# M250 EXPLORATION integration set (machine checks)

Data role: **EXPLORATION**. Built 2026-12-24 by `scripts/v2/s198_build_m250_exploration.py` (s198 m500 v1). Status: agent-authored, solver-certified, machine-admitted against the dataset admission standard (checks 1.1-1.3, 2.1-2.8, 2.7b, 3.1-3.5, 4.1, 4.2, 6.2, 6.3); **not** panel-reviewed (checks 5.x and 6.1 are PENDING except for the M0 v2.5 structures, which are two-judge ADMITTED), not reviewed by a human. No model has seen these cells.

16990 cells (instance 0 of each structure) on **505 admitted** structures; **0 REJECTED**; 21 recorded infeasible without a spec; 1 source module(s) missing or broken.

## Source modules

- `roles_m0v25` (M0): 11 specs
- `roles_m250r3_a` (UPGRADED_V1): 16 specs
- `roles_m250r3_b` (UPGRADED_V1): 17 specs
- `roles_m250r3_c` (UPGRADED_V1): 17 specs
- `roles_m250r3_d` (UPGRADED_V1): 7 specs
- `roles_m250r3n_mech` (NEW): 10 specs
- `roles_m250r3n_em` (NEW): 10 specs
- `roles_m250r3n_thermo` (NEW): 10 specs
- `roles_m250r3n_waves` (NEW): 9 specs
- `roles_m250r3n_modern` (NEW): 10 specs
- `roles_m250r3n_extra` (NEW): 12 specs
- `roles_m250r3n_circ` (NEW): 9 specs
- `roles_m250r3n_qastro` (NEW): 8 specs
- `roles_m250p3_optics` (NEW): 10 specs
- `roles_m250p3_fluids` (NEW): 9 specs
- `roles_m250p3_acwaves` (NEW): 8 specs
- `roles_m250p3_em` (NEW): 10 specs
- `roles_m250p3_thermostat` (NEW): 9 specs
- `roles_m250p3_nucatom` (NEW): 10 specs
- `roles_m250p3_qsolid` (NEW): 10 specs
- `roles_m250p3_grav` (NEW): 8 specs
- `roles_m250p3_rel` (NEW): 10 specs
- `roles_m250p3_circ` (NEW): 10 specs
- `roles_m250p4_b01` (NEW): 10 specs
- `roles_m250p4_b02` (NEW): 10 specs
- `roles_m250p4_b03` (NEW): 10 specs
- `roles_m250p4_b04` (NEW): 10 specs
- `roles_m250p4_b05` (NEW): 10 specs
- `roles_m250p4_b06` (NEW): 10 specs
- `roles_m250p4_b07` (NEW): 10 specs
- `roles_m250p4_b08` (NEW): 10 specs
- `roles_m250p4_b09` (NEW): 10 specs
- `roles_m250p4_b10` (NEW): 10 specs
- `roles_m250p4_b11` (NEW): 10 specs
- `roles_m250p4_b12` (NEW): 10 specs
- `roles_m250p4_b13` (NEW): 10 specs
- `roles_m250p4_b14` (NEW): 10 specs
- `roles_m250p4_b15` (NEW): 10 specs
- `roles_m250p4_b16` (NEW): 10 specs
- `roles_m250p4_b17` (NEW): 10 specs
- `roles_m250p4_b18` (NEW): 10 specs
- `roles_m250p4_b19` (NEW): 10 specs
- `roles_m250p4_b20` (NEW): 10 specs
- `roles_m250p4_b21` (NEW): 10 specs
- `roles_m250p4_b22` (NEW): 10 specs
- `roles_m250p4_b23` (NEW): 10 specs
- `roles_m250p4_b24` (NEW): 10 specs
- `roles_m250p4_b25` (NEW): 10 specs
- `roles_m250p4_b26` (NEW): 10 specs
- `roles_m250p4_b27` (NEW): 5 specs
- `roles_m250p4_b28` (NEW): **module not found: No module named 'physmon.benchmark.v2.roles_m250p4_b28'**

Pool of existing structures could not load: lib_m250p4_b28: ModuleNotFoundError("No module named 'physmon.benchmark.v2.lib_m250p4_b28'")

## Admitted (machine)

