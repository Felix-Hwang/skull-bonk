"""Every monster of the crowd: id -> (spec and colours, parts builder, animation builder)."""
import importlib

IDS = ["goblin", "slime", "bat", "mushroom", "ghost", "troll", "zombie", "orc", "golem", "dullahan"]


def load():
    modules = {uid: importlib.import_module(f"mon_{uid}") for uid in IDS}
    return {uid: (m.DATA, m.parts, m.anims) for uid, m in modules.items()}
