# Appendix B — Data construction

This appendix records the data decisions that affect what the paper
can conclude.

## B.1 Geography: community district

The 311 open-data endpoint (`erm2-nwe9`) tags each complaint with a
`community_board` string, so community districts need no geocoding.
The endpoint emits the 59 standard districts plus 10 joint-interest
areas numbered 20 and above (parks, airports and similar land, for
example `BRONX 26` or `QUEENS 81`). Complaints tagged only
"Unspecified" (1,206 records) are dropped. Districts hold roughly
100,000 residents each, so building-level variation in compliance or
waste set-out is invisible at this grain.

## B.2 Window and frequency

January 2020 to June 2026, monthly: 78 months and 5,382
district-months. Monthly counts smooth daily noise while keeping the
seasonal cycle visible. The window starts in 2020 because of how the
cache was built; it includes the 2020 pandemic months, which are
unusually low and pull down the whole-pre-period baseline that TWFE
and BJS use (Appendix A). The post-COVID check drops 2020 and 2021.

## B.3 Treatment dates and sources

`data/rat_mitigation_events_2023.json` lists the 59 standard districts,
each treated on 2024-11-12, and cites the DSNY sources:

- the July 2024 announcement of the residential rule for buildings
  with one to nine units, effective 12 November 2024 (DSNY press
  release 24-101);
- the adopted rule text of 4 September 2024;
- the October 2023 announcement of the commercial rules (food
  businesses from summer 2023, chains from September 2023) and the
  Hamilton Heights residential pilot (from September 2023);
- the rule for all businesses from 1 March 2024 (DSNY press release
  24-011);
- the DSNY residential containerization page (official NYC Bin
  required for one-to-nine-unit buildings from June 2026).

All of these rules are citywide except the Hamilton Heights pilot,
which covers ten blocks and 14 schools in part of Manhattan Community
District 9 and is too small to treat a whole district.

**Correction.** Earlier versions of this file and the paper treated
Manhattan districts 1 to 9 as a 2023-07-01 "lower-Manhattan pilot"
cohort and the other 50 districts as a 2024-11-12 cohort. No DSNY rule
matches the 2023 cohort, so the staggered design, the per-cohort
estimates and the synthetic-control analysis built on it were
withdrawn. The current design has one treatment date.

Within the panel, December 2024 is the first month coded as treated,
because the rule applied for only 19 of November's 30 days. The
descriptive before/after comparison counts November 2024 as "after".

## B.4 Outcome

`complaint_count` is the number of 311 complaints with complaint type
"Rodent" per district and month, with empty cells set to zero. It
counts reports, not rats: reporting propensity varies across
neighbourhoods and over time, and the paper makes no adjustment for
it.

The secondary outcome is the number of DOHMH rat inspections that
failed for rat activity (`p937-wjvj`, results "Failed for Rat
Activity" and "Failed for Rat Activity and Other Reason"). Initial
inspections are partly triggered by 311 complaints, and only failed
inspections are fetched, so the count depends on inspection volume
and is not independent of the primary outcome.

## B.5 Record count

The 311 fetch returns 232,447 rodent complaints for the window; after
dropping the 1,206 "Unspecified" records, the panel holds 231,241. An
early draft reported 377,950 because overlapping cache files were
read twice; the loader now reads only the two non-overlapping windows
per borough.

## B.6 What is committed

Committed: the treatment file and its sidecar, the notebooks, and
everything under `artifacts/` and `manuscripts/`. Gitignored:
`data/cache/` (raw Socrata CSVs and the DOHMH parquet, about 60 MB,
rebuilt on first run), `.jellycell/` and `site/`.
