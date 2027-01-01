# Physicist review: flagged items (running list)

This list collects every item marked for the end-of-dataset physicist review (A11). It is a register, not a decision: each item is also recorded in the amendment that raised it, which stays the source. The A11 design does not change (a stratified random sample plus every flagged structure; defect rates with 95% Clopper–Pearson intervals; every analysis reported with and without the rejected items; the data is not rebuilt).

The main session appends to this list when a batch is accepted. An item is closed only by the physicist's verdict.

## What to judge for each item
- Is the physics right, with every stated quantity meaning what the gold assumes?
- Is the wording something a textbook or an exam could print?
- Would a careful student read the text the way the gold does?

## Dataset-wide items

| # | Item | Structures | Source | Question for the reviewer |
|---|---|---|---|---|
| 1 | Same-object (D2) attribute names chosen under rule 18 (role-balanced words), e.g. "warranty rise", "cover depth", "label length", "crown height", "certified setting" | all D2 cells; examples in b10 | A12 addenda 11, 17 | Is each a natural property of that object, in the same unit as the relevant input? |
| 2 | "amount" used for a mass in grams because "mass" is over-used as a relevant-input word | S324 ("solder amount", "leftover amount"), S419 ("suspended amount") | A12 addendum 17 | Is the meaning unambiguous? |
| 3 | Unit choices | S581 PHz (photon rate); S228 W/m²K (printed without brackets: the bracketed form has no equal-length null phrase); S608 mdeg | A12 addenda 10, 11, 17; journal (batch 3 acceptance) | Textbook-acceptable? |
| 4 | "a voltage of" without "rms" (the quantity cancels, so the gold does not depend on it) | S212 | A12 addendum 5 | Is the wording acceptable? |
| 6 | Scene nouns rare or not fitting their object ("the ion in the council", "the grain in the tarn", "the cuvette in the mart"), growing from about b05 on | accepted builds, measured per structure (A12 addendum 18) | A12 addendum 18 | Does the place or object wording make any problem confusing? |
| 7 | "weight" for a mass in kg (D2 "cradle weight"); odd attribute names under rule 18 ("voyaging mass", "electron flow" for a current, "plastic traverse") | S384, S413, S383 | A12 addendum 18 | Acceptable wording? |
| 5 | K_out built where v1 had rejected it: the fuse has blown before the power is found, gold V²/R2 | S15 | A12 addendum 16 | Is the stated time of the measurement enough to remove the ambiguity? |

## Narrow value windows (study values span less than 3×)
The release reports the spread per structure-instance. From b10 on, a window under 3× needs a reason in the spec (A12 addendum 16).

| Batch | Structure-instances | Reason |
|---|---|---|
| b08 | 9 of 20, incl. S37 (about 1.3–1.4×) | S37 forced by a low orbit; the others from spec windows |
| b09 | S220 (1.58×, 1.73×), S218 (2.6×), S523 inst. 1 (2.6×), S428 inst. 1 (2.4×) | spec windows, not forced by physics |
| b10 | S275 inst. 0 (2.98×), S459 inst. 0 (2.44×), S457 inst. 1 (2.25×) | each justified in `b10.py` (3% readout minimum against a physical limit or one digit shape) |

## External (EPC-D) items
From the external adaptation (A10 area of `amendments.md`):
- a source answer with one significant figure gets a tolerance from its precision (e.g. UGPhysics Wave Optics/5330: our 1.887 against "2");
- 4 accepted OpenStax items have no published answer;
- 4 accepted items rest on a convention the text leaves open (listed in the records).

## Log
- 2027-01-02: items 6 and 7 added with b11.
- 2027-01-02: list created from addenda 5, 10, 11, 15, 16, 17 and the EPC-D records (110 structures accepted).
