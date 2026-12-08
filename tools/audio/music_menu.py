"""Title and final-boss themes, plus the win and lose jingles."""
from instruments import bell, horn, kick, marimba, pluck, shaker, taiko, whistle, woodblock, xylo
from mix import Canvas, midi, phrase
from music_battle import CHORDS

TITLE_BARS = "Dm Bb F C Dm Bb Gm A7".split() * 2
TITLE_TUNE = (
    "A5:1.5 F5:.5 D5:2 F5:1.5 D5:.5 A#4:2 C5:1 F5:1 A5:2 G5:1.5 E5:.5 C5:2 "
    "A5:1.5 F5:.5 D6:2 A#5:1.5 F5:.5 D5:2 G5:1 A#5:1 D6:2 C#6:1 A5:1 E5:2"
)
FINAL_BARS = "Dm Dm Bb A Gm Gm Bb A Dm F Bb A Gm Bb A A".split()
FINAL_TUNE = (
    "D5:1 A5:1 G#5:1 A5:1 F5:2 D5:2 F5:1 A#5:1 A5:1 F5:1 E5:2 C#5:2 "
    "G5:1 D6:1 C#6:1 D6:1 A#5:2 G5:2 D6:1 F6:1 D6:1 A#5:1 A5:2 E6:2"
)


def title():
    beat = 60 / 100
    canvas = Canvas(len(TITLE_BARS) * 4 * beat, loop=True)
    for bar, name in enumerate(TITLE_BARS):
        root, fifth, notes = CHORDS[name]
        start = bar * 4 * beat
        canvas.add(pluck(midi(root), 1.2), start, 0.8, -0.1)
        canvas.add(pluck(midi(fifth), 1.0), start + 2 * beat, 0.55, -0.1)
        for step in range(8):
            note = midi(notes[(0, 1, 2, 1)[step % 4]])
            canvas.add(marimba(note, 0.7), start + step * beat / 2, 0.24, 0.35)
        for off in (1, 3):
            canvas.add(woodblock(76), start + off * beat, 0.18, -0.45)
    for at, note, length in phrase(TITLE_TUNE):
        canvas.add(whistle(note, length * beat * 0.95), at * beat, 0.2, 0.1)
        canvas.add(xylo(note), (32 + at) * beat, 0.34, -0.2)
    return canvas.render(0.2, 1.4)


def _final_backing(canvas: Canvas, beat: float, bar: int, name: str) -> None:
    root, _, notes = CHORDS[name]
    start = bar * 4 * beat
    for step in range(16):
        at = start + step * beat / 4
        canvas.add(shaker(), at, 0.1, -0.4)
        canvas.add(xylo(midi(notes[(step * 2) % 3]) + 12, 0.2), at, 0.14, 0.4 - step % 2 * 0.8)
    for step in range(8):
        canvas.add(pluck(midi(root) + (12 if step % 2 else 0), 0.25), start + step * beat / 2, 0.8)
        canvas.add(taiko(70 if step in (0, 3, 6) else 115, 0.35), start + step * beat / 2, 0.7 if step in (0, 3, 6) else 0.28)
    for at in range(4):
        canvas.add(kick(), start + at * beat, 0.55)
    canvas.add(horn(midi(root) + 12, beat * 1.4), start, 0.4, -0.2)
    canvas.add(horn(midi(root) + 18, beat * 0.5), start + 2.5 * beat, 0.25, 0.2)


def final():
    beat = 60 / 150
    canvas = Canvas(len(FINAL_BARS) * 4 * beat, loop=True)
    for bar, name in enumerate(FINAL_BARS):
        _final_backing(canvas, beat, bar, name)
        if bar % 4 == 0:
            canvas.add(bell(50), bar * 4 * beat, 0.3)
    for repeat in (0, 32):
        for at, note, length in phrase(FINAL_TUNE):
            canvas.add(horn(note - 12, length * beat * 0.9), (repeat + at) * beat, 0.42, 0.1)
            if repeat:
                canvas.add(xylo(note), (repeat + at) * beat, 0.4, -0.2)
    return canvas.render(0.14, 1.0)


def win():
    canvas = Canvas(4.6)
    for note, at, length in ((74, 0, 0.18), (74, 0.18, 0.18), (74, 0.36, 0.18), (78, 0.55, 0.5), (76, 1.05, 0.3), (78, 1.35, 0.3), (81, 1.65, 2.0)):
        canvas.add(xylo(note + 12, max(0.4, length)), at, 0.5, -0.2)
        canvas.add(horn(note - 12, length), at, 0.45, 0.15)
    for note in (50, 62, 66, 69, 74):
        canvas.add(marimba(note, 2.2), 1.65, 0.35)
    for at in (0, 0.55, 1.65):
        canvas.add(taiko(80, 0.8), at, 0.7)
    for i, note in enumerate((86, 90, 93, 98, 102, 105)):
        canvas.add(xylo(note, 0.8), 2.0 + i * 0.08, 0.3, 0.3)
    return canvas.render(0.25, 1.4)


def lose():
    canvas = Canvas(4.6)
    for note, at, length in ((74, 0, 0.6), (73, 0.65, 0.6), (72, 1.3, 0.6), (69, 1.95, 1.8)):
        canvas.add(marimba(note, length + 0.4), at, 0.55, -0.15)
        canvas.add(whistle(note, length * 0.9), at, 0.16, 0.2)
    for note, at in ((38, 0), (37, 0.65), (36, 1.3), (38, 1.95)):
        canvas.add(pluck(note, 1.4), at, 0.8)
    for i in range(5):
        canvas.add(woodblock(70 - i * 3), 3.0 + i * 0.12 + i * i * 0.012, 0.4 - i * 0.05)
    return canvas.render(0.28, 1.6)
