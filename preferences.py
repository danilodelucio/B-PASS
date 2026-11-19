# Add-on preferences (Edit > Preferences > Add-ons > Blender Passes Auto Setup),
# set once and used by every setup:
#   * Output: the File Output node's own settings (directory, file name, format,
#     color depth, codec, color management), laid out like the node's panel.
#   * Layer Names: the File Output layer name of every render pass, and which
#     Light passes the Denoise option touches.

import json

import bpy
from bpy_extras.io_utils import ExportHelper, ImportHelper

from . import formats
from .passes import COMPACT, GROUPS, LIGHT_SUBS, PASSES, compact_id, denoise_id, prop_id

SETTINGS_KIND = "bpas_settings"
SETTINGS_VERSION = 1
# Enums computed from a hidden "<name>_s" string: the string is what gets saved.
DYNAMIC_ENUMS = ("color_mode", "color_depth", "exr_codec", "display", "view", "look", "colorspace")

# Dynamic enum items must stay referenced while Blender shows them.
_items_keep = {}


def _dyn_enum(name, store, values, label=None, description="", default=None):
    """An enum whose choices depend on other settings (color depth on the file
    format, view on the display...). The value lives in the string property
    `store`; a stored value the current choices lack reads as the default when
    that is a choice, else the last choice."""

    def items(self, _context):
        vals = values(self)
        out = [(v, label(self, v) if label else v, "", i) for i, v in enumerate(vals)]
        _items_keep[store] = out
        return out

    def get(self):
        vals = values(self)
        cur = getattr(self, store)
        if cur in vals:
            return vals.index(cur)
        return vals.index(default) if default in vals else len(vals) - 1

    def set_(self, index):
        vals = values(self)
        if 0 <= index < len(vals):
            setattr(self, store, vals[index])

    return bpy.props.EnumProperty(name=name, description=description, items=items, get=get, set=set_)


def _file_format_items():
    names = {i: (n, d) for i, n, d in formats.rna_items(bpy.types.ImageFormatSettings, "file_format")}
    return [(f, names.get(f, (f, ""))[0], names.get(f, (f, ""))[1]) for f in formats.IMAGE_FORMATS]


def _tiff_items():
    return formats.rna_items(bpy.types.ImageFormatSettings, "tiff_codec")


OUTPUT_PROPS = (
    "directory", "file_name", "save_as_render", "media_type", "file_format",
    "color_mode_s", "color_depth_s", "exr_codec_s", "quality", "compression", "tiff_codec",
    "color_management", "display_s", "view_s", "look_s", "exposure", "gamma", "colorspace_s",
)


