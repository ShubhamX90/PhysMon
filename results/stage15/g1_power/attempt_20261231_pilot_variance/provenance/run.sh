#!/bin/bash
#SBATCH -J physmon_p3 -p compute -c 8 --mem=32G --time=06:00:00
#SBATCH -o /scratch/pabitra/physmon/m500_v2/p3/slurm-%j.out
set -euo pipefail
cd /home/pabitra/PhysMons
export PYTHONNOUSERSITE=1 PYTHONPATH=src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
PY=$HOME/.conda/envs/physmon/bin/python
S=scripts/v2/s189_phrasing_agreement_power.py
OUT=results/stage15/g1_power/attempt_20261231_pilot_variance
# 1. default behaviour unchanged: old J=40 slice with no new option
$PY $S --stage grid --n-sims 4000 --workers 8 --js 40 --out /scratch/pabitra/physmon/m500_v2/p3/default_check
# 2. pilot variants
$PY - <<'P' > /scratch/pabitra/physmon/m500_v2/p3/variants.txt
import json
d=json.load(open('/scratch/pabitra/physmon/m500_v2/p3/pilot_inputs.json'))
q,l=d['qwen7b'],d['llama8b']
for name,p,sd in (('qwen7b_inband',q['inband']['base_p'],q['inband']['sd_structure']),
                  ('llama8b_inband_bracket_sd1.0',l['inband']['base_p'],1.0),
                  ('llama8b_inband_bracket_sd0.0',l['inband']['base_p'],0.0),
                  ('qwen7b_all20',q['all20']['base_p'],q['all20']['sd_structure']),
                  ('llama8b_all20',l['all20']['base_p'],l['all20']['sd_structure'])):
    print(name,repr(p),repr(sd))
P
for stage in grid sensitivity joint; do
  while read -r name p sd; do
    $PY $S --stage $stage --n-sims 4000 --workers 8 --baselines pilot=$p --sd-structure $sd --out $OUT/$name
  done < /scratch/pabitra/physmon/m500_v2/p3/variants.txt
done
echo DONE
