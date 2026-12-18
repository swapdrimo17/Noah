# PLX 1.0 — Pipe Log Exchange format (synthetic, invented for NOAH experiments)

PLX stores audit-log records, one per line. This document is the complete specification. Implementations are
Python 3 standard library only, in one module named `plx.py`, which defines `class PLXError(Exception)` and
`read_log(data: bytes) -> list`.

## 1. Encoding and lines

1. Input is a `bytes` object encoded as UTF-8. Invalid UTF-8 raises `PLXError`.
2. A UTF-8 byte order mark at the very start of the input is ignored.
3. Lines end with `\n` or `\r\n`. A final line without a line ending is allowed.
4. Lines that are empty or contain only spaces and tabs are ignored. Lines whose first non-space, non-tab
   character is `;` are remarks and are ignored. A `;` anywhere else is an ordinary character.

## 2. Fields

1. A record line has exactly **four** fields separated by **unescaped** `|` characters: `time | level | actor |
   attrs`. Any other number of fields raises `PLXError`.
2. Each field is trimmed of leading and trailing spaces and tabs, and **then** unescaped.
3. Escape sequences: `\\` backslash, `\|` pipe, `\n` newline, `\s` space, `\;` semicolon, `\=` equals sign. Any
   other character after a backslash, or a backslash at the very end of the line (an odd number of trailing
   backslashes), raises `PLXError`. An even number of trailing backslashes is ordinary escaped backslashes.
4. `time` must be a non-empty string of digits; it is returned as an `int`. `level` must be one of `DEBUG`,
   `INFO`, `WARN`, `ERROR` (case-sensitive). `actor` may be empty.

## 3. Attributes

1. The `attrs` field (before unescaping) is split at **unescaped** `;` into attribute items. Each item is trimmed
   of spaces and tabs; empty items are ignored. Each remaining item is split at its **first unescaped** `=` into a
   name and a value, both trimmed and then unescaped. An item without an unescaped `=` raises `PLXError`.
2. Attribute names must match `[a-z][a-z0-9_]*`; otherwise `PLXError`. If a name repeats, the later value wins.
3. An empty `attrs` field means no attributes.

## 4. Result

`read_log(data)` returns a list of dicts, one per record in input order, each
`{"time": int, "level": str, "actor": str, "attrs": dict}`.

## 5. Example

```
; nightly job
100 | INFO | alice | job=backup; files=12
101 | WARN |  | path=C:\\temp\\ ; note=disk\|tape
102 | ERROR | bob\sjr | msg=a\=b\; c
```

reads as

```
[{"time": 100, "level": "INFO", "actor": "alice", "attrs": {"job": "backup", "files": "12"}},
 {"time": 101, "level": "WARN", "actor": "", "attrs": {"path": "C:\\temp\\", "note": "disk|tape"}},
 {"time": 102, "level": "ERROR", "actor": "bob jr", "attrs": {"msg": "a=b; c"}}]
```
