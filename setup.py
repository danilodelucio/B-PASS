# Build a File Output node for a Render Layers node: one layer per enabled pass,
# named from the preferences, with the format / color management from the
# preferences, and optional Denoise nodes on the Light passes.

import bpy

from . import formats
from .passes import BY_SOCKET, crypto_split

SOCKET_TYPES = {"RGBA": "RGBA", "VALUE": "FLOAT", "VECTOR": "VECTOR"}
GUIDE_ALBEDO = "Denoising Albedo"
GUIDE_NORMAL = "Denoising Normal"

GAP = 120          # Render Layers -> File Output, no denoise
DENOISE_COL = 240  # extra room for the Denoise column
DENOISE_STEP = 36  # vertical step of the collapsed Denoise nodes
FILE_OUTPUT_WIDTH = 400


def _try_set(obj, attr, value):
    try:
        setattr(obj, attr, value)
    except (TypeError, ValueError, AttributeError) as exc:
        print(f"BPAS: could not set {attr}={value!r}: {exc}")


def apply_output_settings(prefs, node, file_name=None):
    node.directory = prefs.directory
    node.file_name = file_name if file_name is not None else prefs.file_name
    _try_set(node, "save_as_render", prefs.save_as_render)
    f = node.format
    fmt = prefs.effective_format()
    _try_set(f, "media_type", prefs.media_type)
    if prefs.media_type == "IMAGE":
        _try_set(f, "file_format", fmt)
    if fmt != formats.MULTILAYER:
        _try_set(f, "color_mode", prefs.value("color_mode"))
    _try_set(f, "color_depth", prefs.value("color_depth"))
    if formats.is_exr(fmt):
        _try_set(f, "exr_codec", prefs.value("exr_codec"))
    if fmt in formats.QUALITY_FORMATS:
        _try_set(f, "quality", prefs.quality)
    if fmt == "PNG":
        _try_set(f, "compression", prefs.compression)
    if fmt == "TIFF":
        _try_set(f, "tiff_codec", prefs.tiff_codec)
    _try_set(f, "color_management", prefs.color_management)
    if prefs.color_management == "OVERRIDE":
        if fmt in formats.LINEAR_FORMATS:
            _try_set(f.linear_colorspace_settings, "name", prefs.value("colorspace"))
        else:
            _try_set(f.display_settings, "display_device", prefs.value("display"))
            _try_set(f.view_settings, "view_transform", prefs.value("view"))
            _try_set(f.view_settings, "look", prefs.value("look"))
            _try_set(f.view_settings, "exposure", prefs.exposure)
            _try_set(f.view_settings, "gamma", prefs.gamma)


def _view_layer(rl, context):
    scene = rl.scene or context.scene
    return scene, scene.view_layers.get(rl.layer)


def _is_lightgroup(view_layer, socket):
    if view_layer is None:
        return False
    return any(socket == "Combined_" + g.name for g in view_layer.lightgroups)


def plan_layers(prefs, rl, view_layer, denoise):
    """The File Output layers for a Render Layers node, in socket order:
    [(layer name, socket type, source output, denoise?)]."""
    plan = []
    crypto_done = set()
    beauty = rl.outputs.get("Image")
    for out in rl.outputs:
        if not out.enabled:
            continue
        stype = SOCKET_TYPES.get(out.type, "RGBA")
        base, num = crypto_split(out.name)
        if base:
            name = prefs.name_of(base)
            if base not in crypto_done and beauty is not None:
                plan.append((name, "RGBA", beauty, False))   # the template's beauty layer
                crypto_done.add(base)
            plan.append((name + num, stype, out, False))
            continue
        entry = BY_SOCKET.get(out.name)
        if entry:
            dn = denoise and entry[2] == "LIGHT" and prefs.denoises(out.name)
            plan.append((prefs.name_of(out.name), stype, out, dn))
        else:   # Shader AOV, Light Group or a pass this add-on does not know: keep its name
            dn = denoise and prefs.denoise_lightgroups and _is_lightgroup(view_layer, out.name)
            plan.append((out.name, stype, out, dn))
    return plan


def build(context, tree, rl, prefs, denoise, file_name=None):
    """Create the File Output (and Denoise) nodes for one Render Layers node.
    Returns (file output node, messages)."""
    msgs = []
    scene, vl = _view_layer(rl, context)
    if denoise and scene.render.engine != "CYCLES":
        msgs.append(f"{rl.layer}: Denoise is for Cycles, skipped ({scene.render.engine})")
        denoise = False
    if denoise and vl is not None and not vl.cycles.denoising_store_passes:
        vl.cycles.denoising_store_passes = True   # the Denoise guides (albedo, normal)
        msgs.append(f"{rl.layer}: turned on the Denoising Data passes (Denoise guides)")

    plan = plan_layers(prefs, rl, vl, denoise)
    any_dn = any(p[3] for p in plan)

    x0 = rl.location.x + rl.width
    fo = tree.nodes.new("CompositorNodeOutputFile")
    fo.label = rl.layer
    fo.width = FILE_OUTPUT_WIDTH
    fo.location = (x0 + GAP + (DENOISE_COL if any_dn else 0), rl.location.y)
    apply_output_settings(prefs, fo, file_name)
    fo.file_output_items.clear()

    frame = None
    albedo = rl.outputs.get(GUIDE_ALBEDO)
    normal = rl.outputs.get(GUIDE_NORMAL)
    dn_index = 0
    for name, stype, src, dn in plan:
        item = fo.file_output_items.new(stype, name)
        dst = fo.inputs.get(item.name)   # item.name: Blender may have made it unique
        if dn:
            if frame is None:
                frame = tree.nodes.new("NodeFrame")
                frame.label = "Denoise"
            d = tree.nodes.new("CompositorNodeDenoise")
            d.parent = frame
            d.label = f"Denoise {name}"
            d.hide = True
            d.location = (x0 + GAP * 0.5, rl.location.y - dn_index * DENOISE_STEP)
            dn_index += 1
            tree.links.new(src, d.inputs["Image"])
            if albedo is not None and albedo.enabled:
                tree.links.new(albedo, d.inputs["Albedo"])
            if normal is not None and normal.enabled:
                tree.links.new(normal, d.inputs["Normal"])
            src = d.outputs["Image"]
        tree.links.new(src, dst)
    if dn_index:
        msgs.append(f"{rl.layer}: {dn_index} pass(es) denoised")
    return fo, msgs
