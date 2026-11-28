# extensions.blender.org listing (copy/paste kit)

Not shipped in the zip (`docs/` and `*.md` are excluded in the manifest).
Name, tagline, version, tags, license and website come from `blender_manifest.toml`;
everything below is typed in the extension page on the website.

## Description (Markdown)

**B-PASS** (Blender Passes Auto Setup & Save) creates your File Output node in one click, fully connected, with your own layer names.

- One click to create the File Output node, fully connected
- Your own pass names, saved in the Preferences (and shareable as a JSON file)
- Optional Denoise on the Light passes and Light Groups (Cycles)
- Three presets: **Default**, **Standard** and **Compact**
- One button to create **or update** the File Output when you change your passes
- Works with several Render Layers at once
- Cycles and Eevee

### How to use
In the **Compositor**, press `N` and open the **B-PASS** tab: pick a **Preset**, tick **Denoise** if you want it, and press **Create File Output**.

### Your pass names, set once
In *Edit > Preferences > Add-ons > B-PASS*, type the layer name of every render pass. They are grouped like Blender's own *View Layer > Passes* panel. Next to each pass:
- **Auto Connect**: connect the pass to the File Output when it is enabled.
- **Denoise**: denoise the pass when Denoise is ticked in the B-PASS tab.

The same panel holds the File Output settings (folder, file name, Multi-Layer EXR or single images, format, color depth, compression, color management). **Import / Export Settings** saves everything to a JSON file, handy to share with your team.

### Presets
- **Default**: the File Output with the passes you have enabled.
- **Standard**: also turns on the Light passes Blender uses to build the beauty.
- **Compact**: enables the same Light passes and merges them into final Diffuse, Reflection, Refraction and Volume layers (following the Blender Manual's *Combining Passes*). Light is denoised before it is multiplied by the color.

Denoise works with Cycles only; on Eevee it is skipped with a message.

Full documentation and GIFs: https://github.com/danilodelucio/B-PASS

## Images to upload
- **Icon**: square 256x256 PNG. Not made yet: crop/redo the B-PASS logo (`lab/logo/`) as a square.
- **Featured image**: wide image (the platform's standard is 1920x1080); the cover `lab/logo/bpass_cover_v1.jpg` is 1280x480, so a 16:9 version is needed.
- **Previews** (screenshots / GIFs, the first one shows on the card): `lab/gifs/Screencast_20261128_003922 1.gif`,
  `lab/artwork/standard vs compact v1.jpg`, the Preferences screenshots from the README.

## Release notes for 0.1.0
First public release.
