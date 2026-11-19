# Render pass catalogue: every Render Layers output this add-on knows, with the
# default name it gets on the File Output node.
#
# Socket names are the Blender 5 Render Layers node outputs (checked on 5.3).
# Each entry: (socket name, default output name, group).

GROUPS = (
    ("MAIN", "Main"),
    ("DATA", "Data"),
    ("LIGHT", "Light"),
    ("EFFECTS", "Effects"),
    ("CRYPTO", "Cryptomatte"),
    ("DENOISE", "Denoising data"),
)

PASSES = (
    # Main
    ("Image", "rgba", "MAIN"),
    ("Alpha", "alpha", "MAIN"),
    # Data
    ("Depth", "depth", "DATA"),
    ("Mist", "mist", "DATA"),
    ("Position", "position", "DATA"),
    ("Normal", "normal", "DATA"),
    ("Vector", "motion", "DATA"),
    ("UV", "uv", "DATA"),
    ("Object Index", "indexOB", "DATA"),
    ("Material Index", "indexMA", "DATA"),
    # Light
    ("Diffuse Direct", "diffuse_direct", "LIGHT"),
    ("Diffuse Indirect", "diffuse_indirect", "LIGHT"),
    ("Diffuse Color", "diffuse_color", "LIGHT"),
    ("Glossy Direct", "glossy_direct", "LIGHT"),
    ("Glossy Indirect", "glossy_indirect", "LIGHT"),
    ("Glossy Color", "glossy_color", "LIGHT"),
    ("Transmission Direct", "transmission_direct", "LIGHT"),
    ("Transmission Indirect", "transmission_indirect", "LIGHT"),
    ("Transmission Color", "transmission_color", "LIGHT"),
    ("Volume Direct", "volume_direct", "LIGHT"),
    ("Volume Indirect", "volume_indirect", "LIGHT"),
    ("Volume Scatter", "volume_scatter", "LIGHT"),
    ("Volume Transmit", "volume_transmit", "LIGHT"),
    ("Volume Majorant", "volume_majorant", "LIGHT"),
    ("Emission", "emission", "LIGHT"),
    ("Environment", "env", "LIGHT"),
    # Effects
    ("Ambient Occlusion", "ambient_occlusion", "EFFECTS"),
    ("Shadow", "shadow", "EFFECTS"),
    ("Shadow Catcher", "shadow_catcher", "EFFECTS"),
    ("Transparent", "transparent", "EFFECTS"),
    ("Grease Pencil", "grease_pencil", "EFFECTS"),
    # Cryptomatte (the 00/01/02 sockets share one base name)
    ("CryptoObject", "CryptoObject", "CRYPTO"),
    ("CryptoMaterial", "CryptoMaterial", "CRYPTO"),
    ("CryptoAsset", "CryptoAsset", "CRYPTO"),
    # Denoising data (Cycles)
    ("Noisy Image", "noisy_image", "DENOISE"),
    ("Noisy Shadow Catcher", "noisy_shadow_catcher", "DENOISE"),
    ("Denoising Albedo", "denoising_albedo", "DENOISE"),
    ("Denoising Specular Albedo", "denoising_specular_albedo", "DENOISE"),
    ("Denoising Normal", "denoising_normal", "DENOISE"),
    ("Denoising Roughness", "denoising_roughness", "DENOISE"),
    ("Denoising Depth", "denoising_depth", "DENOISE"),
)


def prop_id(socket):
    """Preference property name for a socket ("Diffuse Direct" -> "name_diffuse_direct")."""
    return "name_" + socket.lower().replace(" ", "_")
