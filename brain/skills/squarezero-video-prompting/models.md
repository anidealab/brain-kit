# Video models: format, limits, traps
*From Square Zero's guides, copied 9 Dec 2026. Limits differ by provider and change: check the provider's page.*

[Seedance](#seedance) · [Veo](#veo-3-and-31) · [Wan 2.2](#wan-22) · [Wan Animate 2](#wan-animate-2) · [HappyWan](#happywan-and-happywan-prime) · [LTX](#ltx-2-23-and-25) · [Ovi](#ovi)

## Seedance
**All versions:** give each reference one job and say what not to carry over from it; check upload order before using numbered tags; put generated dialogue in straight double quotes. On 2.5 and 2.6, when a supplied audio file holds the lines, don't write its words anywhere in the prompt (a written line can get spoken twice): say it is the only source of words, timing and voice, with no extra speech.

**2.0** ([Volcengine guide](https://www.volcengine.com/docs/82379/2222480)): up to 15 s; up to 9 images, 3 videos, 3 audio clips, tagged `@Image 1`, `@Video 1`, `@Audio 1`. Short labels work (`Setting:`, `Camera:`, `Shot 1:`, `Final shot:`). Real people's portraits or voices may need authorisation or identity checks.

**2.5** ([fal guide](https://fal.ai/learn/devs/seedance-2-5-prompting-guide)): up to 30 s. On fal: 4 to 30 s or `auto`, 480p or 720p; text, image and reference are separate endpoints; reference takes at most 30 images, 10 videos, 10 audio, 50 files in all, tagged `@Image1`. Timestamps (`[0-Xs]:`) are approximate.

**2.6** ([ModelArk](https://docs.byteplus.com/en/docs/modelark/seedance-2-6), [fal](https://fal.ai/models/bytedance/seedance-2.6/reference-to-video/api)): 4 to 30 s or automatic; 720p, 1080p or 4K where offered. ModelArk takes 30 images, 10 videos, 10 audio, with 30 s of video and 30 s of audio in total.
- On ModelArk the wording can decide which task runs: "follow the clip's camera move" (new scene), "edit the clip, replace..." (change it), "extend the clip forward" / "backward".
- Tags are `@Image 1` in ModelArk's examples, `@Image1` on fal, numbered per media type.
- ModelArk: adaptive ratio for first-frame, paired-frame, edit and extend; an edit needs a 4 to 30 s source and duration `-1`; no Draft mode for this model.
- fal's reference endpoint defaults to `task=reference`: set `editing` or `extension`, or `auto`.
- Runway's Extend returns only the new footage, to be joined on afterwards.

## Veo 3 and 3.1
([Google's guide](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)) It makes sound. Speech goes in quotes (`A woman says, "We have to leave now."`), effects as `SFX: ...`, background as `Ambient noise: ...`. Exclude by describing what's there ("a desolate landscape with no buildings or roads"), not "no man-made structures". It takes a first and a last frame.

## Wan 2.2
(From [wan-ai.co](https://www.wan-ai.co/blog/wan-22-whats-new-how-to-write-killer-prompts).) `Wan2.2-T2V-A14B` (text), `Wan2.2-I2V-A14B` (image), `Wan2.2-TI2V-5B` (either, lighter, runs locally). With a start image write only motion and camera. It takes a negative prompt, such as `bright colors, overexposed, static, blurred details, low quality, extra fingers, malformed limbs, cluttered background`; keep it to faults you see.

## Wan Animate 2
([Repository](https://github.com/Wan-Video/Wan-Animate-2).) A character picture plus a driving video. The video gives all the movement, so **the prompt is a caption of the picture, not a script**: no actions, poses, camera moves or feelings.
- `prompt`, in Chinese by default, in this shape: `人物外观描述：[character's appearance]. 背景描述：[background].`
- `prompt_ref`, a separate field, always: `人物动作的参考视频`
- The public repo does character animation only, not the older Wan Animate `replacement` mode.
- Matching framing (full body with full body) is more reliable, by community reports.
- Changing viewpoint needs the optional Viewpoint LoRA: add one phrase such as `right 60-degree view`, `top angle` or `eye-level front view` to `prompt`, not a camera path.

## HappyWan and HappyWan Prime
([Alibaba's prompt guide](https://www.alibabacloud.com/help/en/model-studio/happywan-video-generation-prompt-guide), [API](https://www.alibabacloud.com/help/en/model-studio/happywan-video-generation-api-reference).)
- Tags count within each media type in upload order: `@Image1`, `@Video1`, `@Image2`, `@Audio1`. Keep existing ones such as `@图1`.
- For several shots, in order: overview, references, setup that holds throughout, numbered shots. Times are optional: `Shot 1 (0:00–0:04).`
- Model Studio cuts prompts off past 25,000 characters. Duration is automatic or 2 to 45 s.
- Edit: `reference_task_type=edit`, `ratio=adaptive`, `duration=-1`.
- Extend: `reference_task_type=extend`, `ratio=adaptive`, video input only. One-way returns just the new part; extending both ends, `duration` covers the whole result, source included.

## LTX-2, 2.3 and 2.5
**LTX-2** ([guide](https://ltx.io/model/model-blog/prompting-guide-for-ltx-2)): one paragraph, present tense, 4 to 8 sentences, starting `Style: <style>,` then a header such as `INT.` or `EXT.`. No timestamps, cuts or headings. For lip sync to supplied audio, say the person moves their mouth to the words. Weak at readable text and logos and at chaotic motion (jumping, juggling). Spell acronyms as said ("V-RAM").

**LTX-2.3:** more detail and spatial layout (left, right, foreground) pay off. A prompt that reads like a still gives a still. Portrait up to 1080x1920.

**LTX-2.5** ([guide](https://ltx.io/blog/ltx-2-5-prompt-guide), [model](https://docs.ltx.io/models/ltx-2-5)): does multi-shot, best at 2 to 4, written as prose with each cut named ("A hard cut transitions to..."), not a numbered list. A screenplay slugline alone doesn't reliably make a cut. At each cut restate framing, who's who and what the sound does.
- Automatic duration is `duration: null`; it can't be combined with a last frame. For silence, `generate_audio: false`.
- On-screen text isn't reliably spelled: add titles and logos in the edit.
- **Dub-It** (new speech on a speaking video), the whole prompt: `[Speaker] is speaking [language/accent], saying: "[full replacement dialogue]"`. One speaker; it doesn't translate, so write the target language in its own script; match the length (slightly long beats short, too long drops words). Validated: English, French, Spanish, German, Russian.
- **Video Editing IC-LoRA:** one edit a pass, written as the result wanted, then what to preserve.

## Ovi
- Ovi 1.0 makes 5 s only; 1.1 makes 5 or 10 s.
- Speech: `<S>words<E>`, only the spoken words inside.
- Sound: 1.1 takes a line `Audio: ...`; 1.0 takes `<AUDCAP>...<ENDAUDCAP>`, usually at the end.
