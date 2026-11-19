# Blender Passes Auto Setup

Render passes / AOVs to a File Output node, with custom pass names and denoise.
Blender 5.0+ (developed on 5.3). Work in progress, private.

## Plan
- **Preferences** (Edit > Preferences > Add-ons): the output name of every render
  pass, set once and used by every setup. *(done: names + reset)*
- **Setup**: create the File Output node already wired to the Render Layers passes,
  named from the preferences. *(next, from the reference template)*
- **Denoise**: optional Denoise nodes on the light passes. *(next)*

## Layout
| File | What |
|---|---|
| `blender_manifest.toml` | extension manifest (Blender 4.2+ format) |
| `passes.py` | pass catalogue: Render Layers socket, default name, group |
| `preferences.py` | add-on preferences (pass names) |
| `__init__.py` | register / unregister |

Internal ids use the `bpas_` prefix.

## Dev install
Symlink-free: install from the folder as a zip, or point Blender's extension
repository at this folder. Quick test without installing:

```
cd .. && zip -r /tmp/bpas.zip blender-passes-auto-setup -x '*/.git/*'
blender --command extension install-file -r user_default /tmp/bpas.zip
```
