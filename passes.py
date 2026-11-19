# Render pass catalogue: every Render Layers output this add-on knows, with the
# default layer name it gets on the File Output node, plus the Compact setup.
#
# Socket names are the Blender 5 Render Layers node outputs (checked on 5.3).
# Defaults follow the reference template (lab/): the socket name in snake_case,
# "rgba" for the beauty, Cryptomatte keeps Blender's names.
#
# Outputs that are not in this list (Shader AOVs, Light Groups, anything a
# future Blender adds) keep their socket name on the File Output node.

from collections import namedtuple

GROUPS = (
    ("MAIN", "Main"),
    ("DATA", "Data"),
    ("LIGHT", "Light"),
    ("CRYPTO", "Cryptomatte"),
    ("DENOISE", "Denoising Data"),
)

# Sub-titles of the Light group, as in the View Layer > Passes > Light panel.
# (id, title, note: what Eevee calls it / which engine has it)
LIGHT_SUBS = (
    ("DIFFUSE", "Diffuse", "Eevee: Light, Color"),
    ("GLOSSY", "Glossy", "Eevee: Specular Light, Color"),
    ("TRANSMISSION", "Transmission", "Cycles only"),
    ("VOLUME", "Volume", "Eevee: Light"),
    ("OTHER", "Other", ""),
)

# socket: Render Layers output; default: layer name; group / sub: where the
# preferences list it; denoise: the Denoise option touches it by default (Light
# only: Color passes are albedo, no noise; Emission / Environment are clean);
# label: row label in the preferences.
Pass = namedtuple("Pass", "socket default group sub denoise label")


def _p(socket, default, group, sub="", denoise=False, label=None):
    return Pass(socket, default, group, sub, denoise, label or socket)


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
    _p("Diffuse Direct", "diffuse_direct", "LIGHT", "DIFFUSE", True, "Direct"),
    _p("Diffuse Indirect", "diffuse_indirect", "LIGHT", "DIFFUSE", True, "Indirect"),
    _p("Diffuse Color", "diffuse_color", "LIGHT", "DIFFUSE", False, "Color"),
    _p("Glossy Direct", "glossy_direct", "LIGHT", "GLOSSY", True, "Direct"),
    _p("Glossy Indirect", "glossy_indirect", "LIGHT", "GLOSSY", True, "Indirect"),
    _p("Glossy Color", "glossy_color", "LIGHT", "GLOSSY", False, "Color"),
    _p("Transmission Direct", "transmission_direct", "LIGHT", "TRANSMISSION", True, "Direct"),
    _p("Transmission Indirect", "transmission_indirect", "LIGHT", "TRANSMISSION", True, "Indirect"),
    _p("Transmission Color", "transmission_color", "LIGHT", "TRANSMISSION", False, "Color"),
    _p("Volume Direct", "volume_direct", "LIGHT", "VOLUME", True, "Direct"),
    _p("Volume Indirect", "volume_indirect", "LIGHT", "VOLUME", True, "Indirect"),
    _p("Volume Scatter", "volume_scatter", "LIGHT", "VOLUME", True, "Scatter"),
    _p("Volume Transmit", "volume_transmit", "LIGHT", "VOLUME", True, "Transmit"),
    _p("Volume Majorant", "volume_majorant", "LIGHT", "VOLUME", False, "Majorant"),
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
    _p("Noisy Image", "noisy_image", "DENOISE"),
    _p("Noisy Shadow Catcher", "noisy_shadow_catcher", "DENOISE"),
    _p("Denoising Albedo", "denoising_albedo", "DENOISE"),
    _p("Denoising Diffuse Albedo", "denoising_diffuse_albedo", "DENOISE"),
    _p("Denoising Specular Albedo", "denoising_specular_albedo", "DENOISE"),
    _p("Denoising Normal", "denoising_normal", "DENOISE"),
    _p("Denoising Roughness", "denoising_roughness", "DENOISE"),
    _p("Denoising Depth", "denoising_depth", "DENOISE"),
)

BY_SOCKET = {p.socket: p for p in PASSES}
CRYPTO_BASES = tuple(p.socket for p in PASSES if p.group == "CRYPTO")

# ---- Compact setup: the Light passes merged into a few layers.
#   layer = (sum of the light sockets) x color socket
# A socket a view layer lacks (Eevee has no Indirect, no Transmission) is left
# out of the sum; a layer with no light socket at all is not made.
# (key, row label, default layer name, light sockets, color socket)
Compact = namedtuple("Compact", "key label default light color")
COMPACT = (
    Compact("diffuse_light", "Diffuse Light", "diffuse_light", ("Diffuse Direct", "Diffuse Indirect"), None),
    Compact("diffuse_albedo", "Diffuse Albedo", "diffuse_albedo", ("Diffuse Color",), None),
    Compact("reflection", "Reflection", "reflection", ("Glossy Direct", "Glossy Indirect"), "Glossy Color"),
    Compact("refraction", "Refraction", "refraction",
            ("Transmission Direct", "Transmission Indirect"), "Transmission Color"),
    Compact("volume", "Volume", "volume", ("Volume Direct", "Volume Indirect"), None),
)
# The sockets the Compact layers replace on the File Output node.
COMPACT_SOCKETS = frozenset(
    s for c in COMPACT for s in (*c.light, *((c.color,) if c.color else ())))

# The view layer passes Compact turns on, per engine: (owner, property), owner
# "" = the view layer itself, else the engine settings ("cycles" / "eevee").
COMPACT_ENABLE = {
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


def compact_id(key):
    """Name property for a Compact layer ("reflection" -> "cname_reflection")."""
    return "cname_" + key


def crypto_split(socket):
    """'CryptoObject01' -> ('CryptoObject', '01'); anything else -> (None, None)."""
    for base in CRYPTO_BASES:
        if socket.startswith(base) and socket[len(base):].isdigit():
            return base, socket[len(base):]
    return None, None
