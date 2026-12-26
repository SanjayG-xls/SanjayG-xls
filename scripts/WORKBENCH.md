# Electronics workbench assets

The approved art, board renders, mockup drawing code and licensed fonts are in `assets/workbench/source/`. The GitHub README uses separate image sections and native GitHub links. The two PCB plates are the original single-frame PNG exports.

- Run `python scripts/build-workbench.py` with Pillow to regenerate the SVG overlays from the approved exports and section captures.
- To regenerate the section and icon captures, install Playwright and its Chromium browser with `python -m playwright install chromium`, then run the same script with `--render-reference`. Use `--browser` to select an existing Chromium or Edge executable.
- Run `python scripts/update-workbench-activity.py` with an authenticated GitHub CLI or `GH_TOKEN` to refresh the contribution SVGs. If GraphQL is unavailable to the workflow token, the script reads the same account's public contribution calendar from GitHub.
- Use the **Update workbench activity** workflow for an on-demand refresh. A failed fetch or invalid calendar leaves the prior published assets in place.
- Run `python scripts/validate-workbench.py --approved-archive path/to/Workbench-Codex-Assets.zip` to validate the README graphics and compare the PCB plates byte for byte with the approved exports.
