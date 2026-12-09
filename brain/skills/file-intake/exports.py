#!/usr/bin/env python3
"""A phone's exports, as readable Markdown files ready for intake.py's survey.

A phone's contents come in as exports: WhatsApp's "Export chat", Google
Takeout, Apple's copy of your data (privacy.apple.com), and loose files a phone shares (a contact is a .vcf, an
event an .ics). Their text sits in formats the survey can't read or split: a chat in one .txt, every note a JSON
file, a calendar or an address book in one file. This writes them as Markdown, one file per chat, note, calendar
or address book, so the survey counts them, split.txt can sort them, and the file list accounts for each.

    python3 exports.py <export .zip, folder or file>... --out <folder>

- WhatsApp (a chat's menu, Export chat): a zip or a .txt, "WhatsApp Chat with <name>.txt" (Android) or
  "_chat.txt" in "WhatsApp Chat - <name>.zip" (iPhone). One file per chat under WhatsApp/, by day, with the
  attachments listed, not read.
- Google Takeout (takeout.google.com): Keep (one JSON per note; notes in the bin skipped) to Google/Keep/,
  Calendar (.ics) to Google/Calendar/, Contacts (.vcf) to Contacts/, Tasks (Tasks.json) to Google/Tasks.md.
  Gmail's .mbox, Drive and Photos are left for the survey (documents) and its list (photos).
- Apple's copy (privacy.apple.com): zips per service, some holding more zips. iCloud Notes (text or HTML files
  in folders) to Apple/Notes/, its .ics (calendars and reminders) to Apple/Calendar/, .vcf to Contacts/.
  iCloud Drive and Photos are left for the survey. The Notes layout is a loose guess, not yet seen in a real copy.
- Loose .vcf and .ics files: Contacts/ and Calendar/.

Zips are read where they are, nested ones too; nothing in the export is changed. Only a summary is printed,
never a message's or a note's text. Plain Python 3, nothing to install.
"""
import argparse
import datetime
import html.parser
import io
import json
import os
import quopri
import re
import sys
import zipfile

MEDIA = {".jpg", ".jpeg", ".png", ".gif", ".heic", ".heif", ".webp", ".bmp", ".tif", ".tiff", ".mp4", ".mov",
         ".m4v", ".3gp", ".avi", ".mkv", ".mp3", ".m4a", ".aac", ".opus", ".ogg", ".wav", ".amr"}
OPEN = []  # zip files kept open until the end, so their entries can be read


class Entry:
    def __init__(self, vpath, size, mtime, reader):
        self.vpath, self.size, self.mtime, self.reader = vpath.replace("\\", "/"), size, mtime, reader
        self.name = os.path.basename(self.vpath)
        self.ext = os.path.splitext(self.name)[1].lower()
        self.parts = [p for p in self.vpath.split("/") if p]
        self.low = self.vpath.lower()

    def text(self):
        return self.reader().decode("utf-8-sig", errors="replace")

    def parent(self):
        return "/".join(self.parts[:-1])


def walk_zip(z, prefix):
    for info in z.infolist():
        if info.is_dir():
            continue
        vpath = f"{prefix}/{info.filename}"
        mtime = datetime.datetime(*info.date_time) if info.date_time[0] >= 1980 else None
        if info.filename.lower().endswith(".zip"):
            try:
                inner = zipfile.ZipFile(z.open(info))
                OPEN.append(inner)
                yield from walk_zip(inner, vpath)
                continue
            except (zipfile.BadZipFile, NotImplementedError, RuntimeError):
                pass
        yield Entry(vpath, info.file_size, mtime, lambda z=z, info=info: z.read(info))


def walk(path):
    """Every file under a path, a zip's (and its zips') contents included, as Entries."""
    if os.path.isfile(path) and zipfile.is_zipfile(path):
        z = zipfile.ZipFile(path)
        OPEN.append(z)
        yield from walk_zip(z, path)
    elif os.path.isdir(path):
        for root, _, files in os.walk(path):
            for f in sorted(files):
                yield from walk(os.path.join(root, f))
    elif os.path.isfile(path):
        st = os.stat(path)
        yield Entry(path, st.st_size, datetime.datetime.fromtimestamp(st.st_mtime),
                    lambda p=path: open(p, "rb").read())


