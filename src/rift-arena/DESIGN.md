# RIFT — Cinematic Liquid Glass

Интерфейс использует реальные паттерны из EVENT HORIZON: `#f3f4f8` (текст), `#a3a8b4` (вторичный), `#777d8a` (приглушённый), `rgba(10,12,17,.47)` как базовая семантика стекла, холодное голубое освещение и янтарный акцент. Палитра мира: графит, титан, янтарь, лазерный голубой, тёмно-красные монстры. Основная сцена является контентом; стеклянные элементы — компактный функциональный HUD.

- `.glass`: градиент внутреннего отражения, динамический указатель блика `--px/--py`, тонкая светлая граница, inset-слои, blur/saturate фона; низкое качество отключает дорогой backdrop-filter.
- `.primary`: серебристая выпуклая кнопка, сжатие при нажатии и мягкое возвращение.
- `.range`: объёмный стеклянный ползунок, градиент заполнения, растяжение бегунка.
- `.switch`, `.segments`: пружиноподобное переключение; `.modal`: появление из затемнённой сцены.
- `.weapon-dock`, `.vitals`, `.wave`, `.radar`: игровые панели с единой шкалой радиусов и сеткой.
- `.joystick`: объёмный аналоговый бегунок с физически мотивированным смещением и возвратом.
- Motion: `cubic-bezier(.22,1.35,.45,1)` (spring-like), `.16,1,.3,1` (ease-out). CSS учитывает prefers-reduced-motion.
- Мобильный интерфейс: safe areas, высота 100dvh, портретный и альбомный режимы, отдельное сенсорное управление, никаких горизонтальных скроллов.

Точная реализация — `src/style.css` и `src/app.js`. Glass — многослойная CSS-аппроксимация; физический расчёт оптического преломления стекла в этой игре не используется.

## BLACKOUT 2.0 UI additions

Mission Briefing: adaptive three-choice mode grid, four difficulty choices, glass camera segmented control and per-mode records. `choice.selected` changes material, edge light and contrast. Codex uses scrollable content, not a separate canvas. Equipment: compact resource capsule with grenade and turret counters; contract label and tactical strip show real simulation data. FPS/TPS toggle changes camera and aiming model rather than only the icon. Mobile uses compact weapon slots, joystick controls and safe-area spacing. All original optical glass components remain in use; this is CSS layered material, not a physical ray-traced glass simulation.
