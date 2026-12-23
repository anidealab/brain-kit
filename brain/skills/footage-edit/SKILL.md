---
name: footage-edit
description: "Turn real clips (drone, action cam, phone) into a finished edit with make_edit.py: Gyroflow stabilising, picked moments or whole clips, straight cuts or crossfades, cuts on the beat of a music track, music ducked under a voiceover, captions from Whisper, a colour LUT, a loudness target, and a landscape edit, a vertical cut that can follow the subject, and stills. Also planning cuts so a chosen moment lands on a chosen hit, and finding moments from an action camera's gyro. Runs free on the owner's computer with FFmpeg; a GPU only makes it quicker. Use for any edit of real footage or Gyroflow job."
---

# Footage edits: real clips to a finished edit
Raw clips go in; a finished edit comes out. [make_edit.py](make_edit.py) does the whole job from one folder of clips and one small options file, so a job can be run again, changed and run again. Titles, motion graphics and [video made from code](../hyperframes/SKILL.md) are another kind of job: this skill cuts real footage. So is making a clip with an AI video model ([fal](../fal/SKILL.md), its prompt written by [squarezero-video-prompting](../squarezero-video-prompting/SKILL.md)), though once made, such clips cut like any other.

**How it's cut is yours.** This page says what a good edit does, what the tools do, and the traps that have cost a redo. None of it is a style to copy.

## What a good edit does
- **It's about one thing,** and someone who wasn't there could say what.
- **Every shot gives you something, and stays until you've had it.** Too fast reads as fidgeting; too slow, and you're waiting for the next one. The pace belongs to the footage and the sound, not to a number: two halves of one action-cam clip, each cut to its own song, wanted opposite answers, many quick shots to the hard, fast one and fewer, calmer ones to the slower.
- **One thing leads at a time.** *The music*, when the point is energy or mood. *A voice*, when what's said matters: cuts fall where a thought ends. *The event*, when watching it happen is the point (a walk through a house, a ceremony, how a thing is done), and cuts only hide the waiting. A word clipped to make a beat, or a cut that leaves something half done, means the wrong one is leading.
- **The joins don't jolt.** A new shot opens on something already happening and on what it's about, and nothing is cut in the middle of a move.
- **You can hear what's worth hearing:** the words whole, the music under them, the place itself where it matters. Wind can go; a laugh, the vows or a shout may be the best thing in it.
- **It ends on purpose.** With a fixed length, the end gets whatever the middle left over, so choose it early.
- **It suits where it plays:** its shape, its loudness, and whether the words have to be on screen because the sound's off.

