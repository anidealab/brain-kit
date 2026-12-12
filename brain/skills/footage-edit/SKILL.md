---
name: footage-edit
description: "Turn real clips (drone, action cam, phone) into a finished edit with make_edit.py: Gyroflow stabilising, picked moments or whole clips, straight cuts or crossfades, cuts on the beat of a music track, music ducked under a voiceover, captions from Whisper, a colour LUT, a loudness target, and a landscape edit, a vertical cut that can follow the subject, and stills. Also planning cuts so a chosen moment lands on a chosen hit, and finding moments from an action camera's gyro. Runs free on the owner's computer with FFmpeg; a GPU only makes it quicker. Use for any edit of real footage or Gyroflow job."
---

# Footage edits: real clips to a finished edit
Raw clips go in; a finished edit comes out. [make_edit.py](make_edit.py) does the whole job from one folder of clips and one small options file, so a job can be run again, changed and run again. Titles, motion graphics and [video made from code](../hyperframes/SKILL.md) are another kind of job: this skill cuts real footage. So is making a clip with an AI video model ([fal](../fal/SKILL.md), its prompt written by [squarezero-video-prompting](../squarezero-video-prompting/SKILL.md)), though once made, such clips cut like any other.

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
Checks never go in `Edits\<job>\`: that's the folder the owner opens to watch their edits, so keep it to the edits. Paths in `edit.json` may be relative to the job's folder. Gyroflow writes each stabilised clip beside the raw one, and the script moves it straight to `Stabilised`. A clip the owner has already stabilised goes in `Stabilised\<job>\`, and the job runs with `--skip-gyroflow`. For several cuts of one long clip, hard-link it into each job's folder (`New-Item -ItemType HardLink` on a PC) rather than copying it.

## What make_edit.py does
`python skills/footage-edit/make_edit.py "<job>"` (or `--all`: every job with no `done.json` yet):
1. **Stabilises** each clip with the Gyroflow command line, using the gyro data the camera wrote into the file. A clip Gyroflow can't read (a phone clip, or no gyro data), or every clip when Gyroflow isn't there, is used as it is. `--no-stabilise` skips this.
2. **Cuts:** every clip in filename order, or the moments listed in `edit.json`, trimmed, joined with straight cuts or crossfades, and faded in and out. With music it can snap every cut to the beat.
3. **Sound:** the clips' own sound, a music bed, a voiceover the music ducks under, mixed and brought to a loudness target.
4. **Exports** `<job> - edit.mp4` (landscape), `<job> - vertical.mp4` (1080x1920 for Reels, TikTok and Shorts), `captions.srt` if asked, one still per shot in `stills\`, and `done.json` (the shots used and the options that differed from the plain ones).

With no options it makes a plain edit: whole clips, straight cuts, half-second fades at each end, the clips' own sound at -14 LUFS, and a centred vertical cut.

## The options
Give them as flags, or in `edit.json` under the same names with underscores, so a job keeps its own brief (flags win over the file):
```
{ "segments": [{"clip": "GX010123", "in": 12.5, "out": 18.0}, {"clip": "GX010124", "in": 3.0, "out": 7.2}],
  "music": "track.mp3", "cut_to_beat": true, "beat_every": 2, "vertical": "follow" }
