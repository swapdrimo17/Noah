# PLX 1.0 — Canonical writing (synthetic, invented for NOAH experiments)

This extends PLX-spec.md (the reading format). Implement it in one module named `plx_writer.py`, Python 3 standard
library only, defining `class PLXError(Exception)` and `write_log(records: list) -> bytes`. Reading the output with
`read_log` from PLX-spec.md must return the input records exactly.

## 1. Input

1. `records` is a list. Each record is a dict with exactly the keys `time`, `level`, `actor` and `attrs`.
2. `time` is an `int` (not `bool`) that is zero or greater. `level` is one of `DEBUG`, `INFO`, `WARN`, `ERROR`.
   `actor` is a `str`. `attrs` is a dict whose keys match `[a-z][a-z0-9_]*` and whose values are `str`.
3. Anything else raises `PLXError`.

## 2. Output

1. Output is UTF-8 bytes. Each record becomes one line ending in `\n`. An empty list gives `b""`.
2. A line is `time | level | actor | attrs`: the four fields joined by ` | ` (space, pipe, space), with trailing
   spaces removed from the end of the line.
3. `time` is written as decimal digits. `attrs` is written as `name=value` items, in dict order, joined by `; `
   (semicolon, space). An empty value is written as `name=`. No attributes gives an empty field.
4. In `actor` and in attribute values: backslash is written `\\` (first), `|` as `\|`, newline as `\n`, `;` as `\;`
   and `=` as `\=`. A space at the very start or very end of the text is written `\s`; other spaces are written as
   spaces.
5. Text that cannot be read back exactly raises `PLXError`: a carriage return anywhere, a tab at the very start or
   end, or text that cannot be encoded as UTF-8.

## 3. Example

```
[{"time": 100, "level": "INFO", "actor": "alice", "attrs": {"job": "backup", "files": "12"}},
 {"time": 101, "level": "WARN", "actor": "", "attrs": {"note": "disk|tape"}},
 {"time": 102, "level": "ERROR", "actor": " bob", "attrs": {}}]
```

is written as

```
100 | INFO | alice | job=backup; files=12
101 | WARN |  | note=disk\|tape
102 | ERROR | \sbob |
```
