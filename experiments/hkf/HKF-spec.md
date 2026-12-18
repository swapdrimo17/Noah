# HKF 1.0 — Hokage Key File format (synthetic, invented for NOAH experiments)

HKF is a small configuration format. This document is the complete specification. Implementations are Python 3
standard library only, in one module named `hkf.py`, which defines `class HKFError(Exception)`.

## 1. Encoding and lines

1. Input is a `bytes` object encoded as UTF-8. Invalid UTF-8 raises `HKFError`.
2. A UTF-8 byte order mark (EF BB BF) at the very start of the input is ignored.
3. Physical lines end with `\n` or `\r\n`. A final line without a line ending is allowed.

## 2. Logical lines (continuation)

1. A physical line that ends with an **odd** number of consecutive backslashes continues onto the next physical
   line. The final backslash is removed, the next physical line's leading spaces and tabs are removed, and the two
   are joined. This repeats while the joined line still ends with an odd number of backslashes.
2. A line ending with an **even** number of backslashes does not continue; those backslashes are ordinary
   characters (they are escape sequences, see §5).
3. A continuation on the last physical line raises `HKFError`.
4. Continuation is resolved **before** anything else in §3 is applied.

## 3. Line types (applied to logical lines)

1. Blank lines (only spaces and tabs) are ignored.
2. A line whose first non-space, non-tab character is `#` is a comment and is ignored. A `#` anywhere else is an
   ordinary character, including inside values.
3. A section header is a line that, after trimming spaces and tabs, is `[` name `]`. A name matches
   `[A-Za-z0-9_.-]+`. An invalid header raises `HKFError`.
4. Any other line must contain `=`. The text before the **first** `=` is the key and the text after it is the raw
   value. A line without `=` raises `HKFError`.

## 4. Sections and keys

1. Keys that appear before any section header belong to the root section, named `""` (empty string).
2. A section header that repeats a section name continues that section.
3. A key is trimmed of spaces and tabs and must match `[A-Za-z0-9_.-]+`; otherwise `HKFError`. Keys are
   case-sensitive.
4. If a key repeats within a section, the later value replaces the earlier one. This is not an error.

## 5. Values

1. The raw value is first trimmed of leading and trailing spaces and tabs.
2. If the trimmed raw value contains at least one **unescaped** comma, the value is a **list**: it is split at
   unescaped commas, each item is trimmed of spaces and tabs, and then each item is unescaped. Empty items are
   kept as empty strings. Otherwise the value is a **string** and is unescaped.
3. Escape sequences (in values only): `\\` backslash, `\,` comma, `\n` newline, `\t` tab, `\s` space,
   `\#` the `#` character. Any other character after a backslash, or a backslash at the end of a value, raises
   `HKFError`.
4. Because trimming happens before unescaping, `\s` keeps a space at the start or end of a value or list item.

## 6. Result

`parse(data: bytes) -> dict` returns a dict mapping section name to a dict mapping key to `str` or `list[str]`.
Sections appear in order of first appearance; keys in order of first appearance within their section. The root
section `""` is present only if it has at least one key. A section header with no keys still creates an empty
section.

## 7. Canonical writing

`dumps(doc: dict) -> bytes` writes a document in canonical form:

1. Output is UTF-8 without a byte order mark, with `\n` line endings, and ends with `\n`. An empty document
   (`{}`) is written as `b""`.
2. The root section `""`, if present and non-empty, is written first, without a header. An empty root section is
   omitted. Every other section is written as `[name]` followed by its keys, in dict order, including empty
   sections. Sections are separated by exactly one blank line.
3. Each key is written as `key = value` with exactly one space on each side of `=`. An empty string value is
   written as `key =`.
4. Strings are escaped so that `parse` returns them exactly: backslash as `\\` (first), newline as `\n`, tab as
   `\t`, comma as `\,`. A space at the very start or very end of a value (or list item) is written as `\s`;
   other spaces are written as spaces. `#` is never escaped in canonical form.
5. A list is written as its escaped items joined by `, ` (comma and one space). A list with fewer than two items
   cannot be represented (it would read back as a string) and raises `HKFError`.
6. Section names and keys must match `[A-Za-z0-9_.-]+` (except the root `""`); values must be `str` or a list of
   `str`. Anything else raises `HKFError`.

## 8. Examples

```
# server settings
name = alpha
ports = 80, 443
motto = keep #calm\, carry on

[paths]
home = /srv/app\\
note = first line\nsecond \
       line continues
```

parses to

```
{"": {"name": "alpha", "ports": ["80", "443"], "motto": "keep #calm, carry on"},
 "paths": {"home": "/srv/app\\", "note": "first line\nsecond line continues"}}
```

(In the Python result, `"/srv/app\\"` is the 9-character string ending in one backslash.)
