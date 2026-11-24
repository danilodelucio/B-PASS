# Render pass catalogue: every Render Layers output this add-on knows, with the
# default layer name it gets on the File Output node, plus the Compact setup.
#
# Socket names are the Blender 5 Render Layers node outputs (checked on 5.3).
# Defaults follow the reference template (lab/): the socket name in snake_case,
# "rgba" for the beauty, Cryptomatte keeps Blender's names.
#
# Outputs that are not in this list (Shader AOVs, anything a future Blender
# adds) keep their socket name on the File Output node; Light Groups
# ("Combined_<group>") get the group name.

from collections import namedtuple

# Blender manual: how the passes combine back into the beauty.
MANUAL_URL = "https://docs.blender.org/manual/en/latest/render/layers/passes.html#combining"
MANUAL_TEXT = "Blender Manual: Combining Passes"

GROUPS = (
    ("MAIN", "Main"),
    ("DATA", "Data"),
    ("LIGHT", "Light"),
    ("CRYPTO", "Cryptomatte"),
    ("DENOISE", "Denoising Data"),
)

# Sub-titles of the Light group, as in the View Layer > Passes > Light panel.
# An engine in parentheses: only that engine has those passes.
LIGHT_SUBS = (
    ("DIFFUSE", "Diffuse"),
    ("GLOSSY", "Glossy (Cycles) / Specular (Eevee)"),
    ("TRANSMISSION", "Transmission (Cycles)"),
    ("VOLUME", "Volume"),
    ("OTHER", "Other"),
)

# socket: Render Layers output; default: layer name; group / sub: where the
# preferences list it; denoise: the Denoise option touches it by default (Light
# only: Color passes are albedo, no noise; Emission / Environment are clean);
# label: row label in the preferences; connect: the pass goes to the File Output
# by default (off for the Denoising Data group: Cycles turns all of it on at
# once, and the Denoise option only needs its guides on the Render Layers node);
# eevee: (row label, default layer name) when Eevee shows the same socket under
# another name (Blender's View Layer panel and the manual), else None.
Pass = namedtuple("Pass", "socket default group sub denoise label connect eevee")


def _p(socket, default, group, sub="", denoise=False, label=None, connect=True, eevee=None):
    return Pass(socket, default, group, sub, denoise, label or socket, connect, eevee)


PASSES = (
    # Main
    _p("Image", "rgba", "MAIN"),
    _p("Alpha", "alpha", "MAIN"),
    # Data
    _p("Depth", "depth", "DATA"),
    _p("Mist", "mist", "DATA"),
    _p("Position", "position", "DATA"),
    _p("Normal", "normal", "DATA"),
    _p("Vector", "vector", "DATA"),
    _p("UV", "uv", "DATA"),
    _p("Object Index", "object_index", "DATA"),
    _p("Material Index", "material_index", "DATA"),
    _p("Grease Pencil", "grease_pencil", "DATA"),
    _p("Debug Sample Count", "debug_sample_count", "DATA"),
    # Light
    _p("Diffuse Direct", "diffuse_direct", "LIGHT", "DIFFUSE", True, "Direct (Cycles)",
       eevee=("Light (Eevee)", "diffuse_light")),
    _p("Diffuse Indirect", "diffuse_indirect", "LIGHT", "DIFFUSE", True, "Indirect (Cycles)"),
    _p("Diffuse Color", "diffuse_color", "LIGHT", "DIFFUSE", False, "Color"),
    _p("Glossy Direct", "glossy_direct", "LIGHT", "GLOSSY", True, "Direct (Cycles)",
       eevee=("Light (Eevee)", "specular_light")),
    _p("Glossy Indirect", "glossy_indirect", "LIGHT", "GLOSSY", True, "Indirect (Cycles)"),
    _p("Glossy Color", "glossy_color", "LIGHT", "GLOSSY", False, "Color (Cycles)",
       eevee=("Color (Eevee)", "specular_color")),
    _p("Transmission Direct", "transmission_direct", "LIGHT", "TRANSMISSION", True, "Direct"),
    _p("Transmission Indirect", "transmission_indirect", "LIGHT", "TRANSMISSION", True, "Indirect"),
    _p("Transmission Color", "transmission_color", "LIGHT", "TRANSMISSION", False, "Color"),
    _p("Volume Direct", "volume_direct", "LIGHT", "VOLUME", True, "Direct (Cycles)",
       eevee=("Light (Eevee)", "volume_light")),
    _p("Volume Indirect", "volume_indirect", "LIGHT", "VOLUME", True, "Indirect (Cycles)"),
    _p("Emission", "emission", "LIGHT", "OTHER"),
    _p("Environment", "environment", "LIGHT", "OTHER"),
    _p("Ambient Occlusion", "ambient_occlusion", "LIGHT", "OTHER"),
    _p("Shadow", "shadow", "LIGHT", "OTHER", label="Shadow (Eevee)"),
    _p("Transparent", "transparent", "LIGHT", "OTHER", label="Transparent (Eevee)"),
    _p("Shadow Catcher", "shadow_catcher", "LIGHT", "OTHER", label="Shadow Catcher (Cycles)"),
    # Cryptomatte: the base name. The 00/01/02 sockets become <base>00..02, and
    # a <base> layer fed by the beauty goes in front of them (as in the template).
    _p("CryptoObject", "CryptoObject", "CRYPTO"),
    _p("CryptoMaterial", "CryptoMaterial", "CRYPTO"),
    _p("CryptoAsset", "CryptoAsset", "CRYPTO"),
    # Denoising data (Cycles)
    _p("Noisy Image", "noisy_image", "DENOISE", connect=False),
    _p("Noisy Shadow Catcher", "noisy_shadow_catcher", "DENOISE", connect=False),
    _p("Denoising Albedo", "denoising_albedo", "DENOISE", connect=False),
    _p("Denoising Diffuse Albedo", "denoising_diffuse_albedo", "DENOISE", connect=False),
    _p("Denoising Specular Albedo", "denoising_specular_albedo", "DENOISE", connect=False),
    _p("Denoising Normal", "denoising_normal", "DENOISE", connect=False),
    _p("Denoising Roughness", "denoising_roughness", "DENOISE", connect=False),
    _p("Denoising Depth", "denoising_depth", "DENOISE", connect=False),
)

