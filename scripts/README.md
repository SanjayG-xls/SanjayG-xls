# PCB Workbench

The profile links to a static Three.js viewer deployed by the Pages workflow. It uses relative paths, so the repository name remains part of the GitHub Pages URL. Each board has a direct link through its `board` query parameter.

## Regenerate a model

1. Open a working copy of the PCB in KiCad and resolve its STEP model paths. The STM32 design uses the bundled `Libraries` directory for `KICAD6_3DMODEL_DIR`. The QuadLink assembly uses the existing Kycon receptacle geometry, the HRO USB-C model, and the documented simplified upstream Molex clearance envelope.
2. Run `scripts/Export-Board.ps1` with the board file, board ID, KiCad CLI, and a Python installation with NumPy. The exporter retains the KiCad component nodes and combines primitives by material.
3. Update the board's metadata in `viewer/boards.json` with the matching BOM and PCB drawings. Use the CAD reference designators as keys.
4. Rerun the browser check and capture script with Playwright and Pillow. On Windows it can use an installed Edge executable via `--browser`. Run `python scripts/check-viewer.py --capture --stills` to regenerate the README animations and top, bottom, and exploded renders.
5. Commit changes to `main` for automatic Pages deployment.

To add another board, export its GLB with a new `BoardId`, add the drawing files, register its metadata under that ID, and add a board link in `index.html`. Include the ID in the browser script's validation list.

## Inspection data

The component picker uses reference-designator nodes and actual BOM values. Components without compatible 3D geometry are absent from the picker. The exploded view illustrates placement. Copper inspection exposes the exported copper geometry by hiding the substrate, mask, and silkscreen. The drawing selector offers separate KiCad views for each copper layer and a schematic preview. The STEP assemblies and editable PCB files remain in the project repositories.
