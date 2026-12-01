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

<img width="1103" height="680" alt="Screencast_20261128_003922 1" src="https://github.com/user-attachments/assets/bef7c3a1-1ecc-4aec-a675-2f10fe13a899" />

# 🎯 Select, click, done.
In the **Compositor**, press `N` and open the **B-PASS** tab:

- Pick a **Preset**: **Default**, **Standard** or **Compact**;
- Tick **Denoise** if you want it (Cycles only);
- Press **Create File Output**.

That's it!

# ✏️ Your pass names, set once
Go to _Edit → Preferences → Add-ons → B-PASS_ and type the layer name of every render pass. They are grouped just like Blender's own **View Layer → Passes** panel, so everything is easy to find.

<img width="837" height="747" alt="image" src="https://github.com/user-attachments/assets/9279ec66-b9b6-45c0-8b28-0ce5814df150" />

Next to each pass there are two little toggles:
- 🔗 **Auto Connect**: connect the pass to the File Output when it is enabled.
- ✨ **Denoise**: mark the pass to be denoised when Denoise is ticked in the B-PASS tab.

<img width="756" height="705" alt="image" src="https://github.com/user-attachments/assets/4820b6ca-8374-4199-be0e-b0385d3386ad" />

# 💾 Output settings
The same Preferences panel holds the **File Output** settings, laid out just like the node itself: folder, file name, Multi-Layer EXR or single images, file format, color depth, compression and color management.

<img width="836" height="386" alt="image" src="https://github.com/user-attachments/assets/70595315-6eaf-4535-a7ba-352d3a471105" />

<br>Use **Import / Export Settings** to save everything to a JSON file. This is handy to share your setup with your team, or to bring it to a new computer.

<img width="854" height="478" alt="image" src="https://github.com/user-attachments/assets/96aa9cd6-02ee-4607-9c1b-edb179cb2647" />

# 🧱 Presets: Default, Standard and Compact

<img width="1874" height="1732" alt="standard vs compact v1" src="https://github.com/user-attachments/assets/cbc386f4-95dd-4785-b877-3fd06f947c5c" />

**Default**: creates the File Output node with the passes you have enabled. Simple as that.

**Standard**: turns on the Light passes Blender uses to build the beauty, along with the passes you have enabled.

**Compact**: enables the same Light passes and merges them into fewer, ready-to-use layers alongside your other enabled passes, giving you final Diffuse, Reflection, Refraction, and Volume results.

> _These combinations follow the official [Blender Manual: Combining Passes](https://docs.blender.org/manual/en/latest/render/layers/passes.html#combining)._

# ✨ Denoise

<img width="1359" height="685" alt="image" src="https://github.com/user-attachments/assets/75eddf5d-61f5-4b98-9ccd-512ecbc75fea" />

Tick **Denoise** and **B-PASS** adds a Denoise node to each Light pass (and Light Group) you marked in the Preferences.

In **Compact** mode, the light is denoised _before_ it's multiplied by the color, for a cleaner result.

> [!NOTE]
> _Denoise works with **Cycles** only. Eevee renders are already clean, so it's skipped with a message._

# 🧡 Blender Compatibility
- **B-PASS** was developed in **Blender 5.3** and works with **Blender 5.0 or newer**.
- Render engines: **Cycles** and **Eevee**.

# 📥 Download & Install
There are two ways to install **B-PASS**. Pick the one you like best:

<details>
<summary><b>🧩 Option 1: Blender Extensions (inside Blender)</b></summary>
<br>

> [!IMPORTANT]
> _**B-PASS** has been submitted to Blender Extensions and is [waiting for review](https://extensions.blender.org/approval-queue/bpass/). Until it's approved, it won't show up in **Get Extensions** yet, so use **Option 2** for now. Thanks for your patience!_

**B-PASS** is on the official **Blender Extensions** platform, so you can install it right inside Blender:

- Go to _Edit → Preferences → Get Extensions_;
- Search for **B-PASS** and click **Install**.

<!-- GIF: Get Extensions -->

> [!TIP]
> _Don't see it? Turn on **Allow Online Access** in Edit → Preferences → System (Blender asks the first time you open Get Extensions)._

Blender also lets you know when a new version is out, and updates it for you.

💬 Once it's live, a **rating and a short review** on the [B-PASS page at Blender Extensions](https://extensions.blender.org/add-ons/bpass/) helps a lot! It makes the add-on easier to find for other artists and lets me know what you think.

</details>

<details>
<summary><b>📦 Option 2: Download from GitHub</b></summary>
<br>

- ⬇️ [**Download B-PASS 0.1.0**](https://github.com/danilodelucio/B-PASS/releases/download/v0.1.0/B-PASS-0.1.0.zip) (or see [all releases](https://github.com/danilodelucio/B-PASS/releases));
- In Blender, go to _Edit → Preferences → Add-ons_;
- Click the **⌄** menu at the top right and choose **Install from Disk...**;
- Select the `.zip` you downloaded (no need to unzip it).

> [!NOTE]
> _Installed this way, Blender won't update it for you. Come back here for new versions, or switch to **Option 1** once it's approved._

</details>

Now open the **Compositor**, press `N` and look for the **B-PASS** tab.

Enjoy!

# 📜 License

**B-PASS** is free and open source, released under the [GNU GPL v3](LICENSE) (the same license as Blender itself), and you can use it for personal **and commercial** projects, at no cost.

# ☕ Support me!

![Supporters Page](https://danilodelucio.com/wp-content/uploads/2025/12/supporter-badges.jpg)

## Enjoying this tool?
Support me with a coffee on my [Supporters](https://www.danilodelucio.com/supporters) page — get a badge and join the wall of supporters! 😎

You can also ⭐ _star this repository_ ⭐ — it helps a lot with visibility and motivates me to keep developing tools for VFX.

Sharing this project or sending me a positive message would help me in the same way.

# Cheers! 🥂
