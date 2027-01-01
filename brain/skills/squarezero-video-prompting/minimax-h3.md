# Writing a MiniMax H3 prompt
H3 has its own prompt format, from MiniMax's guides. Copy its names and notation exactly. What goes in the shots is yours.

- Full guides, with worked examples: [base modes](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md), [full reference](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md).
- Lengths are 4 to 15 s. Keep model name, duration, shape and settings out of the prompt, apart from the alignment line and cut times.
- Write in English. Keep dialogue, lyrics and visible text in their own language.

## Base modes: text, first frame, last frame, both
Three fields, in this order, a blank line between:
```text
integrated_multimodal_description: [Shot 1] ...

overall_soundscape: ...

non_diegetic_music: ...
```
With frames, one of these is the first line, then a blank line. `N` is the last shot's number, `S.SS` the duration to two decimals.
```text
(first frame) For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.

(first and last) How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot N) aligns with the S.SS-second mark of the target video.

(last frame only) How the reference pictures align with the target video — <Picture 1> (from [Shot N]) aligns with the S.SS-second mark of the target video.
```
The labels in round brackets are not part of the prompt. A last-frame-only picture belongs to the last shot, not Shot 1: write an earlier state that arrives at it. Between a first and a last frame, one continuous shot usually works best.

## Notation
- **Shots:** `[Shot 1]` has no time and opens with the style (`Live-action, cinematic`, `2D-animated`...) and composition. Later: `[Shot 2] At 00:03.500, the camera cuts to...`, times increasing and inside the duration.
- **Camera,** written into the sentence: `Zoom In/Out` (lens only), `Push In/Pull Out` (camera moves), `Pan`, `Truck`, `Tilt`, `Pedestal Up/Down`, `Arc Shot`, `Tracking Shot`, `Static Shot`, `Shake Slightly/Strongly`, `POV`, `Roll Clockwise/Counterclockwise`. Add `with small amplitude` / `with large amplitude` and `at slow speed` / `at fast speed` only when it matters.
- **Speakers:** `(S1)`, `(S2)` in order of first sound, `(S1,S2)` together, none for silent people. Say who and how the voice sounds outside the tags, then `<d>[English] The exact words.</d>`.
- **Voiceover:** use the words `says in an off-screen voiceover`, and after `</d>` say the on-screen person's lips stay completely closed.
- **A line across a cut:** `<scenetrans>` at both joins, and say the audio continues. **Cut off by the end:** `<cutoff>`.
- **Visible text** goes in English double quotes.
- **`overall_soundscape`:** 1 to 4 sentences of ambience, action sounds and non-verbal sounds. No dialogue or in-scene music. `N/A` only for complete silence.
- **`non_diegetic_music`:** 1 to 3 sentences of audience-only score: instruments, tempo, dynamics, not mood words. `N/A` if none. Music the characters hear goes in the description.
- **Complete silence:** `N/A` in both, and no sound anywhere else in the prompt.

## Full reference (images, video, audio)
Six sections, in order: `subject_definitions:`, `summary:`, `retention_analysis:`, `detailed_description:`, `overall_soundscape:`, `non_diegetic_music:`.

**Labels** keep one meaning throughout:
| Label | For |
|---|---|
| `<Subject N>` | Anything visible to reuse: person, object, place, clothing, style, action, pose, choreography. One per thing, naming its source asset |
| `<Picture N>` | An image used as a frame or storyboard. An image that only supplies a subject gets no line of its own |
| `<Video N>` | A whole video: editing it, continuing it, or its camera moves, cuts and rhythm |
| `<Audio N>` | A sound signal copied or referenced. A video with sound doesn't create one by itself |

A voice reference carries its speaker's ID: `<Audio 1> is the voice-timbre reference for <Subject 1> (S1).` If only the voice is borrowed, don't copy the clip's words.

`<Video N>` and `<Audio N>` number separately, so `<Video 1>` and `<Audio 2>` can be one file.

**`summary`** starts with a bracketed task type, joined by ` + `: `keyframe completion`, `reference generation`, `video editing`, `video continuation`, `audio reuse`, `audio reference`. An edit goes on: `The target video is an edited version of <Video 1>.` Keeping a source video's sound in an edit adds `audio reuse`.

**`retention_analysis`,** one line a label, such as `<Subject 1> (appears in [Shot 1], [Shot 3]): fully_preserved - ...`
- Visible: `fully_preserved`, `partially_preserved`, `attribute_transfer`, `weak_reference`.
- Audio: `fully_copy`, `partially_copy`, `reference`, `weak_reference`.
- No `(S1)` IDs here. New actions or backgrounds aren't lost fidelity.

**`detailed_description`** takes the place of `integrated_multimodal_description`. The style is a sentence or two *before* `[Shot 1]`. Cite labels where they first take effect; a speaking subject is `<Subject 2> (S1)`. Words heard only inside a reused soundtrack belong to `<Audio N>`, with no speaker ID. Unintelligible source words are `[unclear]`. MiniMax's guide puts a generation prompt at about 350 to 500 words.

## Transferring a performance from a video
From a third-party guide (Square Zero), built on MiniMax's format.
- Make each performance its own `<Subject>` sourced from the video, apart from the target's looks, and mark it `attribute_transfer`. Say the video gives performance only, not identity or rendering.
- Don't retell choreography or camera moves beat by beat: cite the label and let the video give the timing.
- With two performers, write the mapping out (`LEFT source performer → <Subject 3> → LEFT target <Subject 1> (S1)`), give each voice its own `<Audio N>`, and say the silent one makes no speech-like mouth motion.
- For a drawn target driven by live footage, define the drawn style as a `<Subject>`, mark it `fully_preserved`, and name what must not carry over (photographic skin and hair, live-action light).
- If others are in frame, say only the named performer vocalises.
- Clean, well-lit footage with one clear action, framed like the target (full body for body motion, tight face for acting), transfers best.

## Traps
- In a silent scene, quoted thoughts or imagined lines may come out as speech. Show the feeling in movement.
- Actions that don't fit the duration get missed or muddled: cut actions before adding words.
- With typography, list the only letters allowed and forbid all other readable text. A lens can read as a gun sight: describe its glass and blades and rule out reticles.

Cut down on 31 Dec 2026 from [MiniMax-H3](https://github.com/MiniMax-AI/MiniMax-H3/tree/199b7d0e1fd95e7b3eafa8c15eca692534142427/skills/h3-prompt-writing), commit `199b7d0`, with H3 facts from [Square Zero](https://github.com/Square-Zero-Labs/video-prompting-skill/tree/8c1e175bc5c3c300520eca2a480b478072a28fc8/video-prompting), commit `8c1e175`.