# ---------- writing ----------

def safe(s):
    return re.sub(r"[^\w\- ]+", "", s or "").strip()[:60].strip() or "Untitled"


def write(out, folder, name, lines):
    dest, i = os.path.join(out, folder, name + ".md"), 2
    while os.path.exists(dest):
        dest, i = os.path.join(out, folder, f"{name} ({i}).md"), i + 1
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines).rstrip() + "\n")
    return dest


def md(text):
    """Keep a line of someone's text from becoming a heading."""
    return "\n".join(("\\" + l) if l.lstrip().startswith("#") else l for l in text.split("\n"))


def source_of(e):
    if "takeout" in [p.lower() for p in e.parts]:
        return "Google"
    if "icloud" in e.low or "apple" in e.low:
        return "Apple"
    return ""


# ---------- WhatsApp ----------

MARKS = dict.fromkeys(map(ord, "‎‏‪‫‬‭‮⁦⁧⁨⁩﻿"), None)
STAMP = r"(\d{1,2})[./-](\d{1,2})[./-](\d{2,4}),?\s+(\d{1,2})[:.](\d{2})(?:[:.](\d{2}))?\s*([AaPp]\.?\s?[Mm]\.?)?"
IPHONE = re.compile(r"^\[" + STAMP + r"\]\s?(.*)$")
ANDROID = re.compile(r"^" + STAMP + r"\s[-–]\s(.*)$")
ATTACHED = [re.compile(r"<attached:\s*([^>]+)>"), re.compile(r"(\S+\.\w{2,5}) \(file attached\)")]
OMITTED = re.compile(r"^(<Media omitted>|(image|video|audio|sticker|GIF|document) omitted|.*\bomitted)$", re.I)


def wa_clean(line):
    return line.translate(MARKS).replace(" ", " ").replace(" ", " ").rstrip("\r")


def wa_line(line):
    return IPHONE.match(line) or ANDROID.match(line)


def is_whatsapp_name(e):
    return e.ext == ".txt" and (e.name == "_chat.txt" or e.name.startswith("WhatsApp Chat"))


def sniff_whatsapp(e):
    if e.ext != ".txt" or e.size > 200_000_000:
        return False
    head = [wa_clean(l) for l in e.reader()[:4000].decode("utf-8-sig", "replace").splitlines() if l.strip()][:3]
    return bool(head) and sum(1 for l in head if wa_line(l)) >= min(2, len(head))


def wa_name(e):
    if e.name != "_chat.txt":
        stem = os.path.splitext(e.name)[0]
    else:
        stem = os.path.splitext(e.parts[-2])[0] if len(e.parts) > 1 else "chat"
    stem = re.sub(r"^WhatsApp Chat( with| -)?\s*", "", stem).strip()
    return stem or "chat"


