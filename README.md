
![GitHub Downloads (all assets, all releases)](https://img.shields.io/github/downloads/danilodelucio/B-PASS/total?style=for-the-badge)

# B-PASS
### Blender Passes Auto Setup & Save

<img width="1280" height="480" alt="bpass_cover_v1" src="https://github.com/user-attachments/assets/56c72f5a-bbde-4df6-834c-cc4b97af153e" />

<br>✅ One click to create the File Output node, fully connected;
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

That's it!

# 🔄 Changed your passes? Just update!
Turned on a new pass, or want to try another preset? Press the button again: when the Render Layers node already feeds a B-PASS File Output, the button becomes **Update File Output** and rebuilds the layers, links and helper nodes with the current preset.

Your File Output keeps its place, color and output settings.

> [!TIP]
> _Made a File Output by hand? Select the Render Layers node **and** your File Output, then press the button: B-PASS takes it over and wires it up._

<!-- SCREENSHOT: the B-PASS sidebar tab -->

# ✏️ Your pass names, set once
Go to _Edit → Preferences → Add-ons → B-PASS_ and type the layer name of every render pass. They are grouped just like Blender's own **View Layer → Passes** panel, so everything is easy to find.

<img width="1011" height="783" alt="image" src="https://github.com/user-attachments/assets/44dfa01d-ad27-4282-b45c-0684706b0795" />

Next to each pass there are two little toggles:
- 🔗 **Auto Connect**: connect the pass to the File Output when it is enabled.
- ✨ **Denoise**: enable the necessary passes for denoising and create the Denoise setup.

<img width="756" height="705" alt="image" src="https://github.com/user-attachments/assets/4820b6ca-8374-4199-be0e-b0385d3386ad" />

# 💾 Output settings
The same Preferences panel holds the **File Output** settings, laid out just like the node itself: folder, file name, Multi-Layer EXR or single images, file format, color depth, compression and color management.

<img width="1010" height="781" alt="image" src="https://github.com/user-attachments/assets/b595977d-c278-4b73-a082-36dc1e2b6012" />

Use **Import / Export Settings** to save everything to a JSON file — handy to share your setup with your team, or to bring it to a new computer.

<img width="854" height="478" alt="image" src="https://github.com/user-attachments/assets/96aa9cd6-02ee-4607-9c1b-edb179cb2647" />

# 🧱 Presets: Default, Standard and Compact
**Default**: creates the File Output node with the passes you have enabled. Simple as that.

**Standard**: turns on the Light passes Blender uses to build the beauty, along with the passes you have enabled.

**Compact**: turns on the same Light passes and combines them into fewer, ready-to-use layers, along with the passes you have enabled.

> _These combinations follow the official [Blender Manual: Combining Passes](https://docs.blender.org/manual/en/latest/render/layers/passes.html#combining)._

# ✨ Denoise
Tick **Denoise** and **B-PASS** adds a Denoise node to each Light pass (and Light Group) you marked in the Preferences, using the Albedo and Normal passes as guides. If the **Denoising Data** passes are off, they are turned on for you.

In **Compact** mode, the light is denoised _before_ it's multiplied by the color, for a cleaner result.

<!-- SCREENSHOT: Denoise frame -->

> [!NOTE]
> _Denoise works with **Cycles** only. Eevee renders are already clean, so it's skipped with a message._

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

# ☕ Support me!

![Supporters Page](https://danilodelucio.com/wp-content/uploads/2025/12/supporter-badges.jpg)

## Enjoying this tool?
Support me with a coffee on my [Supporters](https://www.danilodelucio.com/supporters) page — get a badge and join the wall of supporters! 😎

You can also ⭐ _star this repository_ ⭐ — it helps a lot with visibility and motivates me to keep developing tools for VFX.

Sharing this project or sending me a positive message would help me in the same way.

# Cheers! 🥂
