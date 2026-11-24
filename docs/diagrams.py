"""Draw the README's Standard / Compact preset node diagrams (docs/images/*.svg).

Plain SVG in a Blender-like node style, no dependencies:
    python3 docs/diagrams.py
"""

import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
FONT = "DejaVu Sans, Segoe UI, Helvetica, Arial, sans-serif"

# Colors (Blender-ish dark UI)
BG = "#1d1d1d"
NODE = "#303030"
NODE_EDGE = "#161616"
TEXT = "#e6e6e6"
DIM = "#9a9a9a"
HEAD_INPUT = "#83314a"
HEAD_OUTPUT = "#4c6a52"  # the File Output gets a soft random hue in B-PASS
HEAD_MIX = "#5f5f2e"
FRAME = "#3b4250"
SOCK = {"color": "#c7c729", "float": "#a1a1a1", "vector": "#6363c7"}

ROW = 26        # socket row height on the big nodes
HEAD = 30       # node header height
MROW = 22       # row height on the small Mix nodes

# Render Layers outputs: (socket label, socket type, default layer name)
PASSES = [
    ("Image", "color", "rgba"),
    ("Alpha", "float", "alpha"),
    ("Depth", "float", "depth"),
    ("Normal", "vector", "normal"),
    ("Diffuse Direct", "color", "diffuse_direct"),
    ("Diffuse Indirect", "color", "diffuse_indirect"),
    ("Diffuse Color", "color", "diffuse_color"),
    ("Glossy Direct", "color", "glossy_direct"),
    ("Glossy Indirect", "color", "glossy_indirect"),
    ("Glossy Color", "color", "glossy_color"),
    ("Transmission Direct", "color", "transmission_direct"),
    ("Transmission Indirect", "color", "transmission_indirect"),
    ("Transmission Color", "color", "transmission_color"),
    ("Volume Direct", "color", "volume_direct"),
    ("Volume Indirect", "color", "volume_indirect"),
    ("Emission", "color", "emission"),
    ("Environment", "color", "environment"),
]
INDEX = {p[0]: i for i, p in enumerate(PASSES)}

# Compact layers: (layer, light sockets, color socket or None)
COMPACT = [
    ("diffuse", ("Diffuse Direct", "Diffuse Indirect"), "Diffuse Color"),
    ("reflection", ("Glossy Direct", "Glossy Indirect"), "Glossy Color"),
    ("refraction", ("Transmission Direct", "Transmission Indirect"), "Transmission Color"),
    ("volume", ("Volume Direct", "Volume Indirect"), None),
]


class Svg:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.back, self.wires, self.front = [], [], []

    def text(self, x, y, s, size=13, color=TEXT, anchor="start", weight="normal", layer=None):
        (layer if layer is not None else self.front).append(
            f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" font-weight="{weight}" dominant-baseline="middle">{s}</text>')

    def socket(self, x, y, kind):
        self.front.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{SOCK[kind]}" '
                          f'stroke="{NODE_EDGE}" stroke-width="1.5"/>')

    def node(self, x, y, w, h, title, head, hh=HEAD):
        self.front.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{NODE}" '
            f'stroke="{NODE_EDGE}" stroke-width="1.5"/>'
            f'<path d="M{x},{y + hh} v-{hh - 7} q0,-7 7,-7 h{w - 14} q7,0 7,7 v{hh - 7} z" '
            f'fill="{head}"/>')
        self.text(x + 12, y + hh / 2 + 1, title, 13.5, weight="bold")

    def frame(self, x, y, w, h, title):
        self.back.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{FRAME}" '
                         f'fill-opacity="0.55"/>')
        self.text(x + 10, y + 16, title, 13, DIM, weight="bold", layer=self.back)

    def wire(self, x1, y1, x2, y2, kind):
        dx = max(40, (x2 - x1) * 0.5)
        self.wires.append(f'<path d="M{x1},{y1} C{x1 + dx},{y1} {x2 - dx},{y2} {x2},{y2}" '
                          f'fill="none" stroke="{SOCK[kind]}" stroke-width="2.2" stroke-opacity="0.85"/>')

    def save(self, name):
        body = "\n".join(self.back + self.wires + self.front)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}">\n'
               f'<rect width="{self.w}" height="{self.h}" rx="12" fill="{BG}"/>\n{body}\n</svg>\n')
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, name), "w") as f:
            f.write(svg)
        print("wrote", os.path.join(OUT, name))


def heading(svg, title, subtitle):
    svg.text(32, 34, title, 22, weight="bold")
    svg.text(32, 60, subtitle, 13.5, DIM)


