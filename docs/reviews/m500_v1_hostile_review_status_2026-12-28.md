# Status of every problem the hostile review found (2026-12-28)

This goes through the hostile review (`m500_v1_hostile_review_and_fix_plan.md`) item by item. For each item it says:
- the problem, in plain words;
- what was done about it;
- what the checks measured afterwards;
- whether it is fixed.

The second part lists the problems found later, while building the pilot and batch 1.

**Where the numbers come from:**
- Pilot 5d: the 10 pilot problems, rebuilt from scratch with every fix, `results/m500_v2/pilot_5d/`.
- Batch 1: 10 more problems built by the same code, `results/m500_v2/batch_01/`.
- Together they are the 20 problems the GPU pilot will run on. The other 482 problems are not rebuilt yet.

**Status words:**
- **FIXED:** done and measured.
- **PARTLY:** some of it is done; the rest is named.
- **DECIDED:** the fix is decided but not applied yet.
- **OPEN:** not done.
- **PARKED:** deliberately postponed by the owner's decision (no new judge families, no human study until the end).

**How the new problems are built.** This explains most of the fixes below. Each problem now comes in two layers.
- **Tier M (the main, confirmatory layer):** short sentences built as matched twins. Two twins differ in exactly one marked piece, for example which object was changed, or the order of "change, undo, measure". Everything else is word-for-word the same. So any difference in a model's answer can only come from that one piece.
- **Tier E (descriptive only):** about 6 natural-sounding sentences per problem. They are reported, but no main claim rests on them.

---

## Part 1. The hostile review's findings

### A. Can the test be passed without doing physics?

**A1. Surface words gave away which sentence matters (BLOCKER).** A word-counting classifier that knew no physics told "matters" from "doesn't matter" sentences with AUROC 0.92–1.00. "Earlier" never appeared in a sentence that mattered.
- **Done:**
  - Every timing and wording feature now appears equally often in sentences whose answer changes and in sentences whose answer stays. There are sentences about earlier changes that still matter (`R_past`, `R_redone`) and changes now that don't (`D0`, `D2`).
  - Twins differ in one marked piece only.
- **Measured:**
  - The balance check tested 1,301 word and wording features. None is more common in either class (0 flagged).
  - A classifier that sees only the single piece that differs is near chance on what the object is and which property changed:
    - which object (T-obj): 0.68 in the pilot, CI 0.59–0.79; 0.56 in batch 1;
    - which property (T-attr): 0.62 and 0.49;
    - the scene object (T-scene): 0.42 and 0.55.
  - On the timing clause alone, a classifier that reads two-word sequences scores 1.00. This is by design: the clause's words are identical, and only their order says whether the change was undone. Reading that order is exactly what the test asks a model to do.
  - Over the whole changed sentence (object, property and timing together) it scores 0.88 in the pilot and 0.79 in batch 1.
- **Status: PARTLY.**
  - The original "earlier means irrelevant" giveaway is gone.
  - The original target (at most 0.60 for every comparison) is **not met** on the whole sentence.
  - The remaining signal comes from combining pieces, each of which is balanced on its own. A reviewer can still say "a shallow classifier gets 0.88". Our answer has to be that each piece is balanced and that reading word order is the task itself. This answer is plausible, but it has to be argued, not shown by a number.
  - The pilot's object score of 0.68 has a CI that excludes 0.5. It is a small real signal that the fresh hostile review is asked to explain.

**A2. The distractor sentences said "but it is unrelated" (BLOCKER).**
- **Done:** distractors are written as natural parts of the scene. The checker bans "unrelated", "separate", "has nothing to do with" and similar words in every added sentence.
- **Measured:** the checker ran over 69,674 added sentences in the pilot and found 0 errors; batch 1 is also clean.
- **Status: FIXED.**

**A3. The question named the quantity that matters ("counting all the cargo as it stands").**
- **Done:**
  - Questions are plain ("What current flows through the second resistor?").
  - The time anchor moved into the story ("The current is measured at the end of today's session. No measurement is made at any earlier time.").
  - A check forbids the question from naming the changed quantity.
- **Status: FIXED.**

**A4. Every added sentence sat in one place, and there was only one wording of the "some information may not be needed" instruction.**
- **Done:**
  - Three positions, balanced: inside the text, after it, and just before the question. The pilot counts are 23,188 / 23,246 / 23,180.
  - Instructions: none, a neutral one of matched length, and three relevance wordings, 242 cells each in the pilot.
