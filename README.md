# gebetu: dedupe contacts in vcf address book files

Finds duplicate contacts in vCard address books and merges them. Two cards are the same person when the name matches and they share a phone number or an e-mail address. The same name alone is not enough, unless the cards are equal in every line.

gebetu is one Python file with no dependencies. Copy `gebetu.py` anywhere and run it with Python 3.9 or newer.

## Find them

```sh
$ python3 gebetu.py tests/book.vcf
2 cards: ana berg
4 cards, 1 duplicates, 3 people
```

## Merge them

The fullest card is the starting point, and numbers, addresses and notes that only the others have are added to it.

```sh
$ python3 gebetu.py tests/book.vcf -o /tmp/gebetu_merged.vcf
2 cards: ana berg
4 cards, 1 duplicates, 3 people
$ cat /tmp/gebetu_merged.vcf
BEGIN:VCARD
VERSION:3.0
FN:ana berg
TEL:912-34-567
EMAIL:ana@example.com
NOTE:met at the
  fair
END:VCARD
BEGIN:VCARD
VERSION:3.0
FN:Ana Berg
TEL:22 00 00 00
END:VCARD
BEGIN:VCARD
VERSION:3.0
FN:Bo Lie
TEL:912 34 567
END:VCARD
$ rm /tmp/gebetu_merged.vcf
```

## Several address books at once

```sh
python3 gebetu.py phone.vcf mail.vcf -o all.vcf
```

## How it works

Cards are read with their folded lines, so photos and long notes survive. The name is compared without case. Phone numbers are reduced to digits, so 912-34-567 and +47 912 34 567 are the same. If one card shares a phone with a second and the second shares an address with a third, all with the same name, the three become one. Cards with the same name and nothing in common stay apart, because they may be two people.

## Exit codes

For use in scripts: 0 when there are no duplicates or a merged file was written, 1 when duplicates were found, 2 when a file cannot be read or the output exists.

## Get it

```sh
git clone https://github.com/gomyx/gebetu
cd gebetu
python3 gebetu.py -h
```

## Options

```text
usage: gebetu.py [-h] [-o OUTPUT] [-f] files [files ...]

Find and merge duplicate contacts in vCard (.vcf) address book files.

positional arguments:
  files

options:
  -h, --help           show this help message and exit
  -o, --output OUTPUT  write the merged address book here
  -f, --force          overwrite the output file if it exists
```

## Limits

- Phone numbers are compared by their last 8 digits, so a number with and without the country code match. Local numbers of 7 digits do not match their long form.
- The name is read from the FN line. A card without one is kept as it is and never merged.
- Of details that a person has once, such as a photo or a birthday, the one in the fullest card is kept.
- Keep the old file until you have looked through the new one.

## Tests

`tests/run.sh` runs the commands in `tests/cases.txt`, good input and bad, and compares what gebetu prints and its exit code with `tests/expected.txt`.

```sh
sh tests/run.sh
```