def whatsapp(e, siblings, out):
    msgs, firsts, seconds, ampm = [], set(), set(), False
    for raw in e.text().splitlines():
        line = wa_clean(raw)
        m = wa_line(line)
        if m:
            a, b, y, hh, mm, ss, ap, rest = m.groups()
            firsts.add(int(a)); seconds.add(int(b)); ampm = ampm or bool(ap)
            who, text = (rest.split(": ", 1) if ": " in rest else ("", rest))
            msgs.append([(int(a), int(b), int(y), int(hh), int(mm), ap), who.strip(), text])
        elif msgs:
            msgs[-1][2] += "\n" + line
    if not msgs:
        return None
    if any(x > 12 for x in firsts):
        order, guess = "dmy", ""
    elif any(x > 12 for x in seconds):
        order, guess = "mdy", ""
    else:
        order = "mdy" if ampm else "dmy"
        guess = " (a guess: no day in the chat is past the 12th)"
    people, files, days = {}, [], []
    lines_by_day = {}
    for (a, b, y, hh, mm, ap), who, text in msgs:
        d, mo = (a, b) if order == "dmy" else (b, a)
        y = y + 2000 if y < 100 else y
        if ap:
            pm = ap.lower().startswith("p")
            hh = (hh % 12) + (12 if pm else 0)
        try:
            day = datetime.date(y, mo, d).isoformat()
        except ValueError:
            day = f"{y}-{mo:02d}-{d:02d}?"
        text = text.strip()
        for rx in ATTACHED:
            for f in rx.findall(text):
                files.append(f.strip())
            text = rx.sub(lambda m: f"[attachment: {m.group(1).strip()}]", text)
        if OMITTED.match(text):
            files.append("(left out of the export) " + text)
            text = f"[{text}]"
        if who:
            people[who] = people.get(who, 0) + 1
        if day not in lines_by_day:
            lines_by_day[day] = []
            days.append(day)
        lead = f"**{hh:02d}:{mm:02d} {who}:**" if who else f"*{hh:02d}:{mm:02d}*"
        lines_by_day[day].append(f"- {lead} {md(text)}".replace("\n", "\n  "))
    name = wa_name(e)
    lines = [f"# WhatsApp chat: {name}", "", f"- From: WhatsApp's Export chat ({e.parts[-2] if e.name == '_chat.txt' and len(e.parts) > 1 else e.name})",
             f"- {len(msgs)} messages, {days[0]} to {days[-1]}; dates read as {'day/month' if order == 'dmy' else 'month/day'}{guess}",
             "- People: " + ", ".join(f"{p} ({n})" for p, n in sorted(people.items(), key=lambda x: -x[1])),
             "- Who's who: the export's owner is one of these people; WhatsApp doesn't say which.", ""]
    for day in days:
        lines += [f"## {day}", ""] + lines_by_day[day] + [""]
    if files:
        lines += ["## Attachments (listed, not read)", ""]
        for f in files:
            here = "" if f.startswith("(left") else (" (in the export)" if f in siblings else " (not in the export)")
            lines.append(f"- {f}{here}")
    write(out, "WhatsApp", f"{days[0][:10]} {safe(name)}", lines)
    return len(msgs)


# ---------- Google Keep and Tasks ----------

