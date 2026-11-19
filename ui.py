# The BPAS tab in the Compositor's sidebar (N): Denoise option + Create File Output.

import bpy

from . import setup
from .preferences import get_prefs

GITHUB_URL = "https://github.com/danilodelucio/BPAS_BlenderPassesAutoSetup"
MANUAL_URL = "https://docs.blender.org/manual/en/latest/render/layers/passes.html"


def _compositor_tree(context):
    space = context.space_data
    if space and space.type == "NODE_EDITOR" and space.tree_type == "CompositorNodeTree":
        return space.edit_tree or context.scene.compositing_node_group
    return None


def _selected_render_layers(tree):
    nodes = [n for n in tree.nodes if n.select and n.bl_idname == "CompositorNodeRLayers"]
    return sorted(nodes, key=lambda n: -n.location.y)   # top to bottom


def _file_name_for(base, layer, many):
    """With several Render Layers, each file gets its view layer name (before the
    frame number) so the File Outputs never overwrite each other."""
    if not many:
        return base
    head, sep, tail = base.partition(".#")
    return f"{head}_{layer}{sep}{tail}"


class BPAS_OT_create_file_output(bpy.types.Operator):
    """Create a File Output node for each selected Render Layers node, one layer per enabled pass"""

    bl_idname = "bpas.create_file_output"
    bl_label = "Create File Output"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        tree = _compositor_tree(context)
        if tree is None:
            return False
        if not _selected_render_layers(tree):
            cls.poll_message_set("Select a Render Layers node")
            return False
        return True

    def execute(self, context):
        tree = _compositor_tree(context)
        rls = _selected_render_layers(tree)
        prefs = get_prefs(context)
        denoise = context.scene.bpas_denoise
        compact = context.scene.bpas_setup == "COMPACT"
        many = len(rls) > 1
        created = []
        for rl in rls:
            fo, msgs = setup.build(context, tree, rl, prefs, denoise,
                                   _file_name_for(prefs.file_name, rl.layer, many), compact)
            created.append(fo)
            for m in msgs:
                self.report({"INFO"}, m)
        for n in tree.nodes:
            n.select = False
        for fo in created:
            fo.select = True
        tree.nodes.active = created[-1]
        self.report({"INFO"}, f"Created {len(created)} File Output node(s)")
        return {"FINISHED"}


class BPAS_OT_open_preferences(bpy.types.Operator):
    """Open this add-on's preferences (output settings and layer names)"""

    bl_idname = "bpas.open_preferences"
    bl_label = "Output Settings & Layer Names"
    bl_options = {"INTERNAL"}

    def execute(self, context):
        bpy.ops.screen.userpref_show(section="ADDONS")
        bpy.ops.preferences.addon_show(module=__package__)
        return {"FINISHED"}


class BPAS_PT_panel(bpy.types.Panel):
    bl_label = "Blender Passes Auto Setup"
    bl_idname = "BPAS_PT_panel"
    bl_space_type = "NODE_EDITOR"
    bl_region_type = "UI"
    bl_category = "BPAS"

    @classmethod
    def poll(cls, context):
        return _compositor_tree(context) is not None

    def draw(self, context):
        layout = self.layout
        tree = _compositor_tree(context)
        n = len(_selected_render_layers(tree))
        col = layout.column()
        col.label(text=f"Render Layers selected: {n}" if n else "Select a Render Layers node",
                  icon="RENDERLAYERS" if n else "INFO")
        col.row().prop(context.scene, "bpas_setup", expand=True)
        row = col.row()
        row.alignment = "LEFT"
        row.enabled = context.scene.render.engine == "CYCLES"
        row.prop(context.scene, "bpas_denoise")
        hint = row.row()
        hint.active = False
        hint.label(text="(Cycles only)")
        row = col.row()
        row.scale_y = 1.5
        row.operator(BPAS_OT_create_file_output.bl_idname, icon="OUTPUT")
        col.separator()
        col.operator(BPAS_OT_open_preferences.bl_idname, icon="PREFERENCES")
        layout.separator()
        foot = layout.column(align=True)
        foot.active = False   # dimmed, still clickable
        for text, icon, url in (("Blender Manual: Render Passes", "HELP", MANUAL_URL),
                                ("Open BPAS GitHub page", "URL", GITHUB_URL)):
            row = foot.row()
            row.alignment = "LEFT"
            row.operator("wm.url_open", text=text, icon=icon, emboss=False).url = url


classes = (BPAS_OT_create_file_output, BPAS_OT_open_preferences, BPAS_PT_panel)


def register_props():
    bpy.types.Scene.bpas_denoise = bpy.props.BoolProperty(
        name="Denoise",
        description="Put Denoise nodes on the Light passes (the ones ticked in the preferences). Cycles only",
        default=False)


    bpy.types.Scene.bpas_setup = bpy.props.EnumProperty(
        name="Setup",
        items=(("STANDARD", "Standard", "One layer per pass the view layer has enabled"),
               ("COMPACT", "Compact",
                "Turn on the Light passes and merge them: diffuse light, diffuse albedo, "
                "reflection, refraction (Cycles), volume. Cycles and Eevee")),
        default="STANDARD")


def unregister_props():
    del bpy.types.Scene.bpas_setup
    del bpy.types.Scene.bpas_denoise
