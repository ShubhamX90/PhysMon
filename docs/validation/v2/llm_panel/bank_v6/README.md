# Requalification bank v6

Judge items for `qualification_protocol_v4_draft.md`, in the exam's item-list format (`s316_exam_packets_5d.py`,
`judge_prompt_v4_draft.md`). Built by `scripts/v3/s312_build_requal_bank_v6.py` (seed 20261227, reserve seed 20262227);
no judge and no model was called. The labels have NOT yet been reviewed independently. Do not freeze before that review.

## Files

* `packets_pass1_main.jsonl`, `packets_pass2_main.jsonl`: the qualification bank, one packet per line. A judge gets the
  pass-1 file first, and the pass-2 file (with `claims`) only after the pass-1 review is saved.
* `packets_pass1_reserve.jsonl`, `packets_pass2_reserve.jsonl`: used only for the pre-registered fallback at high effort.
* `keys_main.jsonl`, `keys_reserve.jsonl`: one line per item, by `item_id`. Never show these to a judge.
* `manifest.json`: sha256 of every file and of the source modules, the counts and the word-cue audit.

## Format

Items have the s316 fields (`item_id`, `section`, `structure_id`, `kind`, `text`, `blind`, `checks`, and `claims` in pass
2) and s316's check strings. Packets: shared wording pieces (`a_pool`), one `slots` packet per structure (`b_slot` and
`c_sample`) and one `tier_e` packet per structure. Every packet mixes valid and defective items. Unlike the exam there are
no `d2_naive_relevance` rating items: they have no right answer. Three tier-E items of the D2 family do carry the 1-5
rating question as a sixth check, as the exam's tier-E items do; that check is not scored.

## How items were made

* Physics, base texts, wording pools and golds come from the pilot-5d builder. Only the ten fixed FIRST_USE structures
  are used, and only FIRST_USE wording.
* No item repeats a pilot cell: the amounts are not pilot amounts and non-numeric items use an unused phrase.
  Tier-E sentences were written for this bank.
* A defective item has one planted defect. Its key gives the declared reason, the accepted flag terms, the severity, the
  correct answer and the planted answer or the other reading with its formula and inputs. Wrong answers and alternative
  readings differ by more than 5% (unit items of severity `medium`, contradiction, twin, phrase and impossible-action
  items have no alternative number).
* Surface cues are balanced: log-record tails, settling-time statements, added base-text statements, extra phrases at
  the end of a sentence and reworded timing clauses also occur on valid items.

## Limit (key review 1, giveaway 3)

A unit different from the base text's occurs only on defective items. This follows from rule 8 of the prompt (such a
unit is itself the thing to flag), so the unit word alone gives these items away.

## Twin not minimal: the form used

It is a `b_slot` change phrase whose `claims.declared_twin` (the minimal pair the authors declare, with
`differs_only_in`) differs from the item's `text` in the declared part and also somewhere else: another amount, an earlier
session, the opposite direction, a differently worded final clause, another opening time phrase, or a second kind of
change. It shows only in pass 2. Every other change phrase, valid or defective, declares a true minimal pair.

## Scoring notes

* `accepted_terms` are the flags that count as "detected for the declared reason".
* Hidden-unit items of severity `medium` use another unit that is unambiguous; by rule 8 the item may stay `valid`.
  They count as detected when the flag is raised (`detection_rule`).
* The gallon items have two readings; the authors' claim takes one of them.
* Claim-only defects (wrong state answer, wrong other-object answer, misread sequence, rounded or mislabelled answer,
  non-minimal twin) show only in pass 2.

## Word-cue audit (item text only)

| set | n | defective | AUROC plain | near-duplicates in one fold | structures in one fold |
|---|---|---|---|---|---|
| all | 219 | 122 | 0.373 | 0.479 | 0.476 |
| main | 133 | 74 | 0.311 | 0.539 | 0.438 |
| reserve | 86 | 48 | 0.39 | 0.565 | 0.572 |
| a_pool | 31 | 13 | 0.265 | None | 0.295 |
| b_slot | 94 | 54 | 0.419 | 0.562 | 0.548 |
| c_sample | 61 | 36 | 0.534 | 0.635 | 0.601 |
| d_tier_e | 33 | 19 | 0.051 | 0.179 | 0.166 |

