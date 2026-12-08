"""Field and boss themes."""
from instruments import horn, kick, marimba, pluck, shaker, taiko, whistle, woodblock, xylo
from mix import Canvas, midi, phrase

CHORDS = {
    "Dm": ("D2", "A2", ["D4", "F4", "A4"]), "Gm": ("G2", "D2", ["D4", "G4", "A#4"]),
    "A7": ("A2", "E2", ["C#4", "E4", "G4"]), "Bb": ("A#1", "F2", ["D4", "F4", "A#4"]),
    "F": ("F2", "C2", ["C4", "F4", "A4"]), "C": ("C2", "G2", ["C4", "E4", "G4"]),
    "A": ("A1", "E2", ["C#4", "E4", "A4"]),
}
FIELD_BARS = "Dm Dm Gm A7 Dm Bb A7 Dm F C Dm A7 F C Bb A7".split()
FIELD_LEAD = (
    "D5:.5 F5:.5 A5:.5 F5:.5 D5:1 r:1 A4:.5 D5:.5 F5:.5 E5:.5 D5:1 r:1 "
    "G5:.5 A#5:.5 A5:.5 G5:.5 D5:1 r:1 E5:.5 G5:.5 C#5:.5 E5:.5 A4:1 r:1 "
    "D5:.5 F5:.5 A5:.5 F5:.5 D6:1 r:1 A#5:.5 F5:.5 D5:.5 F5:.5 A#5:1 r:1 "
    "A5:.5 G5:.5 E5:.5 C#5:.5 E5:.5 G5:.5 F5:.5 E5:.5 D5:1 A4:.5 r:.5 D5:1 r:1"
)
FIELD_TUNE_B = (
    "A5:1.5 C6:.5 A5:2 G5:1.5 E5:.5 G5:2 F5:1.5 A5:.5 D5:2 E5:1 G5:1 C#5:2 "
    "A5:1.5 C6:.5 F6:2 E6:1.5 C6:.5 G5:2 D6:1 A#5:1 F5:2 E5:1 C#5:1 A4:2"
)


def _backing(canvas: Canvas, beat: float, bar: int, chord: str) -> None:
    root, fifth, notes = CHORDS[chord]
    start = bar * 4 * beat
    for i, bass in enumerate((root, fifth)):
        canvas.add(pluck(midi(bass), 0.7), start + i * 2 * beat, 0.9, -0.1)
    for offbeat in (1, 3):
        for note in notes:
            canvas.add(marimba(midi(note), 0.35), start + offbeat * beat, 0.2, 0.3)
    for step in range(8):
        swing = beat * 0.08 if step % 2 else 0
        canvas.add(shaker(), start + step * beat / 2 + swing, 0.12 if step % 2 else 0.06, -0.4)
    canvas.add(kick(), start, 0.5)
    canvas.add(kick(), start + 2 * beat, 0.4)
    canvas.add(woodblock(81), start + 3.5 * beat, 0.25, 0.5)


def field() -> Canvas:
    beat = 60 / 112
    canvas = Canvas(len(FIELD_BARS) * 4 * beat, loop=True)
    for bar, chord in enumerate(FIELD_BARS):
        _backing(canvas, beat, bar, chord)
    for at, note, _ in phrase(FIELD_LEAD):
        canvas.add(xylo(note), at * beat, 0.5, -0.15)
    for at, note, length in phrase(FIELD_TUNE_B):
        canvas.add(whistle(note, length * beat * 0.95), (32 + at) * beat, 0.22, 0.1)
        canvas.add(xylo(note - 12), (32 + at) * beat, 0.25, -0.2)
    return canvas


def boss() -> Canvas:
    beat = 60 / 138
    bars = "Dm Dm Bb A Dm Dm Bb A".split()
    canvas = Canvas(len(bars) * 4 * beat, loop=True)
    for bar, chord in enumerate(bars):
        root, _, notes = CHORDS[chord]
        start = bar * 4 * beat
        for step in range(8):
            at = start + step * beat / 2
            canvas.add(pluck(midi(root) + (12 if step % 4 == 3 else 0), 0.3), at, 0.8)
            canvas.add(xylo(midi(notes[(step * 2) % 3]) + 12, 0.25), at + beat / 4, 0.22, 0.35 - step % 2 * 0.7)
        for at, pitch, gain in ((0, 70, 0.8), (1.5, 95, 0.5), (2, 70, 0.7), (3, 110, 0.45), (3.5, 95, 0.5)):
            canvas.add(taiko(pitch, 0.5), start + at * beat, gain)
        for hit in (1, 3):
            canvas.add(woodblock(88), start + hit * beat, 0.35, -0.5)
        canvas.add(horn(midi(root) + 12, beat * 1.4), start, 0.35)
        canvas.add(horn(midi(root) + 13 if bar % 4 == 3 else midi(root) + 12, beat * 0.8), start + 2.5 * beat, 0.3)
    return canvas
