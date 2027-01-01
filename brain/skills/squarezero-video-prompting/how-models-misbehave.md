# How AI video models misbehave
**How you direct is yours:** story, shots, style, pace and light. This page is only what the models do that you wouldn't expect.

**How far to trust it:** the skill it's from (August 2026) gave no tests, and numbers here are its rules of thumb. Models change fast, so when a shot matters, try it before planning round a limit. For one model's own wording: [the models](models.md). For making the clips, and their cost: [fal](../fal/SKILL.md).

## Wording
- **From a still, write only what changes,** plus one short line on what holds. Describing the coat, face or room the still already shows makes the model draw them again, and they drift.
- **In a prompt with several shots,** say who it is, the light and the look once at the top. Said again inside a shot, the character is recast; "she" doesn't carry over to the next shot.
- **"No X" can bring X in,** above all where there's no box for negatives. Say what's there instead: "the street stays empty", "his coat is dry under the umbrella". Negatives have to name things: "no modern objects" does nothing, "no plastic, no printed signs" can.
- **Say the camera is locked** if it is. Left unsaid, it drifts or pushes in. Set a move in the tool's slider or in the words, not both: they fight.
- **Say what's seen, not measured.** Models ignore camera heights in metres and count seconds badly. "The table edge cuts across the bottom, the ceiling behind him"; "the door swings until it stops against the wall".
- **A dolly and a zoom often come out the same.** Describe it: she grows faster than the wall behind her.
- **A very slow drift can come out frozen, or as a snap.** Say how far it travels, or add the move in the edit.
- **"Flicker" pumps the whole picture.** Say the flame wavers and the overall light stays even.
- **Don't ask for black bars or scope:** they get painted in. Crop in the edit.
- **Models made in China** (Kling, Seedance, Wan) follow a prompt written wholly in Chinese better, by the source's account. Watch 长镜头 (a long take) against 长焦 (a long lens).

## Movement
- **Faces and hands go when too much moves at once:** the subject, the camera, the background and extra people all draw on the same budget. Take a moving thing out before you reword.
- **The action has to fill the clip.** Too little gives slow motion, idling or a loop; too much gives a blur.
- **Touching, handing over, sitting, falling, pouring** are weak. Stop before the touch and let the cut do it: the reach, then the thing already held.
- **A turn past about 90° invents a face.** Turn less, or pin both ends with a first and a last frame. Orbits, and walking towards a camera that backs away, are the hardest moves.
- **Leaving is easy, arriving is hard.** Someone not in the first frame gets a made-up face: start with a shoulder, hand or shadow already in shot.
- **A thing that's covered or leaves the frame isn't remembered,** and comes back different or not at all. Keep it in view, or lose it on a cut.
- **Small things fail for lack of pixels.** Frame a hand, face or prop closer rather than describing it harder.
- **Extra people walk in** where there's open ground behind the subject. A near wall or a blurred background stops it.
- **Still shaky when this was written:** mirrors, exact counts, crowds with real faces, and small text that has to stay the same.

## First and last frames
- **Make the last frame by editing the first,** never from a new prompt, or you get a dissolve, a changing face or a breathing background.
- **Change one thing between them:** the pose, the camera or the light. Too far apart, and it morphs; make a middle frame and two clips.
- **Extending a clip,** the model sees only its tail. Describe where things are at that moment ("mid-step, right foot forward"), or it starts again from rest.
- **The still's shape decides the clip's,** whatever the tool's setting says. Make 9:16 as 9:16.

## Light
- **It flips on the reverse angle** if you say "light from the left" in both shots. Fix it in the room (the lamp on the far desk), then say which side of the face it falls on for each camera.
- **Close-ups lose it.** Once the lamp is out of frame, light goes soft and frontal. Name it, and one thing it does: "the nose shadow falls across the cheek nearest us".
- **Night gets prettied up:** lifted blacks, wet roads, haze, blue daylight. Name each light, say the road is dry, and say what's black.
- **One lamp in the picture holds best;** "available light" holds worst, and overcast is the safest outdoors.
- **A shot lit from the wrong side** can be mirrored, if there's no text, parting, scar, watch or ring.

## The same person, place or product
- **Paste the description, never retype it.** Feelings and praise ("anxious", "beautiful") change the face; put them in the pose.
- **A reference picture holds a face; a seed doesn't,** once the framing changes. A head crop for close shots, the whole body for wide ones, lit flat so its light doesn't come too.
- **Each edit of a picture shifts it a little.** Go back to the master every two or three.
- **Strength dials run opposite ways** in different tools. Try one frame.
- **Wet, mud and damage reset** in every new clip: say the state each time.
- **Period scenes keep modern fittings** even with the year named. Name the period's lamps and materials.
- **A product's logo and colour never come out exact.** Lay the real product over a made background, and move the light, not the product. Glossy things reflect a studio that isn't there, so say what they reflect.

## Sound
- **Any face near the camera may start talking.** Say "no speech, no lip movement", and "no music".
- **Lip-sync holds best on short lines, close up, one face at a time.** Put a longer line over the listener.
- **No two clips agree on the room's sound.** Mute them and lay one unbroken bed under the scene.

## Cutting them together
- **The first and last few frames are the worst:** they ramp in and drift out. Leave room to trim, except on clips made between two frames.
- **Fast cutting costs more than it looks.** Clips have a shortest length: 43 cuts from 43 five-second clips is 215 s paid for, for 30 s of film. Take several pieces from one longer clip; they match better too.
- **Two clips that won't match** can take an empty frame between an exit and an entrance, or a short shot with no face in it.
- **Right except for its light or grade?** Change the clip itself (video to video) before making it again.
- **The same fault twice from the same prompt** won't fix itself. Change the shot, not the words. Hands and teeth are the exception.

**Where it came from:** cut down on 28 Dec 2026 from [DirectorSKILL](https://github.com/wuwangzhang1216/DirectorSKILL) (MIT, [licence](../sources/wuwangzhang1216-DirectorSKILL/LICENSE)), 140,000 words of directing craft, templates and 20 director styles, which are at that link.