BY_SOCKET = {p.socket: p for p in PASSES}
CRYPTO_BASES = tuple(p.socket for p in PASSES if p.group == "CRYPTO")

# ---- Compact setup: the Light passes merged into a few layers, the way the
# Combined pass is built (Blender manual, Passes):
#   diffuse = (Direct + Indirect) x Color, same for Glossy and Transmission.
#   layer = (sum of the light sockets) x color socket
# A socket a view layer lacks (Eevee has no Indirect, no Transmission) is left
# out of the sum; a layer with no light socket at all is not made.
# (key, row label, default layer name, light sockets, color socket)
Compact = namedtuple("Compact", "key label default light color")
COMPACT = (
    Compact("diffuse", "Diffuse", "diffuse", ("Diffuse Direct", "Diffuse Indirect"), "Diffuse Color"),
    Compact("reflection", "Reflection", "reflection", ("Glossy Direct", "Glossy Indirect"), "Glossy Color"),
    Compact("refraction", "Refraction", "refraction",
            ("Transmission Direct", "Transmission Indirect"), "Transmission Color"),
    Compact("volume", "Volume", "volume", ("Volume Direct", "Volume Indirect"), None),
)
# The sockets the Compact layers replace on the File Output node.
COMPACT_SOCKETS = frozenset(
    s for c in COMPACT for s in (*c.light, *((c.color,) if c.color else ())))

# The view layer passes the Standard and Compact presets turn on: the Light
# passes the Combined pass is built from. Per engine: (owner, property), owner
# "" = the view layer itself, else the engine settings ("cycles" / "eevee").
BEAUTY_ENABLE = {
    "CYCLES": (
        ("", "use_pass_diffuse_direct"), ("", "use_pass_diffuse_indirect"), ("", "use_pass_diffuse_color"),
        ("", "use_pass_glossy_direct"), ("", "use_pass_glossy_indirect"), ("", "use_pass_glossy_color"),
        ("", "use_pass_transmission_direct"), ("", "use_pass_transmission_indirect"),
        ("", "use_pass_transmission_color"),
        ("cycles", "use_pass_volume_direct"), ("cycles", "use_pass_volume_indirect"),
        ("", "use_pass_emit"), ("", "use_pass_environment"),
    ),
    "BLENDER_EEVEE": (
        ("", "use_pass_diffuse_direct"), ("", "use_pass_diffuse_color"),
        ("", "use_pass_glossy_direct"), ("", "use_pass_glossy_color"),
        ("eevee", "use_pass_volume_direct"),
        ("", "use_pass_emit"), ("", "use_pass_environment"),
    ),
}


def prop_id(socket):
    """Name property for a socket ("Diffuse Direct" -> "name_diffuse_direct")."""
    return "name_" + socket.lower().replace(" ", "_")


def denoise_id(socket):
    """Denoise toggle for a Light socket ("Diffuse Direct" -> "dn_diffuse_direct")."""
    return "dn_" + socket.lower().replace(" ", "_")


def eevee_id(socket):
    """Eevee name property for a socket ("Glossy Color" -> "ename_glossy_color")."""
    return "ename_" + socket.lower().replace(" ", "_")


def connect_id(socket):
    """Auto Connect toggle for a socket ("Noisy Image" -> "ac_noisy_image")."""
    return "ac_" + socket.lower().replace(" ", "_")


def is_eevee(engine):
    return engine.startswith("BLENDER_EEVEE")


def compact_id(key):
    """Name property for a Compact layer ("reflection" -> "cname_reflection")."""
    return "cname_" + key


def crypto_split(socket):
    """'CryptoObject01' -> ('CryptoObject', '01'); anything else -> (None, None)."""
    for base in CRYPTO_BASES:
        if socket.startswith(base) and socket[len(base):].isdigit():
            return base, socket[len(base):]
    return None, None