def usec(v):
    try:
        return datetime.datetime.fromtimestamp(int(v) / 1e6, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    except (TypeError, ValueError, OverflowError, OSError):
        return ""


def is_keep(e, data):
    return isinstance(data, dict) and ("textContent" in data or "listContent" in data) and \
        any(k in data for k in ("userEditedTimestampUsec", "createdTimestampUsec", "isTrashed"))


def keep(e, n, out):
    title = (n.get("title") or "").strip()
    text = (n.get("textContent") or "").strip()
    first = (text.split("\n")[0] if text else (n.get("listContent") or [{}])[0].get("text", "")).strip()
    created, edited = usec(n.get("createdTimestampUsec")), usec(n.get("userEditedTimestampUsec"))
    flags = [w for k, w in (("isPinned", "pinned"), ("isArchived", "archived")) if n.get(k)]
    lines = [f"# {title or first[:60] or 'Untitled note'}", "", f"- From: Google Keep ({e.name})",
             f"- Created: {created or 'not given'}; last edited: {edited or 'not given'}"]
    labels = [l.get("name") for l in n.get("labels") or [] if l.get("name")]
    if labels:
        lines.append("- Labels: " + ", ".join(labels))
    if flags:
        lines.append("- " + ", ".join(flags).capitalize())
    lines.append("")
    if text:
        lines += [md(text), ""]
    for item in n.get("listContent") or []:
        lines.append(f"- [{'x' if item.get('isChecked') else ' '}] {item.get('text', '').strip()}")
    for a in n.get("annotations") or []:
        if a.get("url"):
            lines.append(f"- Link: {a.get('title') or a['url']} ({a['url']})")
    for a in n.get("attachments") or []:
        lines.append(f"- Attachment (listed, not read): {a.get('filePath', 'a file')}")
    day = (edited or created or "undated")[:10]
    write(out, "Google/Keep", f"{day} {safe(title or first)}", lines)


def gdate(v):
    return (v or "")[:10]


def tasks(e, data, out):
    lists = data.get("items") or []
    lines, count = ["# Google Tasks", "", f"- From: Google Takeout ({e.name})", ""], 0
    for tl in lists:
        lines += [f"## {tl.get('title') or 'Untitled list'}", ""]
        items = tl.get("items") or []
        for t in items:
            done = t.get("status") == "completed"
            bits = [f"due {gdate(t['due'])}" if t.get("due") else "", f"done {gdate(t['completed'])}" if t.get("completed") else ""]
            extra = "; ".join(b for b in bits if b)
            lead = "  " if t.get("parent") else ""
            lines.append(f"{lead}- [{'x' if done else ' '}] {t.get('title') or '(no title)'}" + (f" ({extra})" if extra else ""))
            if t.get("notes"):
                lines.append(f"{lead}  " + md(t["notes"].strip()).replace("\n", f"\n{lead}  "))
            count += 1
        lines.append("")
    write(out, "Google", "Tasks", lines)
    return len(lists), count


# ---------- iCalendar (.ics) and vCard (.vcf) ----------

def unfold(text):
    out = []
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line[:1] in (" ", "\t") and out:
            out[-1] += line[1:]
        elif out and out[-1].endswith("=") and "QUOTED-PRINTABLE" in out[-1].split(":", 1)[0].upper():
            out[-1] = out[-1][:-1] + line
        else:
            out.append(line)
    return out


def prop(line):
    """'item1.TEL;TYPE=CELL:+44...' to ('TEL', {'TYPE': 'CELL'}, '+44...')."""
    if ":" not in line:
        return None
    head, value = line.split(":", 1)
    # a colon inside a quoted parameter (TZID="...") belongs to the head
    while head.count('"') % 2 and ":" in value:
        more, value = value.split(":", 1)
        head += ":" + more
    bits = head.split(";")
    name, params = bits[0].split(".")[-1].upper(), {}
    for b in bits[1:]:
        k, _, v = b.partition("=")
        if not _:
            params.setdefault("TYPE", []).append(k)
        else:
            params.setdefault(k.upper(), []).extend(v.strip('"').split(","))
    enc = (params.get("ENCODING") or [""])[0].upper()
    if enc in ("QUOTED-PRINTABLE", "Q"):
        value = quopri.decodestring(value.encode("latin-1", "replace")).decode((params.get("CHARSET") or ["utf-8"])[0], "replace")
    return name, params, value


def unescape(v):
    return re.sub(r"\\([nN,;\\])", lambda m: "\n" if m.group(1) in "nN" else m.group(1), v)


def ical_when(value, params):
    tz = (params.get("TZID") or [""])[0]
    m = re.match(r"(\d{4})(\d{2})(\d{2})(?:T(\d{2})(\d{2})(\d{2})?(Z)?)?", value or "")
    if not m:
        return value or "", ""
    y, mo, d, hh, mi, _, z = m.groups()
    day = f"{y}-{mo}-{d}"
    if hh is None or (params.get("VALUE") or [""])[0].upper() == "DATE":
        return day, "all day"
    return day, f"{hh}:{mi}" + (" UTC" if z else f" ({tz})" if tz else "")


FREQ = {"DAILY": "every day", "WEEKLY": "every week", "MONTHLY": "every month", "YEARLY": "every year"}


def ics(e, out):
    comps, stack, cal = [], [], {}
    for line in unfold(e.text()):
        p = prop(line)
        if not p:
            continue
        name, params, value = p
        if name == "BEGIN":
            stack.append({"_": value.upper()})
        elif name == "END":
            c = stack.pop() if stack else {}
            if c.get("_") in ("VEVENT", "VTODO") and len(stack) <= 1:
                comps.append(c)
        elif stack:
            stack[-1].setdefault(name, (params, value))
            if stack[-1]["_"] == "VCALENDAR":
                cal.setdefault(name, value)
    title = unescape(cal.get("X-WR-CALNAME", "")) or os.path.splitext(e.name)[0]
    events, todos = {}, []
    for c in comps:
        summary = unescape(c.get("SUMMARY", ({}, "(no title)"))[1]) or "(no title)"
        bits = []
        for key, label in (("LOCATION", "at"), ("STATUS", "status")):
            if c.get(key) and c[key][1]:
                bits.append(f"{label} {unescape(c[key][1])}")
        if c["_"] == "VTODO":
            due = ical_when(*reversed(c["DUE"]))[0] if "DUE" in c else ""
            done = c.get("STATUS", ({}, ""))[1].upper() == "COMPLETED" or "COMPLETED" in c
            todos.append((due or "9999", f"- [{'x' if done else ' '}] {summary}" + (f" (due {due})" if due else ""), c))
            continue
        day, at = ical_when(*reversed(c["DTSTART"])) if "DTSTART" in c else ("undated", "")
        if "DTEND" in c:
            eday, eat = ical_when(*reversed(c["DTEND"]))
            if at != "all day" and eat:
                if eday == day and eat.endswith(")") and at.endswith(eat[eat.find(" ("):]):
                    eat = eat[:eat.find(" (")]
                at += f" to {eat if eday == day else eday + ' ' + eat}"
        if "RRULE" in c:
            rule = c["RRULE"][1]
            freq = re.search(r"FREQ=(\w+)", rule)
            bits.append(f"repeats {FREQ.get(freq.group(1), freq.group(1).lower()) if freq else ''} ({rule})".replace("  ", " "))
        line = f"- **{at or 'time not given'}** {summary}" + (f" ({'; '.join(bits)})" if bits else "")
        desc = unescape(c.get("DESCRIPTION", ({}, ""))[1]).strip()
        if desc:
            line += "\n  " + md(desc).replace("\n", "\n  ")
        events.setdefault(day, []).append(line)
    if not events and not todos:
        return None
    days = sorted(events)
    src = source_of(e)
    lines = [f"# Calendar: {title}", "", f"- From: {(src + ' ') if src else ''}{e.name}",
             f"- {sum(len(v) for v in events.values())} events" + (f", {days[0]} to {days[-1]}" if days else "")
             + f"; {sum(1 for c in comps if 'RRULE' in c)} repeating (shown on their first date); {len(todos)} to-dos", ""]
    for day in days:
        lines += [f"## {day}", ""] + events[day] + [""]
    if todos:
        lines += ["## To-dos", ""] + [t[1] for t in sorted(todos, key=lambda t: t[0])]
    write(out, f"{src}/Calendar" if src else "Calendar", safe(title), lines)
    return sum(len(v) for v in events.values()), len(todos)


def vcards(text):
    cards, cur = [], None
    for line in unfold(text):
        p = prop(line)
        if not p:
            continue
        name, params, value = p
        if name == "BEGIN" and value.upper() == "VCARD":
            cur = []
        elif name == "END" and value.upper() == "VCARD" and cur is not None:
            cards.append(cur)
            cur = None
        elif cur is not None:
            cur.append((name, params, value))
    return cards


def person(card):
    fields, name = {}, ""
    for k, params, v in card:
        fields.setdefault(k, []).append((params, v))
    if fields.get("FN"):
        name = unescape(fields["FN"][0][1]).strip()
    if not name and fields.get("N"):
        parts = [unescape(x) for x in re.split(r"(?<!\\);", fields["N"][0][1])]
        name = " ".join(x for x in (parts[1:2] + parts[:1]) if x).strip()
    if not name and fields.get("ORG"):
        name = unescape(fields["ORG"][0][1]).replace(";", " ").strip()
    name = name or (fields.get("EMAIL") or fields.get("TEL") or [({}, "No name")])[0][1]
    lines = [f"## {name}", ""]
    for key, label in (("TEL", "Phone"), ("EMAIL", "Email"), ("ORG", "Organisation"), ("TITLE", "Job title"),
                       ("ADR", "Address"), ("BDAY", "Birthday"), ("URL", "Web"), ("NOTE", "Notes")):
        for params, v in fields.get(key, []):
            v = unescape(v)
            if key in ("ADR", "ORG"):
                v = ", ".join(x.strip() for x in re.split(r";", v) if x.strip())
            if key == "NOTE":
                v = md(v).replace("\n", "\n  ")
            types = [t.lower() for t in params.get("TYPE", []) if t.lower() not in ("internet", "pref", "voice")]
            if v.strip():
                lines.append(f"- {label}" + (f" ({', '.join(types)})" if types and key in ("TEL", "EMAIL", "ADR") else "") + f": {v.strip()}")
    return name, lines + [""]


def address_book(src, label, entries, out):
    people = []
    for e in entries:
        for card in vcards(e.text()):
            people.append(person(card))
    if not people:
        return 0
    people.sort(key=lambda p: p[0].lower())
    names = ", ".join(sorted({e.name for e in entries})[:5]) + (" and more" if len(entries) > 5 else "")
    lines = [f"# Contacts: {label}", "", f"- From: {(src + ' ') if src else ''}{names}", f"- {len(people)} {'person' if len(people) == 1 else 'people'}", ""]
    for _, l in people:
        lines += l
    write(out, "Contacts", safe(f"{src} {label}".strip()), lines)
    return len(people)


# ---------- Apple's copy: iCloud Notes ----------

class Text(html.parser.HTMLParser):
    BLOCK = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "table"}

    def __init__(self):
        super().__init__()
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script", "head"):
            self.skip += 1
        if tag in self.BLOCK:
            self.out.append("\n")
        if tag == "li":
            self.out.append("- ")
        if tag == "img":
            self.out.append("[image]")

    def handle_endtag(self, tag):
        if tag in ("style", "script", "head") and self.skip:
            self.skip -= 1
        if tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def html_text(s):
    t = Text()
    t.feed(s)
    s = re.sub(r"\n\s*\n(?=- )", "\n", "".join(t.out))
    return re.sub(r"\n{3,}", "\n\n", s).strip()


