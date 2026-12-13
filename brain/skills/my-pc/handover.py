r"""Files from the PC (or Mac) to a cloud session, or to the owner, through Cloudflare R2: the default way to move a file.

Why: a job's `artifact` is kept on a storage host a cloud session's network can refuse or crawl on (a 150 MB render
stalled; through R2 it came down in seconds), and a temporary git branch is slow for anything big and leaves a branch
to delete. R2 is quick from anywhere, and its links work in any browser.

    In a job on the PC or Mac:   python handover.py up FILE_OR_FOLDER ...
        uploads each file (a folder's files, not its sub-folders) to the bucket and prints one line a file:
        LINK <name> <bytes> <link>     the link works for a day, and downloads the file under its name
    In the cloud session:        gh run view <run id> -R <owner>/<repo> --log | python3 handover.py get <folder>
        downloads every file a LINK line names into <folder>

The key: CLOUDFLARE_R2_TOKEN, or CLOUDFLARE_API_TOKEN, a Cloudflare API token with "Workers R2 Storage: Edit"
(R2's S3 keys come from the token itself: the access key is the token's ID and the secret its SHA-256, as Cloudflare's
docs say under "Get S3 API credentials from an API token"). The job's workflow passes it in from the repo's secrets.
The bucket (HANDOVER_BUCKET, default brain-handover) is made on first use, with every file deleted after 7 days, so
it stays on R2's free plan. No token, or R2 not reachable: it says so and exits 3, and the job falls back to the
`artifact` input. Needs boto3 on the computer that uploads (installed on first use); `get` needs only Python.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

API = 'https://api.cloudflare.com/client/v4'
BUCKET = os.environ.get('HANDOVER_BUCKET', 'brain-handover')
DAYS = 7
PREFIX = 'handover/'


def say(*a):
    print(*a, flush=True)


def _cf(method, path, token, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b'{}')
        except ValueError:
            return e.code, {}


def _boto3():
    try:
        import boto3  # noqa: F401
    except ImportError:
        say('installing boto3 (once)')
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet', '--user', 'boto3'], check=True)
        import importlib
        import site
        sys.path.append(site.getusersitepackages())
        importlib.invalidate_caches()
    import boto3
    from botocore.config import Config
    return boto3, Config


def client():
    """The S3 client for R2, with the bucket made if it isn't there; None, said why, if R2 can't be used."""
    token = (os.environ.get('CLOUDFLARE_R2_TOKEN') or os.environ.get('CLOUDFLARE_API_TOKEN') or '').strip()
    if not token:
        say('R2: no CLOUDFLARE_R2_TOKEN or CLOUDFLARE_API_TOKEN in this job (is it in the repo\'s secrets and the workflow?)')
        return None
    code, v = _cf('GET', '/user/tokens/verify', token)
    tid = ((v or {}).get('result') or {}).get('id')
    if code != 200 or not tid:
        say(f'R2: the token did not verify ({code})')
        return None
    acct = os.environ.get('CLOUDFLARE_ACCOUNT_ID')
    if not acct:
        code, a = _cf('GET', '/accounts', token)
        accts = (a or {}).get('result') or []
        if not accts:
            say(f'R2: the token sees no account ({code})')
            return None
        acct = accts[0]['id']
    code, b = _cf('GET', f'/accounts/{acct}/r2/buckets/{BUCKET}', token)
    if code == 404 or (code == 200 and not b.get('success', True)):
        code, b = _cf('POST', f'/accounts/{acct}/r2/buckets', token, {'name': BUCKET})
        if code not in (200, 201):
            say(f'R2: could not make the bucket {BUCKET} ({code}: {str(b)[:300]}); R2 may not be turned on in the Cloudflare account')
            return None
        rule = {'rules': [{'id': f'expire-{DAYS}d', 'enabled': True, 'conditions': {'prefix': ''},
                           'deleteObjectsTransition': {'condition': {'type': 'Age', 'maxAge': DAYS * 86400}}}]}
        lc, lb = _cf('PUT', f'/accounts/{acct}/r2/buckets/{BUCKET}/lifecycle', token, rule)
        say(f'R2: made the bucket {BUCKET}' + ('' if lc == 200 else f'; its {DAYS}-day expiry failed ({lc}: {str(lb)[:200]})'))
    elif code != 200:
        say(f'R2: the bucket {BUCKET} answered {code} ({str(b)[:300]})')
        return None
    boto3, Config = _boto3()
    return boto3.client('s3', endpoint_url=f'https://{acct}.r2.cloudflarestorage.com', region_name='auto',
                        aws_access_key_id=tid, aws_secret_access_key=hashlib.sha256(token.encode()).hexdigest(),
                        config=Config(signature_version='s3v4', retries={'max_attempts': 8, 'mode': 'standard'},
                                      request_checksum_calculation='when_required',
                                      response_checksum_validation='when_required'))


def up(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            files += sorted(os.path.join(p, n) for n in os.listdir(p) if os.path.isfile(os.path.join(p, n)))
        elif os.path.isfile(p):
            files.append(p)
        else:
            say(f'not found: {p}')
    if not files:
        say('nothing to upload')
        return 2
    s3 = client()
    if s3 is None:
        return 3
    for f in files:
        name = os.path.basename(f)
        key = PREFIX + hashlib.sha256(os.path.abspath(f).encode()).hexdigest()[:8] + '/' + name
        s3.upload_file(f, BUCKET, key)
        url = s3.generate_presigned_url('get_object', ExpiresIn=86400, Params={
            'Bucket': BUCKET, 'Key': key, 'ResponseContentDisposition': f'attachment; filename="{name}"'})
        say('LINK', name.replace(' ', '_'), os.path.getsize(f), url)
    return 0


def get(folder):
    os.makedirs(folder, exist_ok=True)
    got = 0
    for line in sys.stdin:
        m = re.search(r'LINK (\S+) (\d+) (https://\S+)', line)
        if not m:
            continue
        name, size, url = os.path.basename(m.group(1)), int(m.group(2)), m.group(3)
        out = os.path.join(folder, name)
        with urllib.request.urlopen(url, timeout=600) as r, open(out + '.part', 'wb') as w:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                w.write(chunk)
        os.replace(out + '.part', out)
        ok = os.path.getsize(out) == size
        say(('got ' if ok else 'SIZE MISMATCH ') + out, os.path.getsize(out))
        got += ok
    if not got:
        say('no LINK lines read (pipe in the job\'s log)')
    return 0 if got else 2


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'up':
        sys.exit(up(sys.argv[2:]))
    if len(sys.argv) == 3 and sys.argv[1] == 'get':
        sys.exit(get(sys.argv[2]))
    print(__doc__)
    sys.exit(2)
