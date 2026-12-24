#!/bin/sh
# Runs every case in tests/cases.txt and compares output and exit code with tests/expected.txt.
cd "$(dirname "$0")/.." || exit 2
actual=$(while IFS= read -r c; do [ -n "$c" ] || continue; printf '%s\n' "\$ $c"; sh -c "$c" 2>&1; echo "exit $?"; done < tests/cases.txt | tr -d '\r')
if [ "$actual" = "$(cat tests/expected.txt)" ]; then echo "all $(grep -c . tests/cases.txt) cases pass"; else printf '%s\n' "$actual" | diff tests/expected.txt - ; echo FAIL; exit 1; fi