- **Status: FIXED.**

**A5. The problem text often handed over the formula, turning problems into plug-in exercises.**
- **Done:**
  - Every stated formula is classified "standard" (to remove) or "model-specific" (to keep), and a `formula_given` flag is stored.
  - The 10 batch-1 problems had no formula in their text.
- **Not done:** 6 of the 10 pilot problems still **state the standard formulas** in the text:
  - Bragg's law (S606);
  - Sackur–Tetrode (S496);
  - Darcy–Weisbach (S505);
  - the Stern–Gerlach force (S551);
  - σT⁴ (S629).
  - They were labelled "standard" but never removed. (S656 and part of S629 are model-specific and stay.)
  - I found this today.
- **Status: OPEN.** It will be fixed in the next rebuild, before scale-up.

**A6. Every problem had a planted "odd" sentence about an unrelated object.**
- **Done:**
  - Other objects are introduced neutrally ("A platform stands by a shed, a lookout tower stands by a gate").
  - In the `R_scene` cells the other object becomes part of the target and *does* matter, so being mentioned never means being irrelevant.
- **Status: FIXED.**

**A7. Some control questions were strange (negative lengths from "this minus system B").**
- **Done:** comparisons are now positive ("By how much does … exceed the value given for …", or "how many times larger").
- **Status: FIXED.**

**A8. Some "relevant" changes moved the answer by about 1%, near the scoring tolerance.**
- **Done:** every change must move each answer by at least 3% (3× the 1% tolerance).
- **Measured:** the smallest change is 3.1% (final answer) and 3.6% (state question); 0 failures.
- **Status: FIXED.**

### B. Validation and provenance

**B1. Claude wrote the items and was also a judge; Gemini was never added (BLOCKER).**
- **Done:**
  - Claude is advisory only; its verdict does not count.
  - GPT-6.1 Sol is the one voting judge.
- **Not done:** a second voting judge from another family.
- **Status: PARKED** by the owner (no new models for now). Until then, a reviewer can say only one independent family validates the data.

**B2. Items were repaired until the judge agreed (BLOCKER).**
- **Done:**
  - The final-exam rule is written and frozen: every piece is judged once by fresh instances, and a failed piece removes every cell built from it. Nothing is repaired after the exam.
  - The exam packets are built: 32 packets and 1,070 items for batch 1.
- **Not done:** the exam itself. It runs once, after all 502 are built.
- **Status: OPEN (by design, it comes last).**

**B3. No human check at all (BLOCKER).**
- **Decided (A11, owner 2026-12-28):**
  - every step the plan gave to independent people is now done by firewalled fresh-context agents plus mechanical checks;
  - one physicist review comes at the end of the whole dataset. It is pre-registered: a stratified sample plus every flagged item, defect rates with 95% intervals, and every analysis reported with and without the rejected items.
- **Limit, stated:** the agents are the same model family as the builders.
- **Status: DECIDED; the physicist review comes at the end.**

**B4. The judges were qualified on a small test (32 items).**
- **Done:**
  - A new test bank of 133 items (74 with planted defects, 10 defect types), its answer key checked independently.
  - GPT passed:
    - found 74 of 74 defects (95% interval 0.95–1.00);
    - accepted 55 of 59 good items (0.84–0.97);
    - at least 6 of 6 for every defect type.
- **Not done:** Claude's run on the same bank. It is advisory, so it is postponed to just before the exam.
- **Status: FIXED for the voting judge.**

**B5. The owner overrode the judge twice (S563, S573).**
- **Done:** the rule is that there are no overrides after the exam. Both go through the exam like every other structure.
- **Status: OPEN until the exam.**

**B6. 64% of the added sentences were rated "slightly artificial".**
- **Done:**
  - The design separates the layers: tier M is allowed to be terse but must not be wrong or ambiguous; tier E must read naturally.
  - The rule is at most 25% "slightly artificial" and 0 "artificial", judged at the exam.
- **Not measured yet:** the exam has not run. Tier M phrases such as "then came reversal, remaking, reversal, then measurement" are terse.
- **Status: OPEN (measured at the exam).** The GPU pilot rule P5 also drops any timing phrase the models clearly misread.

**B7. The judging is hard to reproduce (ChatGPT login, no pinned model).**
- **Done:**
  - Every run records the model name, effort, date and raw outputs, and the event log is audited.
  - The login is kept permanently on scratch.
