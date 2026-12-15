# LANFORGE 0.2.0 — OPERATIONS / Genre UI

## Research scope

This is an original game UI pass, not a copy of any game artwork. A representative cross-genre sample was used instead of claiming a complete audit of 200 games. The Game UI Database was not accessible; the Interface In Game catalog and official design/accessibility materials were available. The catalog is a reference index, not evidence that every entry was inspected.

- [Interface In Game](https://interfaceingame.com/games/) — comparative reference catalog (action, strategy, survival, puzzle, cinematic).
- [Xbox Accessibility Guidelines](https://learn.microsoft.com/en-us/gaming/accessibility/guidelines) — legible HUDs, input and navigation, motion sensitivity.
- [Steam Library](https://store.steampowered.com/libraryupdate) — distinguish game art and content, quick launch.
- [DOOM Eternal: HUD customization](https://slayersclub.bethesda.net/) — prioritize combat information, avoid obscuring the center.
- Hades: choose a meaningful upgrade between combat encounters; choices show the actual effect before confirmation.
- Minecraft: inventory slots, crafting categories, search and direct manipulation.
- Dead Space: use in-world cues alongside a compact HUD instead of assuming all information should be diegetic.

## Design decisions

| Project | Visual language | Interaction |
| --- | --- | --- |
| Launcher | Graphite, muted emerald, individual cover accents | Direct LAN action on every eligible card; separate solo launch |
| RIFT | Amber combat optics, steel-blue modules, angular equipment controls | Route → module → supplies → deploy; objective status, radar and world cues |
| STRATAWILD | Timber, iron, field journal, pixel-style slots | Live recipe-name search, retained categories and inventory |
| Heroes III | Bronze edges, serif heraldry, warm parchment | Retained original map, turns, towns and battle screens |
| CUBIC | Teal precision laboratory, contrast, timing | Focus mode enlarges the stage while preserving timer and controls |
| EVENT HORIZON | Optical instruments, muted amber, minimal overlays | Existing live journey, science and observatory; no UI in the void |
| CODEX GLASS | Terminal typography and restrained teal technical accents | Existing interactive studio, demo and material controls |

No third-party imagery, fonts, icon packs, dependencies, or remote runtime services were added. The existing game art and layouts are retained. The common shell remains responsive; RIFT uses shorter feedback transitions, explicit pressed states and reduced-motion handling. The new presentation layer is deliberately scoped to built-in pages served by LANFORGE, not to arbitrary imports or raw offline game files.

## RIFT Operations

The starting wave is unchanged. Between subsequent waves, choose a route and one available module, buy supplies if desired, then explicitly deploy. In LAN only the room leader selects and purchases for the team. The server validates the chosen ID and route, tracks the objective and authoritatively assigns any reward.

| Route | Rule | Bonus |
| --- | --- | ---: |
| Patrol | Standard wave | 0 CR |
| Salvage | Collect three marked containers (35 CR each) | 90 CR |
| Breach | Three extra enemies; clear before the deadline | 130 CR |
| Hazard | Two additional overload zones; stay below the wave-dependent damage limit | 150 CR |
| Uplink | Remain inside the marked beacon for 10 accumulated combat seconds | 110 CR |

Successful objectives also grant 5 score points per bonus credit. All objective rewards are one-time. A failed operation does not grant a bonus. Existing contracts, modes, bosses and difficulties are kept.

Four additional randomized upgrade modules: Scavenger (+2 grenades/+1 turret, subject to existing caps), Phase Walk (+6% speed/-18% dash cooldown), Surge (+14% pulse damage/-15% pulse cooldown), Mechanic (+10% magazine/-20% reload time). The first wave and existing module logic remain compatible. LAN shares the module modifiers and route state, not independent local copies.

## Implementation

`src/edition.js` registers the same operations on the solo engine in the built-in RIFT page and the authoritative server engine. It also decorates the allowlisted built-in pages; `public/ui/edition.css` supplies scoped presentation. `server.js` caches decorated HTML by source mtime and serves the correct content length for GET/HEAD. Imported HTML remains isolated. The original game files and client prediction/interpolation code are not overwritten. Restart the host after modifying edition CSS.

## Verification

Run `npm test` (Node.js 20+), `npm run dev`, then open `http://localhost:4173`. The browser QA uses Chromium through a test-only HTTP/SSE relay because direct localhost browser navigation in the development sandbox is blocked. Game pages are rendered from served HTML; Heroes is temporarily bundled from the actual source modules for the relay. Forced completion of a wave is a test fixture, not evidence of full gameplay balancing. Physical phones/PCs, hardware GPU, long cooperative campaigns and all difficulty combinations were not tested. See QA-OPERATIONS.md for actual results.
