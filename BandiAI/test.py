#!/usr/bin/env python3
"""
BANDI PoC
입력: song.mp3 / song.m4a
출력:
- Demucs 분리 결과 (vocals.wav, drums.wav, bass.wav, other.wav)
- vocals / bass -> MIDI
- other -> harmonic 추출 -> MIDI
- other MIDI -> Guitar material / Keyboard material 분리
- 5파트 스코어 (Vocal / Guitar / Keyboard / Bass / Drums placeholder)
- band_score.mid
- band_score.musicxml
"""

from __future__ import annotations

import argparse
import copy
import subprocess
import sys
from pathlib import Path
from typing import Optional


def run_command(command: list[str]) -> None:
    print(f"\n[RUN] {' '.join(command)}")
    try:
        subprocess.run(command, check=True)
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"명령 실행 실패: {' '.join(command)}") from exc


def ensure_exists(path: Path, desc: str) -> None:
    if not path.exists():
        raise FileNotFoundError(f"{desc} 파일이 없습니다: {path}")


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


# -----------------------------
# 1. Demucs 분리
# -----------------------------
def separate_with_demucs(
    input_audio: Path,
    output_root: Path,
    model_name: str = "htdemucs",
    device: str = "cpu",
) -> Path:
    ensure_exists(input_audio, "입력 오디오")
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
    ensure_dir(stem_dir)
    return stem_dir


# -----------------------------
# 2. Basic Pitch로 MIDI 변환
# -----------------------------
def transcribe_with_basic_pitch(audio_path: Path, output_dir: Path) -> Path:
    ensure_exists(audio_path, "stem 오디오")
    ensure_dir(output_dir)

    from basic_pitch.inference import predict_and_save
    from basic_pitch import ICASSP_2022_MODEL_PATH

    predict_and_save(
        audio_path_list=[str(audio_path)],
        output_directory=str(output_dir),
        save_midi=True,
        sonify_midi=False,
        save_model_outputs=False,
        save_notes=False,
        model_or_model_path=ICASSP_2022_MODEL_PATH,
    )

    candidates = sorted(output_dir.glob(f"{audio_path.stem}*.mid"))
    if not candidates:
        raise FileNotFoundError(
            f"Basic Pitch 결과 MIDI를 찾지 못했습니다: {audio_path.name}"
        )
    return candidates[0]


# -----------------------------
# 3. other harmonic 추출
# -----------------------------
def extract_harmonic_audio(input_wav: Path, output_wav: Path) -> Path:
    ensure_exists(input_wav, "other.wav")

    import librosa
    import soundfile as sf

    y, sr = librosa.load(str(input_wav), sr=None, mono=True)
    y_harmonic = librosa.effects.harmonic(y)

    ensure_dir(output_wav.parent)
    sf.write(str(output_wav), y_harmonic, sr)
    return output_wav


