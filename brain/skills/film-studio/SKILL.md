---
name: film-studio
description: "Build a 3D film set from code and shoot it, while the owner watches it go up in a window: shapes, lights, surfaces, wet ground, fog, GLB models and your own three.js pieces, real pictures a second or two after each change, cameras, sound and a finished mp4. Several agents can work in one set, each with its own pointer. Use for a 3D scene, a product or place built in 3D, a short film or background shot in one, or a video of agents building something."
---

# The film studio

A 3D set that agents build by writing short scripts. Each line that changes the set is a move the owner sees your pointer make in the window, with your reason beside it. You look at real pictures of the set as you go, then put cameras in it and film it.

**Its manual is `README.md` in the studio's own folder, once it's set up: read it before you build anything** (it says at the top what you can leave out). This page is only how to set it up, and what's worth knowing before a job in it.

## How it fits the brain
- **It isn't on the computer until the owner asks for a set or a film.** This folder is only the instructions: the studio is a 4 MB download, and about 60 MB once it's set up (150 MB more if it has to fetch a browser to draw with). Say so in a line before the first set-up, and wait for their OK.
- **Where it goes:** a `film-studio` folder beside the brain's folder on the owner's computer, never inside the brain: sets and films are too big for it. Put a line about it in the note about their computer, on the systems shelf, and finished films where the owner keeps their videos.
- **Work on the owner's computer,** so they can watch: a session there ([getting-started](../getting-started/SKILL.md) says how). A window started by a job from the [my-pc](../my-pc/SKILL.md) runner closes when the job ends, so the runner is for looks and films, not the window. A cloud session can build and look, slowly, and hands over an `export`.
- **Something new goes to a fresh maker** with a short brief and the manual, kept off this brain's old notes on films: [handoff](../handoff/SKILL.md#new-creative-work-the-maker-reads-only-the-brief) says how, and when to skip it.
- **[One page for any short film](any-short-film.md)** goes to that maker with the brief: what a good one is, and the few things that hold whatever it's about or made with.
- **Several agents at once:** [agent-tree](../agent-tree/SKILL.md) says when it's worth it.

## Set it up (once)
1. **Node 22.15 or newer** (`node --version`). If it's missing or older, install it from https://nodejs.org with the owner's go.
2. **Get the studio:** download https://anidealab.com/skills/agent-studios.zip and unzip it somewhere temporary. The studio is `film-studio/app` in it: copy that folder to where "How it fits the brain" says, as `film-studio`. Everything you make is kept inside it (`sessions/`, `work/`), and a newer copy goes over the old one without touching those two.
3. In that folder:
   ```bash
   npm ci
   ```
   ```bash
   node studio run examples/first-set.mjs --look
   ```
   It prints where a picture is. Open it: a red vending machine at night, mirrored in wet ground. That's the whole studio working. It's only a test, not a look to copy.
4. **If it says there's no browser to draw with:** it uses Playwright's Chromium, or else the Chrome or Edge that's on the computer. This fetches Chromium, once:
   ```bash
   npx playwright install chromium
   ```
5. Open the window for the owner: `node studio window first-set`. It plays the set going up from the first line. `node studio window demo` is a finished one, four agents building a bus stop at night.

`ffmpeg` is needed for mp4 files only: the film itself, and films of the window. Without it everything else works.

## Running a job
**How you build it is yours:** what goes up first, the look, the light, the cameras, how many of you there are. All of it comes from what this one is for. A bottle on a white table, a sunny kitchen and a wet street at night need almost opposite things.

**A good one:**
- Anyone can tell where they are and what they're looking at, at the size it'll be watched.
- It looks like one place, made on purpose, in a light that suits it.
- What the owner wants people to remember is what they remember.
- The owner saw it go up, and had their say while a change was still cheap.

**Worth knowing before you start:**
- **Only the pictures tell you if it looks right.** The numbers don't, and nor does `node studio check <session>`, which finds what floats, sinks, overlaps or costs too much. Open them, and judge what's there, not what you meant. Look at a shot moving, too: one that's right as a still can tell its story backwards.
- **Some things are dear to change late:** the frame's shape (a phone video, a wide film), how long it runs, what it's for. Settle those with the owner first. A picture they like is the best brief there is: `picture:` puts it beside your own view.
- **The window plays the build from its first line and keeps itself up to date,** so give the owner its address as you start.
- **A wrong size or place shows in rough shapes,** before anything's been made well, and rough shapes let other agents work round them.
- **Light changes a set more than detail does,** and it's what gets squeezed out at the end, so leave it room.
- **A look takes seconds and a film takes minutes** (a full-size one can take hours without a graphics card), so let the owner see looks before you film, and a small quick film before the full one. Then it's shots, a cut, sound, `node studio film <session>`.
- `s.take("...")` keeps a moment for the film of the making.

**With several agents,** each needs to know who has which part, by place and by name (one of you has the world and the lights), its own `by` and role, and the manual to read. They see each other's work as it lands and can talk with `s.say`. As many as the set has separate parts.

**A video of the making:** `node studio record <session> --pace fast` films the window from the first line to the last, tall or wide. `node studio export <session> <folder>` makes a folder that replays the set on any computer.

## What to expect
- **With a graphics card** a look takes a second or two. **Without one** (most cloud machines) the first picture takes 15 to 30 seconds, a small quick film of 8 seconds about 7 minutes, and a full-size film can take hours: keep looks small, or build there and film on the owner's computer. The manual's "Good to know" has the settings for a quick one.
- **In the cloud, the owner can't open your window.** Send them the pictures, and an `export` to play themselves.
- **People and animals aren't in it.** Sets, objects, vehicles, signs, places are what it's good at. Bring anything else in as a GLB model, and check that its licence allows the use.
- `STUDIO_GRAPHICS=software` draws without the card, if a driver misbehaves. `node studio painter` says how the part that draws is doing, and `--restart` gives a new one.

## If something goes wrong
| What you see | What it is |
|---|---|
| `there's no command` or odd errors straight away | You're not in the studio's folder, or `npm ci` hasn't run there |
| `there's no browser to draw with` | Step 4 above |
| `the painter gave up`, and 60 s | A full-size picture is too much for a computer without a graphics card. Look at the usual size, or film that one moment (the manual, "A big set") |
| The picture is black | There's no light where the camera looks. `s.world({ exposure: 2 })` shows what's there, then light it |
| The window's address doesn't open | `node studio stop`, then `node studio window <session>` again |
| `ffmpeg isn't on this computer's path` | Install ffmpeg with the owner's go, then run it again |
