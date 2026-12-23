"""Voice a narration in parts with ElevenLabs, each part with its neighbours as context (the voiceover-scripts skill).
It needs the owner's ELEVENLABS_API_KEY, so it runs in the brain's AI job (.github/workflows/ai-job.yml), with code like:
  import os, runpy; os.environ.update(PARTS="<repo path to the parts file>", VOICE="<voice id>"); runpy.run_path("skills/voiceover-scripts/voice_parts.py")
Each call costs ElevenLabs credits (about one per character on its v2 models; the owner's plan says), so voice only on the owner's go.
The parts file: one `id|text` a line (blank lines ignored). Env: PARTS and VOICE (required: a voice id from the owner's
ElevenLabs voices), SEED (default 7; another number is another take), ONLY ("03,07" re-takes those), MODEL (default
eleven_multilingual_v2), STABILITY and SIMILARITY (0 to 1; default 0.5 and 0.75), OUT (default out/vo), NOCONTEXT (ids
voiced without neighbours, e.g. titles).
-> OUT/<id>.mp3 and OUT/<id>.json ({"text", "alignment"} with character times)."""
import base64, json, os, pathlib, requests

H = {"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}
API = "https://api.elevenlabs.io/v1"
VID = os.environ["VOICE"]
MODEL = os.environ.get("MODEL", "eleven_multilingual_v2")
SEED = int(os.environ.get("SEED", "7"))
ONLY = set(filter(None, os.environ.get("ONLY", "").split(",")))
NOCTX = set(filter(None, os.environ.get("NOCONTEXT", "").split(",")))
out = pathlib.Path(os.environ.get("OUT", "out/vo")); out.mkdir(parents=True, exist_ok=True)
parts = [l.rstrip("\n").split("|", 1) for l in open(os.environ["PARTS"]) if l.strip()]
st = {"stability": float(os.environ.get("STABILITY") or 0.5), "similarity_boost": float(os.environ.get("SIMILARITY") or 0.75), "use_speaker_boost": True}
ctx = True
for i, (k, t) in enumerate(parts):
    if ONLY and k not in ONLY:
        continue
    body = {"text": t, "model_id": MODEL, "voice_settings": st, "seed": SEED}
    if ctx and k not in NOCTX:
        if i: body["previous_text"] = parts[i - 1][1]
        if i + 1 < len(parts): body["next_text"] = parts[i + 1][1]
    for _ in range(2):
        r = requests.post(f"{API}/text-to-speech/{VID}/with-timestamps?output_format=mp3_44100_128", headers=H, json=body, timeout=240)
        if r.status_code == 400 and ctx and ("previous_text" in r.text or "next_text" in r.text or "stitch" in r.text.lower()):
            print("no context on this model:", r.text[:200]); ctx = False
            body.pop("previous_text", None); body.pop("next_text", None); continue
        break
    if r.status_code != 200:
        print("failed", k, r.status_code, r.text[:300]); continue
    j = r.json()
    (out / f"{k}.mp3").write_bytes(base64.b64decode(j["audio_base64"]))
    (out / f"{k}.json").write_text(json.dumps({"text": t, "alignment": j.get("alignment")}))
    end = ((j.get("alignment") or {}).get("character_end_times_seconds") or [0])[-1]
    print(f"made {k} {end:.2f} s")
s = requests.get(f"{API}/user/subscription", headers=H, timeout=30).json()
print("plan: used", s.get("character_count"), "of", s.get("character_limit"))
