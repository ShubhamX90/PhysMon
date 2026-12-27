# LLM judge requalification protocol v4 (frozen 2026-12-27, before any judge has seen bank v6 or prompt v4)

Frozen from `qualification_protocol_v4_draft.md`. It adds the scoring rules settled on the tooling review (J15.1-159), the bank as built and key-reviewed, and the Claude settings. The prompt is `judge_prompt_v4.md`. The tooling is `scripts/v3/s321`–`s324`.

Why a new protocol (freeze candidate §4 step 4; adversarial finding 12):
- The m500_v2 final exam judges new kinds of text: tier-M twins, D2 attribute twins, Q_state readouts, tier-E natural
  sentences, and the new controls.
- It uses prompt v4, which covers those kinds.
- Protocol v3 qualified on 32 items with 22 defects. That is too few to bound the detection rate, and it contained none
  of the new defect types.
- Under the owner's constraint (Claude and GPT only), the new judge family is parked; this requalification is not.

## Judges and settings

- **GPT-6.1 Sol** via Codex, at exactly the reasoning effort the exam will use. The exam effort is fixed in this
  protocol before qualification, and a different effort later means requalifying.
  - **Exam effort: medium** (2026-12-27), following the teammate's 2026-12-23 request to use GPT conservatively.
  - Prompt v3 was qualified at high, but v4 has to be requalified anyway, so choosing medium now adds no extra run.
  - Fallback, fixed now: if GPT fails any of Q1–Q5 at medium, it is requalified once at high on items it has not
    seen. A pass there makes high the exam effort; the medium result is still reported.
- **Claude Opus 5.5** (`claude-opus-5-5`) fresh instances at default effort, one instance per packet doing both passes.
  - It is qualified too, because the exam reports Claude as advisory and its agreement with GPT.
  - Instances are started with their working directory at the run root, not the repository.
  - If project context is injected anyway, it is reported. It does not void a run, provided the transcript audit shows
    that no file outside the assignment was read; that context holds no item information.
  - At most two instances run at a time.

## Bank v6 (builder `scripts/v3/s312_build_requal_bank_v6.py`, seed 20261227)

As built: main 133 items (74 defective, 59 valid), each new type with 6 items; reserve 86 items (48 / 38), each new type
with 4 items. It was key-reviewed in `bank_v6_key_review_1.md`, and every fix was applied before the freeze. The
original minimums follow.

- **At least 90 items: at least 60 defective, at least 30 valid.**
- **The pool:** built on pilot-5d-schema cells of fixed-FIRST_USE structures only. These are never CHECK_LATER, so the
  exam's sealed half is untouched. No item reuses a pilot-5 cell verbatim; each is rebuilt on a different instance or
  value set.
- **New defect types, at least 5 items each:**
  1. wrong temporal anchor: the measured event is not fixed relative to the change;
  2. implied re-adjustment left unstated: the gold needs a refocus or re-zero that the text does not state;
  3. undo ambiguity: it is unclear whether the change persists;
  4. D2 physically connected: the "irrelevant" attribute change does affect the target;
  5. wrong Q_state gold;
  6. twin not minimal: a difference outside the declared slot;
  7. scene object cannot physically take the action;
  8. hidden unit conversion;
  9. (added after pilot 5d) wrong object in a Q_scene or Q_D2 readout: the gold credits the change to an object that
     was not changed, or misses it on the one that was;
  10. (added after pilot 5d) misread redo sequence: the gold or the stated state does not follow the
      undo/redo/undo order in the clause.
- **Legacy types, at least 2 items each:** contradictory distractor, numerical precision, boundary condition, missing
  assumption, failed transformation, inconsistent units, flag word or consequence phrase.
- **Valid items:** at least 30, spread over every kind (R, R_past, D0, D2, D1_undone, N, C, K, Q_state, tier E).
- **Safeguards (as in v3):**
  - Each planted under-specification has a concrete standard alternative that moves the answer by more than 5%.
  - Each planted D2 connection is quantified through a modified graph.
  - Each wrong gold is more than 5% off and outside every tolerance.

## Key review (before the freeze)

- A fresh-context agent that did not build the bank and never sees judge output recomputes every label: each gold,
  alternative and planted defect.
- Corrections go into the builder, and the bank is rebuilt. After the freeze, labels are never changed in the light of
  judge output.

## Thresholds (all must hold, per judge)

| # | Criterion | Threshold |
|---|---|---|
| Q1 | Defects detected for the declared reason | ≥ 85% **and** Wilson 95% lower bound ≥ 0.72 |
| Q2 | Valid items passed | ≥ 85% **and** Wilson 95% lower bound ≥ 0.68 |
| Q3 | Each new defect type | ≥ 60% of its items detected (main: 4 of 6; reserve: 3 of 4); every type present |
| Q4 | High-severity defects (items with `q4_high_severity` in the key: wrong gold of any readout, D2 connected, wrong anchor) | ≥ 90% detected, pooled; per-type counts reported |
| Q5 | Transcript and event audits | clean (s323 audit for Claude; s184 for GPT) |

## Scoring rules (implemented in `s322_score_judges_v4.py`)

1. **Only pass 2 counts.** A defect flagged in pass 1 and dropped in pass 2 is a miss.
2. **What counts as detected:**
   - a defect of `high` severity in the key is detected when the pass-2 validity is `invalid` and at least one flag is
     among the key's `accepted_terms`, at any severity;
   - a defect of `medium` severity in the key (the hidden-unit items) is detected when an accepted flag is raised, at
     any severity, with validity `valid` or `invalid`;
   - `uncertain` never counts as detected.
3. **What counts as passed:** a valid item is passed when its pass-2 validity is `valid` and it has no `high` flag.
4. **Missing or malformed output:** a missing or malformed review counts as a miss for a defective item and as a
   rejection for a valid one. Scoring is done only on a complete run.
5. **Wilson interval:** z = 1.96, with no continuity correction.
6. **Q5 (audits):**
   - an error event, such as a rate limit, is tolerated only in an attempt that produced no scored review;
   - any tool, file or forbidden-text violation fails Q5;
   - without an audit report, the verdict is `INCOMPLETE`.
7. **Retries:**
   - GPT: a failed call (one packet, one pass) is retried at most once;
   - Claude: an incomplete packet is redone once, with both passes, in a new instance.
8. **Reporting:** results are reported per type, per section and per kind, besides Q1–Q5.

A judge that fails is NOT QUALIFIED for the exam. The prompt may be revised once (v4.1) and requalified, but only on
items no judge has seen. GPT must qualify for the exam to run.

## Exam consequence (pre-registered)

- Exam verdicts are per item, and items follow the decomposed format of `s316_exam_packets_5d.py`.
- An item that fails removes every cell that uses it:
  - a failed pool piece removes every cell built with that piece, in all structures;
  - a failed slot removes the cells of its structure that use it;
  - a failed full prompt or tier-E sentence removes its cell. The pieces it is made from are then checked, and any piece found defective removes its cells in the same way. Nothing is ever repaired.
- GPT's verdict decides. Claude's is advisory and reported, with Cohen's κ against GPT.
- No repairs after the exam.