- **Not done:** a dated API model id. The project has no API access.
- **Status: PARTLY.**

### C. Difficulty and scope

**C1. The problems are mostly calculation, and the difficulty labels were chosen by the writer.**
- **Done:** difficulty is computed from each problem's solution graph (steps, laws) for all 502, giving low, mid and high bands.
- **Not done:**
  - the formula removal (see A5);
  - difficulty measured by reference models, which needs model runs and is planned on FIRST_USE.
- **Added (A10):** a hard stratum of 30 problems written by others, drawn by seed from PHYSICS-Verified (graduate qualifying exams) and UGPhysics. Each has at least 4 relations and no formula given.
- **Status: PARTLY (decided; builds with block 2).**

**C2. Famous problems invite recall from memory.**
- **Planned:** a "no-numbers" recall probe needs model runs and is planned in the first model stage.
- **Status: OPEN.**

### D. Composition and the split into two halves

**D1. The two halves (FIRST_USE / CHECK_LATER) were different populations.**
- **Done:** a new split (amendment A5), drawn once by a balancing method over level, domain, difficulty, C and K. The rule was committed before the draw.
- **Measured:**
  - 254 / 248 structures;
  - domains close in every domain (e.g. circuits 21 / 20, fluids 21 / 19).
- **Left over:** high-school level is 31 / 0. All 31 high-school structures were already used in earlier runs, so they must stay in FIRST_USE.
- **The answer to that:** comparisons between the halves are pre-registered as within-level or level-adjusted, never on raw totals.
- **Status: FIXED, with that one stated limit.**

**D2. Spelling variants of domain labels split the strata.**
- **Done:** the labels were normalised before the draw.
- **Status: FIXED.**

**D3. Few problems have cancelling (C) or conditional (K) quantities, and some domains are thin.**
- **Done:** batch 1 added C to 8 of 10 and K to 7 of 10 problems.
- **Not done:**
  - the same for the other 482;
  - the thin domains: astrophysics 10, particle physics 13 and modern physics 15 structures need topping up to at least 20, about 30 new structures.
- **Decided (A9, A10):**
  - block 2 tops each thin domain up to 20, and adds 30 high-school structures for the CHECK_LATER half;
  - every new base problem is drawn by seed from OpenStax, UGPhysics or PHYSICS-Verified. The order is committed before reading, rejections are logged, and our solver must reproduce the source's published answer.
- **Status: PARTLY (decided; builds after the 20 are clean).**

**D4. One set of numbers per problem.**
- **Done:** a second number set (instance 1) is built for every problem, as a replicate.
- **Status: FIXED for the 20; to be built for every structure.**

**D5. Shared sentence frames across hundreds of problems could leak between the halves.**
- **Done:**
  - Every wording pool is split in two, and FIRST_USE problems use only the FIRST_USE half. The pilot has 8 time leads, 10 timing-phrase sets, and 9 object and change phrasings per problem, in each half.
  - Related problems are grouped into clusters, and a cluster never straddles the halves.
- **Not done:** the full overlap audit after scale-up.
- **Status: PARTLY.**

**D6. The wording rules changed between batches.**
- **Done:** one checker is applied to everything.
- **Status: FIXED.**

### E. Release and engineering

**E1. 22 control cells were word-for-word copies of another cell.**
- **Done:** the checker forbids duplicate prompts within a problem; where no real unit change exists, the cell is dropped with a reason.
- **Measured:** 0 duplicates.
- **Status: FIXED.**

**E2. No scoring rules stored with the data.**
- **Done:** every cell's full record carries its answer format, tolerance and unit rules, and the answer-line formats are in the dataset's metadata file.
- **Status: FIXED.**

**E3. The metadata contradicted the paper (every cell said EXPLORATION, and the counts were wrong).**
- **Done:** the role of each structure is in the role file.
- **Not done:** the release metadata and the release checker come at the end.
- **Status: OPEN (release step).**

**E4. The split could not be shown to be sealed (BLOCKER).**
- **Done:** a lock in the code refuses CHECK_LATER structures (`seal.py`, with tests). The role file and the sealed list are committed.
- **Not done:** publishing the hash of the sealed list somewhere public.
- **Status: FIXED, except the publication.**

### F. Objections at the level of the study

- **F-a. "Is this robustness or instruction following?"**
  - The no-instruction, neutral and relevance-instruction conditions are all built (see A4).
  - **FIXED.**