def render_layers(svg, x, y, passes, row=ROW, w=210, gap_after_first=0):
    """Draw the Render Layers node; return {socket label: (x, y)} of its outputs."""
    h = HEAD + 10 + row * len(passes) + gap_after_first
    svg.node(x, y, w, h, "Render Layers", HEAD_INPUT)
    out = {}
    for i, (label, kind, _) in enumerate(passes):
        sy = y + HEAD + 5 + row * i + row / 2 + (gap_after_first if i else 0)
        svg.text(x + w - 14, sy, label, 12.5, anchor="end")
        svg.socket(x + w, sy, kind)
        out[label] = (x + w, sy)
    return out


def file_output(svg, x, y, layers, row=ROW, w=220):
    """Draw the File Output node; return {layer: (x, y)} of its inputs."""
    h = HEAD + 10 + row * len(layers)
    svg.node(x, y, w, h, "B-PASS - File Output", HEAD_OUTPUT)
    out = {}
    for i, (layer, kind) in enumerate(layers):
        sy = y + HEAD + 5 + row * i + row / 2
        svg.text(x + 14, sy, layer, 12.5)
        svg.socket(x, sy, kind)
        out[layer] = (x, sy)
    return out


MIX_HEAD = 24
MIX_H = MIX_HEAD + 6 + MROW * 3


def mix(svg, x, y, op, w=130):
    """Draw a small Mix node; return (result socket, input A, input B) positions."""
    svg.node(x, y, w, MIX_H, op, HEAD_MIX, MIX_HEAD)
    r = y + MIX_HEAD + 3 + MROW / 2
    a, b = r + MROW, r + 2 * MROW
    svg.text(x + w - 12, r, "Result", 12, anchor="end")
    svg.text(x + 12, a, "A", 12)
    svg.text(x + 12, b, "B", 12)
    for sx, sy in ((x + w, r), (x, a), (x, b)):
        svg.socket(sx, sy, "color")
    return (x + w, r), (x, a), (x, b)


def standard():
    top = 90
    svg = Svg(820, top + HEAD + 10 + ROW * len(PASSES) + 30)
    heading(svg, "Standard", "The Light passes are turned on, then one layer per enabled pass, named as in the Preferences.")
    src = render_layers(svg, 40, top, PASSES)
    dst = file_output(svg, 560, top, [(layer, kind) for _, kind, layer in PASSES])
    for label, kind, layer in PASSES:
        svg.wire(*src[label], *dst[layer], kind)
    svg.save("standard.svg")


def compact():
    """Only the part that differs from Standard: the Light passes combined.
    Each light group (Direct, Indirect, Color) gets one Add and one Multiply node;
    the Color wire runs through the gap between two Add nodes."""
    top, row, gap = 90, 44, 34
    light = [p for p in PASSES if any(p[0] in (*c[1], c[2]) for c in COMPACT)]
    passes = [PASSES[0]] + light
    rl_h = HEAD + 10 + row * len(passes) + gap
    svg = Svg(1180, top + rl_h + 70)
    heading(svg, "Compact",
            "The Light passes are combined inside Blender: (Direct + Indirect) \u00d7 Color, as in the Blender Manual.")
    src = render_layers(svg, 40, top, passes, row, gap_after_first=gap)
    dst = file_output(svg, 920, top, [("rgba", "color")] + [(c[0], "color") for c in COMPACT], 34)
    svg.wire(*src["Image"], *dst["rgba"], "color")

    add_x, mul_x = 360, 610
    d0 = src[COMPACT[0][1][0]][1]
    last = src[COMPACT[-1][1][0]][1]
    svg.frame(add_x - 26, d0 - 34 - 28, mul_x + 130 + 26 - (add_x - 26), last - 34 + MIX_H + 16 - (d0 - 62),
              "Compact")
    for layer, lights, color in COMPACT:
        d = src[lights[0]][1]                    # the Direct row
        res, a, b = mix(svg, add_x, d - 34, "Add")
        svg.wire(*src[lights[0]], *a, "color")
        svg.wire(*src[lights[1]], *b, "color")
        if color:
            cy = src[color][1]
            res2, a2, b2 = mix(svg, mul_x, cy - (MIX_HEAD + 3 + MROW / 2 + 2 * MROW), "Multiply")
            svg.wire(*res, *a2, "color")
            svg.wire(*src[color], *b2, "color")
            res = res2
        else:                                    # no Multiply: pass under them through a reroute
            rx = mul_x + 130 + 50
            svg.wire(*res, rx, res[1], "color")
            svg.front.append(f'<circle cx="{rx}" cy="{res[1]}" r="5" fill="{SOCK["color"]}"/>')
            res = (rx, res[1])
        svg.wire(*res, *dst[layer], "color")

    svg.text(40, top + rl_h + 34,
             "+ every other pass (Alpha, Depth, Normal, Emission, AOVs, Cryptomatte...) is connected too, one layer each.",
             13, DIM)
    svg.save("compact.svg")


if __name__ == "__main__":
    standard()
    compact()
