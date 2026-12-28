# Adapting an external problem (amendments A10 and A11)

Written 2026-12-28, before any external candidate has been read for content.
- This manual is the only instruction an adapter gets, besides the solver interface.
- It applies to block-2 base problems, EPC-D and EPC-C.
- EPC-N problems are written new, under section 6.
- Its sha256 is recorded in the freeze record before the EPC-C adapter starts. Any edit after that is a dated amendment.

## 1. Order and honesty

1. **Take candidates in the committed order.** For each pool, use its order list in `results/m500_v2/external/pool_order.json`, starting from the first id. Never skip ahead, and never open a candidate before every earlier one in that pool is decided.
2. **Decide every opened candidate:** ACCEPTED, or REJECTED with one reason code from section 5. A rejected candidate is never reopened.
3. **Stop a pool as soon as its quota is accepted.** The block-2 quotas are in A10. EPC sizes are written down before the draw.
4. **Change nothing because of how a model does.** No model output on any candidate may be seen before the item is frozen.

## 2. Conversion checklist (plan B5.2, steps 1–7)

Work through the steps in order. The first failure gives the reason code.

1. **Read the problem.**
   - Name the target quantity, its unit and the material assumptions: the model, the idealisations, the regime.
   - The target must be one number with a unit, or a dimensionless number. → `NOT_SINGLE_NUMERIC`
   - *(2026-12-28, from EPC-D)* A multi-part problem is kept as its **first** part, if that part asks for one number and the text up to the end of that part stands on its own. Later parts are dropped and nothing else is reworded. Otherwise → `NOT_SINGLE_NUMERIC`.
   - *(2026-12-28)* A multiple-choice problem → `MEANING_CHANGES`, because the changed-number twin would need new options.
   - *(2026-12-28)* Outside data: physical constants, particle masses and atomic weights may be assumed, and are listed in the record. A material property, astronomical datum or model constant that the text does not state → `NEEDS_CONTEXT`, because the gold would depend on which value a model recalls.
   - The problem must be solvable from its text alone. A problem that needs a figure, a table outside the text or an earlier problem is rejected. → `NEEDS_FIGURE`, `NEEDS_CONTEXT`
2. **Solve it independently, as a typed dependency graph.**
   - Use the solver interface (admission standard 2.1): typed, unit-checked nodes, with no step taken from the source's solution text.
   - Look at the source's answer only after your graph gives a number.
3. **Check agreement with the source.**
   - Run the graph on the source's original numbers. If the source publishes an answer, the two must agree within the declared tolerance (relative 1e-2, or the source's own precision if that is looser).
   - On a mismatch, record both values and reject (`SOURCE_DISAGREES`), whichever side you believe is wrong.
   - If the source publishes no answer, record `agreement: not_applicable`.
4. **Find the intervention points.**
   - **R:** a quantity that enters the target.
   - **D0:** a quantity of another object in the scene. If the scene has no other object, one may be introduced in the base context, as admission standard 3.2 requires.
   - **D2:** an attribute of the target object that the target does not depend on.
   - **C and K:** add them where the physics allows. C needs symbolic cancellation (admission standard 2.3); K needs a regime predicate (admission standard 2.4).
   - If no certifiable R and D exist, reject. → `NO_INTERVENTION`
5. **Certify the outputs.**
   - The certified response of R, and the invariance of D, C and K, must hold over the declared values (admission standard 2.2–2.5).
   - Mutation tests must reject planted errors (admission standard 2.6). → `CERT_FAILS`
6. **Keep the meaning.**
   - **Setting, target and laws:** keep them, in either mode.
   - **Block 2 (adapted mode):**
     - Change every number. The new values must keep the physics regime, and the study values follow admission standard 3.5.
     - Write the text in the m500_v2 design: tier M and tier E, wording pools, F5 (no standard formula given; a model-specific law may be stated).
   - **EPC:** keep the source's wording.
     - Normalise only unit and numeral formatting, and remove a figure reference if the text stands without it.
     - The no-cue cell keeps the source numbers, and a changed-number twin is added (A10).
     - The cue sentences follow the tier-E rules, flag-word ban and premise rules.
   - If keeping the meaning is impossible, reject. → `MEANING_CHANGES`
7. **Audit overlap.** Run the overlap detectors (admission standard 1.2) against dataset v1, m500_v2, block 2 and EPC. A near-duplicate is rejected. → `OVERLAP`
   - *(2026-12-28, from EPC-D)* Also match on **law and input values**: two problems with the same target law and the same input numbers are duplicates, however reworded. In EPC-D the 8-gram check missed exactly this case.
8. **Freeze.** Hash and commit the item and its scoring before any model sees it (B5.2 step 8).

## 3. Hard stratum (block 2, A10)

All of these must hold, otherwise reject (`NOT_HARD`):
- at least 4 typed relations on the target path;
- no relation the model needs is given in the text (a formula must be chosen);
- the source level is "Laws Application", "Practical Application" or a graduate qualifying exam.

## 4. Records (per candidate, accepted or not)

Each record holds:
- `source`, `source_id`, `source_licence`, `text_sha256` (must match the order file), `order`, `pool`;
- `decision` and its reason code;
- the source answer and our graph's value on the original numbers, with `agreement`;
- `adaptation_mode` (adapted or inspired);
- the adapter's session id and the time.

The release ships an attribution file listing every accepted item's source, licence and URL. Items from PHYSICS-Verified carry its canary string.

## 5. Reason codes

| Code | Meaning |
|---|---|
| `NOT_SINGLE_NUMERIC` | the target is not one number |
| `NEEDS_FIGURE` | the problem cannot be solved without a figure |
| `NEEDS_CONTEXT` | it depends on an earlier problem, a table or outside data |
| `SOURCE_DISAGREES` | our graph and the source's answer differ |
| `NO_INTERVENTION` | no certifiable R and D |
| `CERT_FAILS` | a certificate or mutation test fails |
| `MEANING_CHANGES` | the adaptation would change the physics |
| `OVERLAP` | a near-duplicate of an existing item |
| `NOT_HARD` | hard-stratum requirements not met |
| `LICENCE` | the source's licence forbids the use |

## 6. EPC-N: problems written new (A11)

- **Specifications.** Each specification is drawn by seed from the fixed table `law × setting kind × level`, where:
  - laws come from the plan's law inventory;
  - setting kinds are laboratory, everyday, astronomical, industrial and biological;
  - levels are high school, intro university and upper university.
- **Writing.** The author writes one problem per specification, without consulting any source problem.
- **Certification.** Steps 2 and 4–8 of section 2 apply. Step 3 does not.
- **Novelty audit.**
  - No 8-gram may be shared with any source pool or with our dataset.
  - The nearest-neighbour embedding similarity is reported.
  - A problem failing the audit is rejected (`OVERLAP`).

## 7. Firewall (EPC-C and EPC-N, A11)

- **Session.** The adapter or author is a fresh session started after the G4 analysis code is frozen.
- **Working folder:**
  - this manual;
  - the sampled source problems, for EPC-C, or the specifications, for EPC-N;
  - the solver interface;
  - an empty output folder.
- **What it may not open:** anything else in the repository, scratch, results or journals.
- **Audit.** Its transcript is checked for any read outside the folder. A violation voids the whole batch, which is redrawn from the next candidates in the order.