def is_apple_note(e):
    if e.ext not in (".txt", ".html", ".htm", ".md") or source_of(e) != "Apple":
        return False
    return any("notes" in p.lower() for p in e.parts[:-1])


def apple_note(e, siblings, out):
    stem = os.path.splitext(e.name)[0]
    parts = e.parts[:-1]
    roots = [i for i, p in enumerate(parts) if p.lower() == "notes" or p.lower().startswith("icloud notes")]
    top = roots[-1] if roots else min(i for i, p in enumerate(parts) if "notes" in p.lower())
    inner = parts[top + 1:]
    own = bool(inner) and inner[-1] == stem  # a note in its own folder, with its attachments
    folders = inner[:-1] if own else inner
    folders = [p for p in folders if p.lower() not in ("notes", "icloud notes")]
    raw = e.text()
    text = html_text(raw) if e.ext in (".html", ".htm") else raw.strip()
    date = e.mtime.strftime("%Y-%m-%d") if e.mtime else "undated"
    lines = [f"# {stem}", "", f"- From: Apple's copy of your data, iCloud Notes ({e.name})",
             f"- Folder: {' / '.join(folders) or 'none given'}",
             f"- Date: {date}, the file's date in the export (may be when the copy was made, not the note's)", "", md(text), ""]
    att = sorted(f for f in siblings if f != e.name) if own else []
    if att:
        lines += ["## Attachments (listed, not read)", ""] + [f"- {f}" for f in att]
    write(out, "/".join(["Apple/Notes"] + [safe(f) for f in folders]), f"{date} {safe(stem)}", lines)