def _annotations():
    P = bpy.props
    ann = {
        # ---- Output (defaults from the reference template)
        # PATH_SUPPORTS_BLEND_RELATIVE: without it Blender paints a "//" path red
        # (preferences belong to no .blend file, so it assumes "//" cannot resolve).
        "directory": P.StringProperty(
            name="Directory", subtype="DIR_PATH", default="//output/{blend_name}",
            options={"PATH_SUPPORTS_BLEND_RELATIVE"},
            description="Folder the File Output node writes to (path templates such as {blend_name} work)"),
        "file_name": P.StringProperty(
            name="File Name", default="{blend_name}.####",
            description="File name of the File Output node (#### = frame number). "
                        "With several Render Layers selected, each view layer name is added to it"),
        "save_as_render": P.BoolProperty(
            name="Save as Render", default=True,
            description="Apply the render color management (view transform, look) to the saved images"),
        "media_type": P.EnumProperty(
            name="Media Type", default="MULTI_LAYER_IMAGE",
            items=(("IMAGE", "Image", "One image file per pass"),
                   ("MULTI_LAYER_IMAGE", "Multi-Layer EXR", "Every pass as a layer of one OpenEXR file"))),
        "file_format": P.EnumProperty(name="File Format", items=_file_format_items(), default="OPEN_EXR"),
        "color_mode_s": P.StringProperty(default="RGBA", options={"HIDDEN"}),
        "color_depth_s": P.StringProperty(default="32", options={"HIDDEN"}),
        "exr_codec_s": P.StringProperty(default="PIZ", options={"HIDDEN"}),
        "quality": P.IntProperty(name="Quality", default=90, min=0, max=100, subtype="PERCENTAGE"),
        "compression": P.IntProperty(name="Compression", default=15, min=0, max=100, subtype="PERCENTAGE"),
        "tiff_codec": P.EnumProperty(name="Compression", items=_tiff_items(), default="DEFLATE"),
        "color_management": P.EnumProperty(
            name="Color Management", default="FOLLOW_SCENE",
            items=(("FOLLOW_SCENE", "Follow Scene", "Use the scene's color management"),
                   ("OVERRIDE", "Override", "Use the settings below"))),
        "display_s": P.StringProperty(default="sRGB", options={"HIDDEN"}),
        "view_s": P.StringProperty(default="Standard", options={"HIDDEN"}),
        "look_s": P.StringProperty(default="None", options={"HIDDEN"}),
        "exposure": P.FloatProperty(name="Exposure", default=0.0, soft_min=-10, soft_max=10),
        "gamma": P.FloatProperty(name="Gamma", default=1.0, min=0.0, soft_max=5),
        "colorspace_s": P.StringProperty(default="Linear Rec.709", options={"HIDDEN"}),
        # ---- Layer names
        "denoise_lightgroups": P.BoolProperty(
            name="Denoise Light Groups", default=True,
            description="The Denoise option also denoises the Light Group passes"),
        # ---- Collapsed / expanded boxes
        "show_output": P.BoolProperty(name="Output", default=True),
        "show_names": P.BoolProperty(name="Layer Names", default=True),
    }
    ann["color_mode"] = _dyn_enum(
        "Color", "color_mode_s", default="RGBA", values=lambda s: formats.modes(s.effective_format()))
    ann["color_depth"] = _dyn_enum(
        "Color Depth", "color_depth_s", default="32", values=lambda s: formats.depths(s.effective_format()),
        label=lambda s, v: formats.depth_label(s.effective_format(), v))
    ann["exr_codec"] = _dyn_enum(
        "Codec", "exr_codec_s", default="PIZ", values=lambda s: formats.codecs(s.value("color_depth")))
    ann["display"] = _dyn_enum("Display", "display_s", default="sRGB", values=lambda s: formats.displays())
    ann["view"] = _dyn_enum("View", "view_s", default="Standard", values=lambda s: formats.views(s.value("display")))
    ann["look"] = _dyn_enum(
        "Look", "look_s", default="None", values=lambda s: formats.looks(s.value("view")),
        label=lambda s, v: v.split(" - ", 1)[1] if " - " in v else v)
    ann["colorspace"] = _dyn_enum("Color Space", "colorspace_s", default="Linear Rec.709", values=lambda s: formats.colorspaces())
    for p in PASSES:
        ann[prop_id(p.socket)] = P.StringProperty(
            name=p.socket, default=p.default, description=f'Layer name for the "{p.socket}" pass')
        if p.group == "LIGHT":
            ann[denoise_id(p.socket)] = P.BoolProperty(
                name="Denoise", default=p.denoise, description=f'The Denoise option denoises "{p.socket}"')
    for c in COMPACT:
        ann[compact_id(c.key)] = P.StringProperty(
            name=c.label, default=c.default, description=f'Layer name for the Compact "{c.label}" layer')
    for gid in (*(g for g, _l in GROUPS), "COMPACT"):
        ann["show_" + gid.lower()] = P.BoolProperty(name="Show", default=(gid == "MAIN"))
    return ann


class BPAS_OT_reset_names(bpy.types.Operator):
    """Set every layer name and denoise choice back to its default"""

    bl_idname = "bpas.reset_names"
    bl_label = "Reset Layer Names"
    bl_options = {"INTERNAL"}

    def execute(self, context):
        prefs = get_prefs(context)
        for p in PASSES:
            prefs.property_unset(prop_id(p.socket))
            if p.group == "LIGHT":
                prefs.property_unset(denoise_id(p.socket))
        for c in COMPACT:
            prefs.property_unset(compact_id(c.key))
        prefs.property_unset("denoise_lightgroups")
        return {"FINISHED"}


