"""Draws scenes with Blender's Cycles. Needs bpy (pip install bpy).  python render.py job.json

A job is {"out", "w", "h", "samples", "light", "parts": [npz files]}, and "from" (direction to the camera) or "above".
Each part holds v, f, col (linear RGB per point) and wet, plus kind: paint, sand or figure.
"""
import json
import math
import sys
import bpy
import numpy as np
from mathutils import Vector

job = json.load(open(sys.argv[1]))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
C = scene.cycles
C.device, C.samples, C.use_adaptive_sampling, C.adaptive_threshold = "CPU", job.get("samples", 9), True, .03
C.use_denoising, C.denoiser = True, "OPENIMAGEDENOISE"
C.max_bounces, C.diffuse_bounces, C.glossy_bounces = 2, 2, 1
scene.render.resolution_x, scene.render.resolution_y = job["w"], job["h"]
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = job.get("exposure", .35)


def material(kind):
    m = bpy.data.materials.new(kind)
    m.use_nodes = True
    t = m.node_tree
    n, link = t.nodes, t.links.new
    bsdf = n["Principled BSDF"]

    def node(name, **inputs):
        x = n.new("ShaderNode" + name)
        for k, val in inputs.items():
            x.inputs[k.replace("_", " ")].default_value = val
        return x

    def mult(a, b, fac=1.0):
        x = n.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", "MULTIPLY"
        x.inputs[0].default_value = fac
        link(a, x.inputs[6]), link(b, x.inputs[7])
        return x.outputs[2]

    def ramp(src, *stops):
        x = n.new("ShaderNodeValToRGB")
        while len(x.color_ramp.elements) < len(stops):
            x.color_ramp.elements.new(.5)
        for e, (pos, c) in zip(x.color_ramp.elements, stops):
            e.position, e.color = pos, (*((c,) * 3 if np.isscalar(c) else c), 1)
        link(src, x.inputs[0])
        return x.outputs[0]

    where = n.new("ShaderNodeNewGeometry")
    if kind == "figure":
        bsdf.inputs["Base Color"].default_value = (.3, .33, .37, 1)
        bsdf.inputs["Roughness"].default_value = .45
        return m
    col, wet = n.new("ShaderNodeVertexColor"), n.new("ShaderNodeAttribute")
    col.layer_name, wet.attribute_name = "col", "wet"
    patch, grain = node("TexNoise", Scale=.16, Detail=5.0), node("TexNoise", Scale=5.0, Detail=3.0)
    for x in (patch, grain):
        link(where.outputs["Position"], x.inputs["Vector"])
    c = mult(col.outputs[0], ramp(patch.outputs[0], (.32, .78), (.68, 1.12)))
    c = mult(c, ramp(grain.outputs[0], (.3, .84), (.7, 1.1)))
    ao = node("AmbientOcclusion", Distance=2.2)                         # a dark wash in the recesses
    ao.samples = 1
    c = mult(c, ramp(ao.outputs["AO"], (.25, (.36, .25, .17)), (.85, 1.0)))
    edge = ramp(where.outputs["Pointiness"], (.5, 1.0), (.58, 1.35))    # and lighter raised edges, like a drybrush
    c = mult(c, edge, .8)
    link(c, bsdf.inputs["Base Color"])
    rough = n.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value, rough.inputs["To Max"].default_value = .88, .08
    link(wet.outputs["Fac"], rough.inputs["Value"])
    link(rough.outputs[0], bsdf.inputs["Roughness"])
    bump = node("Bump", Strength=.35, Distance=.12)
    link(grain.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], bsdf.inputs["Normal"])
    return m


