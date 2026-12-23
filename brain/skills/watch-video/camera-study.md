# Studying a film's camera, shot by shot

How to learn a reference film's shot types and camera moves properly: what each shot shows, how the camera moves, how far, how fast, how it eases, and what it lands on (a word, a beat, an action). Use it for any reference film whose camera work is worth learning from.

**Start from the question,** written down, because it decides which shots matter and how many. "How do they shoot two people talking?" needs a few shots looked at hard; "what's this film's camera?" needs them all, counted. And it's evidence about one film: say what kind it was with the findings, so its camera isn't taken for how every film should move.

**Why this way:** a contact sheet at one frame every 2 s shows what's in a shot but not how the camera moves; that takes a frame every quarter second, and closer where the move is quick or subtle. And one agent looking at a long film misses too much: 150 shots took an agent each, writing the same fixed stats to be added up, where a 35-second film with 26 joins was read by one.

**What it costs:** an agent a shot is a big job. A first study, of one film, used about 150, each taking about 20 s and 70,000 tokens on a mid-size model. So tell the owner how many shots there are and agree it first, since it's a lot of their plan; their go on the plan covers that many agents ([how many at once](../agent-tree/SKILL.md#how-many-at-once)). A study of a few picked shots is the small version. Look for a study already in the knowledge library before making a new one.