- **F-b. "Does this matter for real problems?"**
  - Replaced by A10 and plan B5: the external set EPC.
    - EPC-D is a feasibility sample of 30 per source.
    - EPC-C is at least 150 certified problems in their source wording, built by a firewalled agent after the analysis code is frozen.
    - EPC-N is new problems written blind.
  - Pools: 6,758 eligible problems, in a committed order.
  - **DECIDED; built after the 20 are clean.**
- **F-c. "One writer's style."**
  - A paraphrase layer by a writer that is not Claude is needed. GPT is our judge, so it should not also be the writer.
  - **Partly answered (A10):** block-2 base problems and EPC come from text other people wrote. EPC keeps the source's own wording.
  - **OPEN for the 502; a non-Claude paraphrase writer stays parked.**
- **F-d. "The release contaminates the sealed half."**
  - The plan is to release FIRST_USE with the paper and CHECK_LATER after confirmation; the lock exists.
  - **PARTLY** (hash publication and the release plan text are still to do).

---

## Part 2. Problems found later, while building the pilot and batch 1

| # | Problem | What was done | Status |
|---|---|---|---|
| 1 | Odd wording in the timing phrases ("annulment", "rollback", "reissued"; "the reading came first") | Removed; one plain vocabulary | FIXED |
| 2 | Template slips ("the thickness of liner", "the sphere atop the ledge", …) | Corrected | FIXED |
| 3 | The no-number (N) cells had no answers to the "unchanged object" questions | Filled: 7,788 / 7,788 / 7,392 cells | FIXED |
| 4 | Physics of S475 (liner bore), S425, S629, S620 | Fixed and recomputed by hand | FIXED |
| 5 | "Redo" words could predict the answer | P(answer changes) is 0.110 with a redo word and 0.114 without | FIXED |
| 6 | The exam showed only 3 distinct full prompts per problem | Now 12 distinct cells per problem, covering all 4 timing states | FIXED |
| 7 | An earlier-session story plus "…then measurement" can be read as a measurement in that earlier session (found by the GPT judge); 32,908 of 69,934 pilot cells | Every timing phrase will say "today's measurement" | DECIDED, applied in the next rebuild |
| 8 | No-number twins of conditional sentences ("the fuse blows above an unrecorded rating") have no determinable answer; 168 cells | Not built any more; the comparison for K uses the plain problem (amendment A7) | DECIDED, applied in the next rebuild |
| 9 | Standard formulas still stated in 6 pilot problems | See A5 | OPEN, fixed in the next rebuild |
| 10 | Tier E: the word "before" appears only in undo sentences, so it alone separates R_past from D1_undone (1.0 on 21 pairs) | Tier E is descriptive only, and claims must hold in the low-predictability subset | OPEN (accepted limit, stated in the paper) |
| 11 | Terse tier-M timing phrases | Kept; GPU-pilot rule P5 drops any phrase set models misread, decided before any model output | Handled by a rule, not by rewriting |
| 12 | Three bank-v6 test items had faulty twins (not dataset cells) | Recorded; the labels are not changed after the run, as the protocol requires | Bank only; no data impact |
| 13 | Only 1 hard (high-band) problem is available for the GPU pilot | Stated as a limit in A6: the pilot cannot speak for hard problems | Limit |
| 14 | The problem id is written "S006" in one field and "S06" elsewhere (the frozen schema demands 3 digits) | Documented one-to-one mapping | FIXED (documented) |

---

## What happens next

1. **Rebuild the 20:** apply items 7, 8 and 9, rebuild pilot 5d and batch 1 twice each, and rerun every check and test.
2. **Fresh hostile review of the 20:** a new reviewer, one question: what would force a text rewrite after scale-up? It must also address A1 (0.88 whole-sentence score and the pilot's 0.68 object score).
3. **GPU pilot on the 20,** under the rules fixed in A6. It can drop phrase sets or cells, never rewrite text.
4. Only if steps 1–3 are clean: build the other 482. That includes C/K for all, formula removal for all, and about 30 new structures for the thin domains.
5. Then the final exam (B2, B5, B6), the overlap audit, and the release metadata and hash (E3, E4, F-d).

**Still open at the end:**
- **Parked by the owner:** B1 (second judge family) and F-c (paraphrase writer, for the 502).
- **At the very end:** the physicist review (B3, A11).
- **Decided and planned:** F-b (EPC, A10), block 2 with external base problems and the hard stratum (A9, A10).
