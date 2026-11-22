# What the File Output node's format panel offers, per file format, so the
# preferences show only valid choices (the node's own panel does the same).
#
# Tables measured on Blender 5.3 by setting every value on a real
# ImageFormatSettings and keeping the ones it accepted.
# Color management lists come from the active OCIO config (PyOpenColorIO,
# bundled with Blender), the same config Blender's own menus read.

import os

import bpy

MULTILAYER = "OPEN_EXR_MULTILAYER"

# Single-image formats (media type Image). Video is left out: passes go to
# image sequences.
IMAGE_FORMATS = ("OPEN_EXR", "PNG", "TIFF", "JPEG", "JPEG2000", "DPX", "CINEON",
                 "HDR", "WEBP", "AVIF", "BMP", "IRIS", "TARGA", "TARGA_RAW")

DEPTHS = {
    "AVIF": ("8", "10", "12"), "JPEG": ("8",), "OPEN_EXR": ("16", "32"), "PNG": ("8", "16"),
    "WEBP": ("8",), "BMP": ("8",), "CINEON": ("10",), "DPX": ("8", "10", "12", "16"),
    "IRIS": ("8",), "JPEG2000": ("8", "12", "16"), "HDR": ("32",), "TARGA": ("8",),
    "TARGA_RAW": ("8",), "TIFF": ("8", "16"), MULTILAYER: ("16", "32"),
}
MODES = {
    "JPEG": ("BW", "RGB"), "WEBP": ("RGB", "RGBA"), "CINEON": ("RGB",),
    "DPX": ("RGB", "RGBA"), "HDR": ("RGB",),
}
ALL_MODES = ("BW", "RGB", "RGBA")
EXR_CODECS_32 = ("NONE", "ZIP", "PIZ", "DWAA", "DWAB", "HTJ2K", "ZIPS", "RLE", "PXR24")
EXR_CODECS_16 = EXR_CODECS_32 + ("B44", "B44A")
QUALITY_FORMATS = ("JPEG", "JPEG2000", "WEBP", "AVIF")
LINEAR_FORMATS = ("OPEN_EXR", MULTILAYER, "HDR")   # the override sets a color space


def is_exr(fmt):
    return fmt in ("OPEN_EXR", MULTILAYER)


def depths(fmt):
    return DEPTHS.get(fmt, ("8",))


def modes(fmt):
    return MODES.get(fmt, ALL_MODES)


def codecs(depth):
    return EXR_CODECS_16 if depth == "16" else EXR_CODECS_32


def rna_items(struct, prop):
    """(identifier, name, description) of a static RNA enum, for labels."""
    return [(e.identifier, e.name, e.description)
            for e in struct.bl_rna.properties[prop].enum_items]


def depth_label(fmt, depth):
    if is_exr(fmt):
        return {"16": "Float (Half)", "32": "Float (Full)"}.get(depth, depth)
    return depth


# -------------------------------------------------------------- color management

_ocio_cache = {}


def _config():
    path = os.environ.get("OCIO") or bpy.utils.system_resource(
        "DATAFILES", path="colormanagement/config.ocio")
    if path in _ocio_cache:
        return _ocio_cache[path]
    cfg = None
    try:
        import PyOpenColorIO as OCIO
        if path and os.path.exists(path):
            cfg = OCIO.Config.CreateFromFile(path)
    except Exception as exc:   # no OCIO: the menus fall back to the scene's values
        print("B-PASS: could not read the OCIO config:", exc)
    _ocio_cache[path] = cfg
    return cfg


def displays():
    cfg = _config()
    return list(cfg.getDisplays()) if cfg else ["sRGB"]


def views(display):
    cfg = _config()
    return list(cfg.getViews(display)) if cfg and display else ["Standard"]


def looks(view):
    """Looks offered for a view: its own '<view> - X' looks if it has any, else the
    generic ones. Values are the full look names, as Blender stores them."""
    cfg = _config()
    names = [lk.getName() for lk in cfg.getLooks()] if cfg else []
    own = [n for n in names if n.startswith(view + " - ")]
    return ["None"] + (own if own else [n for n in names if " - " not in n])


def colorspaces():
    cfg = _config()
    return [c.getName() for c in cfg.getColorSpaces()] if cfg else ["Linear Rec.709"]
