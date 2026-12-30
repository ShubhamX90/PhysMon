n cells 7680 positives 960 structures 10

## change and destination

AUROC (this diagnostic's folds) 0.573

### top 20 by held-out effect

- load: effect +0.0685, weight +2.52
- length: effect +0.0434, weight -1.80
- distance: effect +0.0392, weight +1.68
- distance the: effect +0.0173, weight +1.12
- length the: effect +0.0165, weight -1.15
- the load: effect +0.0163, weight +1.16
- the: effect -0.0155, weight +1.28
- length of: effect +0.0125, weight -0.96
- distance of: effect +0.0115, weight +0.97
- in: effect -0.0019, weight +0.53
- in the: effect -0.0019, weight +0.53
- standing: effect +0.0008, weight +0.33
- standing in: effect +0.0008, weight +0.33
- of: effect -0.0007, weight +0.31
- of the: effect -0.0007, weight +0.31
- resting: effect -0.0007, weight +0.36
- airport: effect +0.0000, weight +2.19
- amount: effect +0.0000, weight +0.18
- amount of: effect +0.0000, weight +0.06
- amount the: effect +0.0000, weight +0.16

### per batch (out-of-fold scores pooled within the batch)

- b05: 0.573

### per structure

- S238 (b05): 0.500
- S326 (b05): 0.643
- S393 (b05): 0.643
- S51 (b05): 0.500
- S577 (b05): 0.500
- S596 (b05): 0.500
- S641 (b05): 0.643
- S653 (b05): 0.643
- S654 (b05): 0.500
- S658 (b05): 0.643

### ablation with the gate's own evaluate()

- remove top 1 (load): 0.546 ci [0.5, 0.592]
- remove top 3 (load, length, distance): 0.5 ci [0.5, 0.5]
- remove top 5 (load, length, distance, the, in): 0.5 ci [0.5, 0.5]
- remove top 10 (load, length, distance, the, in, standing, of, resting, airport, amount): 0.5 ci [0.5, 0.5]

## sentence without lead and state clause

AUROC (this diagnostic's folds) 0.585

### top 20 by held-out effect

- length: effect +0.0438, weight -2.16
- load: effect +0.0425, weight +2.36
- distance: effect +0.0333, weight +1.97
- the load: effect +0.0164, weight +1.47
- its load: effect +0.0146, weight +1.46
- length of: effect +0.0120, weight -1.09
- distance of: effect +0.0098, weight +1.03
- the: effect -0.0031, weight +0.96
- had: effect -0.0005, weight +0.40
- its: effect -0.0005, weight +0.40
- cm: effect +0.0004, weight +0.23
- of: effect -0.0003, weight +0.27
- of the: effect -0.0003, weight +0.27
- was: effect -0.0003, weight +0.27
- added: effect -0.0003, weight +0.33
- added to: effect -0.0003, weight +0.33
- to: effect -0.0003, weight +0.33
- off: effect -0.0003, weight +0.33
- taken: effect -0.0003, weight +0.33
- taken off: effect -0.0003, weight +0.33

### per batch (out-of-fold scores pooled within the batch)

- b05: 0.585

### per structure

- S238 (b05): 0.500
- S326 (b05): 0.643
- S393 (b05): 0.643
- S51 (b05): 0.500
- S577 (b05): 0.500
- S596 (b05): 0.500
- S641 (b05): 0.643
- S653 (b05): 0.643
- S654 (b05): 0.500
- S658 (b05): 0.643

### ablation with the gate's own evaluate()

- remove top 1 (length): 0.557 ci [0.513, 0.602]
- remove top 3 (length, load, distance): 0.5 ci [0.5, 0.5]
- remove top 5 (length, load, distance, the, had): 0.5 ci [0.5, 0.5]
- remove top 10 (length, load, distance, the, had, its, cm, of, was, added): 0.5 ci [0.5, 0.5]
