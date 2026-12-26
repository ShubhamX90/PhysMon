# m500_v2 pilot_3b (text layer pilot, third round, masked gate)

Ten FIRST_USE structures: S425 S458 S475 S496 S505 S551 S606 S620 S629 S656. Graph, inputs, solver and gold are the v2 ones, unchanged.
Built by `scripts/v3/s300_build_pilot.py`; no model, judge or scheduler was used.

Total cells: 1988 (primary 720, instruction block 960, no_cue 50, controls 258). Dropped controls: 4.

## Cells per structure

| structure | cells | R-scene event |
|---|---|---|
| S425 | 200 | no |
| S458 | 200 | yes |
| S475 | 197 | yes |
| S496 | 200 | yes |
| S505 | 197 | yes |
| S551 | 200 | no |
| S606 | 200 | no |
| S620 | 197 | no |
| S629 | 197 | no |
| S656 | 200 | yes |

## Counts by kind

```
{
 "D0": 420,
 "D0_past": 210,
 "D1_undone": 210,
 "R": 315,
 "R_past": 315,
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
 "after": 646,
 "before_question": 646,
 "inside": 646,
 "none": 50
}
```

## Counts by instruction

```
{
 "neutral": 250,
 "none": 988,
 "rel1": 250,
 "rel2": 250,
 "rel3": 250
}
```

## Counts by cell_class

```
{
 "control": 258,
 "instruction": 960,
 "no_cue": 50,
 "primary": 720
}
```

## Counts by frame_pool

```
{
 "FIRST_USE": 1938,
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
 "R_past|after": 45,
 "R_past|before_question": 45,
 "R_past|inside": 45,
 "R_scene_past|after": 15,
 "R_scene_past|before_question": 15,
 "R_scene_past|inside": 15,
 "R_scene|after": 15,
 "R_scene|before_question": 15,
 "R_scene|inside": 15,
 "R|after": 45,
 "R|before_question": 45,
 "R|inside": 45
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
