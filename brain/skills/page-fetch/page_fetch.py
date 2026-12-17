#!/usr/bin/env python3
"""Fetch public web pages through a real browser on this computer, for agents the cloud can't serve.

A cloud session's requests come from a data centre, so many sites answer them with a 403, a
bot check or a block. The same page opened in a real Chrome (or Edge) on the owner's own computer
usually just loads. This opens each URL in that browser, waits for it to settle, and saves:
  NN-<name>.txt   the page's visible text
  NN-<name>.html  its HTML, as the browser has it after scripts ran
  NN-<name>.png   a full-page screenshot
  files/          files the page links to, when their extension is asked for (--files)
  index.md        one line per URL: status, title, final address, what was saved
A URL that is itself a file (a .xlsx, a .glb) is saved straight into files/.

Public pages only: it never signs in, and it isn't for getting round a site's terms or a paywall.

Usage:
  python page_fetch.py --out <folder> URL [URL ...]
  python page_fetch.py --out <folder> --list urls.txt
Options:
  --files pdf,csv,xlsx   download linked files with these extensions (default: a common set; "" for none)
  --wait 5               extra seconds after load, for bot checks and late scripts (default 5)
  --browser chrome       chrome, msedge or chromium (default: chrome, then msedge if Chrome isn't installed)
  --profile <folder>     the browser profile it keeps between runs (default: ./page-fetch-profile beside --out)
  --headless             no window (default: a real window, which passes more bot checks)

Needs Python 3.9+ and the playwright package (pip install playwright). It uses the installed
Chrome or Edge, so no browser download is needed; with --browser chromium run
"python -m playwright install chromium" once.
"""
import argparse
import os
import re
import sys
import time
from urllib.parse import urljoin, urlparse, unquote

DEFAULT_FILES = "pdf,csv,xlsx,xls,xlsm,ods,zip,json,xml,txt,docx,doc,pptx,glb,gltf,obj,fbx,stl,usdz,mp3,wav,mp4"


def slug(url, n):
    p = urlparse(url)
    name = (p.netloc + p.path).strip("/").replace("/", "-") or "page"
    name = re.sub(r"[^A-Za-z0-9._-]+", "-", name)[:60].strip("-.") or "page"
    return f"{n:02d}-{name}"


def ext_of(url):
    return os.path.splitext(unquote(urlparse(url).path))[1].lower().lstrip(".")


def safe_name(url, folder):
    base = os.path.basename(unquote(urlparse(url).path)) or "file"
    base = re.sub(r"[^A-Za-z0-9._-]+", "-", base)[:100] or "file"
    stem, ext = os.path.splitext(base)
    out, i = os.path.join(folder, base), 2
    while os.path.exists(out):
        out = os.path.join(folder, f"{stem}-{i}{ext}")
        i += 1
    return out


FETCH_JS = """async (url) => {
  const r = await fetch(url, {credentials: 'include'});
  if (!r.ok) return {ok: false, status: r.status};
  const b = new Uint8Array(await r.arrayBuffer());
  let s = '';
  for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode.apply(null, b.subarray(i, i + 0x8000));
  return {ok: true, status: r.status, url: r.url, data: btoa(s)};
}"""


def save_file(context, url, folder, referer=None, wait=3):
    """Download one file from inside a browser page on the file's own site, so the request goes out as
    the real browser's (a bot check that passes the page passes the file too). Returns (path, bytes)."""
    import base64
    os.makedirs(folder, exist_ok=True)
    origin = "{0.scheme}://{0.netloc}/".format(urlparse(url))
    page = context.new_page()
    try:
        page.goto(referer if referer and urlparse(referer).netloc == urlparse(url).netloc else origin,
                  wait_until="domcontentloaded", timeout=90_000)
        try:
            page.wait_for_load_state("networkidle", timeout=15_000)
        except Exception:
            pass
        time.sleep(wait)
        r = page.evaluate(FETCH_JS, url)
        if r.get("ok"):
            body = base64.b64decode(r["data"])
            path = safe_name(r.get("url") or url, folder)
            with open(path, "wb") as fh:
                fh.write(body)
            return path, len(body)
        # Not allowed from a page: let the browser itself download it.
        try:
            with page.expect_download(timeout=120_000) as d:
                try:
                    page.goto(url, timeout=120_000)
                except Exception:
                    pass
            path = safe_name(d.value.suggested_filename or url, folder)
            d.value.save_as(path)
            return path, os.path.getsize(path)
        except Exception:
            raise RuntimeError(f"HTTP {r.get('status')}")
    finally:
        page.close()


def launch(pw, args):
    kinds = [args.browser] if args.browser else ["chrome", "msedge"]
    last = None
    for kind in kinds:
        try:
            opts = dict(headless=args.headless, viewport={"width": 1366, "height": 900}, accept_downloads=True)
            if kind != "chromium":
                opts["channel"] = kind
            return pw.chromium.launch_persistent_context(args.profile, **opts), kind
        except Exception as e:  # not installed: try the next
            last = e
    sys.exit(f"No browser could start ({', '.join(kinds)}): {last}")


