---
name: watch-video
description: "See a video without playing it: watch_video.py turns one into a contact sheet stamped with times, a frame at each scene change, a transcript (Whisper), and motion and loudness per second, with an index.md to read first. Use to check a video an agent made before showing it, pick the best moments from raw footage, follow what a clip says and shows, study a reference film's camera shot by shot (camera-study.md), or hand a builder a moment of a reference video with how it moves and what's said around it (moment_context.py). Needs FFmpeg, so it usually runs on the owner's computer."
---

# Watching a video
An agent can't play a video, but it can read pictures and text. `watch_video.py` (this folder) turns one video into both, so any agent can see what's in it and when.

## Run it
```
python3 skills/watch-video/watch_video.py clip.mp4                     # -> clip.watch/ beside the clip
python3 skills/watch-video/watch_video.py clip.mp4 -o out/ --grid 6x4  # more frames on the sheet
python3 skills/watch-video/watch_video.py clip.mp4 --range 40 55       # a closer look at one part
python3 skills/watch-video/watch_video.py clip.mp4 --at 12.5 13 13.5   # single frames, full size
```
Then read `index.md`, and open `sheet.jpg` and the frames in `scenes/` as images. It writes:
- **`sheet.jpg`**: a grid of frames across the clip, each stamped with its time. Longer clips get one sheet per 5 minutes (`--sheets` sets it).
- **`scenes/`**: a frame just after each scene change (`--scene` sets how big a change counts, 0 to 1, default 0.3; `--max-scenes` caps them, 24 unless you say).
- **`at/`**: the frames asked for with `--at`.
- **`transcript.txt` and `transcript.srt`**: what's said, with times, if Whisper is there (below).
- **`index.md` and `index.json`**: the clip's facts, then a timeline with motion, loudness, scene changes and what's said in each second (or each few seconds, so a long clip stays about 60 rows).

## Where it runs, and what it needs
- **FFmpeg and ffprobe on PATH, and Python.** Nothing else, for everything but the transcript. The script stops at once and says so if either is missing.
- **Where:** wherever the video and FFmpeg both are, which is usually the owner's computer. A session already on that computer runs it there. From a cloud session it's a job through the runner ([my-pc](../my-pc/SKILL.md), or the my-mac skill on a Mac): `checkout` on, so the job has this script; `python`, not `python3`, on a PC; `-o` to a folder the job attaches as its `artifact`, so you can open the index and sheets. A cloud session can run it itself on a small clip it holds, if `ffmpeg -version` answers there: many have no FFmpeg, and none has the owner's footage.
- **No FFmpeg on the owner's computer:** installing it is the owner's go. On a PC, my-pc's "Things to know" has how, and the trap with `winget` from a job.
- **The transcript needs Whisper** where it runs: `pip install faster-whisper` (or `openai-whisper`), set up once, on the owner's go. Without one, the script writes everything else and `index.md` says there's no transcript; `--no-transcript` skips the try. The model downloads on first use, to the computer it runs on (`small` was 461 MB with openai-whisper): `--model tiny` is quick, `small` (the default) is better, `large-v3` is best and slow on a CPU. `--language en` saves it guessing the language.
- **A GPU makes the transcript quick.** It uses an NVIDIA GPU when faster-whisper finds CUDA, and the CPU otherwise (a Mac runs it on the CPU). On Windows the GPU also needs NVIDIA's cuBLAS and cuDNN beside faster-whisper (`pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"`); the script puts their folders on the PATH itself. On one PC's GPU the small model took about 30 s for a 4.5-minute video. If a run on a PC with an NVIDIA card dies on `cublas64_12.dll`, install those two packages: the CPU is far slower on a long video.

## Ways to use it
- **Check a video an agent made** before showing anyone: run it on the output, look at the sheet for dead frames, bad crops, text running off the edge or a frozen stretch, and fix them.
- **Pick the best moments from raw footage:** the motion column finds the action, loudness finds the shouts and the crashes, scene changes split long recordings, and a `--range` sheet shows one moment in detail. All three find the loud and the fast: quiet moments (vows, an interview, a slow walk through a house) don't spike, so find those in the transcript and closer sheets. Write the picks as in and out times.
- **Follow a talking video:** the transcript with times, plus a sheet, is usually enough to cut or caption it.
- **Hand a builder a moment, not only a still.** When a reference video's pictures (its illustrations, scenes or graphics) are remade as assets of the owner's own, a still and a one-line note lose what the moment says and how it moves: what looks like one action in the still can turn out, with the frames and words around it, to be another, making a different point. So for every picture handed to a builder (you or an agent), give three things:
  1. **The still** at the exact time (keep each moment's time to the tenth of a second when you pick it; `--at` grabs it).
  2. **A motion sheet:** frames right through the change, in one grid, so the builder sees what grows, spreads, breaks or vanishes, in what order and from where.
  3. **The words around it,** if anything's said, so it builds the point the picture makes, not only how it looks.

  [`moment_context.py`](moment_context.py) makes 2 and 3 for a list of moments (`NN seconds name` a line) from the video and `watch_video.py`'s `transcript.srt`; its top has the command. Left alone it takes a frame every 0.5 s from 4 s before to 6 s after, and the words 10 s either side; `--before`, `--after` and `--words` fit it to the moment. Run it where the video is.
- **Learn a film's camera, shot by shot** (shot types, what each shot shows, the moves, how far and how fast, what they land on): [studying a film's camera](camera-study.md). `camera_motion.py` finds the shots and measures the moves. A few shots is a small job; a whole film can be an agent a shot, about 150 in a first study, so agree that with the owner first.
- **A second opinion:** a model that watches video itself, such as Google's Gemini through its API, sees motion that stills miss. It needs a key and is paid per use, so it's the owner's go first.

## Things to know
- **Read the index before the pictures.** It says which sheet covers which times and where the scene changes are, so you open only the frames you need.
- **Stills miss motion between them.** A 4x4 sheet of a one-minute clip is a frame every 4 s or so: a flicker, a jump or a half-second glitch can sit between two frames. Where the motion or loudness column jumps, look closer with `--range` or `--at`.
- **Whisper mishears.** On a test clip the `tiny` model got one word in four lines wrong ("still" as "steel"). Check names, numbers and anything that will be quoted against the picture, or run a bigger model. Where there's sound but no speech (music, a tone), it can invent words: openai-whisper wrote a line of nonsense over a plain test tone. So read the transcript against the loudness column and the picture, and use `--no-transcript` on a clip with nothing said.
- **A transcript on its own** (a sound file, or words only): import from `watch_video.py` rather than writing it fresh: with this folder on Python's path, `from watch_video import transcribe`, then `transcribe("talk.mp3", "small", None)` gives `(start, end, text)` lines. It decodes the sound with FFmpeg and hands Whisper the samples, because faster-whisper's own file opening fails where its PyAV package is a mismatched version (a TypeError about `metadata_errors`, on an MP4, a WAV or an MP3 alike), and it finds the GPU's libraries on Windows.
- **Videos stay out of the repo.** The video and its `.watch` folder live on the owner's computer; what goes in the brain is what you found: the times, the picks, and a small sheet if it's worth keeping.

Tell the owner what you looked at and how (the whole clip or a part, with or without a transcript), so they know what a check did and didn't cover.
