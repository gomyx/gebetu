#!/usr/bin/env python3
"""Find and merge duplicate contacts in vCard (.vcf) address book files."""
import argparse, os, re, sys

SINGLE = {"VERSION", "N", "FN", "UID", "REV", "PRODID", "BDAY", "PHOTO", "KIND", "GENDER", "ANNIVERSARY"}


def cards(text):
    """Yield each card as a list of whole properties; folded lines stay together."""
    card = None
    for line in text.split("\n"):
        if re.match(r"BEGIN:VCARD\s*$", line, re.I):
            if card is not None:
                raise ValueError("a card starts inside another card")
            card = []
        elif re.match(r"END:VCARD\s*$", line, re.I):
            if card is None:
                raise ValueError("END:VCARD without BEGIN:VCARD")
            yield card
            card = None
        elif card is None:
            if line.strip():
                raise ValueError("not a vCard file")
        elif card and (line[:1] in " \t" or (re.search(r"QUOTED-PRINTABLE", card[-1].split(":")[0], re.I) and card[-1].endswith("="))):
            card[-1] += "\n" + line
        elif line.strip():
            card.append(line)
    if card is not None:
        raise ValueError("the last card is never closed")


def split(prop):
    """Return (NAME, value) of a property without its group and parameters."""
    flat = re.sub(r"\r?\n[ \t]", "", prop)
    m = re.match(r'((?:[^":]|"[^"]*")*):(.*)', flat, re.S)
    head, value = (m[1], m[2]) if m else (flat, "")
    return head.split(";")[0].rpartition(".")[2].upper(), value.strip()


def phone(value):
    digits = re.sub(r"\D", "", re.sub(r"^tel:", "", value, flags=re.I).split(";")[0])
    return digits[-8:] if len(digits) >= 7 else ""


def norm(name, value):
    return phone(value) or value if name == "TEL" else re.sub(r"\s+", " ", value).strip().casefold()


def marks(card):
    """What makes two cards the same person: name plus a shared phone or e-mail, or everything equal."""
    props = [split(p) for p in card]
    full = next((norm(n, v) for n, v in props if n == "FN" and v), "")
    shared = [("tel", phone(v)) for n, v in props if n == "TEL" and phone(v)] + [("mail", norm(n, v)) for n, v in props if n == "EMAIL" and v]
    if not full:
        return []
    return [(full,) + s for s in shared] or [(full, "only a name", tuple(sorted((n, norm(n, v)) for n, v in props if n not in ("REV", "UID", "PRODID", "VERSION"))))]


def merge(group):
    """Start with the fullest card and add what the others have and it lacks."""
    group = sorted(group, key=len, reverse=True)
    out, have = list(group[0]), {(n, norm(n, v)) for n, v in map(split, group[0])}
    names = {n for n, _ in have}
    for card in group[1:]:
        for prop in card:
            n, v = split(prop)
            if (n, norm(n, v)) in have or (n in SINGLE and n in names):
                continue
            # a group prefix such as item1. could clash with one in the first card
            out.append(re.sub(r"^[\w-]+\.(?=[A-Za-z])", "", prop))
            have.add((n, norm(n, v)))
            names.add(n)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs="+")
    p.add_argument("-o", "--output", help="write the merged address book here")
    p.add_argument("-f", "--force", action="store_true", help="overwrite the output file if it exists")
    a = p.parse_args(argv)
    if a.output and os.path.exists(a.output) and not a.force:
        print(f"{a.output} exists already; use --force to overwrite it", file=sys.stderr)
        return 2
    everyone = []
    for path in a.files:
        try:
            with open(path, encoding="utf-8-sig", newline=None) as f:
                everyone += cards(f.read())
        except (OSError, ValueError) as e:
            print(f"{path}: cannot read: {e}", file=sys.stderr)
            return 2
    group, first = list(range(len(everyone))), {}
    for n, card in enumerate(everyone):
        for mark in marks(card):
            if mark in first:
                old, new = group[n], group[first[mark]]
                group = [new if g == old else g for g in group]
            first.setdefault(mark, n)
    out, dropped = [], 0
    for g in dict.fromkeys(group):
        same = [everyone[n] for n in range(len(everyone)) if group[n] == g]
        out.append(merge(same) if len(same) > 1 else same[0])
        if len(same) > 1:
            dropped += len(same) - 1
            print(f"{len(same)} cards: {next(v for n, v in map(split, out[-1]) if n == 'FN')}")
    if a.output:
        with open(a.output, "w", encoding="utf-8", newline="\r\n") as f:
            for card in out:
                f.write("BEGIN:VCARD\n" + "\n".join(card) + "\nEND:VCARD\n")
    print(f"{len(everyone)} cards, {dropped} duplicates, {len(out)} people", file=sys.stderr)
    return 1 if dropped and not a.output else 0


if __name__ == "__main__":
    sys.exit(main())