## Where it runs, and what it needs
- **Where:** wherever the footage and FFmpeg are, which is the owner's computer. A session already on that computer runs it there; from a cloud session it's a job through the runner ([my-pc](../my-pc/SKILL.md), or the my-mac skill on a Mac), with `checkout` on so the job has these scripts, started with `Set-Location $env:GITHUB_WORKSPACE`, and `python`, not `python3`, on a PC. Attach what you need to look at (the stills, a contact sheet of the edit) as the run's `artifact`. Footage and finished files stay on the computer, never in the repo.
- **Required:** FFmpeg and ffprobe on PATH, and Python. The script stops and says so if FFmpeg is missing. Installing anything is the owner's go; my-pc's "Things to know" has how to install FFmpeg from a job, and the trap with `winget`.
- **Optional, each only when a job asks for it:** Gyroflow for stabilising (below); `numpy` for `--vertical follow` and [grade_lut.py](grade_lut.py); `librosa` and `soundfile` for finding a track's beat ([beat_grid.py](beat_grid.py), [track_hits.py](track_hits.py)); `faster-whisper` (or `openai-whisper`) for captions from speech, through [watch-video](../watch-video/SKILL.md)'s transcriber; `telemetry-parser` and `scipy` for [gyro_moments.py](gyro_moments.py). Without one, the rest still works, and the script says what's missing.
- **A GPU is never needed.** `--encoder auto` uses NVENC where an NVIDIA card has it and x264 on the CPU otherwise (slower, slightly smaller files). Gyroflow renders on the GPU where there is one; `GYROFLOW_GPU=0` makes it use the CPU. Whisper on the CPU is fine for short clips (on Windows the GPU needs NVIDIA's cuBLAS and cuDNN beside faster-whisper; watch-video says how). The slow parts on a CPU are made in-between frames for smooth slow motion (about a minute per second of 2.7K) and upscaling (below).

## Folder layout
The video folder is `Video\` in the brain's folder on the owner's computer (the runner gives a job that folder as `$env:BRAIN_FOLDER`, and the script finds it from there; the PC's note, `knowledge/systems/my-pc.md`, says where it is). `--root` or the env var `VIDEO_ROOT` points it at another folder, such as a bigger drive the PC's note lists. A job keeps one name in every folder:
```
Video\Footage\<job>\raw\       <- the original clips (read only, kept as they are)
Video\Footage\<job>\edit.json  <- the job's options, and its music or voiceover files beside it
Video\Stabilised\<job>\        <- Gyroflow output
Video\Edits\<job>\             <- "<job> - edit.mp4", "<job> - vertical.mp4", captions.srt, stills\, done.json
Video\Checks\<job>\            <- contact sheets and other checks (watch-video -o here)
```
**Keep the plan** beside the job too: `edit.json`, a beat plan, and any script that built them (or in the repo, if small). A session's scratch folder goes when the session does, and a change should be an edit and a re-run.

Checks never go in `Edits\<job>\`: that's the folder the owner opens to watch their edits, so keep it to the edits. Paths in `edit.json` may be relative to the job's folder. Gyroflow writes each stabilised clip beside the raw one, and the script moves it straight to `Stabilised`. A clip the owner has already stabilised goes in `Stabilised\<job>\`, and the job runs with `--skip-gyroflow`. For several cuts of one long clip, hard-link it into each job's folder (`New-Item -ItemType HardLink` on a PC) rather than copying it.

## What make_edit.py does
`python skills/footage-edit/make_edit.py "<job>"` (or `--all`: every job with no `done.json` yet):
1. **Stabilises** each clip with the Gyroflow command line, using the gyro data the camera wrote into the file. A clip Gyroflow can't read (a phone clip, or no gyro data), or every clip when Gyroflow isn't there, is used as it is. `--no-stabilise` skips this.
2. **Cuts:** every clip in filename order, or the moments listed in `edit.json`, trimmed, joined with straight cuts or crossfades, and faded in and out. With music it can snap every cut to the beat.
3. **Sound:** the clips' own sound, a music bed, a voiceover the music ducks under, mixed and brought to a loudness target.
4. **Exports** `<job> - edit.mp4` (the first clip's shape, or `--size`), `<job> - vertical.mp4` (1080x1920 for Reels, TikTok and Shorts), `captions.srt` if asked, one still per shot in `stills\`, and `done.json` (the shots used and the options that differed from the plain ones).

**The vertical cut is the whole edit, cropped.** A short piece for a phone, out of a longer film, is usually a job of its own, cut from the clips again (`--size 1080x1920 --vertical none`).

**A run writes over the job's last one,** so copy a take someone has seen to another name, and check the copy, before you render again.

With no options it makes a plain edit: whole clips, straight cuts, half-second fades at each end, the clips' own sound at -14 LUFS, and a centred vertical cut.

## The options
Give them as flags, or in `edit.json` under the same names with underscores, so a job keeps its own brief (flags win over the file):
```
{ "segments": [{"clip": "GX010123", "in": 12.5, "out": 18.0}, {"clip": "GX010124", "in": 3.0, "out": 7.2}],
  "music": "track.mp3", "clip_audio": 0.3 }
```
| Option | What it does |
|---|---|
| `segments` | The moments to use, in order, by clip name and in and out seconds. Pick them with [watch-video](../watch-video/SKILL.md): its motion and loudness columns find the action, and a `--range` sheet shows a moment in detail. Without it, every clip, whole. Any number works: a long filter graph goes to FFmpeg in a file, since Windows caps a command line. Per segment: `"speed"` (0.5 is half speed, its sound stretched to match); `"smooth": true` makes the in-between frames instead of repeating them (slow on a CPU); `"audio"`, that shot's own sound level in place of `clip_audio`; `"xfade"`, a crossfade into it in place of `--transition`; `"fade_in"` and `"fade_out"`, a dip from or to black, picture and its own sound, while the music plays on. |
| `--trim START END` | Seconds off the start and end of every clip (a drone's takeoff and landing). |
| `--min-clip` | Shots shorter than this are left out (default 0.5 s). Set it to 0 for any planned cut with short shots, or every later cut moves. |
| `--transition` | Crossfade seconds between shots; 0 (the default) is a straight cut. A crossfade overlaps two shots, so the film is that much shorter than the shots add up to. |
| `--fade` | Fade in from and out to black, picture and sound (default 0.5 s; 0 for none). |
| `--fade-out`, `--end-hold` | A different fade at the end, and seconds of black after it while the music plays on and fades out. |
| `--size`, `--fps` | Output size, like `1920x1080`, and frame rate; default the first clip's as it plays, so an upright phone clip first makes an upright edit. Clips of other shapes are filled and cropped to fit. |
| `--lut look.cube` | A colour grade over every shot. [grade_lut.py](grade_lut.py) writes a gentle one (gamma, contrast, saturation; black and white stay put, so bright snow or sky doesn't clip). Its defaults are one bright snow job's, and gamma 1.2 darkens the mids, so set your own for anything else, and try it on stills first. |
| `--clip-audio` | Level of the clips' own sound: 1 as recorded, 0 off. Default 1, or 0.3 under music or a voiceover. |
| `--music`, `--music-start`, `--music-volume` | A music bed, from a point in the track; looped if short, faded out at the end. |
| `--cut-to-beat`, `--beat-every N` | Shorten each shot so every cut lands on a beat, or every Nth (4 = each bar, counted from the bar lines). With a crossfade, the new shot is fully in on the beat. The grid comes from `--beats`, or `<track>.beats.json` beside the music, or is made with [beat_grid.py](beat_grid.py) (needs librosa). |
| `--voiceover`, `--voiceover-start` | A voice laid over the edit; the music ducks under it while it speaks. Writing and voicing one: [voiceover-scripts](../voiceover-scripts/SKILL.md). |
| `--captions` | `voiceover` or `clips` (transcribed by Whisper), or an `.srt` file. Burned into both cuts, sized for each, and saved as `captions.srt`. `--whisper-model` (default `small`) and `--language` tune it. The model downloads on first use. |
| `--loudness` | The mix's target in LUFS (default -14, right for social; -16 suits YouTube and the web). It's measured, then the whole mix is turned up or down once, with peaks held under -1 dB. |
| `--vertical` | `centre`; `follow`, which finds the subject in each frame (what stands out and what moves) and glides the crop after it (needs numpy); `keys`, from `vertical_keys` in `edit.json` (`[[seconds, 0 to 1 across the frame], ...]`); or `none`. |
| `--encoder` | `auto`, `nvenc` or `x264`. `--crf` sets the quality (default 18; lower is better and bigger). |
| `--no-stills` | Skip the stills. |

**What it can't do.** It's a tool, not a limit: where a job needs one of these, use plain FFmpeg or [video made from code](../hyperframes/SKILL.md), before or after it.
- **One picture track:** it can't lay a picture over another shot's sound. Someone talking on under other shots is their sound as the `--voiceover`, with those shots' own `"audio"` low or off.
- **No titles or logos,** and one plain caption style.
- **One LUT for every shot,** so clips from different cameras won't match by themselves: grade copies towards the best-looking one first.
- **No noise cleaning** (FFmpeg has `highpass` and `afftdn`), **and no steadying without gyro data** (its `vidstabdetect` and `vidstabtransform` work from the picture).
- **A clip of another shape is cropped to fill,** which cuts heads off an upright clip in a wide film. To keep the whole picture, make a copy with itself, blurred, at the sides: `ffmpeg -i in.mp4 -filter_complex "[0:v]split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=40[bg];[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0,setsar=1" -c:a copy out.mp4`
- **HDR isn't converted:** a phone's HDR clip comes out 8-bit and still marked HDR. Make it normal colour (Rec. 709) first.

## Cutting to music
For an edit the music leads. What makes a cut feel on the music, and the traps in making a moment land: [cutting-to-music.md](cutting-to-music.md). `--cut-to-beat` only shortens shots to the nearest beat. To make a chosen moment hit a chosen beat (a landing on the drop), or to build the bed from pieces of tracks with a silence for a voice:
1. **The grid:** [beat_grid.py](beat_grid.py) writes `<track>.beats.json` (beats and bar lines). A tracker can lock onto half or double the tempo, and its bar lines can sit off the real downbeat: check the one against the kicks and snares, and by ear, before planning on it.
2. **The hits:** [track_hits.py](track_hits.py) lists the low end's onsets (kick, 808, bass) with their strength and where each sits in the bar. Land moments on these, not on grid lines: a grid can run tens of ms off the kicks.
3. **The plan:** [beat_plan.py](beat_plan.py) places each shot so its cut falls on a bar, a song time or a bed time, or so a moment (`"land"`) plays on a hit (`"on_song"`), with every cut on a whole frame; a shot from another clip names its own (`"clip"`). It writes `segments` into `edit.json`, prints each cut and skip, and prints the FFmpeg filter that builds the bed. Then run make_edit without `--cut-to-beat`, with `"music": "bed.wav"` and `"min_clip": 0` (beat_plan warns when a shot is under half a second).

## The owner's part
- **They set the brief:** what it's for, where it plays, any length, and what must or mustn't be in it. Ask for what you can't work out. The cutting is yours.
- **Take their words as they said them.** "You can" is allowed, not required; "keep", "must" and "no" are fixed. A note on one edit is about that edit, unless they make it general.
- **Their best parts help,** if they give them: which stretches matter most, and which are filler. They may simply hand over the footage and the music and leave the rest to you.
- **What they liked stays as they saw it,** the same frames on the same sound, while the rest changes round it.
- **A look they can't describe: ask for a reference clip first.** When the owner floats a style they aren't sure of, ask for a clip of an edit that has it before building anything. Guessing effects from a vague description misses, and every miss is a render and a round of notes.
- **Check before sending:** run [watch-video](../watch-video/SKILL.md) on the edit and look at its sheet (dead frames, bad crops, black edges, a frozen stretch), unless the owner says they'll check it themselves. Then tell them where the files are on their computer.

## The camera's own motion
[gyro_moments.py](gyro_moments.py) reads the gyro an action camera or drone writes into the original file (with telemetry-parser, Gyroflow's library, MIT or Apache 2.0) and lists landings (a spike in the vibration), airtime candidates, spins (about 350 degrees in 2.5 s) and each second's vibration and turning; `--swings` lists every quick look or turn of the view, and `--picture` checks each against the video's own sideways slide. `--match stabilised.mp4` gives the times in a trimmed or stabilised copy, matched on the sound. On action footage, run it before choosing moments: it finds moves nobody listed. A 180 doesn't show on a head or chest camera, and a smooth glide looks like airtime, so check each candidate on a `--range` sheet, and plan by what the frames show (a named "spin" can turn out to be a turn on the ground).

## Stabilising with Gyroflow
[Gyroflow](https://github.com/gyroflow/gyroflow) (GPL-3.0; it runs on the owner's computer and isn't shipped with the brain, and the videos it makes aren't covered by its licence) stabilises from the camera's gyro data. Install it on the owner's go: on a PC the portable zip from its releases page, since a runner job can't start the Microsoft Store copy ("Access is denied"); then set `GYROFLOW` to its `Gyroflow.exe` if it isn't on PATH. make_edit asks it to keep each clip's sound.
- **Record with in-camera stabilisation off** (DJI's RockSteady and HorizonSteady, GoPro's HyperSmooth), or Gyroflow has no clean gyro data to work from. Most action cameras and drones write gyro data; most phones don't.
- **Presets** in [gyroflow-presets/](gyroflow-presets/) set only the stabilising (the lens profile and gyro data still come from each clip); `--preset <name or path>` picks one, and with none Gyroflow uses its own defaults. Pick by the footage and say which you used; if the owner has a preset of their own, use theirs.

| Preset | For | Smoothness | Max smoothness | Horizon lock | Dynamic zoom window |
|---|---|---|---|---|---|
| `property-walkthrough` | slow fly-throughs of houses and sites; the gimbal look | 0.8 | 2 s | 100% | 8 s (slow, so no visible zoom breathing) |
| `cinematic-cruise` | smooth outdoor cruising, reveals, orbits (Gyroflow's defaults) | 0.5 | 1 s | 100% | 4 s |
| `fpv-fast` | fast, precise flying, chases, proximity | 0.3 | 0.6 s | off (keeps the rolls) | 2 s |
| `action-sports-fpv` | first-person action-cam footage (snowboarding, biking): you see the rider's leans and quick turns, smoothed so it isn't jumpy (zoom limit 120%, lens correction 100%, FOV 1.03) | 0.204 | 1 s | off | 2.98 s |

- **A person's view keeps its horizon free.** Horizon lock is for scenic flying; on a rider's camera it hides the leans that make the footage, so the first-person presets leave it off.
- **Less punched in:** a lower zoom limit, less smoothing or less lens correction barely change the framing, because the dynamic zoom fills the frame again. The output FOV (`"fov"` in a preset's `stabilization`) does, a little: on one snowboard run FOV 1.10 left black corners in a third of the frames and 1.03 in none. Scan the frames the cut uses for black edges after rendering and step the FOV down; dark rock at a frame's edge reads as black too, so compare with FOV 1.0's scan. Change only the FOV when widening: lowering the smoothing to widen made it too shaky.
- **On the command line:** `Gyroflow.exe clip.mp4 --preset <file> -f -t _suffix -p "{ 'codec': 'H.264/AVC', 'bitrate': 100, 'use_gpu': true, 'audio': true }"`; `-t` adds the suffix to the output name beside the clip, and `-f` overwrites. In PowerShell, pipe its output (`2>&1 | Select-Object -Last 3`) so PowerShell waits for it to finish. On a mid-range NVIDIA GPU a short 4K clip took under a minute and a longer one about four; a CPU is several times slower.
- **To stabilise part of a long clip,** export a project (`--export-project 1`), set its `trim_ranges_ms` (`[[start_ms, end_ms]]`) and `stabilization`, and render the project file: the output starts exactly at the trim. A project ignores `-p`, so set its `output` block too (`codec`, `use_gpu`, `bitrate`, `output_folder`, `output_filename`): left alone, one rendered HEVC on the CPU at 8 fps, 47 minutes for 8 minutes of 2.7K.
- **Judge a stabiliser by eye.** A frame-to-frame motion measure can't: on a moving rider it measures the ground sliding past as much as the camera turning. Compare the settings, and let the owner's eyes judge.

## Things to know
- **`ffmpeg -ss <t>` shows the first frame after t,** so seek a few ms early when checking the frame a shot opens on.
- **Screen recordings are variable frame rate** (a frame only when the screen changes), so `-ss` before `-i` at an in-point inside a still stretch jumps to the next change: seek early and hold the frame with the `fps` filter. Any cut from a screen recording wants the same.
- **A one-word shout in wind** is easy for Whisper to miss: where a moment matters, read the loudness column and listen to the range rather than trusting the transcript.
- **Upscaling** is done to the finished edit, or to the shots that need it, never in the script, and only to the keepers once the cut is settled. Free on the owner's computer: Real-ESRGAN's portable `realesrgan-ncnn-vulkan` (BSD 3-Clause; any GPU with Vulkan) upscales frames FFmpeg splits out, joined again with the original sound; slow, but fine for short clips. Better and paid: a video upscaler such as SeedVR2 on a rented GPU, or one fal hosts ([fal](../fal/SKILL.md)); spending is the owner's go.

Tell the owner what you made and how (which clips and moments, which preset, what the music and voice are, what you checked), and what it cost them, if anything.