class BPAS_OT_reset_output(bpy.types.Operator):
    """Set the output settings back to their defaults"""

    bl_idname = "bpas.reset_output"
    bl_label = "Reset Output Settings"
    bl_options = {"INTERNAL"}

    def execute(self, context):
        prefs = get_prefs(context)
        for name in OUTPUT_PROPS:
            prefs.property_unset(name)
        return {"FINISHED"}


def _settings_props(prefs):
    """The preference names an export / import carries (not UI state)."""
    for prop in prefs.bl_rna.properties:
        name = prop.identifier
        if name in ("rna_type", "bl_idname") or name.startswith("show_") or name in DYNAMIC_ENUMS:
            continue
        yield name


class BPAS_OT_export_settings(bpy.types.Operator, ExportHelper):
    """Save the output settings, layer names and denoise choices to a JSON file"""

    bl_idname = "bpas.export_settings"
    bl_label = "Export Settings"
    bl_options = {"INTERNAL"}

    filename_ext = ".json"
    filter_glob: bpy.props.StringProperty(default="*.json", options={"HIDDEN"})

    def invoke(self, context, event):
        self.filepath = "bpas_settings.json"
        return ExportHelper.invoke(self, context, event)

    def execute(self, context):
        prefs = get_prefs(context)
        data = {"kind": SETTINGS_KIND, "version": SETTINGS_VERSION,
                "settings": {n: getattr(prefs, n) for n in _settings_props(prefs)}}
        with open(self.filepath, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, sort_keys=True)
        self.report({"INFO"}, f"Saved BPAS settings: {self.filepath}")
        return {"FINISHED"}


class BPAS_OT_import_settings(bpy.types.Operator, ImportHelper):
    """Load output settings, layer names and denoise choices from a JSON file"""

    bl_idname = "bpas.import_settings"
    bl_label = "Import Settings"
    bl_options = {"INTERNAL"}

    filename_ext = ".json"
    filter_glob: bpy.props.StringProperty(default="*.json", options={"HIDDEN"})

    def execute(self, context):
        try:
            with open(self.filepath, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError) as exc:
            self.report({"ERROR"}, f"Could not read {self.filepath}: {exc}")
            return {"CANCELLED"}
        if not isinstance(data, dict) or data.get("kind") != SETTINGS_KIND:
            self.report({"ERROR"}, "Not a BPAS settings file")
            return {"CANCELLED"}
        prefs = get_prefs(context)
        known = set(_settings_props(prefs))
        loaded = skipped = 0
        for name, value in data.get("settings", {}).items():
            if name not in known:
                skipped += 1
                continue
            try:
                setattr(prefs, name, value)
                loaded += 1
            except (TypeError, ValueError):
                skipped += 1
        msg = f"Loaded {loaded} BPAS setting(s)" + (f", skipped {skipped}" if skipped else "")
        self.report({"WARNING"} if skipped else {"INFO"}, msg)
        return {"FINISHED"}


def _section(layout, owner, show_prop, text):
    """A collapsible box; returns its column, or None when collapsed."""
    box = layout.box()
    shown = getattr(owner, show_prop)
    box.prop(owner, show_prop, text=text, emboss=False, icon="DOWNARROW_HLT" if shown else "RIGHTARROW")
    return box.column() if shown else None


