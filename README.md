![GitHub Downloads (all assets, all releases)](https://img.shields.io/github/downloads/danilodelucio/B-PASS/total?style=for-the-badge)

# B-PASS
### Blender Passes — Auto Setup & Save

<!-- COVER IMAGE -->

# 🧩 Introduction
**B-PASS** connects your render passes to a **File Output** node in one click — every pass with the name you want, already wired, and denoised if you ask for it.

Set your pass names **once** in the Preferences, and from then on every scene is ready to render in seconds. No more renaming dozens of sockets by hand on every project! 😅

✅ One click to create the File Output node, fully connected;
<br>✅ Your own pass names, saved in the Preferences (and shareable as a JSON file);
<br>✅ Optional Denoise on the Light passes and Light Groups;
<br>✅ Three presets: **Default**, **Standard** and **Compact**;
<br>✅ One button to create **or update** the File Output when you change your passes;
<br>✅ Works with several Render Layers at once;
<br>✅ Cycles and Eevee;
<br>✅ Free and open source, for personal **and commercial** work.

<!-- GIF: selecting a Render Layers node and pressing Create File Output -->

# 🎯 Select, click, done.
In the **Compositor**, press `N` and open the **B-PASS** tab:

- Pick a **Preset**: **Default**, **Standard** or **Compact**;
- Tick **Denoise** if you want it (Cycles only);
- Press **Create File Output**.

That's it! You get one **File Output** node per Render Layers node, with the passes connected and named, in the same order as the Render Layers sockets.

No need to select anything in simple scenes:
- **Empty Compositor?** B-PASS creates the Render Layers node (for the active View Layer) and the File Output for you;
- **Only one Render Layers node?** It's used right away;
- **Several Render Layers nodes?** Select the ones you want (B-PASS asks you to).

# 🔄 Changed your passes? Just update!
Turned on a new pass, or want to try another preset? Press the button again: when the Render Layers node already feeds a B-PASS File Output, the button becomes **Update File Output** and rebuilds the layers, links and helper nodes with the current preset.

Your File Output keeps its place, color and output settings (folder, file name, format...). The layer names come back from the Preferences.

> [!TIP]
> _Made a File Output by hand? Select the Render Layers node **and** your File Output, then press the button: B-PASS takes it over and wires it up._

<!-- SCREENSHOT: the B-PASS sidebar tab -->

> [!TIP]
> _Using several View Layers? Select all their Render Layers nodes at once. Each file name gets the view layer name, so nothing overwrites anything._

# ✏️ Your pass names, set once
Go to _Edit → Preferences → Add-ons → B-PASS_ and type the layer name of every render pass. They are grouped just like Blender's own **View Layer → Passes** panel, so everything is easy to find.

<!-- SCREENSHOT: Layer Names in the Preferences -->

Next to each pass there are two little toggles:
- 🔗 **Auto Connect**: should this pass go to the File Output when it's enabled?
- ✨ **Denoise**: should the Denoise option touch this pass?

A few things are handled for you:
- **Shader AOVs** and **Light Groups** keep the names you gave them in Blender;
- **Cryptomatte** layers are named and numbered automatically;
- **Eevee** has its own names for the passes it calls differently (_Diffuse Light_, _Specular Light_, _Volume Light_...).

# 💾 Output settings
The same Preferences panel holds the **File Output** settings, laid out just like the node itself: folder, file name, Multi-Layer EXR or single images, file format, color depth, compression and color management.

<!-- SCREENSHOT: Output settings in the Preferences -->

Use **Import / Export Settings** to save everything to a JSON file — handy to share your setup with your team, or to bring it to a new computer.

# 🧱 Presets: Default, Standard and Compact
**Default**: one layer for each pass you enabled. Nothing is turned on for you. Simple as that.

**Standard**: turns on the Light passes Blender builds the beauty from (Diffuse, Glossy, Transmission, Volume, Emission, Environment), then one layer for each enabled pass.

![Standard setup](docs/images/standard.svg)

**Compact**: turns on the same Light passes and combines them inside Blender, so you get fewer, ready-to-use layers.

![Compact setup](docs/images/compact.svg)

| Layer | Cycles | Eevee |
|---|---|---|
| **diffuse** | (Diffuse Direct + Indirect) × Diffuse Color | Diffuse Light × Color |
| **reflection** | (Glossy Direct + Indirect) × Glossy Color | Specular Light × Color |
| **refraction** | (Transmission Direct + Indirect) × Transmission Color | - |
| **volume** | Volume Direct + Indirect | Volume Light |

In every preset, the other passes you enabled (Data, Cryptomatte, Shader AOVs, Light Groups...) are connected too.

> _These combinations follow the official [Blender Manual: Combining Passes](https://docs.blender.org/manual/en/latest/render/layers/passes.html#combining)._

# ✨ Denoise
Tick **Denoise** and **B-PASS** adds a Denoise node to each Light pass (and Light Group) you marked in the Preferences, using the Albedo and Normal passes as guides. If the **Denoising Data** passes are off, they are turned on for you.

In **Compact** mode, the light is denoised _before_ it's multiplied by the color, for a cleaner result.

<!-- SCREENSHOT: Denoise frame -->

> [!NOTE]
> _Denoise works with **Cycles** only. Eevee renders are already clean, so it's skipped with a message._

# 🎨 Tidy node trees
Every File Output gets the label **B-PASS - File Output** and a random soft color. Helper nodes are placed in neat rows inside frames, right next to the socket they feed, so the Compositor stays readable.

<!-- SCREENSHOT: final node tree -->

# 🧡 Blender Compatibility
- **B-PASS** was developed in **Blender 5.3** and works with **Blender 5.0 or newer**.
- Render engines: **Cycles** and **Eevee**.

# 📥 Download & Install
- Download the latest release of **B-PASS**:

👉 [Download B-PASS](https://github.com/danilodelucio/B-PASS/releases/latest/download/B-PASS.zip)

- In Blender, go to _Edit → Preferences → Get Extensions_, click the arrow at the top right and choose **Install from Disk...**;
- Select the `B-PASS.zip` file you downloaded (no need to extract it!).

<!-- GIF: Install from Disk -->

> [!TIP]
> _Even quicker: drag and drop the `B-PASS.zip` file straight into the Blender window._

Now open the **Compositor**, press `N` and look for the **B-PASS** tab.

Enjoy!

# 📜 License
**B-PASS** is free and open source, released under the [GNU GPL v3](LICENSE) (the same license as Blender itself).

- ✅ Use it for personal **and commercial** projects, at no cost;
- ✅ Your renders and project files are 100% yours — the license only covers the add-on's code;
- 🔁 If you share a modified version of the add-on, keep it open under the same license.

# 🛠️ Troubleshooting
If you have feedback, suggestions, or feature requests, please visit the [Discussions](https://github.com/danilodelucio/B-PASS/discussions) page and create a **New Discussion**.

For bugs, please go to the [Issues](https://github.com/danilodelucio/B-PASS/issues) page and create a **New Issue**.

# ☕ Support me!

![Supporters Page](https://danilodelucio.com/wp-content/uploads/2025/12/supporter-badges.jpg)

## Enjoying this tool?
Support me with a coffee on my [Supporters](https://www.danilodelucio.com/supporters) page — get a badge and join the wall of supporters! 😎

You can also ⭐ _star this repository_ ⭐ — it helps a lot with visibility and motivates me to keep developing tools for VFX.

Sharing this project or sending me a positive message would help me in the same way.

# Cheers! 🥂
