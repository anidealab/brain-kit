#!/usr/bin/env python3
"""Catch a weekday that doesn't match its date, like "Friday 9 January 2027" (a Saturday).

AI models guess a weekday from patterns rather than working it out, and get it wrong, often with last year's
calendar. So a weekday next to a date comes from a command, never memory, and this checks text for any that don't match.

  python3 skills/brain-spec/check_dates.py FILE...          check files; exit 1 and list any mismatch
  python3 skills/brain-spec/check_dates.py --email FILE     check only an email's body (after `<!-- email body -->`)
  python3 skills/brain-spec/check_dates.py --text "..."     check a line of text (a subject, a draft)
  python3 skills/brain-spec/check_dates.py --day "9 Jan 2027"         print its weekday
  python3 skills/brain-spec/check_dates.py --workdays 10 "15 Dec 2026"  the date N working days on (Mon-Fri)

A date with no year is taken as the one nearest today (within six months either way), as a reader would.
Run it on anything with a date in it before it goes out (an email, a letter, a post).
"""
import datetime as dt
import re
import sys

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september",
          "october", "november", "december"]
DAY = r"(?P<wd>mon|tues?|wed(?:nes)?|thu(?:rs?)?|fri|sat(?:ur)?|sun)(?:day)?\.?"
MON = r"(?P<mon>jan|feb|mar|apr|may|jun|jul|aug|sept?|oct|nov|dec)[a-z]*\.?"
NUM = r"(?P<d>\d{1,2})(?:st|nd|rd|th)?"
YEAR = r"(?:,?\s+(?P<y>\d{4}))?"
# "Friday 9 January 2027", "Fri, 9th of Jan", "Friday, January 9, 2027", "Friday the 9th of January"
PATTERNS = [
    re.compile(rf"\b{DAY},?\s+(?:the\s+)?{NUM}\s+(?:of\s+)?{MON}{YEAR}\b", re.I),
    re.compile(rf"\b{DAY},?\s+{MON}\s+{NUM}{YEAR}\b", re.I),
]


def weekday_of(name):
    name = name.lower()
    return next(i for i, d in enumerate(DAYS) if d.startswith(name[:3]))


def month_of(name):
    return next(i for i, m in enumerate(MONTHS) if m.startswith(name.lower()[:3])) + 1


def resolve(day, month, year, today):
    if year:
        return dt.date(year, month, day)
    options = []
    for y in (today.year - 1, today.year, today.year + 1):
        try:
            options.append(dt.date(y, month, day))
        except ValueError:
            pass
    return min(options, key=lambda d: abs((d - today).days)) if options else None


def problems(text, today=None):
    """[(line number, what's written, what's true)] for each weekday that doesn't match its date."""
    today = today or dt.date.today()
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        for pat in PATTERNS:
            for m in pat.finditer(line):
                try:
                    date = resolve(int(m["d"]), month_of(m["mon"]), int(m["y"]) if m["y"] else None, today)
                except (ValueError, StopIteration):
                    date = None
                if date is None:
                    out.append((n, m[0], "no such date"))
                elif date.weekday() != weekday_of(m["wd"]):
                    out.append((n, m[0], f"{date:%A} {date.day} {date:%B %Y}"))
    return out


def email_body(text):
    """The text an email sends, with what's above it blanked so line numbers stay the file's."""
    if "<!-- email body -->" in text:
        head, body = text.split("<!-- email body -->", 1)
    else:
        m = re.match(r"\A---\n.*?\n---\n", text, flags=re.S)
        head, body = (m[0], text[m.end():]) if m else ("", text)
    return "\n" * head.count("\n") + body


def parse_date(s):
    for f in ("%d %b %Y", "%d %B %Y", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(s.strip(), f).date()
        except ValueError:
            pass
    sys.exit(f"Can't read the date '{s}': write it like 9 Jan 2027")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--day":
        d = parse_date(" ".join(argv[1:]))
        print(f"{d:%A} {d.day} {d:%B %Y}")
        return 0
    if argv[0] == "--workdays":
        n, d = int(argv[1]), parse_date(" ".join(argv[2:]) or dt.date.today().strftime("%d %b %Y"))
        while n > 0:
            d += dt.timedelta(days=1)
            n -= d.weekday() < 5
        print(f"{d:%A} {d.day} {d:%B %Y} (Mon-Fri only: public holidays not counted out)")
        return 0
    found = []
    if argv[0] == "--text":
        found = [("text", *p) for p in problems(" ".join(argv[1:]))]
    else:
        email = argv[0] == "--email"
        for path in argv[1:] if email else argv:
            text = open(path, encoding="utf-8").read()
            found += [(path, *p) for p in problems(email_body(text) if email else text)]
    for where, n, written, true in found:
        print(f"{where}:{n}: \"{written}\" is wrong: it's {true}")
    if found:
        print("A weekday that doesn't match its date. Work it out with --day, fix the text, and check again.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