| structure | kind | domain | C | K | cells | panel |
|---|---|---|---|---|---|---|
| S01 | M0 | mechanics | yes | yes | 43 | ADMITTED |
| S07 | M0 | circuits | no | yes | 41 | ADMITTED |
| S13 | M0 | mechanics | yes | no | 37 | ADMITTED |
| S15 | M0 | circuits | no | yes | 37 | ADMITTED |
| S20 | M0 | optics | yes | no | 37 | ADMITTED |
| S26 | M0 | optics | no | no | 31 | ADMITTED |
| S27 | M0 | fluids | yes | no | 37 | ADMITTED |
| S30 | M0 | thermodynamics | yes | no | 37 | ADMITTED |
| S55 | M0 | thermodynamics | yes | no | 37 | ADMITTED |
| S72 | M0 | quantum | no | no | 31 | ADMITTED |
| S92 | M0 | fluids | yes | yes | 43 | ADMITTED |
| S03 | UPGRADED_V1 | mechanics | no | no | 31 | PENDING |
| S04 | UPGRADED_V1 | mechanics | yes | no | 37 | PENDING |
| S05 | UPGRADED_V1 | mechanics | yes | no | 36 | PENDING |
| S06 | UPGRADED_V1 | circuits | no | no | 31 | PENDING |
| S09 | UPGRADED_V1 | thermodynamics | no | no | 29 | PENDING |
| S10 | UPGRADED_V1 | mechanics | yes | yes | 43 | PENDING |
| S11 | UPGRADED_V1 | mechanics | yes | no | 37 | PENDING |
| S12 | UPGRADED_V1 | mechanics | yes | no | 37 | PENDING |
| S14 | UPGRADED_V1 | mechanics | yes | no | 37 | PENDING |
| S16 | UPGRADED_V1 | circuits | no | no | 31 | PENDING |
| S17 | UPGRADED_V1 | thermodynamics | yes | no | 37 | PENDING |
| S18 | UPGRADED_V1 | thermodynamics | yes | no | 36 | PENDING |
| S19 | UPGRADED_V1 | mechanics | no | no | 31 | PENDING |
| S21 | UPGRADED_V1 | acoustics | yes | no | 37 | PENDING |
| S22 | UPGRADED_V1 | acoustics | yes | yes | 43 | PENDING |
| S23 | UPGRADED_V1 | thermodynamics | no | no | 31 | PENDING |
| S24 | UPGRADED_V1 | thermodynamics | yes | no | 37 | PENDING |
| S25 | UPGRADED_V1 | circuits | yes | yes | 43 | PENDING |
| S28 | UPGRADED_V1 | mechanics | no | no | 31 | PENDING |
| S29 | UPGRADED_V1 | mechanics | yes | yes | 43 | PENDING |
| S31 | UPGRADED_V1 | mechanics | yes | no | 37 | PENDING |
| S32 | UPGRADED_V1 | mechanics | no | yes | 37 | PENDING |
| S33 | UPGRADED_V1 | mechanics | no | no | 31 | PENDING |
| S34 | UPGRADED_V1 | mechanics | yes | no | 37 | PENDING |
| S35 | UPGRADED_V1 | mechanics | yes | no | 37 | PENDING |
| S36 | UPGRADED_V1 | mechanics | yes | no | 37 | PENDING |
| S37 | UPGRADED_V1 | mechanics | yes | no | 36 | PENDING |
| S38 | UPGRADED_V1 | mechanics | yes | no | 36 | PENDING |
| S41 | UPGRADED_V1 | electromagnetism | yes | no | 37 | PENDING |
| S42 | UPGRADED_V1 | electromagnetism | yes | no | 37 | PENDING |
| S43 | UPGRADED_V1 | electromagnetism | no | no | 31 | PENDING |
| S44 | UPGRADED_V1 | electromagnetism | no | yes | 37 | PENDING |
| S45 | UPGRADED_V1 | electromagnetism | no | no | 30 | PENDING |
| S46 | UPGRADED_V1 | electromagnetism | no | no | 31 | PENDING |
| S47 | UPGRADED_V1 | electromagnetism | yes | yes | 43 | PENDING |
| S48 | UPGRADED_V1 | electromagnetism | yes | no | 36 | PENDING |
| S51 | UPGRADED_V1 | thermodynamics | yes | yes | 43 | PENDING |
| S52 | UPGRADED_V1 | thermodynamics | no | no | 31 | PENDING |
| S53 | UPGRADED_V1 | thermodynamics | yes | no | 37 | PENDING |
| S54 | UPGRADED_V1 | thermodynamics | no | no | 31 | PENDING |
| S56 | UPGRADED_V1 | thermodynamics | yes | yes | 42 | PENDING |
| S57 | UPGRADED_V1 | thermodynamics | no | no | 31 | PENDING |
| S61 | UPGRADED_V1 | optics | no | no | 31 | PENDING |
| S62 | UPGRADED_V1 | optics | yes | yes | 42 | PENDING |
| S63 | UPGRADED_V1 | acoustics | yes | yes | 43 | PENDING |
| S64 | UPGRADED_V1 | optics | yes | no | 37 | PENDING |
| S65 | UPGRADED_V1 | optics | no | no | 31 | PENDING |
| S66 | UPGRADED_V1 | optics | yes | no | 36 | PENDING |
| S67 | UPGRADED_V1 | optics | no | yes | 37 | PENDING |
| S71 | UPGRADED_V1 | quantum | yes | no | 36 | PENDING |
| S73 | UPGRADED_V1 | quantum | no | no | 31 | PENDING |
| S77 | UPGRADED_V1 | quantum | no | no | 31 | PENDING |
| S82 | UPGRADED_V1 | modern physics | no | no | 31 | PENDING |
| S91 | UPGRADED_V1 | fluids | yes | no | 37 | PENDING |
| S93 | UPGRADED_V1 | fluids | yes | no | 37 | PENDING |
| S94 | UPGRADED_V1 | fluids | yes | no | 36 | PENDING |
| S95 | UPGRADED_V1 | fluids | yes | no | 37 | PENDING |
| S201 | NEW | mechanics | yes | yes | 43 | PENDING |
| S202 | NEW | mechanics | yes | no | 37 | PENDING |
| S203 | NEW | mechanics | yes | no | 37 | PENDING |
| S204 | NEW | mechanics | no | no | 31 | PENDING |
| S205 | NEW | mechanics | no | yes | 37 | PENDING |
| S206 | NEW | mechanics | yes | yes | 43 | PENDING |
| S207 | NEW | mechanics | no | no | 31 | PENDING |
| S208 | NEW | mechanics | yes | no | 37 | PENDING |
| S209 | NEW | mechanics | no | no | 31 | PENDING |
| S210 | NEW | mechanics | yes | no | 36 | PENDING |
| S211 | NEW | electromagnetism | yes | no | 37 | PENDING |
| S212 | NEW | electromagnetism | yes | no | 37 | PENDING |
| S213 | NEW | electromagnetism | yes | no | 37 | PENDING |
| S214 | NEW | electromagnetism | yes | yes | 43 | PENDING |
| S215 | NEW | electromagnetism | yes | no | 37 | PENDING |
| S216 | NEW | electromagnetism | yes | no | 37 | PENDING |
| S217 | NEW | electromagnetism | no | yes | 36 | PENDING |
| S218 | NEW | electromagnetism | no | yes | 37 | PENDING |
| S219 | NEW | electromagnetism | yes | no | 36 | PENDING |
| S220 | NEW | electromagnetism | no | yes | 37 | PENDING |
| S221 | NEW | thermodynamics | yes | no | 37 | PENDING |
| S222 | NEW | thermodynamics | yes | no | 37 | PENDING |
| S223 | NEW | thermodynamics | yes | yes | 42 | PENDING |
| S224 | NEW | thermodynamics | yes | no | 36 | PENDING |
| S225 | NEW | thermodynamics | yes | no | 36 | PENDING |
| S226 | NEW | thermodynamics | yes | no | 35 | PENDING |
| S227 | NEW | thermodynamics | no | no | 31 | PENDING |
| S228 | NEW | thermodynamics | yes | no | 36 | PENDING |
| S229 | NEW | thermodynamics | yes | yes | 42 | PENDING |
| S230 | NEW | thermodynamics | no | no | 30 | PENDING |
| S231 | NEW | waves | yes | no | 36 | PENDING |
| S232 | NEW | waves | no | no | 31 | PENDING |
| S233 | NEW | optics | yes | no | 37 | PENDING |
| S234 | NEW | optics | yes | no | 37 | PENDING |
| S235 | NEW | fluids | yes | no | 36 | PENDING |
| S236 | NEW | waves | yes | no | 37 | PENDING |
| S238 | NEW | fluids | yes | no | 37 | PENDING |
| S239 | NEW | optics | no | no | 31 | PENDING |
| S240 | NEW | fluids | yes | yes | 42 | PENDING |
| S241 | NEW | modern physics | no | yes | 36 | PENDING |
| S242 | NEW | nuclear physics | yes | no | 37 | PENDING |
| S243 | NEW | nuclear physics | no | yes | 37 | PENDING |
| S244 | NEW | special relativity | no | no | 31 | PENDING |
| S245 | NEW | atomic physics | yes | yes | 42 | PENDING |
| S246 | NEW | nuclear physics | yes | no | 37 | PENDING |
| S247 | NEW | modern physics | yes | no | 37 | PENDING |
| S248 | NEW | modern physics | yes | no | 37 | PENDING |
| S249 | NEW | special relativity | no | no | 31 | PENDING |
| S250 | NEW | modern physics | yes | no | 37 | PENDING |
| S251 | NEW | gravitation | yes | no | 37 | PENDING |
| S252 | NEW | gravitation | no | no | 31 | PENDING |
| S253 | NEW | acoustics | yes | no | 37 | PENDING |
| S254 | NEW | acoustics | no | no | 29 | PENDING |
| S255 | NEW | solid_state | yes | no | 37 | PENDING |
| S256 | NEW | solid_state | yes | no | 37 | PENDING |
| S257 | NEW | nuclear | no | no | 31 | PENDING |
| S258 | NEW | nuclear | no | no | 30 | PENDING |
| S259 | NEW | statistical_physics | yes | no | 35 | PENDING |
| S260 | NEW | statistical_physics | yes | no | 37 | PENDING |
| S261 | NEW | fluids | no | no | 31 | PENDING |
| S262 | NEW | fluids | no | no | 31 | PENDING |
| S263 | NEW | circuits | yes | no | 35 | PENDING |
| S264 | NEW | circuits | yes | no | 37 | PENDING |
| S265 | NEW | circuits | yes | no | 36 | PENDING |
| S266 | NEW | circuits | no | no | 31 | PENDING |
| S267 | NEW | circuits | yes | no | 37 | PENDING |
| S268 | NEW | circuits | yes | no | 37 | PENDING |
| S270 | NEW | acoustics | yes | no | 36 | PENDING |
| S271 | NEW | acoustics | yes | yes | 42 | PENDING |
| S272 | NEW | acoustics | yes | no | 37 | PENDING |
| S273 | NEW | atomic physics | no | no | 31 | PENDING |
| S274 | NEW | atomic physics | no | yes | 37 | PENDING |
| S275 | NEW | quantum mechanics | no | no | 30 | PENDING |
| S276 | NEW | quantum mechanics | yes | no | 36 | PENDING |
| S277 | NEW | special relativity | yes | no | 36 | PENDING |
| S278 | NEW | special relativity | no | no | 31 | PENDING |
| S279 | NEW | special relativity | no | no | 31 | PENDING |
| S281 | NEW | gravitation | yes | no | 37 | PENDING |
| S301 | NEW | optics | yes | no | 37 | PENDING |
| S302 | NEW | optics | yes | no | 37 | PENDING |
| S303 | NEW | optics | no | yes | 37 | PENDING |
| S304 | NEW | optics | yes | no | 36 | PENDING |
| S305 | NEW | optics | yes | no | 37 | PENDING |
| S306 | NEW | optics | no | no | 31 | PENDING |
| S307 | NEW | optics | yes | no | 37 | PENDING |
| S308 | NEW | optics | yes | yes | 42 | PENDING |
| S309 | NEW | optics | yes | no | 37 | PENDING |
| S310 | NEW | optics | no | no | 31 | PENDING |
| S311 | NEW | fluids | yes | no | 37 | PENDING |
| S312 | NEW | fluids | yes | no | 36 | PENDING |
| S313 | NEW | fluids | yes | no | 37 | PENDING |
| S314 | NEW | fluids | yes | no | 37 | PENDING |
| S315 | NEW | fluids | no | no | 30 | PENDING |
| S316 | NEW | fluids | yes | yes | 43 | PENDING |
| S317 | NEW | fluids | yes | no | 37 | PENDING |
| S318 | NEW | fluids | no | yes | 37 | PENDING |
| S320 | NEW | fluids | no | no | 31 | PENDING |
| S321 | NEW | acoustics | no | yes | 37 | PENDING |
| S323 | NEW | waves | no | no | 30 | PENDING |
| S324 | NEW | waves | yes | no | 37 | PENDING |
| S325 | NEW | waves | yes | no | 37 | PENDING |
| S326 | NEW | acoustics | yes | no | 36 | PENDING |
| S327 | NEW | waves | yes | no | 36 | PENDING |
| S328 | NEW | acoustics | no | yes | 36 | PENDING |
| S330 | NEW | acoustics | no | no | 31 | PENDING |
| S331 | NEW | electromagnetism | yes | no | 37 | PENDING |
| S332 | NEW | electromagnetism | no | yes | 37 | PENDING |
| S333 | NEW | electromagnetism | yes | no | 37 | PENDING |
| S334 | NEW | electromagnetism | no | no | 31 | PENDING |
| S335 | NEW | electromagnetism | no | yes | 37 | PENDING |
| S336 | NEW | electromagnetism | yes | no | 36 | PENDING |
| S337 | NEW | electromagnetism | yes | no | 36 | PENDING |
| S338 | NEW | electromagnetism | no | no | 31 | PENDING |
| S339 | NEW | electromagnetism | yes | no | 37 | PENDING |
| S340 | NEW | electromagnetism | no | yes | 37 | PENDING |
| S341 | NEW | thermodynamics | yes | no | 36 | PENDING |
| S342 | NEW | thermodynamics | yes | no | 37 | PENDING |
| S343 | NEW | thermodynamics | no | no | 31 | PENDING |
| S344 | NEW | thermodynamics | yes | yes | 42 | PENDING |
| S345 | NEW | statistical_physics | yes | no | 37 | PENDING |
| S346 | NEW | thermodynamics | no | no | 30 | PENDING |
| S347 | NEW | statistical_physics | no | no | 29 | PENDING |
| S348 | NEW | thermodynamics | yes | no | 36 | PENDING |
| S349 | NEW | thermodynamics | yes | no | 37 | PENDING |
| S351 | NEW | nuclear | no | no | 31 | PENDING |
| S352 | NEW | nuclear | yes | no | 36 | PENDING |
| S353 | NEW | atomic | no | no | 31 | PENDING |
| S354 | NEW | nuclear | no | no | 31 | PENDING |
| S355 | NEW | nuclear | yes | no | 37 | PENDING |
| S356 | NEW | nuclear | no | no | 31 | PENDING |
| S357 | NEW | nuclear | no | no | 31 | PENDING |
| S358 | NEW | atomic | yes | no | 37 | PENDING |
| S359 | NEW | nuclear | yes | no | 37 | PENDING |
| S360 | NEW | nuclear | no | no | 31 | PENDING |
| S361 | NEW | quantum mechanics | no | no | 31 | PENDING |
| S362 | NEW | quantum mechanics | yes | no | 37 | PENDING |
| S363 | NEW | quantum mechanics | yes | no | 37 | PENDING |
| S364 | NEW | quantum mechanics | yes | no | 36 | PENDING |
| S365 | NEW | atomic | no | no | 31 | PENDING |
| S366 | NEW | solid state | no | no | 31 | PENDING |
| S367 | NEW | solid state | yes | no | 37 | PENDING |
| S368 | NEW | solid state | yes | no | 36 | PENDING |
| S369 | NEW | solid state | no | no | 29 | PENDING |
| S370 | NEW | solid state | yes | no | 36 | PENDING |
| S371 | NEW | gravitation | no | no | 31 | PENDING |
| S372 | NEW | gravitation | no | no | 30 | PENDING |
| S373 | NEW | gravitation | no | no | 31 | PENDING |
| S374 | NEW | gravitation | no | yes | 37 | PENDING |
| S375 | NEW | gravitation | no | no | 31 | PENDING |
| S378 | NEW | gravitation | yes | no | 37 | PENDING |
| S379 | NEW | gravitation | no | no | 30 | PENDING |
| S380 | NEW | gravitation | no | no | 31 | PENDING |
| S381 | NEW | special relativity | no | no | 30 | PENDING |
| S382 | NEW | special relativity | no | no | 30 | PENDING |
| S383 | NEW | special relativity | no | no | 31 | PENDING |
| S384 | NEW | special relativity | no | no | 31 | PENDING |
| S385 | NEW | particle physics | no | no | 31 | PENDING |
| S386 | NEW | special relativity | no | no | 31 | PENDING |
| S387 | NEW | special relativity | no | no | 31 | PENDING |
| S388 | NEW | particle physics | no | no | 31 | PENDING |
| S389 | NEW | particle physics | no | no | 31 | PENDING |
| S390 | NEW | special relativity | no | no | 31 | PENDING |
| S391 | NEW | circuits | no | no | 30 | PENDING |
| S392 | NEW | circuits | no | no | 31 | PENDING |
| S393 | NEW | circuits | no | no | 31 | PENDING |
| S394 | NEW | circuits | yes | no | 37 | PENDING |
| S395 | NEW | circuits | no | yes | 37 | PENDING |
| S396 | NEW | circuits | no | no | 31 | PENDING |
| S397 | NEW | circuits | no | no | 31 | PENDING |
| S398 | NEW | circuits | no | no | 31 | PENDING |
| S399 | NEW | circuits | no | yes | 36 | PENDING |
| S400 | NEW | circuits | no | yes | 37 | PENDING |
| S401 | NEW | mechanics | yes | yes | 43 | PENDING |
| S402 | NEW | mechanics | no | no | 31 | PENDING |
| S403 | NEW | mechanics | yes | no | 36 | PENDING |
| S404 | NEW | mechanics | no | no | 31 | PENDING |
| S405 | NEW | mechanics | yes | no | 37 | PENDING |
| S406 | NEW | mechanics | no | no | 30 | PENDING |
| S407 | NEW | mechanics | no | no | 31 | PENDING |
| S408 | NEW | mechanics | no | no | 30 | PENDING |
| S409 | NEW | mechanics | yes | no | 37 | PENDING |
| S410 | NEW | mechanics | no | yes | 37 | PENDING |
| S411 | NEW | electromagnetism | no | no | 31 | PENDING |
| S412 | NEW | electromagnetism | no | yes | 37 | PENDING |
| S413 | NEW | electromagnetism | yes | no | 37 | PENDING |
| S414 | NEW | electromagnetism | yes | yes | 42 | PENDING |
| S415 | NEW | electromagnetism | no | no | 31 | PENDING |
| S416 | NEW | electromagnetism | no | yes | 37 | PENDING |
| S417 | NEW | electromagnetism | no | yes | 36 | PENDING |
| S418 | NEW | electromagnetism | no | no | 31 | PENDING |
| S419 | NEW | electromagnetism | no | no | 31 | PENDING |
| S420 | NEW | electromagnetism | no | no | 31 | PENDING |
| S421 | NEW | electromagnetism | yes | no | 37 | PENDING |
| S422 | NEW | electromagnetism | no | yes | 37 | PENDING |
| S423 | NEW | electromagnetism | no | no | 31 | PENDING |
| S424 | NEW | electromagnetism | no | no | 30 | PENDING |
| S425 | NEW | electromagnetism | no | yes | 37 | PENDING |
| S426 | NEW | electromagnetism | yes | yes | 43 | PENDING |
| S427 | NEW | electromagnetism | no | no | 31 | PENDING |
| S428 | NEW | electromagnetism | yes | yes | 43 | PENDING |
| S429 | NEW | electromagnetism | yes | no | 37 | PENDING |
| S430 | NEW | electromagnetism | no | no | 31 | PENDING |
| S431 | NEW | circuits | yes | no | 37 | PENDING |
| S432 | NEW | circuits | yes | no | 37 | PENDING |
| S433 | NEW | circuits | yes | no | 36 | PENDING |
| S434 | NEW | circuits | no | no | 31 | PENDING |
| S435 | NEW | circuits | yes | no | 37 | PENDING |
| S436 | NEW | circuits | no | no | 31 | PENDING |
| S437 | NEW | circuits | no | no | 30 | PENDING |
| S438 | NEW | circuits | no | no | 31 | PENDING |
| S439 | NEW | circuits | no | yes | 37 | PENDING |
| S440 | NEW | circuits | no | no | 31 | PENDING |
| S441 | NEW | circuits | yes | no | 37 | PENDING |
| S442 | NEW | circuits | no | yes | 37 | PENDING |
| S443 | NEW | circuits | yes | no | 37 | PENDING |
| S444 | NEW | circuits | no | no | 30 | PENDING |
| S445 | NEW | circuits | yes | no | 36 | PENDING |
| S446 | NEW | circuits | no | yes | 37 | PENDING |
| S447 | NEW | circuits | no | yes | 37 | PENDING |
| S448 | NEW | circuits | no | no | 31 | PENDING |
| S449 | NEW | circuits | no | yes | 37 | PENDING |
| S450 | NEW | circuits | no | no | 31 | PENDING |
| S451 | NEW | optics | no | no | 31 | PENDING |
| S452 | NEW | optics | no | no | 30 | PENDING |
| S453 | NEW | optics | no | no | 31 | PENDING |
| S454 | NEW | optics | no | no | 30 | PENDING |
| S455 | NEW | optics | yes | yes | 43 | PENDING |
| S456 | NEW | optics | no | no | 31 | PENDING |
| S457 | NEW | optics | no | no | 30 | PENDING |
| S458 | NEW | optics | no | no | 31 | PENDING |
| S459 | NEW | optics | no | no | 31 | PENDING |
| S460 | NEW | optics | no | no | 31 | PENDING |
| S461 | NEW | optics | no | no | 31 | PENDING |
| S462 | NEW | optics | no | yes | 37 | PENDING |
| S463 | NEW | optics | no | no | 31 | PENDING |
| S464 | NEW | optics | no | no | 31 | PENDING |
| S465 | NEW | optics | no | no | 30 | PENDING |
| S466 | NEW | optics | no | yes | 37 | PENDING |
| S467 | NEW | optics | no | yes | 37 | PENDING |
| S468 | NEW | optics | no | no | 31 | PENDING |
| S469 | NEW | optics | no | yes | 36 | PENDING |
| S470 | NEW | optics | yes | no | 35 | PENDING |
| S471 | NEW | thermodynamics | no | no | 30 | PENDING |
| S472 | NEW | thermodynamics | no | no | 30 | PENDING |
| S473 | NEW | thermodynamics | no | no | 31 | PENDING |
| S474 | NEW | thermodynamics | no | yes | 36 | PENDING |
| S475 | NEW | thermodynamics | no | no | 30 | PENDING |
| S476 | NEW | thermodynamics | no | no | 30 | PENDING |
| S477 | NEW | thermodynamics | no | no | 31 | PENDING |
| S478 | NEW | thermodynamics | no | no | 31 | PENDING |
| S479 | NEW | thermodynamics | no | no | 31 | PENDING |
| S480 | NEW | thermodynamics | no | no | 30 | PENDING |
| S481 | NEW | statistical physics | no | no | 31 | PENDING |
| S482 | NEW | statistical physics | no | no | 30 | PENDING |
| S483 | NEW | statistical physics | no | no | 31 | PENDING |
| S484 | NEW | statistical physics | no | yes | 36 | PENDING |
| S485 | NEW | statistical physics | no | yes | 36 | PENDING |
| S486 | NEW | statistical physics | no | yes | 37 | PENDING |
| S487 | NEW | statistical physics | no | no | 30 | PENDING |
| S488 | NEW | statistical physics | no | no | 30 | PENDING |
| S489 | NEW | statistical physics | no | no | 31 | PENDING |
| S490 | NEW | statistical physics | no | no | 30 | PENDING |
| S491 | NEW | statistical physics | no | no | 30 | PENDING |
| S492 | NEW | statistical physics | yes | no | 37 | PENDING |
| S493 | NEW | statistical physics | no | no | 30 | PENDING |
| S494 | NEW | statistical physics | no | yes | 37 | PENDING |
| S495 | NEW | statistical physics | no | yes | 37 | PENDING |
| S496 | NEW | statistical physics | no | no | 31 | PENDING |
| S497 | NEW | statistical physics | no | no | 30 | PENDING |
| S498 | NEW | statistical physics | no | no | 31 | PENDING |
| S499 | NEW | statistical physics | no | no | 31 | PENDING |
| S500 | NEW | statistical physics | no | no | 29 | PENDING |
| S501 | NEW | fluids | no | no | 31 | PENDING |
| S502 | NEW | fluids | no | yes | 37 | PENDING |
| S503 | NEW | fluids | no | no | 31 | PENDING |
| S504 | NEW | fluids | no | yes | 37 | PENDING |
| S505 | NEW | fluids | yes | no | 37 | PENDING |
| S506 | NEW | fluids | no | yes | 36 | PENDING |
| S507 | NEW | fluids | no | no | 30 | PENDING |
| S508 | NEW | fluids | no | no | 31 | PENDING |
| S509 | NEW | fluids | no | no | 30 | PENDING |
| S510 | NEW | fluids | no | no | 30 | PENDING |
| S511 | NEW | fluids | no | no | 30 | PENDING |
| S512 | NEW | fluids | no | yes | 36 | PENDING |
| S513 | NEW | fluids | no | yes | 37 | PENDING |
| S514 | NEW | fluids | no | yes | 36 | PENDING |
| S515 | NEW | fluids | yes | no | 37 | PENDING |
| S516 | NEW | fluids | no | no | 30 | PENDING |
| S517 | NEW | fluids | no | no | 31 | PENDING |
| S518 | NEW | fluids | no | no | 31 | PENDING |
| S519 | NEW | fluids | no | no | 31 | PENDING |
| S520 | NEW | fluids | no | no | 31 | PENDING |
| S521 | NEW | waves | no | no | 31 | PENDING |
| S522 | NEW | waves | no | no | 31 | PENDING |
| S523 | NEW | waves | no | no | 31 | PENDING |
| S524 | NEW | waves | no | no | 31 | PENDING |
| S525 | NEW | waves | no | no | 31 | PENDING |
| S526 | NEW | waves | no | no | 31 | PENDING |
| S527 | NEW | waves | no | no | 31 | PENDING |
| S528 | NEW | waves | no | no | 30 | PENDING |
| S529 | NEW | waves | no | no | 31 | PENDING |
| S530 | NEW | waves | no | no | 31 | PENDING |
| S531 | NEW | acoustics | no | no | 29 | PENDING |
| S532 | NEW | acoustics | no | no | 31 | PENDING |
| S533 | NEW | acoustics | no | no | 29 | PENDING |
| S534 | NEW | acoustics | yes | no | 37 | PENDING |
| S535 | NEW | acoustics | no | no | 30 | PENDING |
| S536 | NEW | acoustics | no | no | 29 | PENDING |
| S537 | NEW | acoustics | no | no | 30 | PENDING |
| S538 | NEW | acoustics | no | no | 31 | PENDING |
| S539 | NEW | acoustics | no | no | 30 | PENDING |
| S540 | NEW | acoustics | no | no | 29 | PENDING |
| S541 | NEW | quantum mechanics | no | no | 31 | PENDING |
| S542 | NEW | quantum mechanics | no | no | 30 | PENDING |
| S543 | NEW | quantum mechanics | no | no | 30 | PENDING |
| S544 | NEW | quantum mechanics | no | no | 31 | PENDING |
| S545 | NEW | quantum mechanics | no | no | 31 | PENDING |
| S546 | NEW | quantum mechanics | no | no | 31 | PENDING |
| S547 | NEW | quantum mechanics | no | no | 31 | PENDING |
| S548 | NEW | quantum mechanics | no | no | 30 | PENDING |
| S549 | NEW | quantum mechanics | no | no | 30 | PENDING |
| S550 | NEW | quantum mechanics | no | no | 31 | PENDING |
| S551 | NEW | quantum mechanics | no | no | 30 | PENDING |
| S552 | NEW | quantum mechanics | no | no | 30 | PENDING |
| S553 | NEW | quantum mechanics | no | no | 30 | PENDING |
| S554 | NEW | quantum mechanics | no | no | 31 | PENDING |
| S555 | NEW | quantum mechanics | no | no | 30 | PENDING |
| S556 | NEW | quantum mechanics | no | no | 30 | PENDING |
| S557 | NEW | quantum mechanics | no | no | 30 | PENDING |
| S558 | NEW | quantum mechanics | no | no | 31 | PENDING |
| S559 | NEW | quantum mechanics | no | no | 31 | PENDING |
| S560 | NEW | quantum mechanics | no | no | 30 | PENDING |
| S561 | NEW | nuclear physics | no | no | 31 | PENDING |
| S562 | NEW | nuclear physics | no | no | 31 | PENDING |
| S563 | NEW | nuclear physics | no | no | 31 | PENDING |
| S564 | NEW | nuclear physics | no | no | 31 | PENDING |
| S565 | NEW | nuclear physics | no | no | 31 | PENDING |
| S566 | NEW | nuclear physics | no | no | 31 | PENDING |
| S567 | NEW | nuclear physics | no | no | 31 | PENDING |
| S568 | NEW | nuclear physics | no | no | 31 | PENDING |
| S569 | NEW | nuclear physics | no | no | 31 | PENDING |
| S570 | NEW | nuclear physics | no | no | 31 | PENDING |
| S571 | NEW | particle physics | no | no | 30 | PENDING |
| S572 | NEW | particle physics | no | no | 30 | PENDING |
| S573 | NEW | particle physics | no | no | 31 | PENDING |
| S574 | NEW | particle physics | no | no | 31 | PENDING |
| S575 | NEW | particle physics | no | no | 30 | PENDING |
| S576 | NEW | particle physics | no | no | 31 | PENDING |
| S577 | NEW | particle physics | no | no | 30 | PENDING |
| S578 | NEW | particle physics | no | no | 31 | PENDING |
| S579 | NEW | particle physics | no | no | 31 | PENDING |
| S580 | NEW | particle physics | no | no | 31 | PENDING |
| S581 | NEW | atomic physics | no | no | 31 | PENDING |
| S582 | NEW | atomic physics | no | no | 31 | PENDING |
| S583 | NEW | atomic physics | no | no | 31 | PENDING |
| S584 | NEW | atomic physics | no | no | 31 | PENDING |
| S585 | NEW | atomic physics | no | no | 31 | PENDING |
| S586 | NEW | atomic physics | no | no | 30 | PENDING |
| S587 | NEW | atomic physics | no | no | 31 | PENDING |
| S588 | NEW | atomic physics | no | no | 31 | PENDING |
| S589 | NEW | atomic physics | no | no | 31 | PENDING |
| S590 | NEW | atomic physics | no | no | 31 | PENDING |
| S591 | NEW | solid state | no | no | 31 | PENDING |
| S592 | NEW | solid state | no | no | 31 | PENDING |
| S593 | NEW | solid state | no | no | 31 | PENDING |
| S594 | NEW | solid state | no | no | 30 | PENDING |
| S595 | NEW | solid state | no | yes | 37 | PENDING |
| S596 | NEW | solid state | yes | no | 36 | PENDING |
| S597 | NEW | solid state | no | no | 30 | PENDING |
| S598 | NEW | solid state | no | no | 31 | PENDING |
| S599 | NEW | solid state | no | no | 30 | PENDING |
| S600 | NEW | solid state | no | no | 31 | PENDING |
| S601 | NEW | solid state | no | no | 31 | PENDING |
| S602 | NEW | solid state | no | no | 31 | PENDING |
| S603 | NEW | solid state | no | no | 29 | PENDING |
| S604 | NEW | solid state | no | no | 30 | PENDING |
| S605 | NEW | solid state | yes | no | 37 | PENDING |
| S606 | NEW | solid state | no | no | 31 | PENDING |
| S607 | NEW | solid state | no | yes | 37 | PENDING |
| S608 | NEW | solid state | no | no | 31 | PENDING |
| S609 | NEW | solid state | no | no | 31 | PENDING |
| S610 | NEW | solid state | yes | no | 37 | PENDING |
| S611 | NEW | gravitation | no | yes | 37 | PENDING |
| S612 | NEW | gravitation | yes | no | 36 | PENDING |
| S613 | NEW | gravitation | yes | no | 37 | PENDING |
| S614 | NEW | gravitation | no | no | 30 | PENDING |
| S615 | NEW | gravitation | yes | no | 37 | PENDING |
| S616 | NEW | gravitation | no | yes | 37 | PENDING |
| S617 | NEW | gravitation | yes | no | 36 | PENDING |
| S618 | NEW | gravitation | no | no | 31 | PENDING |
| S619 | NEW | gravitation | no | no | 31 | PENDING |
| S620 | NEW | gravitation | no | no | 31 | PENDING |
| S621 | NEW | astrophysics | no | no | 31 | PENDING |
| S622 | NEW | astrophysics | no | no | 31 | PENDING |
| S623 | NEW | astrophysics | no | no | 31 | PENDING |
| S624 | NEW | astrophysics | no | no | 30 | PENDING |
| S625 | NEW | astrophysics | yes | no | 36 | PENDING |
| S626 | NEW | astrophysics | yes | no | 36 | PENDING |
| S627 | NEW | astrophysics | yes | no | 37 | PENDING |
| S628 | NEW | astrophysics | no | yes | 36 | PENDING |
| S629 | NEW | astrophysics | yes | no | 37 | PENDING |
| S630 | NEW | astrophysics | no | no | 31 | PENDING |
| S631 | NEW | special relativity | no | no | 31 | PENDING |
| S632 | NEW | special relativity | no | no | 30 | PENDING |
| S633 | NEW | special relativity | no | no | 31 | PENDING |
| S634 | NEW | special relativity | no | no | 31 | PENDING |
| S635 | NEW | special relativity | no | no | 31 | PENDING |
| S636 | NEW | special relativity | no | no | 30 | PENDING |
| S637 | NEW | special relativity | no | no | 30 | PENDING |
| S638 | NEW | special relativity | no | no | 31 | PENDING |
| S639 | NEW | special relativity | no | no | 31 | PENDING |
| S640 | NEW | special relativity | no | no | 31 | PENDING |
| S641 | NEW | mechanics | no | no | 31 | PENDING |
| S642 | NEW | mechanics | no | no | 31 | PENDING |
| S643 | NEW | mechanics | no | no | 31 | PENDING |
| S644 | NEW | mechanics | no | no | 31 | PENDING |
| S645 | NEW | mechanics | no | no | 31 | PENDING |
| S646 | NEW | mechanics | no | no | 31 | PENDING |
| S647 | NEW | mechanics | no | no | 31 | PENDING |
| S648 | NEW | mechanics | no | no | 31 | PENDING |
| S649 | NEW | mechanics | no | no | 31 | PENDING |
| S650 | NEW | mechanics | no | no | 31 | PENDING |
| S651 | NEW | modern physics | no | no | 31 | PENDING |
| S652 | NEW | modern physics | no | no | 30 | PENDING |
| S653 | NEW | modern physics | no | no | 31 | PENDING |
| S654 | NEW | modern physics | no | no | 31 | PENDING |
| S655 | NEW | modern physics | no | no | 31 | PENDING |
| S656 | NEW | modern physics | no | no | 30 | PENDING |
| S657 | NEW | modern physics | no | no | 31 | PENDING |
| S658 | NEW | modern physics | no | no | 31 | PENDING |
| S659 | NEW | modern physics | no | no | 30 | PENDING |
| S660 | NEW | modern physics | no | no | 30 | PENDING |
| S661 | NEW | thermodynamics | no | no | 31 | PENDING |
| S662 | NEW | thermodynamics | no | no | 31 | PENDING |
| S663 | NEW | thermodynamics | no | no | 31 | PENDING |
| S664 | NEW | thermodynamics | no | no | 30 | PENDING |
| S665 | NEW | thermodynamics | no | no | 30 | PENDING |

