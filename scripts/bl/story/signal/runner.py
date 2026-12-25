"""Real human runs on any of our bodies: runs.json (runs_bake.py) gives the places of the joints, every bone is turned the way the runner's was"""
import json, math, os
from mathutils import Vector, Matrix, Quaternion
import bpy
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mocap.py")).read(); SIDES = ("L", "R"); _d = _s[_s.index("def frame_of"):_s.index("def main")]; exec(_d[:_d.index("def src_points")] + _d[_d.index("def recipes"):]); RUNS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs.json"))); _RT = {}


def leg(rig):
    if rig.name not in _RT:
        T = tgt_points(rig); _RT[rig.name] = (T, sum((T["hip" + s] - T["knee" + s]).length + (T["knee" + s] - T["ankle" + s]).length for s in SIDES) / 2)
    return _RT[rig.name]


def stride(rig, name):
    """metres of one whole stride for this body"""
    return RUNS[name]["stride"] * leg(rig)[1] * rig.scale[0]


def run(rig, name, ph):
    """the body in the moment ph (strides) of the run; the place and direction are already set. -> how high the hips are over the ground, minus their height at rest"""
    T, k = leg(rig); F = RUNS[name]["P"]; u = ph % 1 * len(F); i = int(u); f = u - i; A, B = F[i % len(F)], F[(i + 1) % len(F)]; P = {n: (Vector(A[n]) * (1 - f) + Vector(B[n]) * f) * k for n in A}; q = solve(rig, P, T)
    for n, v in q.items():
        b = rig.pose.bones[n]; b.matrix_basis = Matrix.Translation(b.location) @ Quaternion(v).to_matrix().to_4x4()
    bpy.context.view_layer.update(); return (P["pelvis"].z - P["toe" + ("L" if P["toeL"].z < P["toeR"].z else "R")].z), P["pelvis"].z * rig.scale[0]


CLIPS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clips.json")))


def clip(rig, name, t):
    """the body at the moment t (seconds of the recording) -> how far the hips are from their place: forward, to the right, height (metres)"""
    T, k = leg(rig); F = CLIPS[name]["P"]; u = min(max(0, t * 60), len(F) - 1.001); i = int(u); f = u - i; A, B = F[i], F[i + 1]; P = {n: (Vector(A[n]) * (1 - f) + Vector(B[n]) * f) * k for n in A}; o = P["pelvis"].copy(); q = solve(rig, P, T)
    for n, v in q.items():
        b = rig.pose.bones[n]; b.matrix_basis = Matrix.Translation(b.location) @ Quaternion(v).to_matrix().to_4x4()
    bpy.context.view_layer.update(); k = rig.scale[0]; return -o.y * k, -o.x * k, o.z * k
