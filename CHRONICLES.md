# LANFORGE 0.3.0 — Chronicles of Antagarich

Based on the 0.2.0 OPERATIONS package / GitHub branch `feature/game-ui-operations` (424df128). This is an independent fan game, not an official release, exact clone or original asset redistribution. The changes are packaged locally; no remote GitHub commit was made in this task.

## Content

| System | Previous | Chronicles |
|---|---:|---:|
| Factions | 3 | 9 |
| Creature records (including upgraded forms) | 42 | 126 |
| Buildings | 24 | 32 |
| Combat spells | 12 | 23 |
| Adventure spells | 0 | 3 |
| Secondary skills | 8 | 20 |
| Artifacts | 4 | 14 |
| Procedural map templates | 1 | 4 |
| Victory conditions | 1 | 3 |
| Authored procedural chapters | 3 | 7 |

New towns: Tower, Inferno, Dungeon, Stronghold, Fortress, Conflux. All nine have seven tiers, upgrades, statistics, skill profiles and original vector visual assets for new troops. Map regions use faction terrain; roads connect towns and starters; neutral towns, spaced loot, economic objects, guards and connected walkable land. Four map sizes (30,44,60,76). Islands uses land corridors, not ships. Resource starts are equal across seats in Hot Seat/LAN at a given difficulty. Land is connected; enemies and guarded points may still require combat. Map generation and movement use deterministic seeds and a dense-map heap-based A*.

New visitable sites: learning stone, arena, mercenary camp, magic school, garden, water wheel, stables, rally banner, shrine, creature dwelling, seer, obelisk, campfire, library. Rewards and visitation cadence are tracked in state. Find three of four obelisks, start the day at the revealed dig site, claim the Grail, return it to a town and build its sanctuary; sanctuary provides income and growth. Wealth victory is 50,000 gold. Conquest remains a fallback victory.

Guild I–V, Wisdom gating, resource silo, creature growth, hero guild, quick recruitment, eight equipment slots. Combat spells, creature abilities, morale/luck, spell mastery and resistance have simplified implementations. Map magic: View Earth, Town Portal, Dimension Door with validated target, visibility, occupation, movement, mana and daily restrictions. Campaign completion locally recorded; each chapter has a separate generated map, no carryover hero. New atlas, scenario map preview, faction panels, lore, goal and quest UI, spellbook, recruitment, spell level labels, and adaptive layout.

## Research and provenance

Reference sources for classic roster, mechanics, world and UI direction (research, not copied art or text):
- https://heroes.thelazy.net/ (Heroes III wiki, factions, spells, morale and luck, adventure objects and random map templates)
- https://www.gog.com/en/game/heroes_of_might_and_magic_3_complete_edition (official game description and Restoration of Erathia setting)
- https://sites.google.com/site/heroes3hd/ (HD Mod interface conventions)
- Previous LANFORGE and Heroes sources and generated assets in the provided package.

All new visual miniatures are procedural vector drawings; no original extracted art, music, official maps or original campaign dialogue added. Names and lore are references to the original setting; all chapter descriptions and maps are new. No external runtime dependencies added.

## Limitations

Not feature parity: water navigation, underground, diplomacy, original H3M/H3C, full siege/war machines and all faction-specific structures/abilities remain missing; balance is original and not verified across full-length campaigns. New art is intentionally stylized, not original prerend. Existing solo saves were sampled for snapshot compatibility; old seed/replay commands do not reproduce the former generator. LAN is trusted, full state is sent to participants (no anti-cheat/fog privacy), rooms are in-memory; no persistent shared saves. Physical devices and four-person long sessions not tested. See QA report for actual executed tests.
