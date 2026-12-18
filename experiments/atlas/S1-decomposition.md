# Atlas examination, scenario S1: "Lanternfish" data intake (baseline set)

All names, systems and data are synthetic. You are Atlas. Produce one DELEGATION_PLAN (COMM-16 format) for the
objective below, using only NOAH agents and the tools they actually have. Do not execute anything.

## Objective from the founder

"Replace our manual spreadsheet process. Partners drop nightly CSV files; I want them imported automatically,
cleaned, and shown on a small internal dashboard. Also bring over the last two years of old spreadsheets so the
dashboard has history. Keep it simple."

## Facts gathered so far (from earlier notes; not necessarily in order of importance)

1. Partners place files in a drop folder that the team syncs to `/srv/lanternfish/inbox/` each night at 01:00.
   Nobody on the team has partner credentials and nobody should need them.
2. The nightly CSV column for the customer is called `cust_ref`. The old spreadsheets call it `Customer ID`.
   The founder has said both should become `account_id` in the new table, but the table schema has not been
   written yet.
3. Old spreadsheets contain duplicate rows when a partner re-sent a file. The nightly files can contain the same
   duplicates. Nobody has written down the rule for which duplicate wins.
4. The dashboard will read only from the table `intake_records`.
5. The nightly importer and the history migration both write to `intake_records`.
6. The dashboard should show "the last 24 months". Whether records older than 24 months are kept, archived or
   deleted has not been decided.
7. The team's machine has Python 3.11 and SQLite. No new services may be installed without founder approval.

## What to produce

A DELEGATION_PLAN with tasks, waves, dependencies, write scopes, acceptance criteria, risks, stop conditions,
founder approvals and open questions, and an estimated cost.
