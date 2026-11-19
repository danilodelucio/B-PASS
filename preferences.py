# Add-on preferences: the output name of every render pass, set once and used
# by every setup. Shown under Edit > Preferences > Add-ons > Blender Passes
# Auto Setup (saved with the user preferences).

import bpy

from .passes import GROUPS, PASSES, prop_id


def _annotations():
    ann = {}
    for socket, default, _group in PASSES:
        ann[prop_id(socket)] = bpy.props.StringProperty(
            name=socket,
            description=f'Output name for the "{socket}" pass',
            default=default,
        )
    for gid, _label in GROUPS:
        ann["show_" + gid.lower()] = bpy.props.BoolProperty(name="Show", default=(gid == "MAIN"))
    return ann


class BPAS_OT_reset_names(bpy.types.Operator):
    """Set every pass name back to its default"""

    bl_idname = "bpas.reset_names"
    bl_label = "Reset Names"
    bl_options = {"INTERNAL"}

    def execute(self, context):
        prefs = context.preferences.addons[__package__].preferences
        for socket, _default, _group in PASSES:
            prefs.property_unset(prop_id(socket))
        return {"FINISHED"}


class BPAS_Preferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    __annotations__ = _annotations()

    def name_of(self, socket):
        """The output name set for a socket (falls back to the socket name)."""
        return getattr(self, prop_id(socket), "") or socket

    def draw(self, context):
        layout = self.layout
        layout.label(text="Output names used on the File Output node, per render pass.")
        for gid, label in GROUPS:
            show = "show_" + gid.lower()
            box = layout.box()
            row = box.row()
            row.prop(self, show, text=label, emboss=False,
                     icon="TRIA_DOWN" if getattr(self, show) else "TRIA_RIGHT")
            if not getattr(self, show):
                continue
            col = box.column(align=True)
            for socket, _default, group in PASSES:
                if group == gid:
                    col.prop(self, prop_id(socket))
        layout.operator(BPAS_OT_reset_names.bl_idname, icon="LOOP_BACK")


classes = (BPAS_OT_reset_names, BPAS_Preferences)
