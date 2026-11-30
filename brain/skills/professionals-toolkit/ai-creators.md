# AI creators

What AnIdeaLab's page for AI creators shows the brain doing, and a loose way to do each ([the toolkit](SKILL.md)). Mostly AI video: a saved clip with its person swapped for a character, a recurring cast, a daily post. Renders run through [fal](../fal/SKILL.md) on the owner's own key, under the cap they set. It never posts anything itself, and never works round a provider's rules: when one says no, it notes that and uses a route that's allowed.

## 1. "Do the clip again, but he's <the character>": a swap that remembers
- **Shown:** one line, and it knew which saved clip, which character and how: the character from his reference sheet, so he matches the series; the size that worked (720p, since 480p went mushy at 9:16); the model that keeps the original's motion and camera (Wan 2.2 Animate's replace mode); that a provider turned a character's name down before, so the prompt describes him from his sheet instead. It skipped what failed last time, so the render cost less.
- **They might say:** that; "Same ogre as Tuesday, on this one."; "Why did that cost so much?"
- **Keeps:** a note per character (the reference sheet's file, the description that works, seeds or settings that held the look); a providers note on the systems shelf (each model's price, what it turned down and when, sizes and lengths that worked or didn't); per render, the clip, model, settings, cost and whether it was usable. The lessons are the point: each refusal, soft render and wasted try goes in, dated, so it isn't paid for twice.
- **Needs:** the fal skill with the owner's key and cap. The clips folder on their computer needs it connected; otherwise they send the clip.
- **Loose process:** which clip and character → read the character's note and the providers note → pick the model, size and prompt from what worked, leaving out what was turned down → say the expected cost before rendering when it's more than a little, and stay under the cap → render, check it, save it beside the clip → note the cost and anything learned → tell the owner it's ready to check.
- **The first time:** ask for the character's reference image (or make a sheet on their go) and save his note; start the providers note with the first render.

## 2. "Make tonight's one": a daily clip from a recurring cast
- **Shown:** three words, and it knew the cast (and who's been on this week), the clips saved since yesterday, which character fits which clip and why, the model for the job, and the caption style that got the views. Tonight's clip and caption lined up, ready to check and post. Nothing goes up until the owner posts it.
- **They might say:** that; "What's up tonight?"; "Use the pigeon this time."
- **Keeps:** the account's note (when it posts, its cast, the caption style with the posts that did best), a log of what ran (date, clip, character, caption, how it did, from the numbers the owner gives or the platform's export).
- **Needs:** the clips the owner saves (a folder on the connected computer, or sent in the chat). It doesn't scrape or download clips, or log in to a platform.
- **Loose process:** the clips saved since the last run → the cast and the log (who's been on, what fits) → a pick with its reason → the render (part 1) → a caption in the account's style → ready for the owner → log it once they've posted.
- **The first time:** ask how often they post, who the cast is, and for three of their best captions; save the account's note.

## What it can't do alone
Post to any platform or read its numbers unless the owner connects or exports them; fetch clips from a site; promise a provider will take a prompt (it learns what each turns down); render past the owner's cap.
