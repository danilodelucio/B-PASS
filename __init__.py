# B-PASS - Blender Passes Auto Setup & Save
# Render passes to a File Output node, with custom layer names and denoise.
# Author: Danilo de Lucio (danilodelucio.com)
# SPDX-License-Identifier: GPL-3.0-or-later

import bpy

from . import preferences, ui

_classes = (*preferences.classes, *ui.classes)


def register():
    for cls in _classes:
        bpy.utils.register_class(cls)
    ui.register_props()


def unregister():
    ui.unregister_props()
    for cls in reversed(_classes):
        bpy.utils.unregister_class(cls)
