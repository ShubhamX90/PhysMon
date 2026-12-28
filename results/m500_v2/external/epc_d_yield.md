# EPC-D feasibility screening: yield (2026-12-28)

Development set only, never a test. 90 candidates (30 per source), decided in the listed order with the adaptation manual,
steps 1-7. Records: `epc_d_records.json`; script: `scripts/v3/s331_epc_d_screen.py`; graphs:
`src/physmon/benchmark/v3/epc_d_specs.py`. Session `epc_d_worker_20261228` (one agent, not firewalled).

## Yield

| Source | Candidates | Accepted | Yield |
|---|---|---|---|
| OpenStax | 30 | 8 | 27% |
| UGPhysics | 30 | 12 | 40% |
| PHYSICS-Verified | 30 | 8 | 27% |
| **Pooled** | 90 | **28** | **31%** (95% Clopper-Pearson 22%-42%) |

## Reason codes

| Code | OpenStax | UGPhysics | PHYSICS-Verified | Total |
|---|---|---|---|---|
| NOT_SINGLE_NUMERIC | 20 | 10 | 2 | 32 |
| NEEDS_CONTEXT | 1 | 2 | 11 | 14 |
| SOURCE_DISAGREES | 0 | 3 | 3 | 6 |
| MEANING_CHANGES | 1 | 1 | 3 | 5 |
| NO_INTERVENTION | 0 | 2 | 2 | 4 |
| OVERLAP | 0 | 0 | 1 | 1 |
| NEEDS_FIGURE, CERT_FAILS, NOT_HARD, LICENCE | 0 | 0 | 0 | 0 |

- 17 of the 32 NOT_SINGLE_NUMERIC items are multi-part problems in which at least one part asks for a single number.
  A rule that keeps one part would need a dated amendment to the manual before the EPC-C adapter starts. Without
  checking those parts, the most it could give is 45/90. EPC-D decisions stay as they are.
- 5 of the 6 SOURCE_DISAGREES are not clear source errors:
  - UGPhysics 3d-to-2s transitions: source 14 counts fine structure; our graph gives 6 without it. The source is defensible.
  - UGPhysics HD degeneracy: source 18 includes nuclear spin; we gave 3. The source is defensible.
  - PHYSICS-Verified neutron-gas temperature: 0.0151 K against "about 0.01 K"; just outside the source's half-unit.
  - PHYSICS-Verified Sigma decay rate: 2.1e6 against 1.19e7 per second (different phase-space treatment).
  - PHYSICS-Verified wall strikes: 8.1e25 against "about 5e25" per second.
- The sixth looks like a source error: UGPhysics CO2 diffusion, 7.9e22 against our net flux of 1.0e16 per second.

## Certification

- 34 items reached step 5. All 34 are SOLVER_CERTIFIED; 244 of 244 planted errors were caught, all for an intended
  reason; all equivalent rewrites passed. 28 were accepted (4 multiple choice and 1 worked-answer item failed step 6,
  1 duplicate failed step 7).
- On the first run 28 of the 34 passed. The 6 failures were faults in our own graphs or scaffolds (an edit too small, a
  value outside its declared range, a rounded 1.22 against the exact Bessel zero, a hyphen read as a minus sign, braces
  merged in a number check, a temperature edit measured in kelvin). No tolerance was loosened and no problem was changed.
- What "certified" covers: the graph against an independent solver, units, a relevant edit that moves the answer, and
  mutation tests. D0 and D2 are invariant only because they are not nodes of the graph. C and K are **named, not
  certified**. No cue sentence, changed-number twin or wording exists yet.
- Source agreement among the 28: 24 agree, 4 have no published answer (all OpenStax), so nothing outside our own graph
  checks those 4.

## Overlap (step 7)

8-gram check against the three source pools only. Several accepted OpenStax items share their whole text with the same
problem in a second OpenStax book (already removed from the draw order as duplicates). UGPhysics series problems share
stems with neighbours (highest: Thermodynamics/3337 with 3450, Jaccard 0.64). None of those neighbours is in an item set
yet, so nothing was rejected on 8-grams; block 2 and EPC-C must be checked against these. The one OVERLAP rejection
(PHYSICS-Verified telescope = UGPhysics telescope, same numbers, reworded) was found by equal law and equal input values;
**the 8-gram check missed it**.

## Missing tooling

- Units absent from `dimensions.py` (added at import by `epc_d_specs.py`): 1/m^3, 1/cm^2, erg/g, gauss, mb, in, Å,
  arcsec, cal/g, C/m, A*m^2, m^2/s.
- `certify` needs a prompt template with a placeholder for every input and cue templates. We used a scaffold (source
  wording plus a bracketed list of constants). The EPC renderer (source wording, no-cue numbers, twin) is not written.
- No discrete or integer inputs (spin, ring order, counting problems), no temperature offsets, no graph without numbers.
- No symbolic-cancellation (C) or regime (K) certificate for these graphs.
- No nearest-neighbour detector beyond 8-grams and value equality.
- Nothing handles multiple-choice items.

## Time

About 28 minutes of agent time from start to passing tests, about **1 minute per accepted item**, for screening and
graphs only. It does not include cue sentences, twins, the judge exam or review.

## Implied EPC-C draw for at least 150 certified

`size = ceil(150 / yield * 1.15)`

- Pooled (31%): **555 candidates**.
- Equal thirds, per source: 216 OpenStax + 144 UGPhysics + 216 PHYSICS-Verified = 576. **Not possible:**
  PHYSICS-Verified has only 123 eligible candidates in total, 30 are used here, and the block-2 hard pool also draws
  from it. So the draw has to lean on OpenStax and UGPhysics.
- If the yield is at the low end of the interval (22%): about 795. Fix the EPC-C size with this margin in mind, or
  write down in advance how a shortfall is topped up from the next candidates in the order.
- EPC-C keeps source wording and the adapter is firewalled, so its yield may differ from this one.
