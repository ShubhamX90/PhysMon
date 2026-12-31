#!/bin/bash
#SBATCH -J physmon_p3 -p compute -c 8 --mem=32G --time=06:00:00
#SBATCH -o /scratch/pabitra/physmon/m500_v2/p3/slurm-%j.out
set -euo pipefail
cd /home/pabitra/PhysMons
export PYTHONNOUSERSITE=1 PYTHONPATH=src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
PY=$HOME/.conda/envs/physmon/bin/python
S=scripts/v2/s189_phrasing_agreement_power.py
OUT=results/stage15/g1_power/attempt_20261231_pilot_variance
$PY - <<'P' > /scratch/pabitra/physmon/m500_v2/p3/variants2.txt
import json
for tag in ('answerable','plain'):
    d=json.load(open(f'/scratch/pabitra/physmon/m500_v2/p3/pilot_inputs_{tag}.json'))
    for m in ('qwen7b','llama8b'):
        x=d[m]['inband']
        print(f'{m}_inband_{tag}',repr(x['base_p']),repr(x['sd_structure']))
P
for stage in grid sensitivity joint; do
  while read -r name p sd; do
    $PY $S --stage $stage --n-sims 4000 --workers 8 --baselines pilot=$p --sd-structure $sd --out $OUT/$name
  done < /scratch/pabitra/physmon/m500_v2/p3/variants2.txt
done
echo DONE
