from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import pretty_midi

from demucs_stage import ensure_dir, ensure_exists
from vocal_stage import convert_audio_to_midi


def split_other_midi_to_roles(other_mid: Path, output_dir: Path) -> tuple[Path, Path]:
    ensure_exists(other_mid, "other MIDI")
    ensure_dir(output_dir)

    midi = pretty_midi.PrettyMIDI(str(other_mid))

    notes = []
    for inst in midi.instruments:
        if inst.is_drum:
            continue
        notes.extend(inst.notes)

    groups = defaultdict(list)
    for note in notes:
        onset = round(note.start, 2)
        groups[onset].append(note)

    chord_notes = []
    lead_notes = []

    for ns in groups.values():
        if len(ns) >= 2:
            chord_notes.extend(ns)
        else:
            note = ns[0]
            duration = note.end - note.start
            if note.pitch < 55 and duration >= 0.25:
                chord_notes.append(note)
            else:
                lead_notes.append(note)

    def save_role_midi(role_notes, program: int, name: str) -> Path:
        pm = pretty_midi.PrettyMIDI(initial_tempo=120)
        inst = pretty_midi.Instrument(program=program, name=name)

        for n in role_notes:
            inst.notes.append(
                pretty_midi.Note(
                    velocity=n.velocity,
                    pitch=n.pitch,
                    start=n.start,
                    end=n.end,
                )
            )

        pm.instruments.append(inst)

        out_path = output_dir / f"{name}.mid"
        pm.write(str(out_path))
        return out_path

    chord_mid = save_role_midi(
        chord_notes,
        program=26,
        name="chord_role_guitar1",
    )

    lead_mid = save_role_midi(
        lead_notes,
        program=29,
        name="lead_role_guitar2",
    )

    return chord_mid, lead_mid


def process_guitar(other_wav: Path, work_dir: Path) -> tuple[Path, Path, Path]:
    other_midi_dir = work_dir / "midi" / "guitar"
    other_mid = convert_audio_to_midi(
        input_wav=other_wav,
        output_dir=other_midi_dir,
    )

    role_dir = work_dir / "roles" / "guitar"
    chord_mid, lead_mid = split_other_midi_to_roles(
        other_mid=other_mid,
        output_dir=role_dir,
    )

    return other_mid, chord_mid, lead_mid
