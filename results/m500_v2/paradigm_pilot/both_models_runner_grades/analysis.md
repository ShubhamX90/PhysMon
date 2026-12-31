# Paradigm pilot (A6): decisions

Computed by `scripts/v3/s334_paradigm_pilot_analysis.py`.

| Model run | Parse rate (direct / reason) | P1 structures >= 0.80 | P1 regime | P2 structures >= 0.40 | P2 direct final usable |
|---|---|---|---|---|---|
| m500v2_pp_qwen7b_20261228 | 1.000 / 0.747 | 8 of 20 | T2_reasoning | 0 of 20 | False |
| m500v2_pp_llama8b_20261228 | 1.000 / 0.698 | 0 of 20 | T2_reasoning | 0 of 20 | False |

**P5:** excluded FIRST_USE clause sets: none; descriptive-only states: ['persist', 'undo', 'redo', 'redo_undone'].

State medians over sets (pooled): persist 0.269, undo 0.239, redo 0.280, redo_undone 0.227

