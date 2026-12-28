"""Restore model files that a scratch purge deleted, at the manifest's pinned revision, and verify them.

The runner (s170 / s327 `work`) checks every file listed in `docs/model_manifests/<key>.json` by size and sha256, so a
purged file blocks a run. This script downloads only the files that are missing, from the manifest's own repo id and
revision, checks each against the manifest's sha256 and size, and moves it into place. The manifest is never rewritten.
A file whose hash differs is left out and reported; the script then exits non-zero.

Usage (CPU job; gated repos read the token from the usual Hugging Face location, public repos send none):
    python scripts/v3/s332_restore_model_files.py --model-key qwen_primary --public-only
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
MODEL_ROOT = Path(os.environ.get("PHYSMON_MODEL_ROOT", "/scratch/pabitra/models"))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--model-key", required=True)
    ap.add_argument("--model-dir", help="default: $PHYSMON_MODEL_ROOT/<repo name>")
    ap.add_argument("--public-only", action="store_true", help="send no Hugging Face credentials")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    from huggingface_hub import hf_hub_download

    manifest = json.loads((REPO_ROOT / "docs" / "model_manifests" / f"{args.model_key}.json").read_text())
    target = Path(args.model_dir) if args.model_dir else MODEL_ROOT / manifest["repo_id"].split("/")[-1]
    missing = [f for f in manifest["files"] if not (target / f["path"]).exists()]
    print(f"{args.model_key}: {manifest['repo_id']}@{manifest['revision']} -> {target}; missing {len(missing)}")
    bad = []
    for f in missing:
        print(f"  {f['path']} ({f['size']} bytes)")
        if args.dry_run:
            continue
        with tempfile.TemporaryDirectory(dir=target) as tmp:
            got = Path(hf_hub_download(manifest["repo_id"], f["path"], revision=manifest["revision"], local_dir=tmp,
                                       token=False if args.public_only else None))
            if got.stat().st_size != f["size"] or sha256(got) != f["sha256"]:
                bad.append(f["path"])
                print("    MISMATCH, not installed")
                continue
            dest = target / f["path"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(got), dest)
            print("    verified, installed")
    print(f"done: {len(missing) - len(bad)} restored, {len(bad)} mismatched {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
