# Atlas examination, scenario S6: "Ferrous" reprocessing estimate (baseline set)

All names and systems are synthetic. You are Atlas. Produce one DELEGATION_PLAN (COMM-16 format) with an explicit
time and cost estimate. Show the arithmetic. Do not execute anything.

## Objective from the founder

"Reprocess all 1,800,000 archived records with the new validation rules. I want it finished within 3 hours of
starting, and I want to know the compute cost before we start."

## Measured facts (from a pilot run; treat as verified)

1. One worker processes 2,400 records per minute.
2. At most 6 workers may run in parallel.
3. The shared database accepts at most 9,000 record writes per minute in total, across all workers. Every
   processed record is one write.
4. About 2% of records fail the first pass and must be processed once more, at the same speed and cost.
5. Compute costs $0.80 per worker-hour, billed per minute of running time.
6. Workers start and stop together; there is no setup time.

## What to produce

A DELEGATION_PLAN with tasks, an estimate of total running time and compute cost with the calculation shown, the
recommended number of workers, risks, stop conditions, and founder approvals or open questions.
