"""Menu buttons, cards, the altar and screen transitions."""
from instruments import horn, marimba, taiko, woodblock, xylo
from mix import one_shot
from sfx_core import knock
from sfx_weapons import swish


def ui_close():
    return one_shot((woodblock(79), 0, 1), length=0.13)


def ui_tab():
    return one_shot((woodblock(91), 0, 1), length=0.11)


def ui_select():
    return one_shot((knock(380, 0.12), 0, 0.8), (xylo(86, 0.3), 0.02, 0.6), (xylo(93, 0.3), 0.08, 0.6), length=0.4, wet=0.1)


def ui_reroll():
    shuffle = [(woodblock(72 + (i * 5) % 11), 0.035 * i, 0.7) for i in range(8)]
    return one_shot(*shuffle, (xylo(93, 0.2), 0.3, 0.5), length=0.5)


def ui_banish():
    return one_shot((swish(0.3, 400, 3000, 0.1), 0, 0.8), (knock(180, 0.2), 0, 0.8), (knock(130, 0.2), 0.09, 0.6), length=0.34)


def ui_buy():
    coins = [(xylo(n, 0.3), 0.05 * i, 0.5) for i, n in enumerate((91, 98, 95, 103))]
    return one_shot(*coins, (marimba(67, 0.5), 0.18, 0.5), (marimba(74, 0.5), 0.18, 0.5), length=0.7, wet=0.15)


def ui_deny():
    return one_shot((knock(170, 0.14), 0, 1), (knock(135, 0.16), 0.11, 1), length=0.3)


def ui_start():
    drums = [(taiko(85, 0.4), 0, 0.7)]
    call = [(xylo(n, 0.5), 0.06 * i, 0.55) for i, n in enumerate((74, 81, 86))]
    return one_shot(*drums, *call, (horn(62, 0.4), 0.1, 0.3), length=0.75, wet=0.18)


def pause():
    return one_shot((marimba(74, 0.35), 0, 0.8), (marimba(69, 0.4), 0.09, 0.8), length=0.5, wet=0.1)


def count():
    return one_shot((woodblock(79), 0, 1), (marimba(74, 0.25), 0, 0.5), length=0.25)


def go():
    return one_shot((woodblock(91), 0, 1), (marimba(81, 0.4), 0, 0.6), (xylo(93, 0.35), 0.02, 0.5), length=0.4, wet=0.12)


def wipe_iris():
    return one_shot((swish(0.45, 250, 2500, 0.7), 0, 1), (knock(220, 0.12), 0.38, 0.5), length=0.55)


def wipe_slash():
    return one_shot((swish(0.28, 1500, 8000, 0.5), 0, 1), (knock(520, 0.08), 0.16, 0.4), length=0.32)


def wipe_shatter():
    shards = [(xylo(100 - (i * 7) % 19, 0.2), 0.12 + 0.03 * i, 0.35) for i in range(8)]
    return one_shot((swish(0.3, 800, 6000, 0.3), 0, 0.7), (knock(150, 0.25), 0.08, 0.9), *shards, length=0.6, wet=0.18)


def wipe_jaws():
    return one_shot((swish(0.3, 200, 1500, 0.8), 0, 0.6), (knock(200, 0.2), 0.28, 1), (knock(290, 0.15), 0.3, 0.7), length=0.55)


def wipe_crystals():
    sparkle = [(xylo(n, 0.35), 0.04 * i, 0.3) for i, n in enumerate((91, 95, 98, 103, 100, 107))]
    return one_shot((swish(0.45, 2000, 9000, 0.5), 0, 0.5), *sparkle, length=0.65, wet=0.22)


SOUNDS = {
    "ui_close": (ui_close, -24), "ui_tab": (ui_tab, -25), "ui_select": (ui_select, -18), "ui_reroll": (ui_reroll, -20),
    "ui_banish": (ui_banish, -19), "ui_buy": (ui_buy, -17), "ui_deny": (ui_deny, -20), "ui_start": (ui_start, -15),
    "pause": (pause, -20), "count": (count, -20), "go": (go, -18), "wipe_iris": (wipe_iris, -22),
    "wipe_slash": (wipe_slash, -22), "wipe_shatter": (wipe_shatter, -19), "wipe_jaws": (wipe_jaws, -20),
    "wipe_crystals": (wipe_crystals, -22),
}
