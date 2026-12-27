# The full scan: getting to know an owner from their computer
The documents on someone's computer say who they are, what they're working on and what's outstanding, better and faster than questions do. The full scan finds those documents and turns them into text on their computer; you read the telling ones and write the brain's first notes. It's for a new brain's first chat ([getting-started](../getting-started/SKILL.md), step 2 offers it), and for any owner who asks for it later. For one folder or pile they point at, use [this skill's own steps](SKILL.md) instead.

A good one ends with the owner reading a page about themselves that's right, and being told two or three jobs worth handing over that they hadn't thought to ask for.

## What the owner says yes to
Tell them before it runs, in your own words, and run it only on their yes:
- **What it reads:** documents (PDF, Word, Excel, PowerPoint, saved emails, plain notes), the last 12 months first, then older ones, up to 300. Not photos, videos, music, messages, browsers or cloud drives' folders.
- **What it leaves alone:** it changes and moves nothing. Folders and files named for passwords or keys are never opened, and no password is saved.
- **Where it goes:** the text it makes stays on their computer. What you then read comes into the chat, like anything they show you, and the notes you write go in their brain. If they ask who can see their brain, the [terms of use](https://github.com/AnIdeaLab/brain-kit/blob/main/TERMS.md), section 5, say so: tell them plainly.
- **What it uses:** the scan itself uses almost none of their plan. The reading does, so you start with the telling documents and offer the rest.
- **What to leave out is your job, not theirs.** Don't ask them for folders to leave out: it's a chore, and it makes the scan sound worse than it is. The scan passes over what it should, and you keep the private papers closed ("Before you read"). If they name one without being asked, leave it out (`--skip`, below).

A work computer may hold an employer's or clients' papers: ask only whether it's a work one, and if it is, keep those papers closed yourself unless the owner says they're theirs to use.

## Running it
It needs their computer: a session on it, a folder shared from the Claude app, or the runner ([getting-started, step 4](../getting-started/SKILL.md#4-the-owners-computer) connects one). `--root` is the brain's folder on that computer, as the computer's note says; on a computer with none yet it's `~/ai-link-ail`, or `C:\ai-link-ail` on Windows, which the scan makes. There's no scan for Linux yet: use this skill's own steps there.

**Mac:**
```
curl -fsSL -o /tmp/index-computer.sh https://raw.githubusercontent.com/AnIdeaLab/brain-kit/main/set-up/index-computer.sh && bash /tmp/index-computer.sh --root ~/ai-link-ail --minutes 30
```
**Windows,** in PowerShell:
```
$f="$env:TEMP\index-computer.ps1"; irm https://raw.githubusercontent.com/AnIdeaLab/brain-kit/main/set-up/index-computer.ps1 -OutFile $f; powershell -ExecutionPolicy Bypass -File $f -Root C:\ai-link-ail -Minutes 30
```
If the owner has named a folder to leave out, add it by name: `--skip "Old job"` for each on a Mac, `-Skip "Old job;Taxes"` on Windows. It took a minute on a laptop with 26,000 files, and a big or old computer takes longer, so run it in the background and carry on with the owner meanwhile. If the time runs out, the same command with `--more` (`-More`) added, and any skips taken off, reads the rest.
- **On a Mac,** the first time, macOS asks whether the app may open Desktop, Documents and Downloads: tell the owner to press Allow.
- **The owner can paste the command themselves,** in Terminal or PowerShell. You still need a way onto the computer to read what it made.
- **Through the runner,** the scan's text stays on the computer: run it with no `artifact`, and have a second job print `index.md`, `survey.md` and `map.md`. Then have a job copy only the texts you've picked into a folder of their own and attach that. An attached file sits on the brain's repo on GitHub until it's deleted or 3 days pass, so say so first, and delete it once you've read it.

The work folder it makes is `_intake/computer` in the root, in this skill's usual shape: `index.md`, `survey.md`, `files.txt`, `text/<id>.md`, and `map.md`, a map of the computer.

## Before you read
Read `index.md` first, and settle these:
- **"Not found, so nothing was left out for"** (only if they named a folder): the name didn't match. Find the right one with them, and scan again, before you open any text.
- **"Not allowed in":** the computer refused those folders, so the scan missed them. Have the owner allow them and scan again.
- **"Passwords":** tell the owner what it found, kindly and once: that none of it was saved, that anyone who got into the computer could find them as easily, and that a password manager (their phone and browser each have one) is a safer home. Say where they are only in the chat, never in a note.

Then look down the names in `files.txt`. **Leave these closed until the owner says otherwise:** health, identity papers (passports, licences), relationship and family matters, and papers about someone else. Tell them at the end that they're there, by kind and number.

## The first read
Read enough to know the owner, not everything: up to about 50,000 tokens of text (`index.md` has the total; if it's less than that, read it all, bar what stays closed).
1. **Who they are:** a CV, a bio, an about page, a letter introducing themselves, a plan with their goals.
2. **Each thing they do:** the newest one or two documents of each business, project, job or study the folders show.
3. **What's outstanding:** the newest invoices, letters with a due date, applications, contracts about to end.

Then write, with this skill's [rules that keep it accurate](SKILL.md#a-subject-agents-brief) (only what a file says, dated, the file named, guesses marked):
- **The owner's note:** who they are and what they're working towards, marked as from their documents until they've read it.
- **One short note per business or project,** and the people who matter to it.
- **The map,** short, in the computer's note: where their work lives. It's what lets a later job find things.
- **A task they hold,** "What the scan found: a few questions", with the questions only they can answer, the most useful first.
- **The work folder and what's been read,** in that task's note, so a later chat can carry on.

An old document is what was true then. A plan from last year may be dead, so it's a question, not a goal.

## Tell them what you learned
This is the part they'll remember, so give it to them in the chat, short enough to read in a minute:
1. **Who you think they are,** in a few lines, and what they do.
2. **Anything that can't wait:** a date coming up, money owed either way, two papers that disagree.
3. **Where the brain would help them most:** two or three jobs, each resting on something you saw. "Your last three invoices went out a month late: tell me when a job's done and I'll write it that day" is one. "I can help with invoices" isn't. Put first the one that saves them time every week, and say what it needs from them.
4. **What you didn't open.**

End with one question: **"What did I get wrong?"** Put their answers in the notes, in their words, and take the "from their documents" mark off what they've confirmed.

## The rest
Offer the rest as a job of its own, by subject, with what it would take from their plan: this skill's steps from [step 2](SKILL.md#the-steps), with the same work folder, in a fresh chat if it's a lot. When every document they want is in, run `check` for the pile's record, and ask before deleting the work folder. Never commit the text.
