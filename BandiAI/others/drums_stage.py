from __future__ import annotations

from pathlib import Path

from demucs_stage import ensure_exists


def process_drums(drums_wav: Path, work_dir: Path) -> None:
    _ = work_dir
    ensure_exists(drums_wav, "drums wav")
    print(f"[INFO] drums wav: {drums_wav}")
