# Blender Passes Auto Setup (BPAS)

Render passes / AOVs to a File Output node, with custom layer names and denoise.
Blender 5.0+ (developed on 5.3). Work in progress, private.

## Use
1. **Edit > Preferences > Add-ons > Blender Passes Auto Setup** (once):
   - **Output**: the File Output node's settings, laid out like the node's own panel:
     directory, file name, Save as Render, media type (Multi-Layer EXR / Image), file
     format, color, color depth, codec / quality / compression, color management
     (Follow Scene / Override: color space for EXR, display / view / look / exposure /
     gamma for the others). Defaults = the reference template (`//output/{blend_name}`,
     `{blend_name}.####`, Multi-Layer EXR, Float (Full), PIZ, Follow Scene).
   - **Layer Names**: the layer name of every render pass, by group, plus which Light
     passes Denoise touches (icon toggle per pass, and Light Groups).
2. In the Compositor, select one or more **Render Layers** nodes, press **N** > tab **BPAS**,
   tick **Denoise** if wanted, press **Create File Output**.

## What it builds
- One File Output per selected Render Layers node (label = view layer), one layer per
  **enabled** output, in socket order. Several Render Layers: each file name gets
  `_<view layer>` before the frame number so they never overwrite each other.
- Known passes get the names from the preferences. **Shader AOVs, Light Groups** and
  any unknown output keep their socket name.
- **Cryptomatte**: a `<base>` layer fed by the beauty, then `<base>00..02` (as in the template).
- **Denoise** (Cycles only): one Denoise node per ticked Light pass (and Light Groups),
  with Denoising Albedo / Normal as guides, inside a "Denoise" frame. Turns on the
  view layer's Denoising Data passes when they are off. Eevee: skipped with a message.

## Layout
| File | What |
|---|---|
| `blender_manifest.toml` | extension manifest |
| `passes.py` | pass catalogue: socket, default layer name, group, denoised by default |
| `formats.py` | valid format choices per file format; OCIO lists for color management |
| `preferences.py` | add-on preferences (output settings, layer names) |
| `setup.py` | builds the File Output / Denoise nodes |
| `ui.py` | BPAS sidebar tab + operators |
| `build.sh` | zip + install into the real Blender (flatpak) |
| `lab/` | reference scenes (ignored) |

Internal ids use the `bpas_` prefix.
