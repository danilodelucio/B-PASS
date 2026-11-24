# The B-PASS tab in the Compositor's sidebar (N): preset, Denoise option and
# Create / Update File Output.

import bpy

from . import setup
from .passes import MANUAL_TEXT, MANUAL_URL
from .preferences import get_prefs

GITHUB_URL = "https://github.com/danilodelucio/B-PASS"


def _compositor_space(context):
    space = context.space_data
    return space is not None and space.type == "NODE_EDITOR" and space.tree_type == "CompositorNodeTree"


def _compositor_tree(context):
    """The compositor node tree being edited, or None when the scene has none yet."""
    if not _compositor_space(context):
        return None
    return context.space_data.edit_tree or context.scene.compositing_node_group


def _selected(tree, idname):
    nodes = [n for n in tree.nodes if n.select and n.bl_idname == idname]
    return sorted(nodes, key=lambda n: -n.location.y)   # top to bottom


def _file_name_for(base, layer, many):
    """With several Render Layers, each file gets its view layer name (before the
    frame number) so the File Outputs never overwrite each other."""
    if not many:
        return base
    head, sep, tail = base.partition(".#")
    return f"{head}_{layer}{sep}{tail}"


def plan_jobs(context):
    """What Create / Update File Output will do: (jobs, error). A job is
    (render layers node or None, file output node or None): no Render Layers =
    make one for the active view layer, no File Output = make one.
      - No compositor tree / no Render Layers node: make everything.
      - Render Layers selected: those. Else File Outputs selected: the Render
        Layers feeding them. Else the only Render Layers node of the tree.
        Several and none selected: error.
      - Each Render Layers updates the B-PASS File Output it already feeds, if any.
        One Render Layers + one File Output selected: that File Output (it can
        be one made by hand: it is taken over)."""
    tree = _compositor_tree(context)
    if tree is None:
        return [(None, None)], None
    sel_fo = _selected(tree, setup.FILE_OUTPUT)
    rls = _selected(tree, setup.RENDER_LAYERS)
    picked_rl = bool(rls)
    if not rls and sel_fo:
        for fo in sel_fo:
            rls.extend(rl for rl in setup.find_render_layers(tree, fo) if rl not in rls)
    if not rls:
        every = [n for n in tree.nodes if n.bl_idname == setup.RENDER_LAYERS]
        if len(every) > 1:
            return [], f"{len(every)} Render Layers: select one"
        if not every:
            return [(None, None)], None
        rls = every
    jobs = []
    for rl in rls:
        if picked_rl and len(rls) == 1 and len(sel_fo) == 1:
            fo = sel_fo[0]
        else:
            found = setup.find_outputs(tree, rl)
            chosen = [f for f in found if f in sel_fo] or found
            fo = chosen[0] if chosen else None
        jobs.append((rl, fo))
    return jobs, None


def _button_text(jobs):
    updates = sum(fo is not None for _rl, fo in jobs)
    if jobs and updates == len(jobs):
        return "Update File Output"
    return "Create / Update File Output" if updates else "Create File Output"