# -----------------------------
# 4. other MIDI -> Guitar / Keyboard 분리
# -----------------------------
def split_other_midi_to_guitar_and_keyboard(
    other_midi: Path,
    output_dir: Path,
) -> tuple[Path, Path]:
    ensure_exists(other_midi, "other MIDI")
    ensure_dir(output_dir)

    from music21 import chord, converter, instrument, note, stream

    score = converter.parse(str(other_midi))

    guitar_part = stream.Part()
    guitar_part.id = "GuitarMaterial"
    guitar_part.partName = "GuitarMaterial"
    try:
        guitar_part.insert(0, instrument.ElectricGuitar())
    except Exception:
        pass

    keyboard_part = stream.Part()
    keyboard_part.id = "KeyboardMaterial"
    keyboard_part.partName = "KeyboardMaterial"
    try:
        keyboard_part.insert(0, instrument.KeyboardInstrument())
    except Exception:
        pass

    flat_elems = score.flatten().notesAndRests

    for elem in flat_elems:
        if elem.isRest:
            guitar_part.append(copy.deepcopy(elem))
            keyboard_part.append(copy.deepcopy(elem))
            continue

        target = "guitar"

        if isinstance(elem, chord.Chord):
            pitches = [p.midi for p in elem.pitches]
            polyphony = len(pitches)
            pitch_span = max(pitches) - min(pitches) if pitches else 0
            avg_pitch = sum(pitches) / len(pitches) if pitches else 60

            # Keyboard material 규칙:
            # 1) 동시발음이 많음
            # 2) 음역 폭이 넓음
            # 3) chord인데 음역이 너무 낮거나 너무 높게 치우침
            if polyphony >= 4:
                target = "keyboard"
            elif pitch_span >= 16:
                target = "keyboard"
            elif polyphony >= 3 and (avg_pitch < 55 or avg_pitch > 72):
                target = "keyboard"
            else:
                target = "guitar"

        elif isinstance(elem, note.Note):
            # 단일 note는 우선 Guitar material
            target = "guitar"

        if target == "keyboard":
            keyboard_part.append(copy.deepcopy(elem))
        else:
            guitar_part.append(copy.deepcopy(elem))

    guitar_score = stream.Score()
    guitar_score.append(guitar_part)

    keyboard_score = stream.Score()
    keyboard_score.append(keyboard_part)

    guitar_midi = output_dir / "guitar_material.mid"
    keyboard_midi = output_dir / "keyboard_material.mid"

    guitar_score.write("midi", fp=str(guitar_midi))
    keyboard_score.write("midi", fp=str(keyboard_midi))

    return guitar_midi, keyboard_midi


# -----------------------------
# 5. music21 score 생성
# -----------------------------
def build_score(
    vocal_midi: Optional[Path],
    guitar_midi: Optional[Path],
    keyboard_midi: Optional[Path],
    bass_midi: Optional[Path],
    output_dir: Path,
) -> tuple[Path, Path]:
    ensure_dir(output_dir)

    try:
        from music21 import converter, instrument, meter, note, stream, tempo
    except ImportError as exc:
        raise ImportError("music21이 필요합니다. pip install music21") from exc

    score = stream.Score(id="BANDI_POC")
    score.insert(0, tempo.MetronomeMark(number=120))
    score.insert(0, meter.TimeSignature("4/4"))

    def get_part(midi_path: Path, name: str):
        parsed = converter.parse(str(midi_path))
        parts = list(parsed.parts)
        part = parts[0] if parts else parsed.flatten().stream()

        part.id = name
        part.partName = name

        try:
            if name == "Vocal":
                instr = instrument.Vocalist()
            elif name == "Guitar":
                instr = instrument.ElectricGuitar()
            elif name == "Keyboard":
                instr = instrument.KeyboardInstrument()
            elif name == "Bass":
                instr = instrument.ElectricBass()
            else:
                instr = instrument.Instrument()
            part.insert(0, instr)
        except Exception:
            pass

        return part

    highest_time = 16.0
    for midi_path in [vocal_midi, guitar_midi, keyboard_midi, bass_midi]:
        if midi_path and midi_path.exists():
            parsed = converter.parse(str(midi_path))
            highest_time = max(highest_time, float(parsed.highestTime or 16.0))

    if vocal_midi and vocal_midi.exists():
        score.append(get_part(vocal_midi, "Vocal"))

    if guitar_midi and guitar_midi.exists():
        score.append(get_part(guitar_midi, "Guitar"))

    if keyboard_midi and keyboard_midi.exists():
        score.append(get_part(keyboard_midi, "Keyboard"))

    if bass_midi and bass_midi.exists():
        score.append(get_part(bass_midi, "Bass"))

    # Drums placeholder
    drum_part = stream.Part()
    drum_part.id = "Drums"
    drum_part.partName = "Drums"
    try:
        drum_part.insert(0, instrument.UnpitchedPercussion())
    except Exception:
        pass
    drum_part.insert(0, meter.TimeSignature("4/4"))

    remain = highest_time
    while remain > 0:
        ql = min(4.0, remain)
        drum_part.append(note.Rest(quarterLength=ql))
        remain -= ql

    score.append(drum_part)

    midi_out = output_dir / "band_score.mid"
    musicxml_out = output_dir / "band_score.musicxml"

    score_with_measures = score.makeMeasures(inPlace=False)

    score_with_measures.write("midi", fp=str(midi_out))
    score_with_measures.write("musicxml", fp=str(musicxml_out))

    return midi_out, musicxml_out


