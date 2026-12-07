"""Keeps the hero's raised arms wide of the skull in the hand-made Jump and Throw clips."""
import bpy

from lib import raised

# (action, bone, frame): (flex, out). Values are absolute, so the step can be re-run.
ARM_KEYS = {
    ("SK_Jump", "upperarm.L", 0): (-2.4, -0.5), ("SK_Jump", "upperarm.R", 0): (-2.4, 0.5),
    ("SK_Jump", "upperarm.L", 6): (-2.6, -0.7), ("SK_Jump", "upperarm.R", 6): (-2.6, 0.7),
    ("SK_Jump", "upperarm.L", 12): (-2.4, -0.5), ("SK_Jump", "upperarm.R", 12): (-2.4, 0.5),
    ("SK_Throw", "upperarm.R", 4): (-3.0, 0.45),
}


def set_rotation(action, bone, frame, euler):
    curves = bpy.data.actions[action].layers[0].strips[0].channelbags[0].fcurves
    for curve in curves:
        if curve.data_path != f'pose.bones["{bone}"].rotation_euler':
            continue
        for key in curve.keyframe_points:
            if round(key.co.x) == frame:
                shift = euler[curve.array_index] - key.co.y
                key.co.y += shift
                key.handle_left.y += shift
                key.handle_right.y += shift
        curve.update()


def apply():
    for (action, bone, frame), (flex, out) in ARM_KEYS.items():
        set_rotation(action, bone, frame, raised(flex, out)["r"])
