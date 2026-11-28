# B-PASS - developer notes (technical reference; the user-facing README is README.md)

Render passes / AOVs to a File Output node, with custom layer names and denoise.
Blender 5.0+ (developed on 5.3). Work in progress, private.
Passes reference: [Blender Manual: Combining Passes](https://docs.blender.org/manual/en/latest/render/layers/passes.html#combining).

## Use
1. **Edit > Preferences > Add-ons > B-PASS** (once):
   - **Output**: the File Output node's settings, laid out like the node's own panel:
     directory, file name, Save as Render, media type (Multi-Layer EXR / Image), file
     format, color, color depth, codec / quality / compression, color management
     (Follow Scene / Override: color space for EXR, display / view / look / exposure /
     gamma for the others). Defaults = the reference template (`//output/{blend_name}`,
     `{blend_name}.####`, Multi-Layer EXR, Float (Full), PIZ, Follow Scene).
   - **Import / Export Settings**: everything above to / from a JSON file.
   - **Layer Names**: the layer name of every render pass, by group (Light split into
     Diffuse / Glossy-Specular / Transmission / Volume / Other, as in the View Layer panel),
     and per pass two icon toggles:
     - **Auto Connect** (link icon): the pass goes to the File Output when the view layer
       has it enabled. On by default, off for the whole **Denoising Data** group (Cycles
       turns all of it on at once; the Denoise option still uses its Albedo / Normal
       guides straight from the Render Layers node).
     - **Denoise** (Light passes, and Light Groups): what the Denoise option touches.

     Plus the names of the Compact layers.
   - **Eevee names**: Eevee reuses the Cycles sockets (Diffuse Direct, Glossy Direct /
     Color, Volume Direct) but Blender's panel and the manual call them Diffuse Light,
     Specular Light / Color and Volume Light, so those get their own layer names
     (`diffuse_light`, `specular_light`, `specular_color`, `volume_light`), used when the
     scene renders with Eevee.
2. In the Compositor, press **N** > tab **B-PASS**, pick a **Preset** (Default / Standard /
   Compact, dropdown, Default first), tick **Denoise** if wanted (Cycles only), press
   **Create / Update File Output**. **Open B-PASS Settings** jumps to the preferences.

## Create / Update File Output (`ui.plan_jobs`)
Which Render Layers node(s):
- No compositor node tree: one is made (Image output + Group Output), then as below.
- Render Layers selected: those. Else File Outputs selected: the Render Layers feeding them.
  Else the only Render Layers node of the tree; none: one is made for the active view
  layer (its Image linked to the Group Output when free). Several and none selected:
  warning, nothing done.

Per Render Layers node: **update** the B-PASS File Output it already feeds (straight or
through helper nodes), else **create** one. One Render Layers + one File Output selected:
that File Output is updated even if made by hand (taken over). The panel's first line and
the button text tell which ("Create File Output", "Update File Output", or "Create / Update File Output" when mixed).

Update: layers, links and helper nodes rebuilt from the preset; the node keeps its place
(moved right only when the helpers need room), label, color and output settings; layer names
come back from the preferences (manual renames are lost, by design). The File Output stores
an id (`bpass_id` custom property); its helper nodes and frames store the same id
(`bpass_owner`), so only those are removed. File Outputs from before the ids: untagged
Add / Denoise / Multiply nodes that only feed it are removed, and the "Compact" / "Denoise"
frames they leave empty.

## What it builds
- One File Output per Render Layers node (label "B-PASS - File Output", a random
  hue at saturation / value 0.3), one layer per **enabled** output with Auto Connect on,
  in socket order. Several Render Layers at once, or a scene with several view layers: each
  new file name gets `_<view layer>` before the frame number so they never overwrite each other.
- Known passes get the names from the preferences. **Shader AOVs** and any unknown
  output keep their socket name; **Light Groups** get the group name (no `Combined_`).
- **Cryptomatte**: a `<base>` layer fed by the beauty, then `<base>00..02` (as in the template).
- **Denoise** (Cycles only): one Denoise node per ticked Light pass (and Light Groups),
  with Denoising Albedo / Normal as guides, inside a "Denoise" frame. Turns on the
  view layer's Denoising Data passes when they are off. Eevee: skipped with a message.

## Presets: Default / Standard / Compact
- **Default**: the passes the view layer has enabled, one layer each. Nothing turned on.
- **Standard** (Cycles, Eevee): turns on the Light passes the Combined pass is built from
  (`passes.BEAUTY_ENABLE`: Diffuse / Glossy / Transmission Direct + Indirect + Color, Volume
  Direct + Indirect, Emission, Environment), then one layer each, like Default.
- Other engines (Workbench): Standard / Compact fall back to Default, with a message.
- **Compact** (Cycles, Eevee): turns on the same Light passes, then merges them:
  | Layer | Cycles | Eevee |
  |---|---|---|
  | diffuse | (Diffuse Direct + Indirect) x Diffuse Color | Diffuse Light x Color |
  | reflection | (Glossy Direct + Indirect) x Glossy Color | Specular Light x Color |
  | refraction | (Transmission Direct + Indirect) x Transmission Color | - |
  | volume | Volume Direct + Indirect | Volume Light |

  The merged passes leave the File Output; everything else stays as in Default.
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
| `ui.py` | B-PASS sidebar tab + operators |
| `build.sh` | validate + build with `blender --command extension build` (`dist/B-PASS-<version>.zip`, the release / upload file; older versions stay in `dist/`) + install into the real Blender (flatpak); `--zip` = build only |
| `docs/diagrams.py` | draws the README diagrams (`docs/images/*.svg`) |
| `LICENSE` | GPL-3.0-or-later |
| `lab/` | reference scenes (ignored) |

Internal ids use the `bpass_` / `BPASS_` prefix.

## Publishing on extensions.blender.org
1. Bump `version` in `blender_manifest.toml` (semver; every upload needs a new one).
2. `bash build.sh --zip` -> validated `dist/B-PASS-<version>.zip` (excludes come from `[build]` in the manifest).
3. The GitHub repo must be **public**: `website` in the manifest and the sidebar GitHub button point to it.
4. First time: <https://extensions.blender.org/submit/> (Blender ID login), upload the zip, add a
   description, icon (256x256) and screenshots/GIFs; a moderator reviews it before it is listed.
   Updates: "Upload new version" on the extension page with the new zip.
5. Optional: attach the same zip to a GitHub release (the README sends users to Get Extensions, not to a release link).
6. Users need *Preferences > System > Allow Online Access* on to see it in *Get Extensions*.
