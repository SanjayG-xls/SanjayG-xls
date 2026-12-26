"""Build self-contained README animations around the approved artwork."""
import argparse
from base64 import b64encode
from collections import deque
from math import sin, tau
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1] / "assets/workbench"


def clear_sprite_background(path):
    image = Image.open(path).convert("RGBA")
    pixels = image.load()
    width, height = image.size
    background = pixels[0, 0][:3]
    edge = deque([(x, y) for x in range(width) for y in (0, height-1)]
                 + [(x, y) for y in range(height) for x in (0, width-1)])
    while edge:
        x, y = edge.popleft()
        value = pixels[x, y]
        if value[3] == 0 or max(abs(a-b) for a, b in zip(value[:3], background)) > 4:
            continue
        pixels[x, y] = (*value[:3], 0)
        edge.extend((nx, ny) for nx, ny in ((x-1,y), (x+1,y), (x,y-1), (x,y+1))
                    if 0 <= nx < width and 0 <= ny < height)
    image.save(path, optimize=True)


def render_reference(browser_path):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=browser_path)
        page = browser.new_page(viewport={"width": 1040, "height": 3200}, device_scale_factor=2)
        page.goto((ROOT / "source/preview/index.html").as_uri())
        page.evaluate("document.fonts.ready")
        for index, heading in enumerate(page.locator("h2").all()):
            heading.screenshot(path=ROOT / f"headings/heading-{index}.png")
        for index, icon in enumerate(page.locator(".sprite").all()):
            icon.screenshot(path=ROOT / f"icons/icon-{index}.png")
        page.locator(".timeline").screenshot(path=ROOT / "timeline.png")
        browser.close()


def asset(name, width, height, layers, source=None):
    source = ROOT / (source or f"{name}.png")
    raster = b64encode(source.read_bytes()).decode("ascii")
    (ROOT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">'
        '<style>@media(prefers-reduced-motion:reduce){.motion{display:none}}</style>'
        f'<image id="art" width="{width}" height="{height}" href="data:image/png;base64,{raster}"/>'
        f'<g class="motion">{layers}</g></svg>\n',
        encoding="utf-8",
    )


def light(x, y, delay=0, period=8, color="#ffbd64", radius=2):
    return (f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}" opacity="0">'
            f'<animate attributeName="opacity" values="0;.75;0;.65;0;0" '
            f'keyTimes="0;.04;.08;.12;.17;1" begin="{delay}s" dur="{period}s" '
            'repeatCount="indefinite"/></circle>')


def signal(path, duration=8, delay=0, color="#ffbd64"):
    return (f'<circle r="2" fill="{color}" opacity="0">'
            f'<animateMotion path="{path}" begin="{delay}s" dur="{duration}s" '
            'keyPoints="0;1;1" keyTimes="0;.27;1" calcMode="linear" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;.85;.85;0;0" keyTimes="0;.02;.23;.27;1" '
            f'begin="{delay}s" dur="{duration}s" repeatCount="indefinite"/></circle>')


def idle_patch(shape, displacement, duration):
    return (f'<clipPath id="idle"><path d="{shape}"/></clipPath>'
            '<g opacity="0"><use href="#art" clip-path="url(#idle)">'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;{displacement};0 0;0 0" '
            f'keyTimes="0;.07;.14;1" dur="{duration}s" repeatCount="indefinite"/></use>'
            f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.03;.12;.15;1" '
            f'dur="{duration}s" repeatCount="indefinite"/></g>')


def hero():
    # The approved 938 × 312 crop places the glass inside these four edges.
    wave = [" ".join(
        f'{ "M" if x == 517 else "L"}{x} {155 + 12 * sin((x-517)*tau/31 + phase*tau/12):.2f}'
        for x in range(517, 618)) for phase in range(13)]
    grid = "".join(
        f'<path d="M{x} 137v34"/>' for x in range(519, 618, 12)
    ) + '<path d="M516 143h103m-103 12h103m-103 12h103"/>'
    scope = (
        '<clipPath id="glass"><path d="M517 121l98 1 3 69-100 2z"/></clipPath>'
        '<g clip-path="url(#glass)" opacity="0"><set attributeName="opacity" to="1" begin=".4s"/>'
        '<rect x="516" y="137" width="103" height="34" fill="#062514"/>'
        f'<g stroke="#25623a" stroke-width=".55">{grid}</g>'
        f'<path d="{wave[0]}" fill="none" stroke="#6cdebd" stroke-opacity=".19" stroke-width="3.4">'
        f'<animate attributeName="d" values="{";".join(wave)}" begin=".4s" dur="4s" repeatCount="indefinite"/></path>'
        f'<path d="{wave[0]}" fill="none" stroke="#80f2a5" stroke-width="1.25">'
        f'<animate attributeName="d" values="{";".join(wave)}" begin=".4s" dur="4s" repeatCount="indefinite"/></path>'
        '<rect x="518" y="121" width="4" height="72" fill="#a0ffd2" opacity=".08">'
        '<animate attributeName="x" from="516" to="618" dur="4s" repeatCount="indefinite"/></rect></g>'
    )
    lamp = ('<ellipse cx="747" cy="77" rx="29" ry="10" transform="rotate(23 747 77)" '
            'fill="#fff0d3" opacity="0"><animate attributeName="opacity" values="0;.025;0" '
            'dur="11s" repeatCount="indefinite"/></ellipse>')
    mark = ('<circle r="1.4" fill="#fff0d3" opacity="0">'
            '<animateMotion path="M70 47H50l-7 7 6 8h17l4 5-7 8H44 M108 47H87l-9 9v12l7 7h23V62H94" '
            'dur="1.6s" begin=".1s"/><animate attributeName="opacity" values="0;.8;0" dur="1.6s" '
            'begin=".1s"/></circle>')
    asset("workbench-hero", 938, 312,
          scope + lamp + mark + light(650, 266, 1, color="#6cdebd", radius=1.9)
          + light(783, 114, 4, 13, radius=.8)
          + signal("M0 273H48l12 10h182l10-10h41", 11, 1),
          "Sanjay-Workbench-Banner.png")


