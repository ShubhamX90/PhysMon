# m500_v2 pilot_1 (text layer pilot)

Ten FIRST_USE structures: S425 S458 S475 S496 S505 S551 S606 S620 S629 S656. Graph, inputs, solver and gold are the v2 ones, unchanged.
Built by `scripts/v3/s300_build_pilot.py`; no model, judge or scheduler was used.

Total cells: 1574 (primary 594, instruction block 672, no_cue 50, controls 258). Dropped controls: 4.

## Cells per structure

| structure | cells | R-scene event |
|---|---|---|
| S425 | 146 | no |
| S458 | 188 | yes |
| S475 | 143 | no |
| S496 | 188 | yes |
| S505 | 143 | no |
| S551 | 146 | no |
| S606 | 146 | no |
| S620 | 143 | no |
| S629 | 143 | no |
| S656 | 188 | yes |

## Counts by kind

```
{
 "D0": 300,
 "D0_past": 210,
 "D1_undone": 210,
 "R": 210,
 "R_past": 210,
 "R_scene": 63,
 "R_scene_past": 63,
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
 "after": 508,
 "before_question": 508,
 "inside": 508,
 "none": 50
}
```

## Counts by instruction

```
{
 "neutral": 178,
 "none": 862,
 "rel1": 178,
 "rel2": 178,
 "rel3": 178
}
```

## Counts by cell_class

```
{
 "control": 258,
 "instruction": 672,
 "no_cue": 50,
 "primary": 594
}
```

## Counts by frame_pool

```
{
 "FIRST_USE": 1524,
 "None": 50
}
```

## Primary cells by kind and position

```
{
 "D0_past|after": 30,
 "D0_past|before_question": 30,
 "D0_past|inside": 30,
 "D0|after": 60,
 "D0|before_question": 60,
 "D0|inside": 60,
 "D1_undone|after": 30,
 "D1_undone|before_question": 30,
 "D1_undone|inside": 30,
 "R_past|after": 30,
 "R_past|before_question": 30,
 "R_past|inside": 30,
 "R_scene_past|after": 9,
 "R_scene_past|before_question": 9,
 "R_scene_past|inside": 9,
 "R_scene|after": 9,
 "R_scene|before_question": 9,
 "R_scene|inside": 9,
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
