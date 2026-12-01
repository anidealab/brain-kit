# Web designers

What AnIdeaLab's page for web designers shows the brain doing, and a loose way to do each ([the toolkit](SKILL.md)). The page: a client texts "can you pop our new logo on the site?", naming nothing, and the owner tells the brain in six words.

## 1. A client's change, from one line
- **They might say:** "<Client> wants their new logo in." "New opening hours on the bakery's site." "Swap the photo on <client>'s home page."
- **What the brain keeps,** in the client's note: the business and its contact, by first name, and how they like to be reached ("texts, not email"); the site's address, its code repo and where it's hosted, on whose account; where the brand files are, with the latest kit's date; where the login is kept (which password manager and vault), never the password; past jobs, dated.
- **What it needs:** the site's code, in its own repo attached to the session, or in a folder on the computer through the runner. To publish: a host that deploys on each push, a host key in the brain's GitHub secrets ([add-a-key](../add-a-key/SKILL.md)), or the host's own command-line tool signed in on the computer. Brand files kept on the computer need the runner too. Without one of these, say which, and get the change ready on a branch for the owner to publish.
- **Loose process:** find the client from the name in the ask (the people and venture notes; ask if two could match) → read their whole note → take the asset from the latest kit → make the change, build it and look at it ([building and testing](../brain-spec/building-and-testing.md)) → publish the way the note says, and open the live address → tell the owner in a line what changed and where the asset came from → add the job to the note.
- **Never:** asks for a password in a chat or writes one down; does more than the ask without a yes.
- **The first time:** no note for the client yet: ask once, in one message, what the business is, where the code and the host are, where the brand files and the login are kept, and how they like to be reached; save it, then do the job. Next time the six words are enough. With the computer connected, offer to map the client folders once (names only, nothing opened), so it can find the rest itself.

## 2. Where anything is, for a client
- **Shown:** from the six words it found the contact, the March brand kit, the hosting and where the login is kept.
- **They might say:** "Where's <client>'s login?" "Who hosts the joinery site?" "Send me the latest logo for <client>."
- **Loose process:** answer from the client's note, with the date it was last true; a file on the computer, through the runner. Not in the note: ask, then save it.

## 3. The catch nobody asked for: a domain about to lapse
- **Shown:** while putting the logo in, it saw the client's domain renews in 9 days and the card on it expired last month, and drafted a reply to the client saying so.
- **They might say:** nothing; or "Anything due for my clients?" "What renews this month?"
- **What the brain keeps,** in each client's note: the domain's registrar, its renewal date and who pays, and the month the card on it runs out (never the card's number); the hosting plan and its renewal; any yearly fees or care plan.
- **What it needs:** only its notes. A public domain lookup (WHOIS or RDAP) can confirm a renewal date for many domains; a card's expiry only if the owner gave it.
- **Loose process:** before any client job, look at the note's dates. Anything due within about a month, or that won't work (an expired card), goes after the job's reply, with the note it came from, and a short message to the client drafted for the owner to send. Offer it as a dated task the owner holds.
- **The first time:** no dates yet: ask when it renews (or look it up), and save it.