```
| Option | What it does |
|---|---|
| `segments` | The moments to use, in order, by clip name and in and out seconds. Pick them with [watch-video](../watch-video/SKILL.md): its motion and loudness columns find the action, and a `--range` sheet shows a moment in detail. Without it, every clip, whole. Any number works: a long filter graph goes to FFmpeg in a file, since Windows caps a command line. Per segment: `"speed"` (0.5 is half speed, its sound stretched to match); `"smooth": true` makes the in-between frames instead of repeating them (slow on a CPU); `"audio"`, that shot's own sound level in place of `clip_audio`; `"xfade"`, a crossfade into it in place of `--transition`; `"fade_in"` and `"fade_out"`, a dip from or to black, picture and its own sound, while the music plays on. |
| `--trim START END` | Seconds off the start and end of every clip (a drone's takeoff and landing). |
| `--min-clip` | Shots shorter than this are left out (default 0.5 s). Set it to 0 for any planned cut with short shots, or every later cut moves. |
| `--transition` | Crossfade seconds between shots; 0 (the default) is a straight cut. A crossfade overlaps two shots, so the film is that much shorter than the shots add up to. |
| `--fade` | Fade in from and out to black, picture and sound (default 0.5 s; 0 for none). |
| `--fade-out`, `--end-hold` | A different fade at the end, and seconds of black after it while the music plays on and fades out. |
| `--size`, `--fps` | Output size, like `1920x1080`, and frame rate; default the first clip's. Clips of other shapes are filled and cropped to fit. |
| `--lut look.cube` | A colour grade over every shot. [grade_lut.py](grade_lut.py) writes a gentle one (gamma, contrast, saturation; black and white stay put, so bright snow or sky doesn't clip): try it on stills first. |
| `--clip-audio` | Level of the clips' own sound: 1 as recorded, 0 off. Default 1, or 0.3 under music or a voiceover. |
| `--music`, `--music-start`, `--music-volume` | A music bed, from a point in the track; looped if short, faded out at the end. |
| `--cut-to-beat`, `--beat-every N` | Shorten each shot so every cut lands on a beat, or every Nth (4 = each bar, counted from the bar lines). With a crossfade, the new shot is fully in on the beat. The grid comes from `--beats`, or `<track>.beats.json` beside the music, or is made with [beat_grid.py](beat_grid.py) (needs librosa). |
| `--voiceover`, `--voiceover-start` | A voice laid over the edit; the music ducks under it while it speaks. Writing and voicing one: [voiceover-scripts](../voiceover-scripts/SKILL.md). |
| `--captions` | `voiceover` or `clips` (transcribed by Whisper), or an `.srt` file. Burned into both cuts, sized for each, and saved as `captions.srt`. `--whisper-model` (default `small`) and `--language` tune it. The model downloads on first use. |
| `--loudness` | The mix's target in LUFS (default -14, right for social; -16 suits YouTube and the web). It's measured, then the whole mix is turned up or down once, with peaks held under -1 dB. |
| `--vertical` | `centre`; `follow`, which finds the subject in each frame (what stands out and what moves) and glides the crop after it (needs numpy); `keys`, from `vertical_keys` in `edit.json` (`[[seconds, 0 to 1 across the frame], ...]`); or `none`. |
| `--encoder` | `auto`, `nvenc` or `x264`. `--crf` sets the quality (default 18; lower is better and bigger). |
| `--no-stills` | Skip the stills. |

## Cutting to music
`--cut-to-beat` only shortens shots to the nearest beat. To make a chosen moment hit a chosen beat (a landing on the drop), or to build the bed from pieces of tracks with a silence for a voice:
1. **The grid:** [beat_grid.py](beat_grid.py) writes `<track>.beats.json` (beats and bar lines). A tracker can lock onto half or double the tempo, and its bar lines can sit off the real downbeat: check the one against the kicks and snares, and by ear, before planning on it.
2. **The hits:** [track_hits.py](track_hits.py) lists the low end's onsets (kick, 808, bass) with their strength and where each sits in the bar. Land moments on these, not on grid lines: a grid can run tens of ms off the kicks.
3. **The plan:** [beat_plan.py](beat_plan.py) places each shot so its cut falls on a bar, a song time or a bed time, or so a moment (`"land"`) plays on a hit (`"on_song"`), with every cut on a whole frame. It writes `segments` into `edit.json`, prints each cut and skip, and prints the FFmpeg filter that builds the bed. Then run make_edit without `--cut-to-beat`, with `"music": "bed.wav"` and `"min_clip": 0` (beat_plan warns when a shot is under half a second).

**Rules that save a redo,** from edits that had to be cut again:
- **Hits on landings, not take-offs.** A heavy hit lands best when a trick lands, with any slow motion in the air before it. Find the landing to the frame: on a board, the scrape in the clip's sound (2 to 10 kHz) goes nearly silent in the air and snaps back on touch-down, about 20 ms exact; a camera's vibration spike ([gyro_moments.py](gyro_moments.py)) agrees within about 30 ms; frames alone were up to half a second out. Give every trick a run-up (its airtime plus about 0.3 s), or a jump-forward cuts off the take-off.
- **What sells sync is the picture on the hit.** Cuts within 10 ms of the kicks still felt off where nothing sharp happened in the picture on the hit, or where the cut jumped between near-identical frames. Before showing an edit, look at the frames round each important cut (watch-video `--range` at a frame or two a step) and fix a hit with nothing visible on it.
- **Choose an in-point by what its frame shows.** A cut forward lands on what the shot is about, not past it, and a cut on a drop opens on motion already under way, not its start. `ffmpeg -ss <t>` shows the first frame after t, so seek a few ms early when checking one.
- **No jump inside a move,** even a short one: move its time into a cut before the move.
- **To slow a moment whose later cuts must stay put,** take the frames it gains from the shot before (speed that shot's run-up a little) so it ramps in. Trimming the shot before instead left a visible skip at the join, on no beat.
- **Where the music stops,** cut slowly and by the sound, one or two cuts, not on the beat, and stop the music on a cut, not part-way through a shot. A shot's own `"audio"` can carry the break (a shout, a laugh). Build such a bed as the song to the end of a phrase, the silence, then the song from a heavy drop's downbeat, so the music comes back on the drop.
- **When the footage outruns the music,** make room by moving later moments to the next hit of the same kind, dropping filler, ending earlier or lengthening the song at a matching bar, before skipping a stretch; and say which it cost.
- **Effects are accents.** A jump or a stutter on every hit of a calm clip is too much; keep them for the moments that want them.
- **Plan the ending before the middle,** choosing the last moment with the footage left to the end in view, or the ride-out drags.
- **What the owner liked stays frame for frame.** When growing a preview into the whole edit, start the music on the same grid so every kept cut lands where they saw it, and keep a praised moment's in-point, fitting the footage before it with small jumps rather than moving the moment.
- **One agent per music track** when an edit uses two: each cuts its own part to its own track, and the parts are joined at the end. One agent syncing two tracks lost track of which grid was which.
- **Keep the plan.** `edit.json`, the beat plan and any script that built them go beside the job on the computer (or in the repo, if small), never only in a session's scratch folder: a session's scratch goes when the session does, and a change should be an edit and a re-run.

One idea that worked, for when it fits: where a song's bass and drums drop out, ramp to half speed on that downbeat (`"speed": 0.5, "smooth": true`, starting where the shot before ends, so there's no jump), and snap back to full speed exactly as the drums return.

## The owner's part
- **Their notes are ideas, not rules.** Cutting the edit is the agent's call. Where they say something *can* be done, take it as allowed, not required, and don't turn a best part into a stretch to keep whole: "play it mostly whole" can mean no big skips, not one long take.
- **Their best parts help,** if they give them: which stretches matter most, and which are filler. They may simply hand over the footage and the music and leave the rest to you.
- **A look they can't describe: ask for a reference clip first.** When the owner floats a style they aren't sure of, ask for a clip of an edit that has it before building anything. Guessing effects from a vague description misses, and every miss is a render and a round of notes.
- **Check before sending:** run [watch-video](../watch-video/SKILL.md) on the edit and look at its sheet (dead frames, bad crops, black edges, a frozen stretch), unless the owner says they'll check it themselves. Then tell them where the files are on their computer.

## The camera's own motion
[gyro_moments.py](gyro_moments.py) reads the gyro an action camera or drone writes into the original file (with telemetry-parser, Gyroflow's library, MIT or Apache 2.0) and lists landings (a spike in the vibration), airtime candidates, spins (about 350 degrees in 2.5 s) and each second's vibration and turning; `--swings` lists every quick look or turn of the view, and `--picture` checks each against the video's own sideways slide. `--match stabilised.mp4` gives the times in a trimmed or stabilised copy, matched on the sound. Run it on every clip that has gyro data before choosing moments: it finds moves nobody listed. A 180 doesn't show on a head or chest camera, and a smooth glide looks like airtime, so check each candidate on a `--range` sheet, and plan by what the frames show (a named "spin" can turn out to be a turn on the ground).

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
- **Screen recordings are variable frame rate** (a frame only when the screen changes), so `-ss` before `-i` at an in-point inside a still stretch jumps to the next change: seek early and hold the frame with the `fps` filter. Any cut from a screen recording wants the same.
- **A one-word shout in wind** is easy for Whisper to miss: where a moment matters, read the loudness column and listen to the range rather than trusting the transcript.
- **Upscaling** is done to the finished edit, or to the shots that need it, never in the script, and only to the keepers once the cut is settled. Free on the owner's computer: Real-ESRGAN's portable `realesrgan-ncnn-vulkan` (BSD 3-Clause; any GPU with Vulkan) upscales frames FFmpeg splits out, joined again with the original sound; slow, but fine for short clips. Better and paid: a video upscaler such as SeedVR2 on a rented GPU, or one fal hosts ([fal](../fal/SKILL.md)); spending is the owner's go.

Tell the owner what you made and how (which clips and moments, which preset, what the music and voice are, what you checked), and what it cost them, if anything.
