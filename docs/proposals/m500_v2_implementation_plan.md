# m500_v2: implementation plan for the hostile-review fixes

Written 2026-12-26 for the user (teammate Atharv). It implements the fix plan in
`docs/reviews/m500_v1_hostile_review_and_fix_plan.md` (F1–F15). m500_v1 is frozen (tag `m500_v1-frozen`, commit 3f4f181e;
tarball `/scratch/pabitra/physmon/backups/m500_v1_frozen_20261225.tar.gz`).

**Status: plan only, awaiting the user's approval. No generator or dataset file has been changed.**

## What the code map shows, and why this is a re-authoring job

A read-only map of the generator (2026-12-26) found the following.

- **Hand-written text:**
  - About 84% of all R/D/N cue text is literal text written per structure in 96 `roles_*` modules: attach phrases, the
    "before ..." clauses, subjects and actions.
  - Scene clauses, questions, C/K sentences and every control template are also hand-written per structure. The control
    templates are the `graph.Render` fields in the `lib_*` modules: "A separate X B … but it is unrelated …",
    comparison sentences and so on.
- **Central code:** only slot formatting (`rolevalue.py:_sentence`, `rolevalue_v2.pair_sentence`), the one instruction
  constant (`rolevalue_v2.py:46`), the hard-coded `after_context` position (`rolevalue_v2.py:315ff`, `design.py:43`) and
  role reversal (`design.py:211`).
- **Fixed frames:** the "During the session …" and "On an earlier day, for one run, …" frames are local helpers copied
  into each p4 batch, not a shared library.

So F1–F3 cannot be done by editing a generator. Every structure's text layer must be re-authored. The physics layer stays
untouched: graphs, solvers, golds, certificates and mutation tests.

## Architecture (one new central layer instead of 96 hand-written modules)

1. **`src/physmon/benchmark/v3/cuespec.py` (new):** a small per-structure semantic spec, with no free sentences. It holds:
   - target object;
   - R quantity (noun, unit, "further X of the same Y");
   - scene object (neutral noun phrase plus its own adjustable quantity and unit);
   - the measured event;
   - the action verbs for R and D.
2. **`src/physmon/benchmark/v3/frames.py` (new):**
   - **Frame library:** at least 30 frames per cell kind, split in advance into a FIRST_USE pool and a CHECK_LATER pool, so
     frames are held out by construction (F1, D5).
   - **Crossed design per structure:** R (now), R-past (earlier, persists), D0 (other object, now), D0-past (other object,
     earlier), D1-undone (same object, earlier, undone).
   - **Tense, "earlier", purpose clauses and object identity** are each crossed with relevance (F1).
3. **Cue positions:** inside the problem text, after it, and just before the question; balanced per structure. This
   extends `rv._assemble` (F4).
4. **Instruction conditions:** three relevance wordings plus a neutral instruction of matched length (F4).
5. **`src/physmon/benchmark/v3/controls.py` (new):**
   - distractors embedded as natural scene parts with the same sentence shape as R, and no flag words;
   - a positive comparison replaces the "minus system B" reversal;
   - real unit changes, or the cell is dropped with a recorded reason (F2).
6. **Questions:** neutral question text plus a time anchor in the base narrative. A gate forbids the question from naming
   the cued quantity (F3).
7. **Scoring contract:** each cell carries an answer format, an absolute and relative tolerance and unit rules. R values
   whose change is under 3× the tolerance are regenerated (F6).
8. **`scripts/v3/s300_surface_gate.py` (new), the classifier gate:**
   - grouped 5-fold TF-IDF logistic regression, word and character features;
   - AUROC ≤ 0.60, with a CI containing 0.5, for every R-vs-D comparison and for changes-vs-stays on the whole prompt;
   - it runs before any judge.
9. **`scripts/v3/s301_linter.py` (new):** one rule set for all 502 structures: banned flag words, frame balance, question
   gate, tolerance contract.

## Authoring (the bulk)

- Per structure, a worker writes only the semantic spec (item 1) and, where the physics needs it, the scene and question
  text. Frames come from the library.
- Formulas: workers classify each formula given in the text as "standard" (remove) or "model-specific" (keep) and set
  `formula_given` (F5). The gold comes from the graph and does not change.
- Batches of 10 structures, Sonnet workers (at most 2 at a time), each reviewed by the main session. That is about 50
  batches.
- The surface gate and linter run per batch and again on the whole set.

## Validation (needs the user; nothing below can start without these)

- **F7:** two voting judges, neither of them Claude: GPT (existing) plus a second family. *Needs:* API or CLI access to
  Gemini or another strong family that is not under test. Requalify on a new bank of at least 80 items with at least 50
  defects.
- **F8:** a final exam, once per structure. Failures are dropped, never repaired.
- **F9:** two physicists, blind to the panel verdicts, check about 60 structures drawn by seed. *Needs:* people.
- **F11:** empirical difficulty and a contamination probe with reference models that are not under test (needs the same
  judge access or GPU time).

## Order

1. Approve this plan.
2. Build the central layer: items 2–4 and 7–9, with tests, on 5 pilot structures from FIRST_USE.
3. Run the surface gate on the pilot. If AUROC is above 0.60, iterate on the frame design before any scale-up.
4. Scale up authoring in batches (F1–F6); add instance 1 (F14) and C/K top-ups plus about 30 new structures in thin
   domains (F13).
5. Validation: F7 requalification, then the F8 exam and the F9 human sample.
6. F15 overlap audit; amendment A5; role re-draw (F12); release metadata and the CHECK_LATER lock (F10).
7. Only then any model run.

## Risks

- Effort is large. The review estimated about 17,000 cells, and re-authoring 502 text layers is weeks of worker time
  under the 5-hour usage limits.
- The surface gate may be hard to meet with templated frames. The pilot (step 3) exists to find that out cheaply.
- Without a second judge family or human checkers, blockers B1 and B3 stay open whatever else is fixed.
