# QA — LANFORGE 0.2.0

Node 22.16.0. `npm test`: 26 passing, 0 failing (original 16 + 9 edition tests + 1 new real HTTP/SSE test). The edition tests cover both engines, all routes, invalid commands, repeat reward protection, a failed deadline, new module modifiers, and all allowlisted HTML pages. The new network test covers leader-only deployment, rejecting invalid routes and sharing the same cache coordinates with two independent SSE clients. Previous 60 Hz simulation and 30 Hz snapshot tests remain in the suite.

Browser checks via Chromium and test relay, 14 scenarios:
- RIFT: 1440x900, 390x844, 844x390; route choice, module choice, explicit deployment, three actual caches.
- CUBIC: 1280x800 and 390x844; focus toggle, scramble, no horizontal overflow.
- STRATAWILD: same two sizes; new world, inventory, recipe search and reset.
- EVENT HORIZON and CODEX GLASS: same two sizes; render, no horizontal overflow or page exceptions.
- Launcher desktop/mobile: six direct LAN actions, profile, library.
- Heroes III: actual host/guest room, turn exchange, desktop and mobile map.

These are scenario checks, not a claim that every control or a full 200-game design audit was tested. Rendering used a sandbox browser, including RIFT low graphics setting; not a benchmark of your RTX 3080 or phone. The original game logic is kept, and no new latency/FPS benchmark on physical LAN hardware was performed.

Reproduce the relay/browser scenarios with Python Playwright and Chromium (QA only). Start a test host on port 4197 with a fresh `LANFORGE_DATA` directory; then run `python tests/operations-visual.py` and `python tests/operations-relay.py`. Set `CHROMIUM_PATH` for the installed browser, or `LANFORGE_QA_BASE` for a different test host address. Do not run these scenarios against a live room; they create test profiles, matches and local browser state. `npm test` requires no Python or npm dependencies.
