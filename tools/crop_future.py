#!/usr/bin/env python3
"""Crop the wide main panel out of each place sheet (reels repo sheets/spaces) into img/future/<slug>.jpg.
Usage: python3 -I tools/crop_future.py [REELS_REPO]   (default ~/Developer/MANTRA_ISHVARA_VIDEO_REELS)
The slugs and order are the FUTURE list in index.html; a new place = one line here + one line there."""
import os, sys
from PIL import Image
import numpy as np
_ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
REELS = os.path.expanduser(_ARGS[0] if _ARGS else "~/Developer/MANTRA_ISHVARA_VIDEO_REELS")
SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# slug -> sheet file, in the order of the walk (bay view first, temple last).
PLACES = {
    "bay": "S00_ESTABLISHING_BAY_VIEW",
    "gate": "S01_P01_GATE",
    "food": "S10_L1_FOOD_TERRACES_AND_LONG_TABLE",
    "fire": "S20_L2_FIRE_CIRCLE_AT_DUSK",
    "village": "S22_L2_BUNJA_VILLAGE_AT_DUSK",
    "crafts": "S30_L3_CRAFTS_YARD",
    "garden": "S40_L4_FIVE_ELEMENTS_GARDEN_CENTRE",
    "stones": "S41_L4_CIRCLE_OF_TWELVE_STONES_AND_FIG_REST",
    "drum": "S50_L5_DRUM_TERRACE",
    "amphi": "S60_L6_AMPHITHEATRE_BLUE_HOUR",
    "bunja-out": "S80_BUNJA_EXTERIOR",
    "temple": "S70_L7_SOUND_TEMPLE_LAST_LIGHT",
    "bunja-in": ("S81_BUNJA_INTERIOR", (12, 486, 444, 762)),  # its large view repeats the exterior; the interior is panel 1
}
# extra trim in px (top, bottom, left, right) after the gutter cut, per slug, from SPACES.txt flaws
TRIM = {}
def gutter(a):
    """first y in 40%..80% of the height whose row is a cream-white gutter line."""
    h = a.shape[0]
    g = a.mean(axis=2)
    for y in range(int(h*.4), int(h*.8)):
        if g[y].mean() > 232 and g[y].std() < 14:
            return y
    return int(h*.66)
def trim_cream(im):
    """cut cream-white border lines (the sheet frame) off the four edges."""
    g = np.asarray(im).astype(float).mean(axis=2)
    l, t, r, b = 0, 0, im.width, im.height
    cream = lambda v: v.mean() > 225 and v.std() < 14
    while r - l > 100 and cream(g[t:b, l]): l += 1
    while r - l > 100 and cream(g[t:b, r - 1]): r -= 1
    while b - t > 100 and cream(g[t, l:r]): t += 1
    while b - t > 100 and cream(g[b - 1, l:r]): b -= 1
    return im.crop((l + 1 if l else 0, t + 1 if t else 0, r - 1 if r < im.width else r, b - 1 if b < im.height else b))
os.makedirs(f"{SITE}/img/future", exist_ok=True)
# 14-15.12.2026: these pictures were regenerated with the true Brac bunja (bunja_reference in the private repo) or
# hand-cropped so the wrong cones are out of frame. The old sheets show the WRONG house shape: never overwrite them
# from a sheet unless the sheet itself is remade with the true shape, then pass --force.
KEEP = {"bay", "gate", "food", "village", "crafts", "garden", "stones", "drum", "amphi", "bunja-out", "temple", "bunja-in"}
FORCE = "--force" in sys.argv
for slug, name in PLACES.items():
    if slug in KEEP and not FORCE:
        print(f"skip {slug}: regenerated picture kept (use --force only after its sheet is remade with the true bunja)")
        continue
    box = None
    if isinstance(name, tuple):
        name, box = name
    im = Image.open(f"{REELS}/sheets/spaces/{name}.png").convert("RGB")
    if box:
        c = im.crop(box)
        c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)  # a small panel, enlarged
    else:
        a = np.asarray(im)
        y = gutter(a)
        t, b, l, r = TRIM.get(slug, (0, 0, 0, 0))
        c = im.crop((l, t, im.width - r, y - 2 - b))
        c = trim_cream(c)
    c.save(f"{SITE}/img/future/{slug}.jpg", quality=82, optimize=True, progressive=True)
    print(slug, im.size, "gutter", y, "->", c.size)