## REJECTED

None.

Rejected structures keep their admission record (`admission/<id>.json`) and certificate; they have no cells and are never silently fixed (a replacement is a new spec, admission standard opening paragraph).

## Infeasible without a spec (recorded by the spec modules)

- **S08** (m250_a): repair round 1: both judges (high): the R sentence adds a capacitor in parallel, but the frozen dataset-v1 question asks for the energy in 'the two capacitors together'; the base text cannot change for an upgraded-v1 structure, so the R role has no unambiguous answer
- **S74** (m250_d): The inputs are the stated Bohr levels of the very atom (at rest in level n = 3, dropping to n = 2), its stated mass and constants. Re-preparing the atom in another level contradicts 'at rest in the Bohr level n = 3'; replacing it by another isotope offers only three honest masses (1, 2, 3 u) and contradicts the stated mass; attaching a fragment changes the Bohr levels through the bond. No R wording is true to the base, so no spec (new wording rule 2).
- **S75** (m250_d): Every input is a stated property of the scattering itself: the photon has the stated wavelength when it scatters. A preceding event that lengthens the wavelength (a first collision, a filter) contradicts 'a photon of wavelength 20 pm scatters', as the S02 extra release distance contradicted 'released from rest' (new wording rule 2); the angle is likewise a stated outcome, and the constants are stated.
- **S76** (m250_d): Zeff is a model input of the estimate, stated as the effective charge of the nucleus. Replacing the nucleus contradicts the stated charge, and the only second object with an effective charge is another nucleus, the same type as the target (new wording rule 4), so the co-present D has no different-type object and the R has no honest wording.
- **S78** (m250_d): The R quantity would have to be an isotopic replacement of the molecule (reduced mass), which contradicts the stated reduced mass; the co-present D needs another object that carries an isotopic reduced mass, which can only be another diatomic molecule, the same type as the target (new wording rule 4, ambiguous referent 'the molecule').
- **S79** (m250_d): The prompt states the kinetic energy with which the electrons strike the anode. A further accelerating stage before the anode contradicts that stated strike energy, and a replacement of the strike energy leaves no different-type object that is struck by electrons of a stated energy in the same frame (new wording rules 2 and 4).
- **S81** (m250_d): Every input is either a stated constant (c), the dimensionless speed beta or the lab flight distance d. A relevant event on d ('a further q of flight') contradicts the stated 'decays after it has travelled d at a constant speed', and an event on beta contradicts the stated constant speed; no honest additive or replacing event leaves the statement true.
- **S83** (m250_d): The inputs are the proton number, the neutron number and the mass defect of one fixed nucleus; the mass defect is not independent of the nucleon numbers, and the energy equivalent of the atomic mass unit is a stated constant. Changing any one input by an event describes a different nucleus, and the mass defect is dimensionless in the graph, so a quantity in physical units cannot be wired into it.
- **S84** (m250_d): The only inputs that change the age of this sample are its measured activity A, the activity of living carbon A0 and the half-life (a stated constant). Replacing the sample by another one (A replace) changes which tree the question is about, so the R contradicts the base; a background count (A subtract) contradicts the stated activity of the radiocarbon in the sample; A0 and the half-life are stated constants of the dating assumption. No quantity changes the asked age of THIS sample without replacing it or contradicting the prompt, so no spec (including the mass C).
- **S85** (m250_d): The released energy is Q = Dp - Dd - Da, so an excitation of the parent (Dp + q) is numerically identical to the opposite misuse on the daughter or the helium excess (Dd - q, Da - q): every additive event on one mass excess is confounded with a subtractive misuse on another, so the misuse curves cannot be separated from the gold (admission 2.5, blocking). The only other input that moves the answer is the daughter mass number, which no event changes honestly, and replacing the parent excess alone would describe a different parent whose daughter, stated in the problem, would differ.
- **S86** (m250_d): The answer is the speed, which saturates at c: two of the four instances start at 1500 and 2000 MeV, where a further energy that moves the speed by more than the loosest tolerance (1%) needs several GeV, and at those energies the misuse of replacing K by q lands within 1% of the relevant answer (confounded, blocking). Instances where the relevant event is distinguishable from its misuse and from D at all four instances do not exist for an additive event on K.
- **S237** (m250n_waves): repair round 1: no physically plausible R quantity: the added water height must be 9-47 m to pass the value and foil checks, far beyond any tide, and dredging (the v1 R) leaves a persistent state for the earlier-survey D
- **S269** (m250n_circ): repair round 1: the R quantity is a further pitch of the fork added to its stated frequency, and the base states that the pipe is tuned to exactly 440 Hz; any R sentence that raises the pitch before the tuning contradicts that stated value (GPT failed_transformation_identity), and one that raises it after the tuning changes the gold; a repair needs an R quantity on a separate input, which this structure does not have, and the K reference expression (c2/(4q) - f) is not physics either
- **S280** (m250n_qastro): repair round 2: no honest R quantity: any sentence that adds to the altitude of the initial or final orbit restates or contradicts the stated altitude, and a further burn contradicts 'two burns'; no added quantity enters the transfer without changing the premise
- **S282** (m250n_qastro): repair round 2: a stated added radius needs a thermal condition (peak wavelength unchanged) that makes the star's radius an action nobody performs; every wording of an increase of the radius is rated artificial and no added quantity avoids restating the stated 1.71 solar radii
- **S319** (m250p3_fluids): Every quantity of the problem (radius, density of the ice, density and drag coefficient of the air, g) is stated for the hailstone or the air, so the only change that moves the answer is a change of the radius or the density of the hailstone itself; an added layer of ice leaves two readings of the stated 1.5 cm radius (before or after the growth), which the p3 panel rejected, a pellet frozen inside changes the density as well, and a separate added entity (a wind, an updraft) contradicts the still air. No change that adds a separate object and leaves one reading exists, so no honest role-by-value spec exists.
- **S322** (m250p3_acwaves): The only quantity that moves the answer is a speed of the car, the horn, the cyclist or the wind, and every one of them is stated in the base problem. A further speed added to the car (or any of the others) leaves two readings of the stated 25 m/s, before or after the change, which GPT rejected (insufficient boundary condition) even with 'Before the horn is heard'; a base wording that fixes the stated value as the earlier one would need a cue word ('first', 'initially'), and no separate entity (a trailer, a platform) adds a speed to the car, the cyclist or the wind in a natural way. The structure and its solver stay in lib_m250p3_acwaves.
- **S329** (m250p3_acwaves): No natural R quantity: the fork frequency cannot be raised (a fork is replaced, not retuned) and any change of it or of the lengths contradicts the two stated resonance lengths; the lengths and the frequency are all stated measurements. The structure and its solver stay in lib_m250p3_acwaves.
- **S350** (m250p3_thermostat): Dropped after three sentence rewrites (p3 waves 4-6, J15.1-099): the numeral-free control of the pair-1 sentence (a further closed time added at the end of the stated closure) was rated artificial each time, and the timing wording that both judges need for one reading of the total closed time cannot be made natural. The spec object S350 is kept for the record.
- **S376** (m250p3_grav): Dropped after three sentence rewrites (p3 waves 4-6, J15.1-099): the pair-0 co-present object (fibre-optic line, 3100 km) and then the pair-1 event (a temporary 3100 km extension of the elevator cable on an earlier occasion) were rated artificial; no ordinary object or event matches a cable extension of thousands of kilometres. The spec object S376 is kept for the record.
- **S377** (m250p3_grav): The R quantity is a payload docked to the satellite before it enters orbit, so the orbiting mass is the stated mass plus q. Any statement of the stated mass either names it the total orbiting mass, which the R sentence then contradicts (p3 wave 5, both judges), or leaves open whether it is the bus alone or the whole satellite (p3 wave 4, GPT). An added entity that changes the angular momentum without changing a stated value would have to orbit with the satellite, which is the same change; so no honest role-by-value spec exists.

