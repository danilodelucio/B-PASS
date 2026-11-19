# Render pass catalogue: every Render Layers output this add-on knows, with the
# default layer name it gets on the File Output node.
#
# Socket names are the Blender 5 Render Layers node outputs (checked on 5.3).
# Defaults follow the reference template (lab/): the socket name in snake_case,
# "rgba" for the beauty, Cryptomatte keeps Blender's names.
#
# Outputs that are not in this list (Shader AOVs, Light Groups, anything a
# future Blender adds) keep their socket name on the File Output node.

GROUPS = (
    ("MAIN", "Main"),
    ("DATA", "Data"),
    ("LIGHT", "Light"),
    ("EFFECTS", "Effects"),
    ("CRYPTO", "Cryptomatte"),
    ("DENOISE", "Denoising Data"),
)

# (socket name, default layer name, group, denoised by default)
# The last field only matters in the LIGHT group: the Denoise option touches
# Light passes only. Color passes are albedo (no noise), Emission and
# Environment are clean, so they start off.
PASSES = (
    # Main
    ("Image", "rgba", "MAIN", False),
    ("Alpha", "alpha", "MAIN", False),
    # Data
    ("Depth", "depth", "DATA", False),
    ("Mist", "mist", "DATA", False),
    ("Position", "position", "DATA", False),
    ("Normal", "normal", "DATA", False),
    ("Vector", "vector", "DATA", False),
    ("UV", "uv", "DATA", False),
    ("Object Index", "object_index", "DATA", False),
    ("Material Index", "material_index", "DATA", False),
    ("Debug Sample Count", "debug_sample_count", "DATA", False),
    # Light
    ("Diffuse Direct", "diffuse_direct", "LIGHT", True),
    ("Diffuse Indirect", "diffuse_indirect", "LIGHT", True),
    ("Diffuse Color", "diffuse_color", "LIGHT", False),
    ("Glossy Direct", "glossy_direct", "LIGHT", True),
    ("Glossy Indirect", "glossy_indirect", "LIGHT", True),
    ("Glossy Color", "glossy_color", "LIGHT", False),
    ("Transmission Direct", "transmission_direct", "LIGHT", True),
    ("Transmission Indirect", "transmission_indirect", "LIGHT", True),
    ("Transmission Color", "transmission_color", "LIGHT", False),
    ("Volume Direct", "volume_direct", "LIGHT", True),
    ("Volume Indirect", "volume_indirect", "LIGHT", True),
    ("Volume Scatter", "volume_scatter", "LIGHT", True),
    ("Volume Transmit", "volume_transmit", "LIGHT", True),
    ("Volume Majorant", "volume_majorant", "LIGHT", False),
    ("Emission", "emission", "LIGHT", False),
    ("Environment", "environment", "LIGHT", False),
    # Effects
    ("Ambient Occlusion", "ambient_occlusion", "EFFECTS", False),
    ("Shadow", "shadow", "EFFECTS", False),
    ("Shadow Catcher", "shadow_catcher", "EFFECTS", False),
    ("Transparent", "transparent", "EFFECTS", False),
    ("Grease Pencil", "grease_pencil", "EFFECTS", False),
    # Cryptomatte: the base name. The 00/01/02 sockets become <base>00..02, and
    # a <base> layer fed by the beauty goes in front of them (as in the template).
    ("CryptoObject", "CryptoObject", "CRYPTO", False),
    ("CryptoMaterial", "CryptoMaterial", "CRYPTO", False),
    ("CryptoAsset", "CryptoAsset", "CRYPTO", False),
    # Denoising data (Cycles)
    ("Noisy Image", "noisy_image", "DENOISE", False),
    ("Noisy Shadow Catcher", "noisy_shadow_catcher", "DENOISE", False),
    ("Denoising Albedo", "denoising_albedo", "DENOISE", False),
    ("Denoising Specular Albedo", "denoising_specular_albedo", "DENOISE", False),
    ("Denoising Normal", "denoising_normal", "DENOISE", False),
    ("Denoising Roughness", "denoising_roughness", "DENOISE", False),
    ("Denoising Depth", "denoising_depth", "DENOISE", False),
)

BY_SOCKET = {p[0]: p for p in PASSES}
CRYPTO_BASES = tuple(p[0] for p in PASSES if p[2] == "CRYPTO")


def prop_id(socket):
    """Name property for a socket ("Diffuse Direct" -> "name_diffuse_direct")."""
    return "name_" + socket.lower().replace(" ", "_")


def denoise_id(socket):
    """Denoise toggle for a Light socket ("Diffuse Direct" -> "dn_diffuse_direct")."""
    return "dn_" + socket.lower().replace(" ", "_")


def crypto_split(socket):
    """'CryptoObject01' -> ('CryptoObject', '01'); anything else -> (None, None)."""
    for base in CRYPTO_BASES:
        if socket.startswith(base) and socket[len(base):].isdigit():
            return base, socket[len(base):]
    return None, None
