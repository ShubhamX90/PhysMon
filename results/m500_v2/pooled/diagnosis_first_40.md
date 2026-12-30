n cells 32256 positives 4056 structures 40

## change and destination

AUROC (this diagnostic's folds) 0.547

### top 20 by held-out effect

- pad: effect +0.0577, weight +3.66
- the pad: effect +0.0577, weight +3.66
- counter: effect -0.0253, weight +0.08
- the counter: effect -0.0253, weight +0.08
- water: effect +0.0231, weight +2.73
- board: effect -0.0220, weight +0.56
- the board: effect -0.0220, weight +0.56
- table: effect -0.0220, weight +1.37
- the table: effect -0.0220, weight +1.37
- slab: effect -0.0217, weight +0.51
- the slab: effect -0.0217, weight +0.51
- ledge: effect +0.0212, weight -2.15
- the ledge: effect +0.0212, weight -2.15
- bench: effect -0.0199, weight +0.81
- the bench: effect -0.0199, weight +0.81
- rear: effect +0.0186, weight -2.90
- edge: effect +0.0180, weight -2.32
- desk: effect -0.0162, weight +0.38
- the desk: effect -0.0162, weight +0.38
- crate: effect +0.0162, weight -2.11

### per batch (out-of-fold scores pooled within the batch)

- b01: 0.504
- b02: 0.539
- b03: 0.588
- pilot: 0.595

### per structure

- S01 (b03): 0.500
- S06 (b01): 0.500
- S10 (b01): 0.865
- S11 (b01): 0.500
- S13 (b03): 0.643
- S14 (b01): 0.786
- S16 (b01): 0.532
- S203 (b03): 0.643
- S207 (b03): 0.643
- S213 (b02): 0.500
- S22 (b02): 0.357
- S223 (b03): 0.536
- S228 (b03): 0.643
- S236 (b03): 0.786
- S25 (b01): 0.286
- S253 (b02): 0.643
- S27 (b01): 0.500
- S303 (b02): 0.643
- S328 (b03): 0.643
- S35 (b03): 0.500
- S36 (b01): 0.286
- S361 (b02): 0.500
- S42 (b01): 0.214
- S425 (pilot): 0.500
- S45 (b02): 0.500
- S458 (pilot): 0.738
- S475 (pilot): 0.722
- S496 (pilot): 0.321
- S505 (pilot): 0.786
- S516 (b03): 0.643
- S52 (b02): 0.643
- S545 (b02): 0.214
- S551 (pilot): 0.643
- S566 (b02): 0.643
- S606 (pilot): 0.786
- S62 (b01): 0.786
- S620 (pilot): 0.500
- S629 (pilot): 0.643
- S631 (b02): 0.643
- S656 (pilot): 0.280

### ablation with the gate's own evaluate()

- remove top 1 (pad): 0.539 ci [0.492, 0.581]
- remove top 3 (pad, counter, water): 0.53 ci [0.486, 0.574]
- remove top 5 (pad, counter, water, board, table): 0.558 ci [0.506, 0.609]
- remove top 10 (pad, counter, water, board, table, slab, ledge, bench, rear, edge): 0.58 ci [0.544, 0.619]

## sentence without lead and state clause

AUROC (this diagnostic's folds) 0.566

### top 20 by held-out effect

- pad: effect +0.0399, weight +3.60
- the pad: effect +0.0399, weight +3.60
- counter: effect -0.0193, weight +0.20
- the counter: effect -0.0193, weight +0.20
- board: effect -0.0179, weight +0.68
- the board: effect -0.0179, weight +0.68
- slab: effect -0.0160, weight +0.82
- the slab: effect -0.0160, weight +0.82
- table: effect -0.0160, weight +1.36
- the table: effect -0.0160, weight +1.36
- height: effect -0.0159, weight +0.35
- desk: effect -0.0147, weight +0.49
- the desk: effect -0.0147, weight +0.49
- water: effect +0.0146, weight +2.30
- ledge: effect +0.0142, weight -2.10
- the ledge: effect +0.0142, weight -2.10
- string: effect +0.0139, weight +2.64
- edge: effect +0.0139, weight -2.48
- rear: effect +0.0132, weight -2.81
- water depth: effect +0.0127, weight +2.15

### per batch (out-of-fold scores pooled within the batch)

- b01: 0.540
- b02: 0.564
- b03: 0.600
- pilot: 0.611

### per structure

- S01 (b03): 0.500
- S06 (b01): 0.524
- S10 (b01): 0.929
- S11 (b01): 0.500
- S13 (b03): 0.643
- S14 (b01): 0.798
- S16 (b01): 0.643
- S203 (b03): 0.643
- S207 (b03): 0.643
- S213 (b02): 0.571
- S22 (b02): 0.611
- S223 (b03): 0.556
- S228 (b03): 0.593
- S236 (b03): 0.786
- S25 (b01): 0.357
- S253 (b02): 0.643
- S27 (b01): 0.524
- S303 (b02): 0.643
- S328 (b03): 0.643
- S35 (b03): 0.643
- S36 (b01): 0.433
- S361 (b02): 0.432
- S42 (b01): 0.214
- S425 (pilot): 0.500
- S45 (b02): 0.500
- S458 (pilot): 0.651
- S475 (pilot): 0.786
- S496 (pilot): 0.321
- S505 (pilot): 0.786
- S516 (b03): 0.643
- S52 (b02): 0.643
- S545 (b02): 0.214
- S551 (pilot): 0.714
- S566 (b02): 0.643
- S606 (pilot): 0.786
- S62 (b01): 0.786
- S620 (pilot): 0.500
- S629 (pilot): 0.571
- S631 (b02): 0.643
- S656 (pilot): 0.311

### ablation with the gate's own evaluate()

- remove top 1 (pad): 0.565 ci [0.518, 0.604]
- remove top 3 (pad, counter, board): 0.574 ci [0.531, 0.614]
- remove top 5 (pad, counter, board, slab, table): 0.608 ci [0.564, 0.654]
- remove top 10 (pad, counter, board, slab, table, height, desk, water, ledge, string): 0.602 ci [0.564, 0.635]
