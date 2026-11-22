# Build a File Output node for a Render Layers node: one layer per enabled pass,
# named from the preferences, with the format / color management from the
# preferences, and optional Denoise nodes on the Light passes.
#
# Setups:
#   STANDARD  the passes the view layer has enabled, one layer each.
#   COMPACT   turns on the Light passes, then merges them (see passes.COMPACT):
#             diffuse = (Direct + Indirect) x Color, same for reflection /
#             refraction. Denoise runs on the light sum, before the color multiply.

import colorsys
import random
from collections import namedtuple

from . import formats
from .passes import BY_SOCKET, COMPACT, COMPACT_ENABLE, COMPACT_SOCKETS, crypto_split

SOCKET_TYPES = {"RGBA": "RGBA", "VALUE": "FLOAT", "VECTOR": "VECTOR"}
GUIDE_ALBEDO = "Denoising Albedo"
GUIDE_NORMAL = "Denoising Normal"

FILE_OUTPUT_LABEL = "B-PASS - File Output"
FILE_OUTPUT_WIDTH = 400
NODE_COLOR_SV = 0.3   # node color: random hue, fixed saturation / value

# Layout, in node-editor units (measured on 5.3 screenshots).
GAP = 120          # Render Layers -> first column / File Output
HELPER_WIDTH = 180 # collapsed helper nodes (Add, Denoise, Multiply)
COLUMN = 220       # column step of the helper nodes
ROW_STEP = 42      # minimum vertical step between helper rows
FRAME_GAP = 70     # extra room between two frames (frame label + border)
CLUSTER_GAP = 160  # a helper row this far below the previous one starts a new frame
FO_FIRST_SOCKET = 76   # File Output top -> first input socket (below directory / file name)
SOCKET_DY = 22         # File Output input socket spacing
HIDDEN_HALF = 10       # collapsed node top -> its socket line

# One File Output layer: the sum of `light` (one or more outputs), denoised when
# `dn`, multiplied by `color` when set.
Layer = namedtuple("Layer", "name stype light color dn")


def _try_set(obj, attr, value):
    try:
        setattr(obj, attr, value)
    except (TypeError, ValueError, AttributeError) as exc:
        print(f"B-PASS: could not set {attr}={value!r}: {exc}")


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


LIGHTGROUP_PREFIX = "Combined_"


def _lightgroup(view_layer, socket):
    """The Light Group behind a socket ("Combined_<group>"), else None."""
    if view_layer is None or not socket.startswith(LIGHTGROUP_PREFIX):
        return None
    name = socket[len(LIGHTGROUP_PREFIX):]
    return name if name in view_layer.lightgroups else None


def random_color():
    """A random hue at a fixed, dark saturation / value (node and frame colors)."""
    return colorsys.hsv_to_rgb(random.random(), NODE_COLOR_SV, NODE_COLOR_SV)


def _paint(node):
    node.use_custom_color = True
    node.color = random_color()


def enable_compact_passes(scene, view_layer):
    """Turn on the Light passes the Compact setup needs. Returns how many were off."""
    turned = 0
    for owner, prop in COMPACT_ENABLE.get(scene.render.engine, ()):
        target = getattr(view_layer, owner) if owner else view_layer
        if hasattr(target, prop) and not getattr(target, prop):
            setattr(target, prop, True)
            turned += 1
    return turned


def _compact_layers(prefs, rl, denoise):
    layers = []
    for c in COMPACT:
        light = [o for o in (rl.outputs.get(s) for s in c.light) if o is not None and o.enabled]
        if not light:
            continue
        color = rl.outputs.get(c.color) if c.color else None
        if color is not None and not color.enabled:
            color = None
        dn = denoise and any(prefs.denoises(o.name) for o in light)
        layers.append(Layer(prefs.compact_name(c.key), "RGBA", light, color, dn))
    return layers


