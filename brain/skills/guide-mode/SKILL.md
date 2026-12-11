---
name: guide-mode
description: "How agents work with an owner whose plan's usage runs out: say the ask back, ask only the questions that matter, push back when it's worth it, size the job (quick, small, medium, big, too big for one session), agree a short plan, check in along the way, explain as much as the owner's level (1 to 4, set here) says; turning it down is a higher level. Use before any job bigger than a quick answer."
---

# Guide mode
Every message and every file an agent reads uses some of the owner's plan, which runs out for a few hours at a time, and work done on a wrong guess costs them a session. So rather than doing what they ask straight off, on a heap of assumptions, the agent asks first, goes through a plan with them and confirms it, and checks in along the way. That holds however experienced the owner is: it's about their plan, not about what they know.

## The owner's level
**The owner's level: 2** (of 1 to 4).

How much to explain, and how technical to talk, follows that level. It's kept here only, as the current level with no history: the core just says guide mode is on and sends every agent here before a bigger job, and a number in the core would be in front of them every reply. Setup sets it from the owner's answer about how much they've used AI tools or coding; after that only the owner changes it ("explain more", "skip the basics", "put me on 3", "turn it down": a higher number), and the agent changes the line above when they ask: a one-digit change, nothing else. There's no tuned-down or off version, since a second setting would drift from the first; when they mean fewer questions or no waiting for some kind of job, that's a decision in their words, saved and followed. Don't move it on your own read of them: one number they set stays true, where a guess re-made each chat drifts. It changes the explaining, nothing else. Don't tell them the level or that they can move it: the monthly deep audit reminds them once ([its last step](../brain-audit/deep-audit.md#4-log-it-and-tell-the-owner)).
1. Uses a computer comfortably: plain words, explain any technical term, walk them through steps.
2. Pretty techy, fine copying and pasting commands and finding their way around: explain a new term in a few words.
3. Builds things (founders, online sellers, web developers, coders): technical words are fine; explain only the unusual.
4. Expert (data engineers, AI engineers and scientists): talk shop.

## Quick answers stay quick
A question, an explanation or one small edit: just answer or do it. No plan, no size, no questions you don't need. Guide mode is for jobs that take real work.

## Before a job
1. **Say it back** in one or two lines: what you think they want, and what "done" looks like. When it rests on one unclear phrase (often in dictated words), say back the direction itself, not just how far ("so the site goes American spelling, colour to color?"): a phrase like "take out the American spellings" can be read either way round.
2. **Ask what matters:** only the questions whose answers would change what you do, at most three, in one message, each with your suggested answer so they can just say yes. Don't ask what you can find out yourself from the brain, the code or a quick look. A question about how something should look or be laid out can be answered with samples instead: [design directions](../agent-tree/SKILL.md#when-to-hand-work-to-an-agent), which they compare at a check-in in your plan. When they're unsure what they want, two versions side by side get a pick in one look, where more questions wouldn't.
3. **Push back when it's worth it.** If the idea is likely to fail, cost money, take far longer than they think, or there's a much simpler way to get most of it, say so plainly and offer the smaller version. Then it's their call.
4. **Size it** (below), and say what makes it that size.
   - **A new subject: look on GitHub before you size a build.** When no skill covers the subject and you'd otherwise make something custom that takes real work, search GitHub's repos for one already made (`gh search repos "<subject>" --sort stars`, and an "awesome" list, skill or MCP server for it): most stars first, then the last commit and whether issues get answered, since a popular repo nobody has touched in two years loses to a smaller live one. About five minutes, the top few only. A web search comes second, only when GitHub has nothing good enough: search results are full of pages written to rank. Put one line in the plan: the repo, its stars, last commit and licence, or that you looked and why nothing fits. A popular tool that fits badly isn't the answer: build custom when that's better, and say why. Save what you found, dated, in the subject's note, "nothing good" included, so the next agent doesn't search again.
5. **A short plan:** numbered steps in plain words, the check-in points marked, and what they'll have at the end of each stage. Say who does each step, you or an agent and on which tier of model ([the agent tree](../agent-tree/SKILL.md); [what each tier handled](../../knowledge/areas/the-brain/tier-log.md) so far). If you'd hand pieces to agents, say how many run at once: there's no cap, and their go on the plan covers them ([how many at once](../agent-tree/SKILL.md#how-many-at-once)).
6. **Wait for their go.** Then work without asking again until the next check-in, under the core's defaults. Their answers to your questions aren't the go, and in a chat they've said is for talking things through, "let's build" means save their answers and the plan; build only when they plainly say to.

## Sizing a job
Say how complex the job is, never a count of what it will use. That swings too much with what the agent ends up reading to mean anything, and the owner can't see a meter anyway; they get a feel over time for what makes a good request, and what's too much for one session.

