# GPT-6.1 Sol requalification on bank v6 (main), prompt v4, effort medium (2026-12-27)

- **Run:** `s321_run_codex_judge_v4.py` from the kit built by `s324`. The kit manifest is in `kit_manifest.json`; the prompt sha256 is `1e4aa026…`, matching `freeze_v4.json`.
- **Calls:** 19 packets × 2 passes = 38 calls, with no retries and no rate-limit stops.
- **Event audit:** `s184` found 0 flagged calls. Each call has only thread, turn and agent-message events.
- **Verdict (`s322`, protocol v4): QUALIFIED.**
  - Q1: 74/74 defects detected for the declared reason (Wilson 0.951–1.000).
  - Q2: 55/59 valid items passed (Wilson 0.838–0.973).
  - Q3: every new type 6/6.
  - Q4: 32/32.
  - Q5: clean.
- **The four valid items not passed:** labels are not changed after judge output (protocol v4). These notes are for the record only.
  - B6:S425:slot:003, B6:S505:slot:000 and B6:S620:slot:001: GPT says the bank's declared twin is not minimal or refers to a missing cage.
    - All three are bank-construction faults: the bank built its twins its own way, which the key review missed. GPT is right.
    - The pilot-5d exam packets do not have these faults: their twins differ only in the object.
  - B6:S606:sample:000: an earlier-session lead combined with a timing clause that mentions "measurement". GPT reads it as a measurement in the earlier session, against the base text's "No measurement is made at any earlier time".
    - This construction is in the real data: 32,908 of 69,934 pilot-5d tier-M cells.
    - It is handled as a data fix (J15.1-160).
