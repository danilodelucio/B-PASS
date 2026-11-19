# BPAS - Blender Passes Auto Setup

Render passes / AOVs to a File Output node, with custom layer names and denoise.
Blender 5.0+ (developed on 5.3). Work in progress, private.
Passes reference: [Blender Manual: Combining Passes](https://docs.blender.org/manual/en/latest/render/layers/passes.html#combining).

## Use
1. **Edit > Preferences > Add-ons > Blender Passes Auto Setup** (once):
   - **Output**: the File Output node's settings, laid out like the node's own panel:
     directory, file name, Save as Render, media type (Multi-Layer EXR / Image), file
     format, color, color depth, codec / quality / compression, color management
     (Follow Scene / Override: color space for EXR, display / view / look / exposure /
     gamma for the others). Defaults = the reference template (`//output/{blend_name}`,
     `{blend_name}.####`, Multi-Layer EXR, Float (Full), PIZ, Follow Scene).
   - **Import / Export Settings**: everything above to / from a JSON file.
   - **Layer Names**: the layer name of every render pass, by group (Light split into
     Diffuse / Glossy / Transmission / Volume / Other, as in the View Layer panel), which
     Light passes Denoise touches (icon toggle per pass, and Light Groups), and the
     names of the Compact layers.
2. In the Compositor, select one or more **Render Layers** nodes, press **N** > tab **BPAS**,
   pick **Standard** or **Compact**, tick **Denoise** if wanted (Cycles only), press
   **Create File Output**.

## What it builds
- One File Output per selected Render Layers node (label "BPAS - File Output", a random
  hue at saturation / value 0.3), one layer per **enabled** output, in socket order. Several Render Layers: each file name gets
  `_<view layer>` before the frame number so they never overwrite each other.
- Known passes get the names from the preferences. **Shader AOVs** and any unknown
  output keep their socket name; **Light Groups** get the group name (no `Combined_`).
- **Cryptomatte**: a `<base>` layer fed by the beauty, then `<base>00..02` (as in the template).
- **Denoise** (Cycles only): one Denoise node per ticked Light pass (and Light Groups),
  with Denoising Albedo / Normal as guides, inside a "Denoise" frame. Turns on the
  view layer's Denoising Data passes when they are off. Eevee: skipped with a message.

## Standard / Compact
- **Standard**: the passes the view layer has enabled, one layer each.
- **Compact** (Cycles, Eevee): turns on the Light passes, then merges them:
  | Layer | Cycles | Eevee |
  |---|---|---|
  | diffuse | (Diffuse Direct + Indirect) x Diffuse Color | Diffuse Light x Color |
  | reflection | (Glossy Direct + Indirect) x Glossy Color | Specular Light x Color |
  | refraction | (Transmission Direct + Indirect) x Transmission Color | - |
  | volume | Volume Direct + Indirect | Volume Light |

  The merged passes leave the File Output; everything else stays as in Standard.
  Helper nodes sit in rows next to the File Output socket they feed. Mix nodes go in a "Compact" frame (frames get a random hue too). With Denoise, the light sum is denoised
  before the color multiply (a layer is denoised when any of its light passes is
  ticked in the preferences).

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