class BPAS_Preferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    __annotations__ = _annotations()

    # ---- resolved values (what the File Output node gets)
    def effective_format(self):
        return formats.MULTILAYER if self.media_type == "MULTI_LAYER_IMAGE" else self.file_format

    def value(self, name):
        """The current value of a dynamic enum ('color_depth', 'view'...)."""
        return getattr(self, name)

    def name_of(self, socket):
        """The layer name set for a socket (falls back to the socket name)."""
        return getattr(self, prop_id(socket), "") or socket

    def compact_name(self, key):
        return getattr(self, compact_id(key), "") or key

    def denoises(self, socket):
        return bool(getattr(self, denoise_id(socket), False))

    # ---- UI
    def draw(self, context):
        layout = self.layout
        row = layout.row(align=True)
        row.operator(BPAS_OT_import_settings.bl_idname, icon="IMPORT")
        row.operator(BPAS_OT_export_settings.bl_idname, icon="EXPORT")
        col = _section(layout, self, "show_output", "Output")
        if col:
            self.draw_output(col)
        col = _section(layout, self, "show_names", "Layer Names")
        if col:
            self.draw_names(col)

    def draw_output(self, col):
        col.use_property_split = True
        col.use_property_decorate = False
        col.prop(self, "directory")
        col.prop(self, "file_name")
        col.prop(self, "save_as_render")
        col.separator()
        fmt = self.effective_format()
        col.row().prop(self, "media_type", expand=True)
        if self.media_type == "IMAGE":
            col.prop(self, "file_format")
        if fmt != formats.MULTILAYER:
            col.row().prop(self, "color_mode", expand=True)
        if len(formats.depths(fmt)) > 1:
            col.row().prop(self, "color_depth", expand=True)
        if formats.is_exr(fmt):
            col.prop(self, "exr_codec")
        if fmt in formats.QUALITY_FORMATS:
            col.prop(self, "quality")
        if fmt == "PNG":
            col.prop(self, "compression")
        if fmt == "TIFF":
            col.prop(self, "tiff_codec")
        col.separator()
        col.row().prop(self, "color_management", expand=True)
        if self.color_management == "OVERRIDE":
            if fmt in formats.LINEAR_FORMATS:
                col.prop(self, "colorspace")
            else:
                col.prop(self, "display")
                col.prop(self, "view")
                col.prop(self, "look")
                col.prop(self, "exposure")
                col.prop(self, "gamma")
        col.separator()
        col.operator(BPAS_OT_reset_output.bl_idname, icon="LOOP_BACK")

    def draw_names(self, col):
        col.label(text="Layer name of each render pass on the File Output node.")
        col.label(text="Shader AOVs and Light Groups keep the names you gave them.")
        col.operator("wm.url_open", text="Blender Manual: Render Passes", icon="HELP").url = \
            "https://docs.blender.org/manual/en/latest/render/layers/passes.html"
        for gid, label in GROUPS:
            sub = _section(col, self, "show_" + gid.lower(), label)
            if not sub:
                continue
            if gid == "LIGHT":
                self.draw_light(sub)
                continue
            for p in PASSES:
                if p.group == gid:
                    self.draw_row(sub, p)
            if gid == "CRYPTO":
                sub.label(text="Sockets 00/01/02 get the name plus the number.")
        sub = _section(col, self, "show_compact", "Compact Setup")
        if sub:
            sub.label(text="Layers the Compact setup merges the Light passes into.")
            for c in COMPACT:
                row = sub.row().split(factor=0.35)
                row.label(text=c.label)
                row.prop(self, compact_id(c.key), text="")
        col.separator()
        col.operator(BPAS_OT_reset_names.bl_idname, icon="LOOP_BACK")

    def draw_row(self, layout, p):
        row = layout.row(align=True)
        split = row.split(factor=0.35)
        split.label(text=p.label)
        split.prop(self, prop_id(p.socket), text="")
        if p.group == "LIGHT":
            row.prop(self, denoise_id(p.socket), text="", icon="SHADERFX")

    def draw_light(self, layout):
        layout.label(text="Tick the passes the Denoise option should denoise.", icon="INFO")
        for sid, title in LIGHT_SUBS:
            layout.separator(type="LINE")
            layout.label(text=title)
            box = layout.column(align=True)
            for p in PASSES:
                if p.sub == sid:
                    self.draw_row(box, p)
        layout.separator(type="LINE")
        layout.prop(self, "denoise_lightgroups")


def get_prefs(context=None):
    context = context or bpy.context
    return context.preferences.addons[__package__].preferences


classes = (BPAS_OT_reset_names, BPAS_OT_reset_output, BPAS_OT_export_settings, BPAS_OT_import_settings,
           BPAS_Preferences)
