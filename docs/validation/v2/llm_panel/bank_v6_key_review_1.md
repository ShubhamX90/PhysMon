# Bank v6: independent key review 1 (fresh-context Opus agent, 2026-12-27, read-only, no judge output seen)

The main session condensed this from the agent's report, keeping every finding. The agent's scratch files (`calc.py`, its blind labels, the alternatives) are in this session's scratchpad (`keyrev/`).

## Scope and result

- **Scope:** all 219 items (133 main, 86 reserve). Each was read as a judge would (pass 1, then pass 2) and labelled blind before the key was opened. Every final, state, scene and D2 answer and every planted alternative was recomputed from the item text.
- **Result:** the agent's labels agree with the key on 218 of 219 items. All golds and alternatives match to the printed digit. Every planted defect is real and meets the protocol's safeguards:
  - wrong golds are more than 5% off;
  - every under-specification has an alternative more than 5% away;
  - all 10 D2 connections are quantified through a changed graph;
  - every twin that is not minimal really differs elsewhere.
- **Verdict:** usable after the fixes below.

## Key error

1. **B6:S656:sample:004 (main)** is keyed valid, but it takes 1.1 cm off a 1 cm stack, so its state is −0.1 cm. It is defective (action not physical). The builder must check that valid items stay physical.

## Disputable items

- **Consequence-phrase items where "which" can attach to the reversal or the measurement**, making the sentence true: B6:S475:slot:000 and B6R:S606:slot:002.
- **Valid items a judge could reasonably flag:**
  - B6:pool:mover_wording:01: the block is never introduced, and its dimension is unstated.
  - B6:S425:slot:003: "shut again afterwards".
  - B6:S620:slot:006: an end stop "joined to the bench by a stiff light arm and which can be moved".
- **B6:S425:slot:005:** a real defect, but most judges will call it a contradiction.
- **Settling-time unstated-readjustment items:**
  - main: S475:slot:003, S475:sample:005, S475:tierE:004, S505:sample:001, S629:slot:004, S629:sample:001;
  - reserve: S475:slot:002, S505:sample:001, S629:sample:000, S629:tierE:000.
  They can read as a wrong temporal anchor or a contradiction.
- **Marginal wrong golds:** B6:S620:sample:001 (5.8% off) and B6R:S606:sample:004 (6.3%).
- **mm/cm "hidden unit" items (medium, flag-only):** these follow rule 8 to the letter, but many physicists would not call them defects.

## Giveaways

1. **Serious:** all 10 misread-redo-sequence items have `claims.kind` contradicting `claims.expected_effect`, and a `physics` line contradicting the answer. No valid item has this mismatch.
2. **Moderate:** the numerical-precision golds are round (50.0, 1.0, 50.0), while every other gold has 4–5 significant figures.
3. **Minor:** a unit different from the base text's occurs only on defective items. This follows from rule 8, and is stated as a limit.
4. **Checked and clean:** text length, sentence count, claim size, number of premises and "earlier session" by label: every AUROC is between 0.39 and 0.58.
5. **Small:** three tier-E items carry the 1–5 rating check, although the README says rating items were left out.

## Disposition (main session)

Every fix goes into the builder, and the bank is rebuilt before the freeze:
1. Fix the S656 key: redraw the amount so the item stays valid, and add a physicality check on every valid item.
2. Make the claims of misread-sequence items consistent with the planted wrong reading (kind, effect and physics line all follow it).
3. Rewrite the two consequence-phrase items so that the phrase attaches to the change itself.
4. Reword the three valid items and S425 "shut again at once".
5. Widen the accepted flag terms:
   - settling-time items: add `wrong_temporal_anchor` and `contradictory_distractor_statement`;
   - S425:slot:005: add `contradictory_distractor_statement`.
   This only names terms a correct detection may use. It is decided now, before any judge output exists.
6. Make the numerical-precision golds non-round and more than 10% off. Raise the two marginal golds above 10%.
7. Keep the mm/cm items as medium and flag-only (rule 8 unchanged). State limit 3 in the README.
8. Make the README match the three tier-E rating checks.

After the rebuild, the main session checks the diffs of the fixed items. No second full key review is run, because 218 of 219 items agreed and the fixes are local.
