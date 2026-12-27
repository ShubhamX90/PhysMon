# Draft rule for the m500_v2 role re-draw (to become amendment A5)

Written 2026-12-27, **before any m500_v2 role is drawn** and before any model output exists on m500_v2. It becomes
amendment A5 in `freeze/amendments.md` only when the final structure list exists (after the final exam). At that point
the rule may be finalised, but not changed in substance, and the draw is run exactly once. Why a re-draw is allowed:
the m500_v1 draw (`m500_roles_v1.json`) has known defects, found before any result:
- unmatched halves (all 31 high-school structures and all 57 UPGRADED_V1 structures in FIRST_USE);
- raw domain labels splitting strata;
- clusters that were singletons by construction.

No m500_v2 model output exists, and m500_v1 is a frozen record that no model may run on (seal policy).

## What stays from A3

- The seed **20261207**. No other seed is tried and no other draw is computed.
- The fixed-FIRST_USE rule: every M0 and UPGRADED_V1 structure is FIRST_USE, because models have already been run on
  that lineage.
- The aim of roughly half and half. Totals are reported as they fall and never forced.

## What changes

1. **The unit is the relatedness cluster** from `scripts/v3/s305_relatedness_audit.py` (rule fixed 2026-12-27), run on
   the final m500_v2 base texts. A whole cluster goes to one half. A cluster that contains a fixed-FIRST_USE structure is
   FIRST_USE as a whole, so nothing related to an already-seen structure can enter CHECK_LATER.
2. **Labels are normalised** before stratification, using the dataset's own `DOMAIN_SYNONYMS` and level rule
   (composition.json).
3. **Allocation by minimisation with a random element** (Pocock–Simon). This is the standard method for balancing
   several factors when strata are too small for stratified blocks.
   - Clusters are taken in a seeded random order.
   - For each cluster, compute the imbalance that would result from each choice, summed over these factors (each half's
     count, including the fixed FIRST_USE ones):
     - level (4 values);
     - normalised domain (18);
     - structural-difficulty band (low/mid/high, `s306`);
     - has C;
     - has K;
     - formula given.
   - The cluster goes to the half with the smaller imbalance with probability 0.8, and to the other half with
     probability 0.2. Ties are broken by a fair coin.
   - All draws come from one `random.Random(20261207)` stream, in the order written in the script.
4. **Report, not force:** the balance of every factor is reported with counts per half, including the factors that
   cannot balance because the fixed structures are concentrated (high school: all 31 are fixed FIRST_USE).
   Pre-registered analysis consequence: every FIRST_USE vs CHECK_LATER comparison is made within strata or adjusted
   for the factors above, never on raw totals.

## Checks before the draw is accepted

- The script is committed before it runs, with a test on synthetic data showing that it is deterministic and respects
  the cluster and fixed-FIRST_USE constraints.
- Inputs are hashed into the output: final ready list, cluster file, difficulty file, labels.
- The seal policy switches to `pending_redraw: false` with the new role file in the same commit as the draw.
