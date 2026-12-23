# Cutting to a song: what to aim for, and the traps
*Beside the [footage-edit skill](SKILL.md#cutting-to-music), which has the tools. The aim is first; the rest is to look up when you reach it. It was learned on sports footage cut to songs with a heavy bass, so where your song or your footage is another kind, trust what you hear and see over a line here.*

**How much a job needs:** a holiday montage may only want `--cut-to-beat --beat-every 4` and a look. Planning the cuts pays when chosen moments have to meet chosen notes. Where a voice or the event itself leads the edit, the song goes under it and most of this page doesn't apply.

## What makes it feel on the music
- **The picture does something on the hit.** Cuts within 10 ms of the kicks still felt off where nothing happened in the frame there, or where the cut jumped between two near-identical frames. Fix the hit with nothing to see on it before you fix milliseconds.
- **The hit belongs to the moment that completes something,** not the one that starts it: a landing rather than a take-off, the door open, the plate set down. Find your footage's version.
- **Follow whatever leads the song just then,** which can move from the drums to the bass to the voice. A cut meant for the end of a sung word goes where the word ends, not on the next kick.
- **Accents, not every hit.** A jump, a stutter or a speed change on every beat stops being an accent, and tires soonest on calm footage.
- **When the song changes, let the picture change with it,** most of all where it empties out. (Once, that was half speed from the downbeat where the drums dropped out, back to full speed as they returned. It suited a long, open stretch; the same thing on a small moment only dragged.)
- **Where the music stops, the clip's own sound takes over the clock.** Cut where a sound, a sentence or an action ends, not on a beat nobody can hear. Stop the music on a cut, not part-way through a shot. A shot's own `"audio"` can carry the break (a shout, a laugh).

## The traps in making a moment land
- **Between two fixed moments, the footage has to lose a set amount,** so fewer jumps means bigger ones. Work that out before choosing where to jump, and fix the last moment first, or the ending gets whatever is left.
- **Other ways to find room** than skipping a stretch: move a later moment to the next hit of the same kind, end earlier, drop filler, speed a run-up slightly, or lengthen the song at a matching bar. Tell the owner what it cost.
- **Slowing one moment pushes every later cut late.** The frames it gains can come out of the shot before, sped up a little so it ramps into the slow part. Trimming the shot before instead left a visible skip at the join, on no beat.
- **A jump just before a moment can cut off its start.** Leave its run-up in.
- **A preview that grows into the whole edit** keeps its cuts where they were seen only if the music starts on the same frame grid. A moment the owner liked keeps its frames and its note: fit the footage round it.
- **Shots under half a second** are left out by make_edit unless `"min_clip": 0`, and then every later cut comes early.
- **An edit to two songs:** keep each song's grid, hits and plan apart. One agent syncing both in one go lost track of which grid was which; an agent a song, each with its own side of the footage, is one way round it.

## Finding a moment to the frame
- **Its sound is often the most exact.** On a board, the scrape (2 to 10 kHz) goes nearly silent in the air and snaps back on touch-down, within about 20 ms. A door, a clap or a dropped plate has a sharp start of its own.
- **The camera's vibration** ([gyro_moments.py](gyro_moments.py)) agreed with the sound within about 30 ms. Frames alone were up to half a second out, until looked at on a close `--range` sheet (a frame or two a step).

## The song
- **The tools listen for a low end and count four beats to a bar.** On a waltz, a piano piece or a choir expect them to miss: go by the song's loudness and by ear.
- **A break in the music** is built as the song to the end of a phrase, the silence, then the song again from a strong downbeat, so it comes back in rather than fading up. To lose or repeat bars, jump on the bar line between two bars that sound alike, after the last word of a line.