def _new_compositor_tree(context):
    """A compositor node tree for the scene, with its Image output (what the
    editor's New button gives)."""
    tree = bpy.data.node_groups.new("Compositor Nodes", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    tree.nodes.new("NodeGroupOutput")
    context.scene.compositing_node_group = tree
    return tree


def _new_render_layers(context, tree):
    """A Render Layers node for the active view layer, left of the other nodes,
    its Image linked to the Group Output when that one is free."""
    rl = tree.nodes.new(setup.RENDER_LAYERS)
    rl.layer = context.view_layer.name
    others = [n for n in tree.nodes if n != rl and n.bl_idname not in ("NodeFrame", "NodeGroupOutput")]
    if others:
        rl.location = (min(n.location.x for n in others) - rl.width - setup.GAP,
                       max(n.location.y for n in others))
    out = next((n for n in tree.nodes if n.bl_idname == "NodeGroupOutput"), None)
    if out is not None and out.inputs and not out.inputs[0].is_linked:
        tree.links.new(rl.outputs["Image"], out.inputs[0])
    return rl


class BPASS_OT_create_file_output(bpy.types.Operator):
    """Create a File Output node with the chosen preset, or update the one the Render Layers node already feeds. """ \
        """Makes the Render Layers node (and the compositor node tree) when there is none"""

    bl_idname = "bpass.create_file_output"
    bl_label = "Create / Update File Output"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return _compositor_space(context)

    def execute(self, context):
        jobs, error = plan_jobs(context)
        if error:
            self.report({"WARNING"}, error)
            return {"CANCELLED"}
        tree = _compositor_tree(context)
        fresh = tree is None
        if fresh:
            tree = _new_compositor_tree(context)
        prefs = get_prefs(context)
        denoise = context.scene.bpass_denoise
        preset = context.scene.bpass_setup
        many = len(jobs) > 1 or len(context.scene.view_layers) > 1
        done, created, updated = [], 0, 0
        for rl, fo in jobs:
            if rl is None:
                rl = _new_render_layers(context, tree)
                if fresh:   # the Group Output above, out of the helper nodes' way
                    for n in tree.nodes:
                        if n.bl_idname == "NodeGroupOutput":
                            n.location = (rl.location.x + rl.width + setup.GAP, rl.location.y + 200)
                self.report({"INFO"}, f"Created a Render Layers node for {rl.layer}")
            is_update = fo is not None
            fo, msgs = setup.build(context, tree, rl, prefs, denoise, preset, fo,
                                   _file_name_for(prefs.file_name, rl.layer, many))
            done.append(fo)
            created += not is_update
            updated += is_update
            for m in msgs:
                self.report({"INFO"}, m)
        for n in tree.nodes:
            n.select = False
        for fo in done:
            fo.select = True
        tree.nodes.active = done[-1]
        parts = [f"{what} {n} File Output node(s)" for what, n in (("Created", created), ("Updated", updated)) if n]
        self.report({"INFO"}, f"{', '.join(parts)} ({setup.PRESET_LABEL[preset]})")
        return {"FINISHED"}


class BPASS_OT_open_preferences(bpy.types.Operator):
    """Open this add-on's preferences (output settings, layer names, Auto Connect, denoise)"""

    bl_idname = "bpass.open_preferences"
    bl_label = "Open B-PASS Settings"
    bl_options = {"INTERNAL"}

    def execute(self, context):
        bpy.ops.screen.userpref_show(section="ADDONS")
        bpy.ops.preferences.addon_show(module=__package__)
        return {"FINISHED"}


class BPASS_PT_panel(bpy.types.Panel):
    bl_label = "B-PASS - Blender Passes Auto Setup & Save"
    bl_idname = "BPASS_PT_panel"
    bl_space_type = "NODE_EDITOR"
    bl_region_type = "UI"
    bl_category = "B-PASS"

    @classmethod
    def poll(cls, context):
        return _compositor_space(context)

    @staticmethod
    def _status(jobs, error):
        """(text, icon) of the line above the presets: what the button will do."""
        if error:
            return error, "ERROR"
        if jobs == [(None, None)]:
            return "No Render Layers node: one will be made", "INFO"
        if len(jobs) == 1:
            rl, fo = jobs[0]
            return f"{rl.layer}: {'update' if fo else 'new'} File Output", "RENDERLAYERS"
        updates = sum(fo is not None for _rl, fo in jobs)
        return f"{len(jobs)} Render Layers: {len(jobs) - updates} new, {updates} update", "RENDERLAYERS"

    def draw(self, context):
        layout = self.layout
        jobs, error = plan_jobs(context)
        col = layout.column()
        text, icon = self._status(jobs, error)
        col.label(text=text, icon=icon)
        col.prop(context.scene, "bpass_setup")
        row = col.row()
        row.enabled = context.scene.render.engine == "CYCLES"
        row.prop(context.scene, "bpass_denoise", text="Denoise (Cycles only)")
        row = col.row()
        row.scale_y = 1.5
        row.operator(BPASS_OT_create_file_output.bl_idname, text=_button_text(jobs) if not error else "Create File Output",
                     icon="OUTPUT")
        layout.separator(type="LINE")
        col = layout.column()
        col.operator(BPASS_OT_open_preferences.bl_idname, icon="PREFERENCES")
        col.operator("wm.url_open", text="Open B-PASS GitHub page", icon="URL").url = GITHUB_URL
        col.operator("wm.url_open", text=MANUAL_TEXT, icon="HELP").url = MANUAL_URL


classes = (BPASS_OT_create_file_output, BPASS_OT_open_preferences, BPASS_PT_panel)


def register_props():
    bpy.types.Scene.bpass_denoise = bpy.props.BoolProperty(
        name="Denoise",
        description="Put Denoise nodes on the Light passes (the ones ticked in the preferences). Cycles only",
        default=False)
    bpy.types.Scene.bpass_setup = bpy.props.EnumProperty(
        name="Preset",
        description="How the File Output is built",
        items=setup.PRESETS,
        default="DEFAULT")


def unregister_props():
    del bpy.types.Scene.bpass_setup
    del bpy.types.Scene.bpass_denoise