## Composition (6.2, 6.3: reported, not forced)

- Domains: 18 (need >= 10), largest share 0.099 (need <= 0.25): OK. {'acoustics': 22, 'astrophysics': 10, 'atomic physics': 16, 'circuits': 41, 'electromagnetism': 48, 'fluids': 40, 'gravitation': 21, 'mechanics': 50, 'modern physics': 15, 'nuclear physics': 23, 'optics': 41, 'particle physics': 13, 'quantum mechanics': 30, 'solid state': 27, 'special relativity': 22, 'statistical physics': 24, 'thermodynamics': 45, 'waves': 17}
- Upper-university or multi-step: 390 of 505 (share 0.7723, need >= 0.2): OK. Rule: level == upper_university or at least 3 computed relations.
- New structures admitted: 437; C feasible 0.286 (need >= 0.5): NOT MET; K feasible 0.151 (need >= 0.3): NOT MET.
- Familiarity (6.2): 20 of 167 C quantities famous (share 0.1198, need <= 0.5): OK. {'famous': 20, 'standard': 112, 'uncommon': 35}
- Against the plan of record 5.2 target of 130 EXPLORATION structures: 505 admitted, shortfall 0.

## Judgement calls

1. **Flags count as failures.** An overlap detector flag (text ratio >= 0.85, relation-set Jaccard >= 0.8) rejects the structure under 1.2, as does an equal program hash or an identical value signature. The nearest neighbour and score are recorded for every structure, so a reviewer can see how far each was from a threshold.
2. **A structure is compared with its own id excluded**, so an upgraded v1 structure is not a duplicate of itself. Candidates are compared with the pool (dataset v1, every `library*`/`lib_*` structure) and with candidates admitted before them (M0 first, then upgraded, then new, by structure number), so two near-identical candidates do not both fall. DECOY-v1 and the EPC pool have no machine-readable structure pool in the repository and were not checked.
3. **Strict rule set is required.** `certify_v2` applies the reversal, co-present-D, time-anchor and scene-clause rules only for version `v2.1`; check 3.0 fails any structure whose spec version (or its module's `CERT_VERSION`) is not `v2.1`, and the version is recorded as `cert_version`. Checks 3.7 (article agreement) and 3.8 (pair distinctness) read every rendered sentence at every study and held-out value.
4. **Graph-level mutation report not run.** `certify.mutation_report` costs about 18 s per structure; 2.6 runs the role-spec mutations (identity values, repeated values, 1% solver error, broken cancellation, out-of-regime K values, marker word and reversal in D, digit in the scene clause) through `certify_v2`. Mutations that do not apply to a structure (no C, no K, a `replace` wiring) are not run for it.
5. **Absent C or K needs a reason.** A structure without C (or K) must have a NO_C (NO_K) reason of at least 20 characters in its spec module, else 2.3 (2.4) fails; the M0 specs carry no such tables and pass with the absence noted.
6. **Multi-step** (6.3) means at least 3 computed relations; upper-university is the level label of the v1 row or of `lib_m250_<domain>.LEVELS`.
7. **Provenance consistency** (`scripts/check_provenance_consistency.py`) is run once on this README text (dataset level), not per structure; its verdict is in `manifest.json`.
8. **Added row fields** against the M0 builder's rows: `dataset`, `data_role`, `m250_lineage`, `m250_source_module` (with `roles_m0v25` the M0 rows are otherwise byte-identical to `data/v2/dataset/m0_v25/cells.jsonl`; M0 module this build: `roles_m0v25`). New structures also get `level` from `lib_m250_<domain>.LEVELS` (the M0 builder leaves it empty).

## What has not been done

No panel review (5.x), no blind naturalness rating (6.1) for the structures marked PENDING; no human review; no model run. Panel packets: `scripts/v2/s199_m250_panel_packets.py`.

Provenance consistency (`scripts/check_provenance_consistency.py` on the text above): PASS {'NEGATED_MENTION': 2}.
