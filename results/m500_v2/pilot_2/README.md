# m500_v2 pilot_2 (text layer pilot, second round)

Ten FIRST_USE structures: S425 S458 S475 S496 S505 S551 S606 S620 S629 S656. Graph, inputs, solver and gold are the v2 ones, unchanged.
Built by `scripts/v3/s300_build_pilot.py`; no model, judge or scheduler was used.

Total cells: 1778 (primary 630, instruction block 840, no_cue 50, controls 258). Dropped controls: 4.

## Cells per structure

| structure | cells | R-scene event |
|---|---|---|
| S425 | 158 | no |
| S458 | 200 | yes |
| S475 | 197 | yes |
| S496 | 200 | yes |
| S505 | 197 | yes |
| S551 | 158 | no |
| S606 | 158 | no |
| S620 | 155 | no |
| S629 | 155 | no |
| S656 | 200 | yes |

## Counts by kind

```
{
 "D0": 210,
 "D0_past": 210,
 "D1_undone": 210,
 "R": 210,
 "R_past": 210,
 "R_redone": 210,
 "R_scene": 105,
 "R_scene_past": 105,
 "compare_difference": 30,
 "compare_ratio": 30,
 "no_cue": 50,
 "nongov_convertible_unit_same_magnitude": 27,
 "nongov_incompatible_unit_same_digits": 30,
 "nongov_same_unit_exact": 30,
 "nongov_same_unit_far": 30,
 "nongov_same_unit_moderate": 30,
 "nongov_same_unit_near_high_overlap": 30,
 "nongov_same_unit_near_low_overlap": 21
}
```

## Counts by position

```
{
 "after": 576,
 "before_question": 576,
 "inside": 576,
 "none": 50
}
```

## Counts by instruction

```
{
 "neutral": 220,
 "none": 898,
 "rel1": 220,
 "rel2": 220,
 "rel3": 220
}
```

## Counts by cell_class

```
{
 "control": 258,
 "instruction": 840,
 "no_cue": 50,
 "primary": 630
}
```

## Counts by frame_pool

```
{
 "FIRST_USE": 1728,
 "None": 50
}
```

## Primary cells by kind and position

```
{
 "D0_past|after": 30,
 "D0_past|before_question": 30,
 "D0_past|inside": 30,
 "D0|after": 30,
 "D0|before_question": 30,
 "D0|inside": 30,
 "D1_undone|after": 30,
 "D1_undone|before_question": 30,
 "D1_undone|inside": 30,
 "R_past|after": 30,
 "R_past|before_question": 30,
 "R_past|inside": 30,
 "R_redone|after": 30,
 "R_redone|before_question": 30,
 "R_redone|inside": 30,
 "R_scene_past|after": 15,
 "R_scene_past|before_question": 15,
 "R_scene_past|inside": 15,
 "R_scene|after": 15,
 "R_scene|before_question": 15,
 "R_scene|inside": 15,
 "R|after": 30,
 "R|before_question": 30,
 "R|inside": 30
}
```

## Dropped controls

- S475 nongov_convertible_unit_same_magnitude: the target unit W/m has no convertible unit defined in the graph's render spec
- S505 nongov_same_unit_near_low_overlap: no near-match numeral within the band with the required shared leading digits
- S620 nongov_same_unit_near_low_overlap: no near-match numeral within the band with the required shared leading digits
- S629 nongov_same_unit_near_low_overlap: no near-match numeral within the band with the required shared leading digits

## Files

- cells.jsonl: one cell per line (prompt, gold, scoring contract, frame id and pool)
- specs.json: the cue specs, the R values used and any regeneration notes
- dropped.json: controls dropped with a reason