mats, points = {}, []
for i, name in enumerate(job["parts"]):
    d = np.load(name)
    v, f, kind = d["v"].astype("f4"), d["f"].astype("i4"), str(d["kind"])
    me = bpy.data.meshes.new(f"m{i}")
    me.vertices.add(len(v)), me.loops.add(f.size), me.polygons.add(len(f))
    me.vertices.foreach_set("co", v.ravel())
    me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, f.shape[1], dtype="i4"))
    me.update(calc_edges=True)
    if "col" in d:
        a = me.color_attributes.new("col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.c_[d["col"], np.ones(len(v))].astype("f4").ravel())
        me.attributes.new("wet", "FLOAT", "POINT").data.foreach_set("value", d["wet"].astype("f4"))
    me.shade_smooth()
    if kind != "figure":
        me.set_sharp_from_angle(angle=math.radians(38))
    me.materials.append(mats.get(kind) or mats.setdefault(kind, material(kind)))
    scene.collection.objects.link(bpy.data.objects.new(f"o{i}", me))
    points.append(v[np.random.default_rng(0).choice(len(v), min(len(v), 4000), replace=False)])
points = np.concatenate(points)
lo, hi = points.min(0), points.max(0)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
aspect = job["w"] / job["h"]
cam.data.clip_end = 5000
if job.get("above"):
    cam.data.type, cam.data.ortho_scale = "ORTHO", job["above"]
    cam.location = (*((lo + hi) / 2)[:2], 200)
else:
    cam.data.angle = math.radians(24)                    # a long lens, the way you would photograph a miniature
    back = Vector(job["from"]).normalized()
    cam.rotation_euler = (-back).to_track_quat("-Z", "Y").to_euler()
    R = np.array(cam.rotation_euler.to_matrix())
    q = (points - (lo + hi) / 2) @ R                     # in camera axes: right, up, towards the camera
    tx = math.tan(cam.data.angle / 2) * job.get("fill", .86)
    ty = tx / aspect
    best = None                                          # closest camera that sees everything, centred
    for axis, t in ((0, tx), (1, ty)):
        a, b = (q[:, axis] / t + q[:, 2]).max(), (-q[:, axis] / t + q[:, 2]).max()
        best = max(best or 0, (a + b) / 2)
    mid = [((q[:, k] + t * (q[:, 2] - best)).max() + (q[:, k] - t * (q[:, 2] - best)).min()) / 2 for k, t in ((0, tx), (1, ty))]
    cam.location = Vector((lo + hi) / 2) + Vector(R @ np.array([mid[0], mid[1], best]))

if job.get("above"):
    me = bpy.data.meshes.new("under")                    # so the joins read as dark lines
    me.from_pydata([(-9, -9, .01), (999, -9, .01), (999, 999, .01), (-9, 999, .01)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("under")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.01, .008, .006, 1)
    me.materials.append(m)
    scene.collection.objects.link(bpy.data.objects.new("under", me))
else:
    me = bpy.data.meshes.new("floor")                    # a plain table, curving up behind
    b = np.array(job["from"][:2]) / np.hypot(*job["from"][:2])
    side, c = np.array([-b[1], b[0]]), ((lo + hi) / 2)[:2]
    prof = [(900, 0)] + [(-260 - 200 * math.sin(a), 200 - 200 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 24)] + [(-460, 1500)]
    vs = [(*(c + b * d + side * s), z - .02) for d, z in prof for s in (-2500, 2500)]
    me.from_pydata(vs, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)])
    me.shade_smooth()
    m = bpy.data.materials.new("table")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.05, .065, .1, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .7
    me.materials.append(m)
    scene.collection.objects.link(bpy.data.objects.new("floor", me))


def sun(direction, strength, colour, size):
    s = bpy.data.lights.new("sun", "SUN")
    s.energy, s.color, s.angle = strength, colour, math.radians(size)
    o = bpy.data.objects.new("sun", s)
    o.rotation_euler = (-Vector(direction)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(o)


sun(job["light"], 4.6, (1, .84, .64), 5)                 # low and warm, with soft edges
if not job.get("above"):
    sun((-job["light"][0], 160, 70), 1.1, (.62, .76, 1), 30)      # a cool rim from behind
w = scene.world = bpy.data.worlds.new("sky")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .9, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = .55
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = job["out"]
bpy.ops.render.render(write_still=True)
