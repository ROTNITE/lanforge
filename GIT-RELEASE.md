# Chronicles of Antagarich 0.3.0 — Git checkout

The source, runtime assets, LAN integration, automated tests and release documentation match the 0.3.0 release archive. The GitHub connector cannot transfer the 4.4 MB generated standalone Heroes HTML file. The obsolete 0.2.0 `play.html` is removed instead of leaving a stale game build. LANFORGE loads `public/games/heroes/index.html` and the source modules directly, so normal `npm run dev` does not require the standalone file.

To regenerate the standalone build from the repository:

```sh
cd public/games/heroes
node tools/portable.mjs
```

Expected Git blob SHA of the generated `play.html`: `f5f16618f513ad9200744522a0c6a354d21bfd3d`. Run the same command before browser tests that read the standalone HTML. Additional generated QA screenshots and raw logs in the downloadable release archive are not committed here. See QA-CHRONICLES.md for results.
