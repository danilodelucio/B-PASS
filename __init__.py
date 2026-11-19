# Blender Passes Auto Setup
# Render passes to a File Output node, with custom pass names and denoise.
# Author: Danilo de Lucio (danilodelucio.com)
# SPDX-License-Identifier: GPL-3.0-or-later

import bpy

from . import preferences

_classes = (*preferences.classes,)


def register():
    for cls in _classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(_classes):
        bpy.utils.unregister_class(cls)
