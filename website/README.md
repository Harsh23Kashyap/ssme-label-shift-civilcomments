# website

A static Vite and TypeScript site: the study write-up and a split bench over the 60 evaluation splits.

- `npm ci`, then `npm run build` (runs `build/project_data.py`, which writes `public/data.json` from `claims.json` and `results/extension/splits.json` after checking their hashes, then builds `dist/`).
- `npm run check` runs `build/check_projection.py`, which compares every split and claim on the page data back to the sources.
- `npm run preview` serves `dist/` on 127.0.0.1.
- `tools/check_export.py <file>` recomputes an exported selection and checks its data hash and claim ids.
- `SITE_BASE` sets the base path (default `./`).
