# v1.4.3 brief-aware retrieval: acceptance rule (written after the DEV run, before the HELD-OUT set exists)
DEV result (rule B): recall@5 0.817, 0/10 relevant briefs with no hit, 1.8 irrelevant records per relevant brief,
2/10 unrelated briefs inject memory. Rule A (v1.4.2 objective-only): recall 0.0, 0/10 injection.
No further tuning after this point.
Accept v1.4.3 retrieval if, on the HELD-OUT set:
1. recall@5 >= 0.70, and
2. unrelated briefs injecting memory <= 25% (3 of 12), and
3. relevant briefs with no hit <= 25%.
If any fails, report it and keep v1.4.2 behaviour as the documented default (no retuning on the held-out set).