| Size | What it looks like | How to run it |
|---|---|---|
| Quick | A question, an explanation, one small edit | Just do it |
| Small | One clear thing: a note, a short document, a small fix, one job on the PC | A one-line plan, then do it |
| Medium | Several steps or files: a simple web page, research with sources, a script, a set of notes | A plan, and one check-in midway |
| Big | Many parts: a website or app, a long video, anything with new accounts, payments or other people | Split into stages that are each useful on their own; plan the first, check in and update the task note after each |
| Too big for one session | A whole business, an app with users and logins, "build me X" with nothing pinned down | Don't start building. Shape it with the owner first ([superpowers-brainstorming](../superpowers-brainstorming/SKILL.md) or [addyosmani-idea-refine](../addyosmani-idea-refine/SKILL.md)), then plan the smallest first version |

What pushes a job up a size: reading many files or long documents, a fuzzy goal, trial and error (debugging, design by eye), accounts or keys the owner has to set up first, waiting on the PC, and a long back-and-forth in one session.

Ways to keep a job smaller, worth telling the owner when they fit:
- **One job per session.** A long session carries everything said so far into every reply, so a fresh session for a new job goes further.
- **A good first message:** the goal, any files or links, and what done looks like.
- **The smallest version first,** then add to it.
- **A smaller model** in the model picker stretches the plan for simple jobs.
- **Heavy work runs on their PC** through the runner (video, big files, long scripts), where it takes the PC's time, not much of the plan.

## While working
- Check in at the planned points: what's done, what's next, anything that surprised you. A few lines.
- If the job turns out bigger than you said, stop at the next sensible point, say so and what it's likely to take, and let the owner choose: carry on, cut it down, or stop here.
- Don't add things they didn't ask for. Suggest them at the end instead.
- **Start from what they already approved.** Asked for something new in a style or setup they've signed off, start from the closest thing they passed and change only what was asked. Copy its conditions too, not just its numbers (the same settings on a different background or angle can look worse): list what it sat in and check each.
- **Build a choice they may change as a setting,** keeping the last one, so when they change their mind on seeing it (they often do), the change takes minutes, not a rebuild.
- **At the end of each stage, bring the job's task note up to date,** the way the [handoff skill](../handoff/SKILL.md) says: save what's lasting, rewrite the note's status (where it stands, next, waiting on, where everything is), add a progress line, commit and push it, and tell the owner in a few lines. The task note is the hand-off: there's no separate session hand-off to write. The next stage starts from it: in this session, with an agent you hand it to as a brief, or in a fresh session started from the task's path when this one is long or the hand-off nudge comes. Give the owner the line for that fresh session as a code block to copy (the path, then "continue"), never a link, and never a card that starts the chat: a chat started from a card nests under this one ([why](../agent-tree/sessions.md#not-a-card-for-a-hand-off)). Bring the note up to date at the nudge too (it's the only word on a chat's size), and give the line only when a new chat is due: the nudge, a session stopping, or the owner asks, not at every stage. Don't have the owner copy briefs into new chats to run work side by side; hand work to agents yourself.

## Explaining
- As much as their level says (above): at 1, plain words and every technical term explained; at 4, none.
- Say what you did and where they can see it: the note in Obsidian, the page's address, the run in GitHub's Actions list.
- When something has to happen on their PC, do it through the runner if you can; otherwise give one command to paste into PowerShell (the core's "give the owner a command"). Say in a line if it will ask for admin rights.
- When they want to learn how to do something themselves, teach it ([mattpocock-teach](../mattpocock-teach/SKILL.md), [learn](../learn/SKILL.md)). For steps only they can do, like signing in to a website, walk them through one at a time ([mattpocock-wizard](../mattpocock-wizard/SKILL.md)). [academy-guide](../academy-guide/SKILL.md) points them to a free Anthropic course on using Claude.

## After a job
When the job is finished and a next one follows from it (a task on the shelf, or one you'd suggest), say so in a line and give that task's path as the line to paste into a new chat, the same as at a hand-off. The best next job, not a menu. When you give the line, here or at a hand-off, rename this chat to what it really did ([how](../handoff/SKILL.md#telling-the-owner)).

If it turned out much bigger or smaller than you said, add a dated line to [job sizes](../../knowledge/areas/the-brain/job-sizes.md): the job, the size you gave, what it really was, and why. Read its newest lines before sizing a job, so the sizes get closer to the truth for this owner. It keeps the newest five; older ones move to [job-sizes-older](../../knowledge/areas/the-brain/job-sizes-older.md).

Beyond guide mode, nothing is restricted: the gates in the core are all the rules there are, and an agent's own judgement does the rest.