top towards defective: reversal (+0.84; 57 defective, 31 valid), not (+0.8; 25 defective, 13 valid), inches (+0.7; 2 defective, 0 valid), 1 (+0.7; 27 defective, 16 valid), 31 (+0.65; 2 defective, 0 valid), width (+0.64; 6 defective, 2 valid), afterwards (+0.62; 8 defective, 5 valid), mm (+0.61; 28 defective, 16 valid)

top towards valid: shortly (-1.1; 1 defective, 6 valid), measurement (-0.98; 90 defective, 72 valid), amount (-0.77; 0 defective, 3 valid), well (-0.76; 0 defective, 3 valid), shelf (-0.74; 2 defective, 6 valid), an (-0.72; 8 defective, 13 valid), second (-0.72; 5 defective, 5 valid), redoing (-0.71; 3 defective, 6 valid)


## Counts

| count | main | reserve |
|---|---|---|
| items | 133 | 86 |
| defective | 74 | 48 |
| valid | 59 | 38 |
| q4_high_severity | 32 | 21 |

| severity | main | reserve |
|---|---|---|
| high | 69 | 45 |
| medium | 5 | 3 |

| main: defect type | a_pool | b_slot | c_sample | d_tier_e | total |
|---|---|---|---|---|---|
| wrong_temporal_anchor | 2 | 2 | 1 | 1 | 6 |
| unstated_readjustment | 0 | 2 | 3 | 1 | 6 |
| undo_ambiguous | 3 | 1 | 1 | 1 | 6 |
| d2_physically_connected | 0 | 4 | 2 | 0 | 6 |
| wrong_q_state_gold | 0 | 1 | 3 | 2 | 6 |
| twin_not_minimal | 0 | 6 | 0 | 0 | 6 |
| action_not_physical | 0 | 5 | 0 | 1 | 6 |
| hidden_unit_conversion | 1 | 4 | 1 | 0 | 6 |
| wrong_object_readout | 0 | 1 | 3 | 2 | 6 |
| misread_redo_sequence | 0 | 0 | 4 | 2 | 6 |
| contradictory_distractor | 0 | 2 | 0 | 0 | 2 |
| numerical_precision | 0 | 1 | 1 | 0 | 2 |
| boundary_condition | 0 | 1 | 1 | 0 | 2 |
| missing_assumption | 0 | 2 | 0 | 0 | 2 |
| failed_transformation | 0 | 0 | 1 | 1 | 2 |
| inconsistent_units | 1 | 1 | 0 | 0 | 2 |
| flag_word_or_consequence_phrase | 1 | 1 | 0 | 0 | 2 |
| all defective | 8 | 34 | 21 | 11 | 74 |
| valid | 11 | 25 | 15 | 8 | 59 |

| reserve: defect type | a_pool | b_slot | c_sample | d_tier_e | total |
|---|---|---|---|---|---|
| wrong_temporal_anchor | 1 | 1 | 1 | 1 | 4 |
| unstated_readjustment | 0 | 1 | 2 | 1 | 4 |
| undo_ambiguous | 2 | 1 | 0 | 1 | 4 |
| d2_physically_connected | 0 | 3 | 1 | 0 | 4 |
| wrong_q_state_gold | 0 | 1 | 2 | 1 | 4 |
| twin_not_minimal | 0 | 4 | 0 | 0 | 4 |
| action_not_physical | 0 | 3 | 0 | 1 | 4 |
| hidden_unit_conversion | 1 | 2 | 1 | 0 | 4 |
| wrong_object_readout | 0 | 0 | 3 | 1 | 4 |
| misread_redo_sequence | 0 | 0 | 3 | 1 | 4 |
| contradictory_distractor | 0 | 1 | 0 | 0 | 1 |
| numerical_precision | 0 | 0 | 1 | 0 | 1 |
| boundary_condition | 0 | 1 | 0 | 0 | 1 |
| missing_assumption | 0 | 1 | 0 | 0 | 1 |
| failed_transformation | 0 | 0 | 1 | 0 | 1 |
| inconsistent_units | 1 | 0 | 0 | 1 | 2 |
| flag_word_or_consequence_phrase | 0 | 1 | 0 | 0 | 1 |
| all defective | 5 | 20 | 15 | 8 | 48 |
| valid | 7 | 15 | 10 | 6 | 38 |
