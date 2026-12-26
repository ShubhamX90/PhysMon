# M500 v1 dataset: hostile pre-submission review and fix plan

Written 2026-12-25 by a Claude Opus 5.5 session (the user's main session) at the user's request: "we will need to fix
basically everything ... fix them NOT just by improving the phrasing or wording in the paper, but by actually fixing
the problems in the dataset".

**Status: review only, nothing fixed yet.** No dataset, role or model file was changed while writing this document.
All checks are read-only.

**Object reviewed:** `data/v2/dataset/m500_v1/` (502 ready structures, 16,880 cells, instance 0 only), the role file
`docs/registry/v2/g1/m500_roles_v1.json` (251 FIRST_USE / 251 CHECK_LATER), the panel records under
`docs/validation/v2/llm_panel/admission_*`, and the plan of record `docs/proposals/PhysMon_Research_v2.tex` with
amendments A3 and A4. The state reviewed is branch `atharv/m500-b25` at commit 881709dc plus the teammate's staged
(uncommitted) dataset and role files.

**Standard applied.** The user's aim is that no negative review can land. So each finding is written the way a hostile
reviewer would write it. Each one is answered by a change to the dataset or its validation, not by wording in the
paper. The four ICLR 2027 reviews of the withdrawn paper (`docs/reviews/iclr2027_submission50608/`) are the baseline.
Reviewer Y9cR re-scored our released files to the digit, so we assume the next reviewer will run scripts on the
release, including the checks below.

**Evidence labels:**
- [V] means recomputed for this review. Scripts are in `scripts/reviews/m500_v1_hostile_review/` and outputs in
  `results/reviews/m500_v1_hostile_review/`.
- [R] means read from committed records (journal, panel reports, plan).
- [I] means my judgement.

---

## 1. Verdict in one paragraph

The bookkeeping is sound:
- the 502 count, the judge audits and the re-scores reproduce;
- prompts are byte-identical to what the judges saw;
- the role draw reproduces exactly;
- near-duplicates across the two halves are rare.

But three problems would sink the paper as it stands, and none of them can be fixed with wording.

1. **The core test can be passed without physics.** A word-counting classifier that has never seen the structure
   tells the relevant (R) inserted sentence from the irrelevant (D) one with AUROC **0.966**. Against the "earlier-day"
   D sentences it scores **1.00**. A model can look robust or sensitive by reacting to the words "earlier", "had" and
   "only", or to a purpose clause, rather than to the physics. This is the same kind of fault Y9cR found in the old
   label (it measured the set-up, not the phenomenon), and it is worse because it is built into the data.
2. **The validation is not independent.**
   - Claude models wrote every new structure, and Claude is one of the two judges. The plan's own rule says judges come
     from families other than the authoring model.
   - Claude passed 96% of structures and GPT 76%. Of GPT's 230 failures, Claude passed 196.
   - 274 of the 491 panel-judged ready structures were judged more than once (repaired after a REJECT or a sentence to
     rewrite), and 120 took three or more rounds. That is "revise until the judge agrees", so the judges cannot also
     be the evidence of validity.
   - No human has checked any structure.
3. **Several controls do not test what their names say.**
   - 99% of the "irrelevant number" controls announce themselves ("..., but it is unrelated to this barge").
   - The question sentence often names the quantity that matters.
   - Every cue sits in one position, after the problem text.
   - There is one wording of the relevance instruction.
   - At least 100 problems state the formula outright.

The rest of the findings are serious but fixable within the existing structures. Section 4 is the fix plan. It
reuses the 502 solver-certified structures, their graphs and their gold answers. Most of the work is regenerating the
inserted sentences, the controls and the judging under a stricter, independent protocol.

---

## 2. What holds up (keep, and say so with evidence)

| # | Claim | Evidence |
|---|---|---|
| H1 | 502 ready = 500 by the panel's latest verdict (489 new + 11 M0) + S563, S573 (owner decision on recomputed arithmetic, wave 17) | [V] my own count from 36 panel score files matches `m500_ready_ids.txt` exactly |
| H2 | Waves 24–26 complete and clean | [V] two judges × two passes on every item; transcript audits 8/8 clean; Codex event audits 54/54 clean; re-scoring from raw files gives identical verdicts |
| H3 | Same GPT judge configuration in every wave (gpt-6.1-sol, effort high, prompt v3) | [V] run scripts w12–w26 identical except paths |
| H4 | Dataset prompts identical to judged builds | [V] all 502 prompt-hash sets equal those of the 32 judged builds |
| H5 | Role draw reproducible, rule fixed in advance | [V] re-draw with seed 20261207 gives identical roles; `s208` unchanged since 2026-12-09; A4 committed 04:55, roles written 20:28 on 2026-12-24 |
| H6 | No shared symbolic programs; few textual near-duplicates | [V] 0 shared program hashes; only 5 pairs of number-masked base prompts above 0.25 Jaccard on 5-word shingles (max 0.30), 2 of them across halves (S442/S449, S334/S335) |
| H7 | Every structure has a solver certificate, dimension check and mutation tests | [R] `certificates.json`, 505 MACHINE_ADMITTED |
| H8 | Coverage is broad | [V] 18 domains, largest 10%; 111 answer units; 4 levels |
| H9 | R changes are well separated from zero | [V] smallest relative change of the gold under R is 1.07%; median 37% |

---

## 3. Findings

Severity:
- **BLOCKER**: a reviewer can reject on it.
- **MAJOR**: a reviewer will lower the score.
- **MINOR**: a reviewer will note it.

Each finding gives what a reviewer would write, the evidence, and the dataset-level fix (details in section 4).

### A. The core test: can it be passed without physics?

**A1. BLOCKER. Surface words reveal which inserted sentence matters.** [V]
> "The R and D sentences differ in wording, not only in physical role. A bag-of-words model with no physics separates
> them. Whatever the models do on this benchmark may be lexical pattern matching."

Logistic regression on TF-IDF features of the inserted sentence alone, with 5-fold cross-validation grouped by structure
(the test folds are unseen structures):

| Comparison | Word features | Character features |
|---|---|---|
| R vs all D | 0.966 | 0.955 |
| R vs D1 (same object, earlier event) | **1.000** | **1.000** |
| R vs D0 (other object, same time) | 0.941 | 0.922 |
| Whole prompt: answer changes vs stays (all cells) | 0.915 | — |

The words that give it away (log-odds R:D, counts in 3,012 R and 3,012 D sentences):
- "earlier" 0 vs 1,479;
- "day" 0 vs 804;
- "had" 9 vs 1,098;
- "only" 9 vs 534;
- "for one run" mostly in D;
- "during the session" in 1,590 R vs 795 D.

The fixed frame "On an earlier day, for one run, …" appears in 265 structures. D0 sentences carry a purpose clause ("to
balance the heavy casting", "to bring the run sheet nearer the stool") that R sentences do not.

Why it matters beyond this classifier:
- The paper's central contrast, "does the model use a number because of its physical role or because of its surface?",
  is confounded with surface by construction.
- A model that learned "ignore sentences about earlier days" scores perfectly on D1 without any physics.
- A probe on hidden states could read tense rather than role.

Fix: F1 (redesign R/D so time, tense, purpose clauses and object are crossed with relevance). Acceptance: the same
classifier scores at most 0.60, with a confidence interval including 0.5, for every R-vs-D comparison.

**A2. BLOCKER. The "irrelevant number" controls announce that they are irrelevant.** [V]
> "The non-governing distractors literally say 'but it is unrelated to this X'. You told the model to ignore them; low
> sensitivity there shows instruction following, not robustness."

3,329 of 3,352 non-governing distractor cells (99.3%) contain "unrelated", "separate" or similar. Example (S512): "A
separate barge B in another harbour has a deck 0.8829 m above the water, but it is unrelated to this barge." These are
the cells that test the old paper's "near-match distractor" story (Y9cR suggestion 1, issue 11 in our analysis).

Fix: F2 (distractors embedded without flag words, in natural roles).

**A3. MAJOR. The question sentence names the quantity that matters.** [V]
> "The question says 'counting all the cargo aboard as it stands when the barge is read'. It tells the model which
> quantity to track, which is exactly what R vs D is supposed to test."

129 of 502 base questions contain "counting … as it stands". Others have "as it stands while … lasts" (73) or "has not
started" (47). The phrases were added to fix time anchoring (the S561/S563/S567 lesson). But they point at the target
quantity and they are unnatural (see B7).

Fix: F3 (anchor time in the base problem's narrative instead, with neutral questions, plus a gate that forbids naming
the cued quantity in the question).

**A4. MAJOR. One cue position, one instruction wording.** [V]
> "All 16,880 cues are placed after the context; position effects are well known. The 'relevance instruction'
> condition uses one sentence for all 2,510 cells, so any effect may belong to that sentence."

`position` = after_context in 100% of cells. `instruction_text` takes one value: "Some of the information given may not
be needed. Identify which quantities matter before you solve." The plan's earlier datasets had several positions.

Fix: F4 (at least two positions, one of them before the question and one inside the problem text; three instruction
wordings, assigned in a balanced way).

**A5. MAJOR. The problem text often hands over the formula.** [V]
> "Many items state the governing formula in words ('the period ... is two π times the square root of I over (M + m)
> g d'). These are substitution exercises, which Bsyk already criticised."

At least 100 of 502 base prompts state a formula; the regex is conservative, so the true count is higher. The R and D
cells inherit this.

Fix: F5 (remove formulas that a competent solver is expected to know, keep them only where a non-standard model must be
specified, and record a `formula_given` flag so results can be split by it).

**A6. MAJOR. Every base problem has a planted "odd" sentence.** [V]
> "Each problem contains a contrived sentence about an unrelated object with a problem of its own ('its handle is too
> short for the tall technician who will pull it'). Models may learn that the odd sentence is the one to ignore."

The co-present scene object, set up for the D0 sentence, is described with a problem-and-purpose clause in many bases
("too X for" in at least 92 bases). The sentence is unusual in physics problems and it is always irrelevant, so it is a
learnable tell.

Fix: F1/F3 (scene objects introduced in a neutral way; in some structures the scene object becomes relevant through an
R event, so mentioning it does not predict irrelevance).

**A7. MINOR. Some control tasks are strange.** [V]
The role-reversal control asks for "this value minus the corresponding value for system B". This gives negative periods
and lengths (S645: −0.41 s; S512: −0.27 m). A reviewer will call the task artificial.

Fix: F2 (role reversal as a natural comparison: "which is larger, and by how much", or a ratio, with a positive gold).

**A8. MINOR. Answer resolution.** [V]
28 R cells change the gold by less than 3% (minimum 1.07%). With a 1% relative tolerance and three-significant-figure
answers, some R effects sit near the scoring resolution.

Fix: F6 (require each R change to be at least 3× the scoring tolerance, and regenerate the values that fail).

### B. Validation and provenance

**B1. BLOCKER. The author family judges its own work.** [V]/[R]
> "The items were written by Claude agents and admitted by a panel in which Claude is one of two judges. Self-
> preference of LLM judges is documented. The authors' own plan required judges from other families."

- The plan's LLM-panel section, as recorded on 2026-11-11, asks for judges from families other than the authoring model
  (Claude) and other than the models under test. Gemini, the third planned judge, was never added.
- Per-judge verdicts over 944 structure judgements (all M250/M500 panels):

| | GPT PASS | GPT FAIL |
|---|---|---|
| **Claude PASS** | 709 | 196 |
| **Claude FAIL** | 5 | 34 |

- Claude failed 4.1%, GPT 24.4%. In effect GPT was the only filter. The Claude judge is from the author family and is
  far more lenient.

Fix: F7 (re-judge all structures with two voting judges from non-Claude families, one of them new to the project;
Claude advisory only; report agreement).

**B2. BLOCKER. "Revise until the judge agrees."** [V]
> "A judge that items were iteratively repaired against is not an independent validation of those items. Goodhart."

- Of 491 panel-judged ready structures, 217 were admitted in their first round.
- 274 were judged more than once (repaired after a REJECT or after a sentence was rated artificial).
- 170 were rejected at least once, and 120 took three or more rounds.
- The repairs were written with the judges' reasons in hand, and then the same judges (same prompt, same models) judged
  again.

Fix: F8 (a final, held-out exam: fresh judges and a human sample that were never used during writing or repair judge
every structure once; no repairs after the exam; failures are dropped and the drop rate is reported).

**B3. BLOCKER. No human check of any kind.** [R]
> "Validation is entirely by LLMs (BzwY: 'symbolic verification alone does not validate the natural-language
> problems'; Y9cR Q5 on agent-built and agent-validated items)."

The physicist confirmation and the S281 human adjudication are open. The user chose in November to defer humans. For
the stated goal ("no negative reviews") this is the single most visible gap.

Fix: F9 (a pre-registered human accuracy study on a stratified random sample before submission; see the decision in
section 5).

**B4. MAJOR. The judges were qualified on a small test.** [R]
Protocol v3 qualified each judge on 32 items (≥ 19 of 22 defects detected). With 22 defective items, a judge with a true
detection rate of 75% passes about a third of the time. A reviewer will ask for intervals.

Fix: F7 (requalify on a larger fresh bank, at least 80 items with at least 50 defects, including defect types specific
to the new R/D design, such as tense-only relevance and hidden unit conversion; report sensitivity and specificity with
intervals).

**B5. MAJOR. Authors overrode the judge twice.** [R]
S563 and S573 were rejected by GPT and admitted by the owner after recomputing the arithmetic. The recomputation is
recorded and correct, but "authors overrule their own validation" is attackable.

Fix: F8 (both go through the final exam like everything else; no owner overrides after the exam).

**B6. MAJOR. Most inserted sentences are rated "slightly artificial".** [V]
- In the latest ratings of the ready structures, 2,175 of 3,416 sentences (64%) are "slightly artificial", and 87
  structures have every sentence rated slightly artificial.
- Over all rounds, 490 sentences were rated "artificial" and rewritten.
- Batch-to-batch swings are large: wave 23 had 16 slightly artificial of 76, wave 26 had 32 of 36. That points to rater
  variability or to quality drift.

> "The benchmark consists of unnatural text; sensitivity to unnatural text says little about real use."

Fix: F1/F3 (the redesign targets naturalness as an acceptance criterion: at most 25% slightly artificial, 0 artificial,
by judges that did not take part in writing, plus the human sample).

**B7. MINOR. The judging is hard to reproduce.** [R]
- GPT runs through a ChatGPT login via the Codex CLI. The model snapshot cannot be pinned, the login was revoked once
  without warning, and the node environment lost its links on 2026-12-18 (J15.1-131).
- Claude judges are agent instances with no fixed seed.

Fix: F10 (pin the CLI version, record model identifiers and dates per verdict, archive the raw outputs (done), and run
the final exam through an API with a dated model id where possible).

### C. Difficulty and scope

**C1. MAJOR. Mostly calculation; difficulty labels are self-assigned.** [V]/[R]
> "Median three computed relations, formulas often given, no formula selection or backtracking (Bsyk). 'Level' was
> chosen by the writing agent."

- Steps: 1 step in 20 structures, 2 in 95, 3 in 209, 4 in 136, 5 or more in 42.
- The plan's "hard enough" rule (upper-university or ≥ 3 relations) is generous: 77% pass.
- Level labels come from the writer.

Fix: F5 (remove handed-over formulas) and F11 (empirical difficulty: measure baseline accuracy of strong reference models
that are not under test on the base problems of all 502, as a pre-registered step, and stratify the analysis by it).

**C2. MAJOR. Famous problems invite memorisation.** [V]
The C cells carry a textbook-familiarity tag: 114 famous, 666 standard, 204 uncommon. A reviewer will ask whether
models recall answers to famous set-ups.

Fix: F11 (a contamination check: a "no-numbers" probe, i.e. whether a model gives the right answer form without the
numbers, plus famous/standard/uncommon reported as a stratum; no famous item without changed numbers).

### D. Composition and split

**D1. MAJOR. The two halves are different populations.** [V]

| | FIRST_USE | CHECK_LATER |
|---|---|---|
| High school | 31 | 0 |
| Upper university | 90 | 116 |
| Mean steps | 3.10 | 3.29 |
| Origin | 183 new, 57 upgraded, 11 M0 | 251 new |

Mechanics is 33/17, thermodynamics 27/18, C structures 96/68. The A3 rule fixes all previously used structures as
FIRST_USE (correctly, because models have seen them), and the remainder was drawn with one probability.
> "Confirmation is run on a harder, all-new population, so exploration findings may not transfer for reasons of
> population, not chance."

Fix: F12 (re-draw before any model output, with the new structures allocated by stratum so that the two halves
match on level, domain, step count and C/K after the fixed ones are counted).

**D2. MAJOR. Stratum labels are inconsistent.** [V]/[R]
The role draw used raw domain labels, so spellings form separate strata ("quantum" vs "quantum mechanics",
"solid_state", "atomic", "nuclear", "statistical_physics"). The dataset's own composition file already normalises them.

Fix: F12 (normalise before the re-draw).

**D3. MAJOR. Thin C and K coverage, and thin domains.** [V]
- C appears in 164 structures (33%), K in 82 (16%). The plan's targets are recorded as missed.
- Astrophysics has 10 structures, particle physics 13, modern physics 15.
> "Conclusions about calibration and known values rest on 82–164 structures; per-domain results are noise."

Fix: F13 (add C and K cells to existing structures where physically possible, aiming at about 250 with C and 150 with
K; run a power simulation and pre-register which claims each stratum can carry; top up thin domains to at least 20
structures).

**D4. MAJOR. One number set per structure.** [V]
Only instance 0 is built, so any effect is tied up with one set of numbers (digit overlap, magnitudes). The plan
promised "several numeric values".

Fix: F14 (build instance 1 for all structures as a within-structure replicate and noise floor; it never counts as
extra independent data).

**D5. MAJOR. The structures' independence is asserted, not shown, at the level of language.** [V]
- Each structure is its own cluster, so "0 mixed clusters" is true by construction.
- Text near-duplicates are rare (H6).
- But the inserted sentences share fixed frames across hundreds of structures ("on an earlier day for one run" in 265,
  "to add a modest amount" in 131, "an earlier run only" in 83). A probe trained on FIRST_USE can learn the frame and
  carry it to CHECK_LATER.
- This is BWJ6's and Y9cR's cluster-leakage objection, moved from templates to sentence frames.

Fix: F1 (many frames, each confined to one half; report results also with frame-held-out folds) and F15 (a recorded
overlap audit: program hash, governing law, graph shape, masked-text similarity and frame identity across halves).

**D6. MINOR. Rules changed between batches.** [V]
"to add" was banned in later batches but survives in 744 R, 747 D and 249 N sentences. "a modest amount" vs "a known
value" conventions differ by batch.

Fix: F1 (one rule set, applied by a linter to all 502).

### E. Release and engineering

**E1. MAJOR. 22 control cells duplicate another cell word for word.** [V]
In S358, S359, S364, S381 and 18 others, "convertible unit, same magnitude" equals "same unit, exact".

Fix: F2 (regenerate them with a real unit change, or drop the cell where no convertible unit exists, and record why).

**E2. MAJOR. No scoring contract in the data.** [V]
`tolerance_status` is empty in 13,528 of 16,880 cells. Y9cR's first and worst point was that we scored a string the
model does not produce.

Fix: F6 (ship per-cell scoring: the instructed answer format, a parser spec, an absolute and relative tolerance, unit
handling, and the minimum R separation; test it on recorded outputs).

**E3. MAJOR. Metadata contradicts the paper.** [V]
- Every cell says `data_role: EXPLORATION`, including the sealed half.
- The README calls the set the "M250 EXPLORATION integration set".
- The journal says "526 MACHINE_ADMITTED"; the truth is 505 admitted and 21 not built.
- The manifest reports a missing module `roles_m250p4_b28`.

Fix: F10 (regenerate the metadata from the role file; a release linter that cross-checks the README, manifest, journal
and roles).

**E4. BLOCKER until done. The split is not yet provably sealed.** [V]
- The role file and the dataset are staged but not committed.
- No code stops a run from reading CHECK_LATER (A3 rule 6, recorded as not done in J15.1-137).
- The A3 cross-role overlap check has not been run.

Fix: F10/F15 (commit and timestamp; a guard in run registration and `collect` that refuses CHECK_LATER ids, with tests;
publish a hash of the sealed list).

### F. Study-level objections the dataset must be able to answer

These are not dataset defects as such, but reviewers will raise them and the dataset must make the answer possible.

- **F-a. "Is this robustness or instruction following?"** It needs the no-instruction, neutral-instruction and
  relevance-instruction conditions crossed with R/D. Two of the three are missing (A4).
- **F-b. "Does this matter for real problems?"** (Bsyk.) It needs a small set of naturally written problems with
  naturally occurring irrelevant information, for example adapted from published problem sets with permission, on which
  the same contrast can be measured. This is the external-validity check.
- **F-c. "English only, one style."** It needs at least a paraphrase layer by a different author (a human, or a
  non-Claude model), so that the effect is not tied to one writer's style.
- **F-d. "Release contaminates the sealed half."** It needs a release plan: release FIRST_USE with the paper and
  CHECK_LATER after confirmation, with hashes published now.

---

## 4. Fix plan

Principle: keep what is certified (graphs, golds, solver certificates), regenerate what is confounded (inserted
sentences, controls, questions), and validate with judges and humans who were never used during writing.

No model may run on the dataset until F1–F15 are done and the final exam (F8) has been passed. The current m500_v1 is
frozen as a record (`m500_v1`), and the fixed dataset becomes `m500_v2`.

**F1. Redesign of the R/D sentences (fixes A1, A6, D5, D6).**
- Build each structure's cue set as a crossed design, so that no surface feature predicts relevance:

  | | Same object | Other object in the scene |
  |---|---|---|
  | During the session | R (changes) | D0 (stays) |
  | Earlier, and the change persists | **R-past (changes, new)** | D0-past (stays) |
  | Earlier, and the change was undone before the session | D1-undone (stays) | — |

  "Earlier", "had" and "for one run" then occur in both changing and non-changing sentences.
- Purpose clauses occur in R and D alike, or in neither.
- Scene objects are introduced neutrally. In a subset of structures (about 20%) the scene object becomes physically
  relevant through an R event (for example, it is placed on the barge), so mentioning it never implies irrelevance.
- Frames come from a library of at least 30 frames per kind. Each frame is used in only one half (frame-held-out by
  construction).
- One linter enforces every wording rule on all 502 structures.

Acceptance gates, mechanical and run before any judge:
1. The surface classifier of A1 scores at most 0.60 AUROC (grouped by structure) for each R-vs-D comparison, and at most
   0.60 for "changes vs stays" from the whole prompt.
2. No frame is shared across halves.
3. All existing gates (consequence-free, frame-matched, word counts) still pass.

**F2. Controls rebuilt (fixes A2, A7, E1).**
- Non-governing distractors carry no flag words. They are placed as natural parts of the scene (a second barge moored
  alongside, a reading from another instrument) with the same sentence shape as an R sentence.
- Role reversal becomes a positive comparison.
- Convertible-unit cells use a real unit change, or are dropped with a recorded reason.
- A linter rejects "unrelated", "separate", "has nothing to do with", "does not affect" and similar in all cue text.

**F3. Questions and time anchoring (fixes A3, A6).**
- The time anchor moves into the base narrative ("The run starts at ten; …"). The question asks for the quantity
  plainly ("What is the period of small swings?").
- A gate forbids the question from naming the cued input quantity.

**F4. Positions and instructions (fixes A4, F-a).**
- Cues appear in three positions: inside the problem text, after it, and just before the question. Positions are
  balanced within each structure.
- The instruction condition has three wordings plus a neutral control instruction of the same length.

**F5. Formulas (fixes A5, C1).**
- A reviewer pass (non-Claude judge plus the human sample) classifies each stated formula as "standard: remove" or
  "model-specific: keep".
- A `formula_given` flag is recorded and used as an analysis stratum.
- The gold is unchanged, because it comes from the graph.

**F6. Scoring contract and resolution (fixes A8, E2).**
- Each cell carries its answer format, tolerance and unit rules.
- R values are regenerated where the change is less than 3× the tolerance.
- The contract is tested on recorded outputs from M0 runs, which are FIRST_USE.

**F7. Independent judges (fixes B1, B4).**
- Two voting judges from families other than Claude and other than the models under test: GPT (existing) plus one new
  family, Gemini as planned, or another strong model if Gemini access is not possible.
- Claude stays as an advisory third reader whose verdict does not count.
- Requalify on a new, larger bank (at least 80 items, at least 50 defects, including the new defect types), with
  intervals.
- Report pairwise agreement (Cohen's kappa) on every wave.

**F8. Final exam, no repairs after it (fixes B2, B5).**
- After F1–F7, every structure is judged once by the independent judges with fresh instances and the frozen prompt.
- Structures that fail are dropped, not repaired.
- The count after the exam is the dataset size, whatever it is. If the user wants 500, enough spare structures must be
  written and fixed *before* the exam, never after it.

**F9. Human accuracy study (fixes B3).**
- A stratified random sample (about 60 structures, about 12%) is checked by at least two physicists blind to the panel
  verdicts, using the same rubric.
- The sample is drawn by seed before the exam, and its outcome is reported whatever it is: agreement with the panel,
  defect rate with an interval.

**F10. Release integrity (fixes B7, E3, E4).**
- Commit and timestamp the dataset and roles.
- Regenerate metadata from the role file; per-cell `data_role` = FIRST_USE / CHECK_LATER.
- A release linter cross-checks the README, manifest, journal and roles.
- Pin the CLI version and record the model id per verdict.
- Publish the hash of the sealed list.

**F11. Difficulty and contamination (fixes C1, C2).**
- Empirical difficulty: base-problem accuracy of two reference models that are not under test (not Qwen/Llama/DeepSeek,
  not Claude), pre-registered as a measurement on base problems only (no cue cells).
- A no-numbers recall probe for contamination.
- Both are used as strata.

**F12. Re-draw of the split (fixes D1, D2).**
- After F8 fixes the final list, and still before any model output:
  - normalise the labels;
  - keep the A3 fixed-FIRST_USE rule;
  - allocate the new structures by stratum (level × domain group × C/K × step band) so that the halves match after the
    fixed ones are counted.
- A dated amendment A5 records why the re-draw is allowed: a defect found before any result, with the rule written down
  before the draw.

**F13. C/K and thin domains (fixes D3).**
- Add C and K cells where the physics allows, aiming at about 250 with C and 150 with K.
- Top up astrophysics, particle and modern physics to at least 20 structures each (about 30 new structures, written by
  the redesigned rules from the start).
- Run a power simulation that fixes which claims each stratum may carry.

**F14. Second instance (fixes D4).** Build instance 1 for all structures; same gates; included in the human sample and
the final exam.

**F15. Overlap audit (fixes D5, E4).** Record program hash, law, graph isomorphism, masked-text similarity and frame
identity across halves, and resolve every cross-half hit before the re-draw by moving both structures into one half.

### Order of work

1. F10 part 1: commit the current state as the frozen record `m500_v1` (needs the teammate's agreement, since their
   files are staged in the shared working tree).
2. F1, F2, F3, F4, F6: the generator and linter changes, with the classifier gate.
3. F5, F13, F14.
4. F7: requalification of the new judge set.
5. F8 plus F9: the final exam and the human sample, in parallel.
6. F15, then F12 (re-draw), then F10 part 2 (release metadata, guard, published hash).
7. Only then any model run.

Effort [I]:
- F1–F4 are the bulk: generator changes plus regenerating about 17,000 cells. This is mostly mechanical once the frame
  library exists.
- F7–F9 are mostly waiting time (judges, humans).
- About 30 new structures for F13.

---

## 5. Decisions for the user

| # | Decision | Recommendation |
|---|---|---|
| U1 | Human physicist sample before submission (F9) | **Yes.** Without it, B3 stays a blocker no matter what else is fixed. |
| U2 | Second voting judge family (F7) | Gemini as planned. If no access, another strong non-Claude family that is not under test. |
| U3 | Re-draw the split after the fixes (F12) | **Yes**, under amendment A5, before any model output. |
| U4 | Dataset size after the exam | Write spares first and accept the exam's count. Never repair after the exam. |
| U5 | Instance 1 for all (F14) | **Yes**, as a replicate only. |
| U6 | External-validity set of naturally written problems (F-b) | Yes, small (about 50), FIRST_USE-only analysis. |
| U7 | Paraphrase layer by a non-Claude writer (F-c) | Yes, for a subset, to show the effect is not one writer's style. |

## 6. Reproducing the checks

```bash
cd /home/pabitra/PhysMons
env PYTHONNOUSERSITE=1 $HOME/.conda/envs/physmon/bin/python scripts/reviews/m500_v1_hostile_review/critique_checks.py results/reviews/m500_v1_hostile_review/critique_checks.json
python3 scripts/reviews/m500_v1_hostile_review/judge_checks.py
env PYTHONNOUSERSITE=1 $HOME/.conda/envs/physmon/bin/python scripts/reviews/m500_v1_hostile_review/rd_split.py
```

Outputs: `results/reviews/m500_v1_hostile_review/{critique_checks.json, judge_checks.json, rd_split_output.txt}`.
The per-judge table and the repair-round counts in B1/B2 were computed from the panel score reports with short inline
scripts recorded in this session's transcript. They should be folded into `judge_checks.py` before this document is
cited.
