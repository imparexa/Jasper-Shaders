<p align="center">
  <a href="https://modrinth.com/shader/jasper-shaders"><img src="https://cdn.modrinth.com/data/cached_images/1f355b2383b232215474ed2892121c6ffb9e53eb.png" width="420" alt="Jasper Shaders"></a>
</p>

<p align="center">
  <a href="https://github.com/imparexa/Jasper-Shaders/releases/latest"><img alt="Latest GitHub release" src="https://img.shields.io/github/v/release/imparexa/Jasper-Shaders?label=Release&amp;color=bc53a3&amp;logo=github"></a>
  <a href="https://modrinth.com/shader/jasper-shaders/versions"><img alt="Modrinth downloads" src="https://img.shields.io/modrinth/dt/8gcPgAgn?label=Downloads&amp;color=178556&amp;logo=modrinth&amp;logoColor=white"></a>
  <a href="https://modrinth.com/shader/jasper-shaders/versions"><img alt="Supported Minecraft versions" src="https://img.shields.io/modrinth/game-versions/8gcPgAgn?label=Minecraft&amp;color=557e40"></a>
  <a href="https://discord.gg/csYfeBDNfJ"><img alt="Jasper Shaders Discord" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fdiscord.com%2Fapi%2Fv10%2Finvites%2FcsYfeBDNfJ%3Fwith_counts%3Dtrue&amp;query=%24.guild.name&amp;label=Discord&amp;logo=discord&amp;logoColor=white&amp;color=5865F2"></a>
</p>

<p align="center">
  <strong>Jasper Shaders · Minecraft Java Edition</strong><br>
  A medium-weight shader pack with colored lighting, realistic water, sun rays and soft shadows.
</p>

<p align="center">
  <a href="https://modrinth.com/shader/jasper-shaders/versions"><strong>Download on Modrinth</strong></a> ·
  <a href="https://modrinth.com/shader/jasper-shaders/gallery">Gallery</a> ·
  <a href="LICENSE">Personal Use Licence</a>
</p>

<p align="center">
  <a href="https://cdn.modrinth.com/data/8gcPgAgn/images/dcff2d48f2aa3b1f0201a3404ecc971ada17f66e.png"><img width="49%" src="https://cdn.modrinth.com/data/8gcPgAgn/images/dcff2d48f2aa3b1f0201a3404ecc971ada17f66e.png" alt="Volumetric clouds above a mountain ridge"></a>
  <a href="https://cdn.modrinth.com/data/8gcPgAgn/images/06bda8bf889e21e8adcc9e769438650dc7c3e204.png"><img width="49%" src="https://cdn.modrinth.com/data/8gcPgAgn/images/06bda8bf889e21e8adcc9e769438650dc7c3e204.png" alt="Sunlight reflected in the water beside a sandy beach"></a><br>
  <a href="https://cdn.modrinth.com/data/8gcPgAgn/images/d8c2a762a609b078d4ec880df6dda75a859022ef.png"><img width="49%" src="https://cdn.modrinth.com/data/8gcPgAgn/images/d8c2a762a609b078d4ec880df6dda75a859022ef.png" alt="Sun rays filtering through water"></a>
  <a href="https://cdn.modrinth.com/data/8gcPgAgn/images/9623cc016294c6e3c91703b12385609fdc8a23f5.png"><img width="49%" src="https://cdn.modrinth.com/data/8gcPgAgn/images/9623cc016294c6e3c91703b12385609fdc8a23f5.png" alt="Ringed planet in the End"></a>
</p>

## Download Jasper Shaders 1.6.0

This release adds reflections on ice, gentle plant movement and smoother edges with temporal supersampling. [Read the release notes](https://github.com/imparexa/Jasper-Shaders/releases/tag/v1.6.0).

| Edition | What to expect | Download |
| --- | --- | --- |
| **Iris · Windows** | Recommended for colored voxel lighting | [Iris v1.6.0 ↗](https://github.com/imparexa/Jasper-Shaders/releases/download/v1.6.0/Jasper-Shaders-v1.6.0-Iris.zip) |
| **Iris · macOS** | Mac preset and colored handheld light | [macOS v1.6.0 ↗](https://github.com/imparexa/Jasper-Shaders/releases/download/v1.6.0/Jasper-Shaders-v1.6.0-macOS.zip) |
| **OptiFine** | Fallback lighting and less frequent updates | [OptiFine v1.6.0 ↗](https://github.com/imparexa/Jasper-Shaders/releases/download/v1.6.0/Jasper-Shaders-v1.6.0-OptiFine.zip) |

**Looking for a different version?** Filter by Minecraft version on [Modrinth](https://modrinth.com/shader/jasper-shaders/versions).

## Features

- **Light and shadow** — Torches and glowstone cast colored light on Iris for Windows. Soft daylight shadows give way to clear, playable nights.
- **Rain and clouds** — Rain leaves a sheen on surfaces. Switch between volumetric clouds and a lighter, more stylized sky.
- **Water and ice** — Waves catch reflections, sunlight streams underwater and bright ice reflects the landscape around it.
- **Nether and End** — High contrast brings out the Nether’s glow. A ringed planet and aurora fill the End sky.

## Installation

1. Install [Iris](https://www.irisshaders.dev/) or [OptiFine](https://optifine.net/downloads) for your version of Minecraft.
2. Download the ZIP for your setup from the table above. **Leave it compressed.**
3. In Minecraft’s video settings, open **Shader Packs** (Iris) or **Shaders** (OptiFine). Open the folder from that menu and drop the ZIP inside.
4. Select **Jasper Shaders** and apply your settings.

> [!TIP]
> Jasper can have a medium to high impact on frame rate. Try a lighter profile in Shader Settings, switch to stylized clouds or disable colored voxel lighting where available.

<details>
<summary><strong>Hardware compatibility</strong></summary>

Jasper supports NVIDIA graphics and Intel and AMD processors. Intel and AMD graphics have yet to be confirmed. On Apple hardware, use the macOS edition. Performance and available effects vary by device.

</details>

## Help and feedback

[Report a bug](https://github.com/imparexa/Jasper-Shaders/issues/new) or [join the Discord](https://discord.gg/csYfeBDNfJ). Include your Minecraft version, shader edition, loader version, graphics card and preset. A screenshot and steps to reproduce the issue help too.

## Source and licence

For a local build, run `python3 tools/build.py --release` from the repository root or double-click `tools/build.bat` on Windows. The three ZIPs appear in `dist/`.

Explore the [shared shaders](shaders/shared/shaders), [platform files](shaders/platform) and [templates](shaders/templates/shaders). The [development guide](docs/DEVELOPMENT.md) covers building, testing and version history.

**© 2026 Jasper** · [Jasper Shaders Personal Use Licence](LICENSE)

You can play with Jasper, customize your own copy and share gameplay videos or screenshots. Please share the [official Modrinth page](https://modrinth.com/shader/jasper-shaders) instead of reuploading the pack. The bundled licence requires prior written permission for redistribution, sales or reuse of protected code in another published pack.