def plan_layers(prefs, rl, view_layer, denoise, compact=False, engine=""):
    """The File Output layers for a Render Layers node, in socket order.
    Compact: the Compact layers take the place of the first Light pass they
    replace, and those passes are left out. Known passes with Auto Connect off
    are left out too (the Denoise guides come straight from the Render Layers,
    so they still work)."""
    plan = []
    crypto_done = set()
    compact_done = False
    beauty = rl.outputs.get("Image")
    for out in rl.outputs:
        if not out.enabled:
            continue
        stype = SOCKET_TYPES.get(out.type, "RGBA")
        if compact and out.name in COMPACT_SOCKETS:
            if not compact_done:
                plan.extend(_compact_layers(prefs, rl, denoise))
                compact_done = True
            continue
        base, num = crypto_split(out.name)
        if base:
            if not prefs.connects(base):
                continue
            name = prefs.name_of(base)
            if base not in crypto_done and beauty is not None:
                plan.append(Layer(name, "RGBA", [beauty], None, False))   # the template's beauty layer
                crypto_done.add(base)
            plan.append(Layer(name + num, stype, [out], None, False))
            continue
        entry = BY_SOCKET.get(out.name)
        if entry:
            if not prefs.connects(out.name):
                continue
            dn = denoise and entry.group == "LIGHT" and prefs.denoises(out.name)
            plan.append(Layer(prefs.name_of(out.name, engine), stype, [out], None, dn))
        elif (group := _lightgroup(view_layer, out.name)) is not None:   # Light Group: its name
            dn = denoise and prefs.denoise_lightgroups
            plan.append(Layer(group, stype, [out], None, dn))
        else:   # Shader AOV or a pass this add-on does not know: keep its name
            plan.append(Layer(out.name, stype, [out], None, False))
    return plan


def _socket(sockets, identifier):
    return next(s for s in sockets if s.identifier == identifier)


class _Graph:
    """Helper nodes between the Render Layers and the File Output: collapsed
    nodes in columns (Add | Denoise | Multiply), one row per layer that needs
    any, each row as close as it can get to its File Output socket. Rows of a
    kind ("Compact" chains, "Denoise"-only layers) next to each other share a
    frame; frames never overlap."""

    def __init__(self, tree, rl, plan, fo_y):
        self.tree = tree
        self.x0 = rl.location.x + rl.width + GAP
        cols = []
        if any(len(l.light) > 1 for l in plan):
            cols.append("add")
        if any(l.dn for l in plan):
            cols.append("denoise")
        if any(l.color is not None for l in plan):
            cols.append("multiply")
        self.cols = {c: i for i, c in enumerate(cols)}
        self.width = (len(cols) - 1) * COLUMN + HELPER_WIDTH if cols else 0
        self.count = {"add": 0, "denoise": 0, "multiply": 0}
        self.colors = {}
        self.frames = {}
        # rows: layer index -> (y, frame key)
        self.rows = {}
        prev_y = prev_kind = None
        cluster = 0
        for i, layer in enumerate(plan):
            if not self._needs_nodes(layer):
                continue
            kind = "Compact" if (len(layer.light) > 1 or layer.color is not None) else "Denoise"
            y = fo_y - FO_FIRST_SOCKET - i * SOCKET_DY + HIDDEN_HALF
            if prev_y is not None:
                new_frame = kind != prev_kind or prev_y - y > CLUSTER_GAP
                y = min(y, prev_y - ROW_STEP - (FRAME_GAP if new_frame else 0))
                cluster += new_frame
            self.rows[i] = (y, (kind, cluster))
            prev_y, prev_kind = y, kind

    @staticmethod
    def _needs_nodes(layer):
        return len(layer.light) > 1 or layer.dn or layer.color is not None

    def _frame(self, key):
        if key not in self.frames:
            kind = key[0]
            f = self.tree.nodes.new("NodeFrame")
            f.label = kind
            f.use_custom_color = True
            f.color = self.colors.setdefault(kind, random_color())   # one hue per kind
            self.frames[key] = f
        return self.frames[key]

    def _node(self, row, kind, idname, label):
        y, key = row
        n = self.tree.nodes.new(idname)
        n.parent = self._frame(key)
        n.label = label
        n.hide = True
        n.width = HELPER_WIDTH
        n.location = (self.x0 + self.cols[kind] * COLUMN, y)
        self.count[kind] += 1
        return n

    def _mix(self, row, kind, blend, a, b, label):
        m = self._node(row, kind, "ShaderNodeMix", label)
        m.data_type = "RGBA"
        m.blend_type = blend
        m.clamp_result = False
        m.clamp_factor = True
        _socket(m.inputs, "Factor_Float").default_value = 1.0
        self.tree.links.new(a, _socket(m.inputs, "A_Color"))
        self.tree.links.new(b, _socket(m.inputs, "B_Color"))
        return _socket(m.outputs, "Result_Color")

    def source(self, index, layer, guides):
        """The output socket that feeds layer number `index`."""
        src = layer.light[0]
        row = self.rows.get(index)
        if row is None:
            return src
        for extra in layer.light[1:]:
            src = self._mix(row, "add", "ADD", src, extra, f"{layer.name} light")
        if layer.dn:
            d = self._node(row, "denoise", "CompositorNodeDenoise", f"Denoise {layer.name}")
            self.tree.links.new(src, d.inputs["Image"])
            for guide, inp in guides:
                self.tree.links.new(guide, d.inputs[inp])
            src = d.outputs["Image"]
        if layer.color is not None:
            src = self._mix(row, "multiply", "MULTIPLY", src, layer.color, f"{layer.name} x color")
        return src


