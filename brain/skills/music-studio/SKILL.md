---
name: music-studio
description: "Make a track from code while the owner watches and listens in a window: drums, basses, keys, pads and effects, a mixer, numbers and pictures of the sound to work from, and finished WAV and MP3 files. Comes with a drum kit that's free to use in anything. Several agents can work in one song, each with its own pointer. Use for a beat, a loop, a backing track or a full tune, or a video of agents making music."
---

# The music studio

A song that agents make by writing short scripts. Each line is a move the owner sees your pointer make in the window: a note placed, a knob turned, an effect added, with your reason beside it. **You can't hear it.** You work from numbers and pictures of the sound, and the owner is the ears, so render often and ask.

**Its manual is `README.md` in the studio's own folder, once it's set up: read all of it before you make anything.** This page is only how to set it up and how to run a job in it.

## How it fits the brain
- **It isn't on the computer until the owner asks for music.** This folder is only the instructions: the studio is a 6 MB download, and about 500 MB once it's set up, most of it Python's sound and number packages. Say so in a line before the first set-up, and wait for their OK.
- **Where it goes:** a `music-studio` folder beside the brain's folder on the owner's computer, never inside the brain: songs and their sound files are too big for it. Put a line about it in the note about their computer, on the systems shelf.
- **Work on the owner's computer,** so they can watch and listen: a session there ([getting-started](../getting-started/SKILL.md) says how). A window started by a job from the [my-pc](../my-pc/SKILL.md) runner closes when the job ends. A cloud session makes music just as well, but the owner hears it only from the files it hands over.
- **Something new goes to a fresh maker** with a short brief and the manual, kept off this brain's old notes on music: [handoff](../handoff/SKILL.md#new-creative-work-the-maker-reads-only-the-brief) says how, and when to skip it.
- **Several agents at once:** [agent-tree](../agent-tree/SKILL.md) says when it's worth it.

## Set it up (once)
1. **Python 3.11 or newer** (`python3 --version`, or `python --version` on Windows); on an Intel Mac, 3.11, 3.12 or 3.13. The one that comes with a Mac is too old. If there's none that fits, install 3.13 from https://python.org with the owner's go.
2. **Get the studio:** download https://anidealab.com/skills/agent-studios.zip and unzip it somewhere temporary. The studio is `music-studio/app` in it: copy that folder to where "How it fits the brain" says, as `music-studio`. Everything you make is kept inside it (`sessions/`, `work/`), and a newer copy goes over the old one without touching those two.
3. In that folder, on a Mac or Linux:
   ```bash
   python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
   ```
   On Windows:
   ```powershell
   python -m venv .venv; .venv\Scripts\pip install -r requirements.txt
   ```
   From here on, the manual's `python` means `.venv/bin/python` (`.venv\Scripts\python` on Windows).
4. Try it:
   ```bash
   .venv/bin/python -m studio run examples/first_loop.py
   ```
   It prints a line of numbers for eight bars of garage. The first run takes ten seconds or more while the sounds compile; after that it's one or two.
5. Open the window for the owner: `python -m studio window first-loop`. The song goes up from the first line, and the space bar plays it.

It needs no other programs: the MP3s are made without ffmpeg.

## Run a job
1. **Settle the brief in a few lines:** the kind of music, the speed, the key if they care, how long, and a track they like the feel of. Work out what makes that kind of music move (where the kick and snare fall, how busy the hats are, what the bass does between kicks) and say it back.
2. **Open the window before the first line** and give the owner the address.
3. **First, something they can judge.** For most music that's a small whole idea: a few bars with chords, a bass, a tune and a plain beat, on ordinary sounds, standing on a chord loop that's known to work (the manual's "Chords, bass and tune"). Two or three different ones beat one. Music that is its drums (techno, drum and bass) can start with drums and bass.
4. **Then build on the one they like, a part at a time,** with the rest left the same: the bass's sound, then the drums, and so on. A few takes of that part, at the same loudness, for them to rank. Don't say which you'd pick: you can't hear them, and it leans on their answer.
5. **Small steps between:** one or two changes, render, read the numbers against the last render, look at the picture.
6. **Get their ears early and often,** with one plain question: "Is the kick too soft, or right?" Never say it sounds good: you don't know. Say what you were after and what the numbers show. If they turn an idea down, start another rather than polishing it.
7. **Before you call a tune theirs, ask whether it's already a song.** Plain tunes on plain chords often are, and nothing in the studio checks.
8. Keep the good renders (`s.keep`), so there's always one to go back to.
9. **Finish it:** the manual's "Getting loud", then `python -m studio save <session> <name>` for a WAV and an MP3, `--parts` for each track by itself.

**With several agents:** one a track or a pair of tracks (drums, bass, chords and lead), one on the mix, each with its own `by` and role, and the manual to read. None of them can hear the others, but `python -m studio news` and each render's numbers say who changed what, and which tracks are fighting. Settle the key, the speed and who has the low end before they start.

**A video of the making:** open the window full screen and record the screen while it replays, or `python -m studio export <session> <folder>` for a folder that replays it, sound and all, on any computer.

## The sounds, and what you may do with the music
Every sound is made by code, or starts from the drum recordings in `studio/sounds/kit/`. Those are all CC0, given away for any use, and each one's source is listed in that folder's `README.md`. So nothing in the studio stops the owner releasing or selling what they make. To use drum hits of their own, that same page says how; then their own files' terms apply.

## If something goes wrong
| What you see | What it is |
|---|---|
| `No module named studio` | You're not in the studio's folder |
| `No module named numpy` (or another) | You ran the computer's own Python, not `.venv`'s |
| `pip` tries to build something and fails | This Python is too new or too old for a package: make the `.venv` with 3.13 |
| The window's address doesn't open | `python -m studio stop`, then `window` again |
| A render clips, or two tracks are "fighting" | It says so in its line: the manual's "Render, look, decide" says what to do |

`python -m studio selftest` tries every sound and effect, in under a minute.