def main():
    hero()
    header_traces = zip((357, 368, 308, 380, 414, 290),
                        (908, 910, 913, 912, 907, 908), (20, 20, 20, 21, 21, 21))
    for i, (start, terminal, center) in enumerate(header_traces):
        name = f"headings/heading-{i}"
        height = Image.open(ROOT / f"{name}.png").height / 2
        asset(name, 938, height,
              signal(f"M{start} {center}H{terminal-112}l11-10h65l11 10h25", 8 + i * .55, i * .65)
              + light(terminal, center, 2 + i * .7, 8 + i * .55))
    flow = "".join(light(x, 26, i * 1.12, 11, "#78edbd", 8)
                   for i, x in enumerate((62, 226, 389, 548, 713, 875)))
    flow += "".join(signal(f"M{x} 20h27l9 9h30", 11, .85+i*1.12)
                    for i, x in enumerate((119, 282, 446, 610, 773)))
    asset("Workflow", 938, 85, flow)
    footer_startup = (
        '<g transform="translate(26 24) scale(1 1.12)"><circle r="1.7" fill="#fff0d3" opacity="0">'
        '<animateMotion path="M33 5H12L5 12v4l5 5h18l5 4v4l-6 6H6M73 5H51l-8 8v15l7 7h23V21H60" '
        'dur="1.7s" begin=".2s"/><animate attributeName="opacity" values="0;.8;0" '
        'dur="1.7s" begin=".2s"/></circle></g>'
    )
    asset("Contact-footer", 938, 111, footer_startup
          +
          signal("M535 54h74l16-15h90l16 14h160", 11, 1)
          + light(891, 54, 4, 11, radius=7))
    tool_effects = light(119, 39, 1, 12, radius=2)
    tool_effects += signal("M324 48h11l14-8h10", 13, 4, "#ffbd64")
    tool_effects += "".join(light(586+x, 45+y, 7+i*.3, 14, "#6cdebd", 2)
                            for i, (x, y) in enumerate(((0, 0), (7, 3), (14, 6))))
    tool_effects += signal("M803 45h5l3-8 5 14 5-12 4 6h8", 15, 9, "#82ffcb")
    asset("Tools", 938, 164, tool_effects)
    timeline_height = Image.open(ROOT / "timeline.png").height / 2
    asset("timeline", 938, timeline_height, signal(f"M8 12V{timeline_height-50}", 11, .8, "#6cdebd"))
    for i in range(9):
        relative = f"icons/icon-{i}"
        clear_sprite_background(ROOT / f"{relative}.png")
        width, height = Image.open(ROOT / f"{relative}.png").size
        effect = light(width*.56, height*.57, .7+i*.56, 8+i*.4, radius=2.4)
        if i == 0:
            effect = ('<g opacity="0"><path d="M73 64h6v12h-6zM101 61h5v13h-5z" fill="#39343a"/>'
                      '<path d="M73 73h6m22-2h5" stroke="#e5c9a8" stroke-width="2"/>'
                      '<animate attributeName="opacity" values="0;0;1;1;0;0" '
                      'keyTimes="0;.53;.536;.55;.556;1" dur="6.4s" repeatCount="indefinite"/></g>'
                      + light(63, 52, 1, 9, radius=3)
                      + idle_patch("M126 68l8-12 13 1 3 13-13 14-11 1z", "0 -2", 10))
        elif i == 1:
            effect = "".join(
                f'<path d="M{x} 62v{length}" stroke="#6cdebd" stroke-width="2" opacity="0">'
                f'<animate attributeName="opacity" values="0;.6;.15;.7;0;0" begin="{delay}s" '
                'dur="5s" repeatCount="indefinite"/></path>'
                for x, length, delay in ((145, 7, .3), (151, 13, .4), (157, 9, .5)))
        elif i == 2:
            effect = ('<path d="M114 35q23 0 40 12" fill="none" stroke="#6cdebd" opacity="0">'
                      '<animate attributeName="opacity" values="0;.5;0;0" dur="6s" repeatCount="indefinite"/>'
                      '<animateTransform attributeName="transform" type="rotate" '
                      'values="-8 92 38;12 92 38;12 92 38" keyTimes="0;.4;1" dur="6s" repeatCount="indefinite"/></path>')
        elif i == 7:
            effect = idle_patch("M82 27l12-12 31 1 16 18 2 32-15 15-34-15-14-20z", "2 -1", 12)
        elif i == 8:
            effect = light(114, 98, 2.1, 11, "#6cdebd", 7)
        asset(relative, width, height, effect)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render-reference", action="store_true")
    parser.add_argument("--browser", help="Optional Chromium or Edge executable for Playwright")
    options = parser.parse_args()
    if options.render_reference:
        render_reference(options.browser)
    main()