# -----------------------------
# 6. 전체 파이프라인
# -----------------------------
def run_pipeline(
    input_audio: Path,
    work_dir: Path,
    demucs_model: str,
    device: str,
) -> None:
    ensure_exists(input_audio, "입력 오디오")
    ensure_dir(work_dir)

    separated_root = work_dir / "separated"
    midi_root = work_dir / "midi"
    score_root = work_dir / "score"
    processed_root = work_dir / "processed"

    print("\n=== 1) Demucs 분리 ===")
    stem_dir = separate_with_demucs(
        input_audio=input_audio,
        output_root=separated_root,
        model_name=demucs_model,
        device=device,
    )
    print(f"[OK] stem 폴더: {stem_dir}")

    vocals_wav = stem_dir / "vocals.wav"
    drums_wav = stem_dir / "drums.wav"
    bass_wav = stem_dir / "bass.wav"
    other_wav = stem_dir / "other.wav"

    ensure_exists(vocals_wav, "vocals.wav")
    ensure_exists(drums_wav, "drums.wav")
    ensure_exists(bass_wav, "bass.wav")
    ensure_exists(other_wav, "other.wav")

    print("\n=== 2) vocals / bass MIDI 변환 ===")
    vocal_mid = transcribe_with_basic_pitch(vocals_wav, midi_root / "vocals")
    bass_mid = transcribe_with_basic_pitch(bass_wav, midi_root / "bass")

    print("\n=== 3) other harmonic 추출 ===")
    harmonic_other_wav = extract_harmonic_audio(
        other_wav,
        processed_root / "other_harmonic.wav",
    )
    print(f"[OK] Harmonic other: {harmonic_other_wav}")

    print("\n=== 4) other -> MIDI ===")
    other_mid = transcribe_with_basic_pitch(harmonic_other_wav, midi_root / "other")
    print(f"[OK] Other MIDI: {other_mid}")

    print("\n=== 5) other MIDI -> Guitar / Keyboard 분리 ===")
    guitar_mid, keyboard_mid = split_other_midi_to_guitar_and_keyboard(
        other_mid,
        midi_root / "split_materials",
    )

    print(f"[OK] Vocal MIDI        : {vocal_mid}")
    print(f"[OK] Bass MIDI         : {bass_mid}")
    print(f"[OK] Guitar Material   : {guitar_mid}")
    print(f"[OK] Keyboard Material : {keyboard_mid}")
    print(f"[INFO] Drums는 오디오만 유지: {drums_wav}")

    print("\n=== 6) Score 생성 ===")
    score_mid, score_xml = build_score(
        vocal_midi=vocal_mid,
        guitar_midi=guitar_mid,
        keyboard_midi=keyboard_mid,
        bass_midi=bass_mid,
        output_dir=score_root,
    )

    print(f"[OK] Score MIDI    : {score_mid}")
    print(f"[OK] Score MusicXML: {score_xml}")

    print("\n=== 완료 ===")
    print(f"- Stem 폴더:      {stem_dir}")
    print(f"- Processed 폴더: {processed_root}")
    print(f"- MIDI 폴더:      {midi_root}")
    print(f"- Score 폴더:     {score_root}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="BANDI PoC: audio -> stems -> MIDI -> score")
    parser.add_argument("input_audio", type=Path, help="입력 오디오 파일 경로 (예: ./song.mp3)")
    parser.add_argument(
        "--work-dir",
        type=Path,
        default=Path("./bandi_poc_output"),
        help="출력 작업 폴더",
    )
    parser.add_argument(
        "--demucs-model",
        type=str,
        default="htdemucs",
        help="Demucs 모델명 (기본값: htdemucs)",
    )
    parser.add_argument(
        "--device",
        type=str,
        default="cpu",
        choices=["cpu", "cuda"],
        help="Demucs 실행 디바이스",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_pipeline(
        input_audio=args.input_audio,
        work_dir=args.work_dir,
        demucs_model=args.demucs_model,
        device=args.device,
    )