def main():
    # A Windows console's code page can't print every character: a page title with a macron stopped a run.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("urls", nargs="*")
    ap.add_argument("--list", help="a text file with one URL per line")
    ap.add_argument("--out", required=True)
    ap.add_argument("--files", default=DEFAULT_FILES)
    ap.add_argument("--wait", type=float, default=5)
    ap.add_argument("--browser", choices=["chrome", "msedge", "chromium"])
    ap.add_argument("--profile")
    ap.add_argument("--headless", action="store_true")
    args = ap.parse_args()

    urls = list(args.urls)
    if args.list:
        with open(args.list, encoding="utf-8") as fh:
            urls += [l.strip() for l in fh if l.strip() and not l.lstrip().startswith("#")]
    urls = [u for u in (x.strip() for x in " ".join(urls).split()) if u]
    if not urls:
        sys.exit("No URLs given.")
    for u in urls:
        if urlparse(u).scheme not in ("http", "https"):
            sys.exit(f"Not a web address: {u}")
    wanted = {e.strip().lower().lstrip(".") for e in args.files.split(",") if e.strip()}
    os.makedirs(args.out, exist_ok=True)
    files_dir = os.path.join(args.out, "files")
    args.profile = args.profile or os.path.join(os.path.dirname(os.path.abspath(args.out)), "page-fetch-profile")

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("The playwright package isn't installed: pip install playwright")

    lines = []
    with sync_playwright() as pw:
        context, kind = launch(pw, args)
        print(f"Browser: {kind}, profile {args.profile}")
        page = context.pages[0] if context.pages else context.new_page()
        for n, url in enumerate(urls, 1):
            name = slug(url, n)
            print(f"[{n}/{len(urls)}] {url}", flush=True)
            # A URL that is a file: download it straight away.
            if ext_of(url) in wanted and ext_of(url) not in ("html", "htm", ""):
                try:
                    path, size = save_file(context, url, files_dir)
                    lines.append(f"- {n}. {url}: file saved, `files/{os.path.basename(path)}` ({size:,} bytes)")
                except Exception as e:
                    lines.append(f"- {n}. {url}: file not saved ({e})")
                continue
            try:
                resp = page.goto(url, wait_until="domcontentloaded", timeout=90_000)
                try:
                    page.wait_for_load_state("networkidle", timeout=20_000)
                except Exception:
                    pass
                time.sleep(args.wait)
                status = resp.status if resp else "?"
                title = page.title()
                text = page.inner_text("body") if page.query_selector("body") else ""
                with open(os.path.join(args.out, name + ".txt"), "w", encoding="utf-8") as fh:
                    fh.write(f"URL: {url}\nFinal: {page.url}\nStatus: {status}\nTitle: {title}\n\n{text}")
                with open(os.path.join(args.out, name + ".html"), "w", encoding="utf-8") as fh:
                    fh.write(page.content())
                try:
                    page.screenshot(path=os.path.join(args.out, name + ".png"), full_page=True, timeout=60_000)
                except Exception:
                    page.screenshot(path=os.path.join(args.out, name + ".png"), timeout=60_000)
                got = []
                if wanted:
                    hrefs = page.eval_on_selector_all("a[href]", "els => els.map(e => e.href)")
                    seen = set()
                    for h in hrefs:
                        h = urljoin(page.url, h).split("#")[0]
                        if h in seen or ext_of(h) not in wanted or ext_of(h) in ("html", "htm"):
                            continue
                        seen.add(h)
                        try:
                            path, size = save_file(context, h, files_dir, referer=page.url)
                            got.append(f"`files/{os.path.basename(path)}` ({size:,} bytes)")
                        except Exception as e:
                            got.append(f"{h} not saved ({e})")
                bits = f"status {status}, \"{title}\", {len(text):,} characters of text, `{name}.txt` / `.html` / `.png`"
                if page.url != url:
                    bits += f", ended at {page.url}"
                if got:
                    bits += "; linked files: " + "; ".join(got)
                lines.append(f"- {n}. {url}: {bits}")
            except Exception as e:
                msg = str(e).splitlines()[0]
                if "Download is starting" in msg:  # the address served a file after all
                    try:
                        path, size = save_file(context, url, files_dir)
                        lines.append(f"- {n}. {url}: file saved, `files/{os.path.basename(path)}` ({size:,} bytes)")
                        continue
                    except Exception as e2:
                        msg = f"{msg}; then {e2}"
                lines.append(f"- {n}. {url}: failed ({msg})")
        context.close()

    index = "# Page fetch\n\n" + "\n".join(lines) + "\n"
    with open(os.path.join(args.out, "index.md"), "w", encoding="utf-8") as fh:
        fh.write(index)
    print(index)


if __name__ == "__main__":
    main()
