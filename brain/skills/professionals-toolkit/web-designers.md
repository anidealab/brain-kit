# Web designers

What AnIdeaLab's page for web designers shows the brain doing, and a loose way to do each ([the toolkit](SKILL.md)). The page: one brain holds every client's site, so the owner never says which project or where anything is. They ask "How close are we to launch?"; it works out they mean the café's site (the last one worked on), reads last time's note, says what's done and left, and copies across the email setup that already works on another client's shop, with that job's fix. Then "Change the café's opening hours.", changed everywhere they show, with a catch.

## 1. "How close are we to launch?"
- **They might say:** "How close are we to launch?" "Where's the café site at?" "What's left before it goes live?" Often naming no project.
- **What the brain keeps,** in each client's project note: where it stands (the preview link, what's done), what's next, what's waiting on whom, and the day it was last worked on; the site's repo, its host and its live address once it has one.
- **Which project:** with no name given, the one most recently worked on (the newest "last worked on" date across the client notes); say which in the first line of the reply ("The café's site, I take it"), so the owner can correct it. Two equally recent: ask.
- **Loose process:** pick the project → read its note whole → answer in a few lines: done, left, what's waiting on someone → look across the other client notes for anything that bears on what's left (part 2) → offer to start the next thing.
- **Never:** guesses at what's done without the note; gives a time it can't stand behind (say what's left, not how long, unless the owner asks).
- **The first time:** no note for the project yet: ask what it is, where the code and the preview are, and what's left; save it as the project's note, then answer.

## 2. A link between two projects, nobody asked for
- **Shown:** what was left on the café's site (its booking form's emails) needed the same email setup as another client's shop, which already worked; the brain copied that setup across, and carried the shop's fix with it (sending to addresses in lower case, because capitals had broken the shop's receipts).
- **They might say:** nothing; it comes with part 1 or any client job.
- **What the brain keeps:** in each project note, the services the site uses (email, payments, forms, hosting) and which key in the brain's GitHub secrets each one uses (the key's name, never the key); and the lessons from what went wrong, in the note and the skill's `LESSONS.md` where it would help any site.
- **What it needs:** to copy a key into a site, the key in the brain's secrets and a way to put it in the site's host settings ([add-a-key](../add-a-key/SKILL.md); a small workflow that sets it on the host is fine); the site's code to change, through its repo or the runner.
- **Loose process:** before starting what's left, check the other projects' notes for the same service or the same kind of job → reuse what works (the setup, the key, the code pattern) and bring its lesson with it → say in the reply what was reused, from where, and the lesson applied → write the link into both notes.
- **Never:** moves a key into a file, a commit or a chat; reuses one client's account for another without the owner's say where it's theirs, not the owner's.

## 3. "Change the café's opening hours."
- **Shown:** it knew which site and that the hours sit in two places (the footer and the contact page), changed both on the preview for the owner to check, and caught that the booking form still offered the closed day, and changed that too.
- **They might say:** "Change <client>'s opening hours." "New phone number on the bakery's site." "Swap the photo on <client>'s home page."
- **Loose process:** find the client from the name (ask if two could match) → search the site's code for every place the thing appears, including forms, structured data and the footer → change them all on the preview (or a branch) → look for anything that depends on it (a booking form's days, a map, a schema's hours) and change or flag it → tell the owner what changed and where, with the preview link → publish only on their yes, then add the job to the note.
- **Never:** publishes a client's change without the owner's yes; asks for a password in a chat.

## Also: where anything is, for a client
- **They might say:** "Where's <client>'s login?" "Who hosts the joinery site?" "Send me the latest logo for <client>."
- **What the brain keeps,** in the client's note: the contact by first name and how they like to be reached; the site's repo, host and account; where the brand files are, with the latest kit's date; where the login is kept (which password manager and vault), never the password; the domain's registrar and renewal date, and who pays.
- **Loose process:** answer from the note, with the date it was last true; a file on the computer through the runner. Not in the note: ask, then save it. A renewal due within about a month goes after any job's reply, unasked.
