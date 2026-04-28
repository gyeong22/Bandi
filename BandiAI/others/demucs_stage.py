from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def run_command(command: list[str]) -> None:
    print(f"\n[RUN] {' '.join(command)}")
    try:
        subprocess.run(command, check=True)
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"Command failed: {' '.join(command)}") from exc


def ensure_exists(path: Path, desc: str) -> None:
    if not path.exists():
        raise FileNotFoundError(f"{desc} not found: {path}")


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def separate_with_demucs(
    input_audio: Path,
    output_root: Path,
    model_name: str = "htdemucs",
    device: str = "cpu",
) -> Path:
    ensure_exists(input_audio, "input audio")
    ensure_dir(output_root)

    cmd = [
        sys.executable,
        "-m",
        "demucs.separate",
        "-n",
        model_name,
        "-o",
        str(output_root),
        "--device",
        device,
        str(input_audio),
    ]
    run_command(cmd)

    stem_dir = output_root / model_name / input_audio.stem
    ensure_exists(stem_dir, "Demucs stem directory")
    return stem_dir
