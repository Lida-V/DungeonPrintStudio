<p align="center"><img src="docs/logo.svg" alt="ダンジョンプリントスタジオ / Dungeon Print Studio" width="820"></p>

<p align="center"><b>English</b> | <a href="README.ja.md">日本語</a></p>

Draw or generate floor-by-floor blueprints of dungeons, towers and buildings, then hand them to your coding agent to build them in 3D.

![Screenshot](docs/images/screenshot_en.png)

## Features

- **One HTML file.** `DungeonPrintStudio.html` runs by double-click — no install, no network needed for blueprints.
- **Generate one floor at a time**: rooms & corridors, mazes, building layouts, and side-view vertical structures. Floors are connected by stairs and portals.
- **Angled lines and curves**: draw walls, railings and curved stairs in any direction (detailed mode). Stairs connect to the floor above.
- **Connectivity check** shows places unreachable from the entrance.
- **Export** PNG sheets and a JSON file you can reopen.
- **Agent link (optional)**: buttons send requests (concept art, design sheet, video, 3D assets + assembly) to your running agent over a local bridge / MCP server, and results come back into the app.
- **Procedural assembly in Blender** from the blueprint; swap placeholder boxes for your own part kits (`KIT_wall`, `KIT_floor_room`, …).
- **English / Japanese** UI (button at the top).

## Requirements

| For | You need |
|---|---|
| Blueprints | A modern web browser |
| Agent link | Python 3.9+ (standard library only) and an agent such as Claude Code or Codex |
| 3D generation | [Blender](https://www.blender.org/) with Tripo's [InfHeartOS](https://infheart.tripo3d.ai/en/index.html) add-on, a Tripo account and credits |

Developed and tried on Windows 11. Other platforms are untested.

## Quick start

1. Open `DungeonPrintStudio.html`.
2. Choose Dungeon / Tower / Building and press **🎲 Generate this floor**.
3. Add floors with **⬆ Above** / **⬇ Below**. **🛠 Detailed mode** gives you drawing tools.

Detailed mode keys: Move (1), Room (2), Corridor (3), Wall (4), Erase (5), Stairs (6), Ladder (7), Portal (8), Entry (9), Chest (0), Line (L), Curve (C). Reshape a line with its round handles; Delete removes it. Undo Ctrl+Z, redo Ctrl+Y, switch sheets with PageUp / PageDown.

## Connecting an agent

Without any setup, the buttons on the right **copy a request** (including the blueprint) that you can paste into any agent.

To send requests directly:

1. Run `start-bridge.cmd` (or `python bridge/blueprint_bridge.py serve --open`). The app opens at `http://127.0.0.1:8765/`.
2. Register the MCP server once. For Claude Code:

   ```
   claude mcp add dungeon-print-studio -- python "<path to this folder>/bridge/blueprint_bridge.py" mcp
   ```

3. Tell your agent once: **"Watch Dungeon Print Studio for requests"**. After that, pressing a button is enough.

Agents without MCP can use the same tools from the command line. How agents handle each request is described in the [agent guide](docs/AGENT_GUIDE.md).

## 3D and credits

- Image, video and 3D generation run in InfHeartOS and **consume your Tripo credits**. You choose the models, and can set a credit limit for 3D asset creation. The limit is a rule the agent is asked to follow, not a technical lock — keep an eye on your balance.
- Optional extra tasks (exterior design, low-poly versions, monsters, Unity / Unreal import) are carried out by your agent; results depend on the agent and your environment.
- Assembly can also be run alone:

  ```
  python -I bridge/layout.py blueprint.json layout.json
  blender --background --python bridge/assemble_in_blender.py -- layout.json out.blend preview.png
  ```

  `blueprint.json` is the file stored in `data/requests/<id>/` for each request (not the "Save file" JSON).

![Placeholder assembly](docs/images/assembly_sample.png)

## Privacy and security

- The bridge listens on `127.0.0.1` only. Requests, images and settings are stored locally in `data/` (ignored by git).
- Registered folder paths are read only to count files. Requests include those local paths so your agent can use them.
- What your agent and InfHeartOS send to their services is governed by those products.
- Treat blueprint files and prompts from other people as untrusted input to your agent.

## Referral links

The two Tripo buttons in the app header are **referral (affiliate) links**; the author may receive a benefit if you sign up or buy through them:
[Sign up for Tripo](https://tripo.pxf.io/c/7830352/3975844/55781?p.invite_code=VQRZ86) · [Tripo API credits](https://developers.tripo3d.ai/?invite=U2UHUNVKWZ). Offers may change; check Tripo's pages.

## License

[MIT](LICENSE) © 2026 Lida

Tripo, InfHeartOS, Blender, Unity and Unreal Engine are trademarks of their respective owners. The screenshots in `guide/` show third-party user interfaces and are not covered by the MIT license. Logo lettering is drawn from Noto Sans JP and Cinzel (SIL Open Font License).
