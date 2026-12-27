# Pilot 5d: third adversarial check, fixed items only (fresh-context Opus agent, 2026-12-27, read-only)

The main session condensed this from the agent's report, keeping every finding. The agent's scratch dumps are in this session's scratchpad (`r3/`).

## Verdict

**Freeze the schema.** Every blocker and major item of review 2 is fixed in the built data. What remains is wording in the shared pools and a few small gaps, all fixable without a schema change. They are fixed before the 502-structure build (pilot 5d final pass).

## Rechecked by hand: fixed

- **S475 liner:** the bore and wall are stated (instance 0: 18 / 9.5 / 8.5 mm; instance 1: 14.2 / 7.2 / 7.0 mm).
  - Every D2 value fits with both signs; the tightest case leaves a 1.1 mm bore.
  - Base gold 34.90 W/m and the foils were recomputed.
  - Q_D2 matches on every D2 cell.
- **S425:** the enclosures have a port; the capacitor is replaced by an isolated plate in its own earthed box. 119.84, 158.48 and 86.58 mJ all match.
- **Redo shortcut:** P(changes | redo word) is 0.110 against 0.114 without one; the largest per-structure gap is 0.008.
- **S629:** the core is insulated; tan θ is 1.2716 at 1800 K and 1.612 at 1910 K; the D2 golds equal the base.
- **S620:** the wording is corrected.
- **The 2×2 readouts:**
  - unchanged-object golds equal the base in 42,624 / 42,624 / 39,888 cells;
  - changed-object golds have no errors.
- **S475 object names, S551 (stiff), and the minors** of S425, S458, S551, S606, S656 and S505, plus the N wording and the fam labels: fixed.
- **8 random golds and all 10 base golds:** correct.
- **Counterbalance:** 0 of 1,345 feature tests flagged. No word beats the base rate except the target's own object nouns.

## Remaining problems, most serious first

1. **Register of the new persist/undo/redo pools.**
   - The pools use "annulment" (3,595 cells), "rollback" (6,763), and "annulled / renewed / reissued" (3,296 each).
   - "That rollback came after…" presupposes a rollback.
   - "the reading came first" is used where the quantity is computed, not read.
   - "the change lasted until withdrawn, then was measured".
   - Fix: drop the annul, rollback and reissue/renew variants; say "measurement" instead of "reading"; keep clauses at 9 words or fewer.
2. **Template slips:**
   - "the thickness of liner" (S475);
   - "the sphere atop the ledge" (S425 r1);
   - "had 11 L added to its bath water" (S496);
   - "its rear aluminium backing depth" (S551).
3. **N cells never carry the unchanged-object readouts** (Q_same, Q_diff, Q_D2 blank on about 9,000 cells). Fill them; no new text is needed.
4. **A tier-E timing cue:** "before anything was measured" occurs only in undo sentences (masked AUROC 0.857). Fix: give about half the R/R_past tier-E sentences a neutral timing tail.
5. **Tier-E oddities:**
   - S505 "water" at 640 kg/m³;
   - S425 electroscope contact;
   - S496 "a second evacuated bulb";
   - S425 "its little port" only in D0.
6. **Exam coverage:** 12 full prompts per structure (0.17% of tier M), and `n_cells: 3` suggests only 3 distinct cells. Make the 12 prompts 12 distinct cells across persist/undo/redo/redo_undone and fix the field. The paper states the coverage.
7. **Harmless:**
   - "topped up with water at 300 K" (S496 base).
   - The paper must state that K cells never change the answer.

## Disposition (main session)

All of items 1–6 are fixed in a final pass on pilot 5d, and the "topped up" wording is also fixed. After that, no further full review: the main session checks the diffs and the gates, then freezes the schema.
