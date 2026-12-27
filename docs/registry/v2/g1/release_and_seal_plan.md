# m500_v2 release and seal plan (review E3, E4, F-d, B7; written 2026-12-28, before any study-model output)

## 1. What is sealed, and its fingerprint

- The CHECK_LATER list is `check_later_seal_list` in `docs/registry/v2/g1/m500_v2_roles.json`. It holds 248 ids, sorted, from the A5 draw. The file was first committed in 7c82b6b9 on 2026-12-27 07:41 +0530.
- **The fingerprint to publish:**
  - sha256 of the ids joined by "\n" with a final "\n" = `f5bc1756c0f0fbc27a9ab1c0975c17c8660b9186db56889f24caf56c480c0c92`
  - sha256 of the role file = `811e0ea8292c291ced7f8d367e0e89238b9badb73cdcf52f7d9287d0ccf84bb0`
- **To recompute:**
  `python3 -c "import json,hashlib;L=json.load(open('docs/registry/v2/g1/m500_v2_roles.json'))['check_later_seal_list'];print(hashlib.sha256(('\n'.join(L)+'\n').encode()).hexdigest())"`
- **Where it is published:**
  - in this file and the git history, which is timestamped by the commit and by the push to GitHub;
  - in the paper's appendix and in any preregistration record the owner creates (for example OSF).
  - The external posting is the owner's action; it is not done automatically.
- **Enforcement in code:**
  - `src/physmon/benchmark/seal.py` refuses sealed ids when a run is registered (`s173`), and every committed run is rechecked by `tests/v2/test_seal.py`; ids are compared in registry form, so the padded `S006` of the lean cells is governed like `S06`.
  - `seal_policy.json` clears only fixed FIRST_USE structures until the dataset freeze.

## 2. Release order (F-d)

1. **With the paper:**
   - the FIRST_USE half (cells, structures, certificates, exam verdicts);
   - all code;
   - the fingerprint above;
   - the CHECK_LATER ids, but not their text.
2. **After the G4 confirmation is frozen and run:** the CHECK_LATER text. Its sha256 must match the hashes in the release manifest committed at the dataset freeze.
3. Nothing from CHECK_LATER is shown to any study model, and no CHECK_LATER result is reported, before step 2's run. Judges see CHECK_LATER pieces only in the final exam.

## 3. Release metadata (E3)

- **Per cell:** every lean cell carries `role` (FIRST_USE or CHECK_LATER). It is looked up from the role file, never hard-coded; the field was added to the cell schema on 2026-12-28.
- **Release checker:** a release checker (`s3xx_release_lint`, written at the release step) refuses a release unless every one of these holds:
  - every cell's `role` equals the role file;
  - the README, manifest, journal counts and role file agree on structure counts and cell counts per half;
  - every module the manifest names exists;
  - the dataset title and the role names in the README match the role file (no "EXPLORATION" label, no stale counts).

## 4. Judge environment for the final exam (B7)

- **Recorded per call:** the CLI version, model name, effort, date and raw event log. The v4 requalification ran on codex-cli 0.169.0, `gpt-6.1-sol`, medium, on 2026-12-27.
- **Pinned for the exam:** the same CLI version, model name and effort.
- **If any of these changes before the exam,** the judge is first requalified on the reserve bank of bank v6 under protocol v4, and the exam waits for the result. This includes a CLI update or a change in what `gpt-6.1-sol` denotes, if that becomes known.
- **Limit, stated in the paper:** without API access the model snapshot behind the name cannot be pinned, so exact reproduction of judge verdicts is not guaranteed. The raw outputs are archived.