## The steps
1. **Get the film** as a file where the work will run: the owner's computer, through the runner ([my-pc](../my-pc/SKILL.md), or the my-mac skill on a Mac). For a film on a video site that's a downloader such as yt-dlp there; a cloud session usually can't download from one.
2. **A sparse pass:** `watch_video.py` (this folder): scene changes, a still a shot, the transcript, motion a second. For frame-exact cuts and word times, `camera_motion.py` (this folder): `cuts film.mp4 -o work/` writes every cut to the frame (`shots.csv`, each called hard, through black or soft) and labelled sheets of every shot's first, middle and last frame to pick from (`cands-NN.jpg`); `words film.mp4 -o work/words.json` writes Whisper's word times (it needs faster-whisper). Look over the cut list before counting on it: it has missed cuts between dark shots, slow dissolves and a whip pan, and called flashes cuts. Pick the shots your question needs. Where scenes join by moves and morphs rather than cuts, study fixed stretches of a few seconds instead. `cuts` keeps a small copy of every frame in memory, about 4 GB for ten minutes at 24 frames a second, so run it where there's the memory, or on a part of the film.
3. **A dense pass on each picked shot** (`camera_motion.py dense`, below, does steps 3 to 5 in one go): frames every 0.1 s at least, every frame or every second frame where the move is quick, subtle or eases, as grids of at most about 24 frames with the time printed on each.
4. **Measure the move:** `camera_motion.py` tracks the camera's motion between frames (pan, tilt, zoom, roll, and a hint of parallax for a real push or orbit against a zoom) and writes a curve a shot, so how far, how fast and the easing are numbers, not guesses. Run `python3 skills/watch-video/camera_motion.py dense film.mp4 --shots picks.csv --words words.json -o shots/`, where `picks.csv` has `shot,start,end` (seconds) and any other columns you want copied into each `shot.json` (`cut_in`, `cut_out` from `shots.csv`). It needs `opencv-python-headless` and `numpy`, and `matplotlib` for the plot (a cloud session can `pip install` them; a 720p copy of the film is enough, and travels as a run artifact). Its grids are 4 by 6 frames (24) at 400 px a frame, each stamped with its film time and time into the shot; steps it can't believe (motion blur, a dissolve, a flash) are marked `ok` 0 and count as no move, so a fast fly-through can read as nearly still: go by the frames there. Checked on made-up clips: a 1.267x zoom read as 1.269x, a pan of 0.078 widths a second as 0.075. The script's top says how it measures and what each number means.
5. **One folder a shot, standing alone:** its grids, its motion CSV and plot, and a `shot.json` (times, the words over it with their times, the cut in and out, the grids' filenames and times, and the motion summary: total pan and tilt as a share of the frame, zoom as a scale factor, peak and mean speed, whether it starts and ends at rest). Plus a `manifest.md` you write, listing every shot folder. Keep the folders somewhere that outlives the session: the owner's computer, not a session's scratch folder.
6. **If there are too many shots for one agent, one small agent a shot,** in waves of about ten at once, under the plan the owner said go to: each gets only its folder, not the repo, and writes `analysis.json` in the fixed shape below. Its final message is one line, so the coordinator's memory stays clear.
   - **Ten, not twenty:** twenty at once ran through a usage limit after about 90 agents. Or spread the shots over two limit windows.
   - **The coordinator starts every one:** an agent started by an agent usually can't start its own. Each finish costs the coordinator's memory a little, so hand the waves to a fresh session if it's already long ([handoff](../handoff/SKILL.md)).
   - **A mid-size model reads the shot; the smallest only copies numbers.** Tried on ten shots, the smallest model copied and checked the measured numbers as well, but saw worse: it called two orbits pans, read measurement noise as a move on a locked shot, and missed a top-down and an insert. It trusted the numbers over the frames where the mid-size one weighed them.
7. **Add them up:** one agent reads every `analysis.json` and counts and averages them (shot types, moves by shot type, speeds, easing, what a move lands on and how far before), looks again at the best examples, and writes the patterns, with what kind of film it was, as a reference note in the knowledge library, on the shelf of the work it's for. The frames stay on the owner's computer; a few small example strips can go beside the note.

## The clip agent's prompt
Fill in `<FOLDER>` and the film in the first line. Change what counts as in scope to suit the film, drop the keys your question doesn't need and add the ones it does, but give every agent the same ones, or they can't be added up.

```
You're analysing one shot from <the film, in a line: what it is and how it's made> to learn its camera work. Look only in <FOLDER>: shot.json (times, the words over the shot, the measured camera motion), the frame grids (times printed on each frame) and the motion CSV and plot. Open every grid. Don't read anything else and don't edit anything else.

Write <FOLDER>/analysis.json, exactly these keys (strings unless noted; "unsure" is a fine value; don't guess past what the frames show):
{
 "id": "",
 "in_scope": true,                     // false if it isn't the kind of shot being studied (a graphic, archive footage, a title); then fill only id and notes
 "shot_type": "",                      // establishing wide | wide | medium | close | extreme close | insert (prop) | top-down | over-the-shoulder | POV | two-shot | other: ...
 "subject": "",                        // what the shot is about, in a few words
 "captures": "",                       // what the shot shows that the film needs here: a person, a prop, a reaction, the place, a relation between things
 "subject_frame_pos": "",              // where the subject sits: centre | thirds left/right | top/bottom | moves from X to Y
 "subject_frame_share": 0.0,           // rough share of the frame's height the subject fills, at the end
 "camera_height": "",                  // ground | eye level | above head | high | overhead
 "camera_angle_deg": 0,                // down-angle, 0 level, 90 straight down
 "lens_feel": "",                      // wide | normal | long | macro
 "depth_of_field": "",                 // deep | shallow | very shallow
 "focus_pull": "",                     // none, or from what to what and when (s)
 "move": "",                           // locked | push in | pull out | drift sideways (truck) | pan | tilt | orbit | crane up/down | track along | zoom | combined: ...
 "move_direction": "",                 // e.g. "push toward the desk, slight orbit left"
 "move_amount": "",                    // how far, in words and from shot.json's numbers (e.g. "subject grows 1.3x", "pans 40% of the frame")
 "speed": "",                          // very slow | slow | medium | fast, plus a number from shot.json where it helps
 "easing": "",                         // starts at rest? ends at rest? steady speed? ease in, ease out, both
 "move_start_s": 0.0, "move_end_s": 0.0,  // film seconds
 "lands_on": "",                       // the word, beat or action the shot's subject or move lands on, and the offset in seconds (negative = before it), or "none"
 "scene_motion": "",                   // what the people and things in the shot do: still | slow | full speed | one thing moves: ...
 "lighting_colour": "",                // a few words: key light, colour of the place
 "transition_out": "",                 // hard cut | dissolve | match cut | whip | fade | unsure
 "why_it_works": "",                   // one or two sentences
 "confidence": "",                     // high | medium | low
 "notes": ""
}
Your final message: one line, "<id> done" and the shot type and move, nothing else.
```
