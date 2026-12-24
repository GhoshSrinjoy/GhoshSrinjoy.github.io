"""Cuts the pictures on the home page's project cards (960 x 600) out of the screenshots in assets/projects/.

    python scripts/project_cards.py        (needs Pillow; run it again when a screenshot changes)

Every project with a page of its own needs an entry: the part of its screenshot that is still clear when small.
"""
from pathlib import Path

from PIL import Image

FOLDER = Path(__file__).resolve().parents[1] / 'assets' / 'projects'
CROPS = {  # left, top, right, bottom in the screenshot, about 16:10
    'pdf-chat': (640, 52, 1616, 662),
    'overleaf-mcp': (350, 0, 1660, 819),
    'ghost-job-radar': (52, 318, 912, 855),
}

if __name__ == '__main__':
    for name, box in CROPS.items():
        picture = Image.open(FOLDER / f'{name}.webp').convert('RGB').crop(box).resize((960, 600), Image.LANCZOS)
        picture.save(FOLDER / f'{name}-card.webp', quality=84, method=6)
        print(name, (FOLDER / f'{name}-card.webp').stat().st_size // 1000, 'KB')