# ---------- the run ----------

def left_kind(e):
    if e.ext == ".mbox":
        return "Gmail mailboxes (.mbox)"
    low = [p.lower() for p in e.parts]
    if e.ext in MEDIA or any("photos" in p for p in low):
        return "photos, video and audio"
    if any(p in ("drive", "icloud drive") or p.startswith("icloud drive") for p in low):
        return "Drive and iCloud Drive files"
    return "other files"


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="A phone's exports (WhatsApp, Google Takeout, Apple's copy, .vcf, .ics) as Markdown.")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--out", required=True, help="a folder outside the repo, then survey it")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    entries = [e for p in args.paths for e in walk(p)]
    by_dir = {}
    for e in entries:
        by_dir.setdefault(e.parent(), set()).add(e.name)
    tally, left, books, chats = {}, {}, {}, []

    def add(k, n=1):
        tally[k] = tally.get(k, 0) + n

    for e in entries:
        low = [p.lower() for p in e.parts]
        try:
            if is_whatsapp_name(e) or (e.ext == ".txt" and not is_apple_note(e) and sniff_whatsapp(e)):
                n = whatsapp(e, by_dir.get(e.parent(), set()), args.out)
                if n:
                    add("WhatsApp chats"); add("WhatsApp messages", n)
                    continue
            if is_apple_note(e):
                apple_note(e, by_dir.get(e.parent(), set()), args.out)
                add("Apple notes")
                continue
            if e.ext == ".ics":
                r = ics(e, args.out)
                if r:
                    add("calendars"); add("events", r[0]); add("to-dos", r[1])
                    continue
            if e.ext == ".vcf":
                src = source_of(e)
                books.setdefault((src, e.parent()), []).append(e)
                continue
            if e.name == "conversations.json":
                chats.append(e.vpath)
                continue
            if e.ext == ".json" and e.size < 20_000_000:
                try:
                    data = json.loads(e.text())
                except ValueError:
                    data = None
                if isinstance(data, dict) and (data.get("kind") == "tasks#taskLists" or (e.name == "Tasks.json" and "items" in data)):
                    nl, nt = tasks(e, data, args.out)
                    add("task lists", nl); add("tasks", nt)
                    continue
                if is_keep(e, data):
                    if data.get("isTrashed"):
                        add("Keep notes in the bin, skipped")
                    else:
                        keep(e, data, args.out)
                        add("Keep notes")
                    continue
            if e.ext == ".html" and "keep" in low:
                add("Keep's HTML copies, read from the JSON instead")
                continue
        except Exception as err:  # one bad file shouldn't stop the rest
            print(f"{e.vpath}: couldn't read it ({type(err).__name__}), left for the survey")
        k = left_kind(e)
        left[k] = left.get(k, 0) + 1
    for (src, folder), es in books.items():
        label = os.path.splitext(es[0].name)[0] if len(es) == 1 else (os.path.basename(folder) or "contacts")
        n = address_book(src, label, es, args.out)
        if n:
            add("address books"); add("people", n)
        else:
            left["other files"] = left.get("other files", 0) + len(es)
    order = ["WhatsApp chats", "WhatsApp messages", "Keep notes", "Keep notes in the bin, skipped",
             "Keep's HTML copies, read from the JSON instead", "calendars", "events", "to-dos", "address books",
             "people", "task lists", "tasks", "Apple notes"]
    print(f"{len(entries)} files looked at in {len(args.paths)} export(s).")
    for k in order:
        if tally.get(k):
            print(f"  {k}: {tally[k]}")
    if chats:
        print(f"  AI chat exports (conversations.json): {len(chats)}; split them with chats.py")
    if left:
        print("Left for the survey (unzip the export and survey it; photos are only listed):")
        for k, n in sorted(left.items()):
            print(f"  {k}: {n}")
    print(f"Written under {args.out}. Next: intake.py survey {args.out} --work <work folder>")
    for z in OPEN:
        z.close()


if __name__ == "__main__":
    main()
