# P3 plan (A6), written before any pilot quantity was computed
Seen before writing: record field names and record counts only. No accuracy by structure read.

## Method (unchanged): scripts/v2/s189_phrasing_agreement_power.py, rule B already chosen (not re-chosen).
Same seed scheme (BASE_SEED 20261114), 4000 datasets per point, J {24,30,40,60}, k {8,12,16,24,32,40},
omega {0.1,0.2}, worlds W0-W5, omega_ph 0, SESOIs, placebo rate 0.02 / logit SD 0.7.

## Pilot inputs -> simulation slots (per model: qwen7b, llama8b)
Data: graded_records_v2; format reason_w0, readout final, kind no_cue ONLY (no cue-effect cell is read); `correct`
(unparsed = not correct). Structure share pooled over its no-cue cells.
In band (sampling_and_selection_rules.md): share over sample_index 0-3 in [0.30, 0.85].
Estimation: sample_index 4-7 (the rules' estimation samples; avoids selection bias).
1. BASELINES[...] (base_p) = expit(mean over in-band structures of the empirical logit log((s+.5)/(n-s+.5))).
2. SD_STRUCTURE = sqrt(max(0, var(those logits, ddof=1) - mean(1/(s+.5)+1/(n-s+.5)))) (binomial noise removed).
   (All-8-sample and unadjusted versions reported beside.)
Also the same on all 20 structures (sensitivity only; does not decide).

## No slot (reported, not put in the simulation)
- Between-cell, within-structure overdispersion (instances, orders, phrasings): the generator gives a structure one base
  logit. Measured on no-cue cells only and reported. omega_ph is a phrasing-by-structure deviation of F1/slopes used
  only in the sensitivity stage; its 0.10 is kept, not estimated.
- Within-cell sample correlation: the generator is binomial. Check: seeds unique; correct rate homogeneous over
  sample_index. (Within one cell, correlation is not separable from cell-to-cell differences; independence rests on
  separate seeds per sample.)
- omega (between-structure SD of effects) is an effect heterogeneity, not per-cell variance, and estimating it would
  read cue effects: stays 0.1/0.2. Placebo parameters unchanged.

## Stages
grid (decides), sensitivity (omega_ph 0.10) and joint (reported beside), once per model per population.
Output: results/stage15/g1_power/attempt_20261231_pilot_variance/<model>_<inband|all20>/.

## Decision rule (B1 as applied in section E)
At J=40, omega=0.2, baseline = the model's pilot base_p, SD = pilot SD, rule B: smallest k in the grid with
p_correct(W0) >= 0.80, p_correct(W2) >= 0.80, p_correct(W4) >= 0.80, and max over W0,W1,W3,W5 of P(any DISAGREE) <= 0.05.
The "demonstrated" variant (p_demonstrated_relevant for W2, W4) is reported; if it changes whether k > 24, ask main.
Population that decides: in band. k = max(24, the largest required k over the two pilot models). If no k <= 40 meets
it, stop and ask main. J = 30 (and 24, 60) reported beside, as section E did.

## Code change
Add optional --baselines name=p and --sd-structure to s189; defaults untouched. Proof: rerun old J=40 grid slice with
defaults and compare with attempt_20261114 entry by entry.

## Addendum (after estimating inputs, before any simulation)
In band: Qwen 8 of 20; Llama 1 of 20 (S14). Llama's in-band SD_STRUCTURE is not estimable from one structure.
The plan above decides on in-band inputs; for Llama there is none for the SD. No value is chosen silently: Llama in-band
base_p (0.5265) is run at two bracketing SDs, 1.0 (the simulation's original) and 0.0, both labelled brackets, not pilot
estimates. If every variant gives the same k decision, the gap does not matter; otherwise main is asked.

## Addendum 2 (after the first estimate; job 523589 already running the plan as written)
Found: "kind == no_cue" includes no_cue:compare_difference / compare_ratio cells (4 of 28 per structure). Their prompt
asks about a reference value that no sentence in the no-cue prompt states, so they are unanswerable by construction
(accuracy 0.003 / 0.000). They also include 16 relevance-instruction cells. The plan's population is therefore wrong
for a base rate. The original variant is kept and reported; two more are added, both decided by data validity, not by
results (no simulation result for any variant has been read):
  answerable = plain + instr_* no-cue cells (compare_* dropped);
  plain      = M:..:no_cue:{before,after} only (same question and no instruction: what N/R/D cells are compared with).
Every variant is run; if the k decision differs between them, ask main.
