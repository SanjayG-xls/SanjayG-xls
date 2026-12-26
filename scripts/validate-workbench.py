"""Check README assets and optionally verify the plates against the approved ZIP."""
import argparse
import re
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PLATES = ("QUADLINK-plate.png", "STM32F4VE-plate.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approved-archive", type=Path)
    args = parser.parse_args()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for obsolete in ("github.io", "-rotation.webp"):
        if obsolete in readme:
            raise ValueError(f"Obsolete showcase reference: {obsolete}")
    references = sorted(set(re.findall(r"assets/workbench/[\w./-]+\.(?:png|svg)", readme)))
    for reference in references:
        path = ROOT / reference
        if path.suffix == ".svg":
            ElementTree.parse(path)
        else:
            with Image.open(path) as image:
                image.verify()
    for name in PLATES:
        path = ROOT / "assets/workbench" / name
        with Image.open(path) as image:
            if image.format != "PNG" or image.n_frames != 1:
                raise ValueError(f"Board showcase is not a single-frame PNG: {name}")
        if args.approved_archive:
            with ZipFile(args.approved_archive) as archive:
                entry = next(item for item in archive.namelist() if item.endswith(f"exports/{name}"))
                if path.read_bytes() != archive.read(entry):
                    raise ValueError(f"Board showcase differs from the approved export: {name}")
    print(f"Validated {len(references)} README assets and both static PNG plates")


if __name__ == "__main__":
    main()