def build(context, tree, rl, prefs, denoise, file_name=None, compact=False):
    """Create the File Output (and helper) nodes for one Render Layers node.
    Returns (file output node, messages)."""
    msgs = []
    scene, vl = _view_layer(rl, context)
    engine = scene.render.engine
    if compact and engine not in COMPACT_ENABLE:
        msgs.append(f"{rl.layer}: Compact is for Cycles / Eevee, used Standard ({engine})")
        compact = False
    if compact and vl is not None:
        turned = enable_compact_passes(scene, vl)
        if turned:
            msgs.append(f"{rl.layer}: turned on {turned} Light pass(es) for the Compact setup")
    if denoise and engine != "CYCLES":
        msgs.append(f"{rl.layer}: Denoise is for Cycles, skipped ({engine})")
        denoise = False
    if denoise and vl is not None and not vl.cycles.denoising_store_passes:
        vl.cycles.denoising_store_passes = True   # the Denoise guides (albedo, normal)
        msgs.append(f"{rl.layer}: turned on the Denoising Data passes (Denoise guides)")

    plan = plan_layers(prefs, rl, vl, denoise, compact, engine)
    graph = _Graph(tree, rl, plan, rl.location.y)
    guides = [(o, inp) for o, inp in ((rl.outputs.get(GUIDE_ALBEDO), "Albedo"),
                                      (rl.outputs.get(GUIDE_NORMAL), "Normal"))
              if o is not None and o.enabled]

    fo = tree.nodes.new("CompositorNodeOutputFile")
    fo.label = FILE_OUTPUT_LABEL
    fo.width = FILE_OUTPUT_WIDTH
    _paint(fo)
    fo.location = (graph.x0 + (graph.width + GAP if graph.width else 0), rl.location.y)
    apply_output_settings(prefs, fo, file_name)
    fo.file_output_items.clear()

    for i, layer in enumerate(plan):
        item = fo.file_output_items.new(layer.stype, layer.name)
        dst = fo.inputs.get(item.name)   # item.name: Blender may have made it unique
        tree.links.new(graph.source(i, layer, guides), dst)
    if graph.count["denoise"]:
        msgs.append(f"{rl.layer}: {graph.count['denoise']} layer(s) denoised")
    return fo, msgs
