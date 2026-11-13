#!/usr/bin/env python3
"""Build the Meridian rEFInd theme into dist/meridian/.

Everything is drawn here at 2x and downsampled, so the PNGs are the only output
rEFInd ever sees. Geometry follows rEFInd 0.14: a big tile is big_icon_size * 9/8,
the selection image fills the tile, and the icon is centred on it.
"""
import io
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist' / 'meridian'
FONT = '/usr/share/fonts/inter/InterVariable.ttf'

W, H = 1920, 1080
CARD = 448                 # big_icon_size
TILE = CARD * 9 // 8       # rEFInd's big tile: 504
RADIUS = 30
SS = 2                     # supersampling factor

ARCH_BLUE = (0x17, 0x93, 0xD1)
WIN_BLUE = (0x00, 0x78, 0xD4)
INK = (0xF2, 0xF5, 0xF8)


def hexa(rgb, a=255):
    return (*rgb, a)


def font(size, weight, opsz=32):
    f = ImageFont.truetype(FONT, size * SS)
    f.set_variation_by_axes([opsz, weight])
    return f


def svg(path, height):
    png = subprocess.run(['rsvg-convert', '-h', str(height), str(path)],
                         check=True, capture_output=True).stdout
    return Image.open(io.BytesIO(png)).convert('RGBA')


def tint(img, rgb):
    """Recolour an RGBA mask to one flat colour, keeping its alpha."""
    out = Image.new('RGBA', img.size, hexa(rgb))
    out.putalpha(img.getchannel('A'))
    return out


def rounded_mask(size, radius):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius, fill=255)
    return m


def grain(size, amount, seed):
    rng = np.random.default_rng(seed)
    return rng.normal(0, amount, (size[1], size[0], 1))


def finish_card(canvas, name, sub, name_rgb, sub_rgb):
    """Shared typography and edge for both cards, then clip and downsample."""
    s = CARD * SS
    d = ImageDraw.Draw(canvas)
    x = 36 * SS
    d.text((x, s - 112 * SS), name, font=font(44, 640), fill=hexa(name_rgb))
    d.text((x + 2 * SS, s - 54 * SS), sub, font=font(19, 500, 20), fill=hexa(sub_rgb))
    # a hairline edge so the card reads as a solid object on either half of the split
    d.rounded_rectangle((0, 0, s - 1, s - 1), RADIUS * SS, outline=(255, 255, 255, 22), width=SS)
    canvas.putalpha(Image.fromarray(np.minimum(np.array(canvas.getchannel('A')),
                                               np.array(rounded_mask((s, s), RADIUS * SS)))))
    return canvas.resize((CARD, CARD), Image.LANCZOS)


def arch_card():
    """Arch: flat, exact, technical. A deep navy plate, a measured dot grid,
    and the logo in its own blue, large and unadorned."""
    s = CARD * SS
    yy = np.linspace(0, 1, s)[:, None, None]
    plate = np.array([0x10, 0x24, 0x38]) * (1 - yy) + np.array([0x09, 0x15, 0x22]) * yy
    c = Image.fromarray(np.repeat(plate, s, 1).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(c)
    step = 22 * SS
    for gy in range(step // 2, s, step):
        for gx in range(step // 2, s, step):
            # the grid thins out towards the text so the name sits on quiet ground
            a = int(70 * max(0.0, 1 - gy / (s * 0.74)))
            if a:
                d.ellipse((gx - 1.5 * SS, gy - 1.5 * SS, gx + 1.5 * SS, gy + 1.5 * SS), fill=(0x6F, 0xB6, 0xE0, a))
    logo = svg(ROOT / 'src/logos/arch.svg', 196 * SS)
    c.alpha_composite(logo, ((s - logo.width) // 2, 64 * SS))
    return finish_card(c, 'Arch', 'LINUX', INK, (0x7F, 0xA9, 0xC8))


def windows_card():
    """Windows: Fluent. Layered light falling across a deep blue plate,
    soft where Arch is sharp, with the four-pane mark in Windows blue."""
    s = CARD * SS
    base = np.zeros((s, s, 3), np.float32)
    base[:] = (0x08, 0x12, 0x2B)
    c = Image.fromarray(base.astype(np.uint8)).convert('RGBA')
    light = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(light)
    # two folded ribbons of light, drawn as huge ellipses and softened
    d.ellipse((-0.55 * s, 0.38 * s, 1.15 * s, 1.55 * s), fill=(0x00, 0x67, 0xC0, 150))
    d.ellipse((0.25 * s, 0.55 * s, 1.7 * s, 1.75 * s), fill=(0x4C, 0xC2, 0xFF, 120))
    d.ellipse((-0.4 * s, 0.82 * s, 0.9 * s, 1.9 * s), fill=(0x3A, 0x2F, 0xB0, 110))
    light = light.filter(ImageFilter.GaussianBlur(46 * SS))
    c.alpha_composite(light)
    # keep the logo area dark so the mark stays crisp
    shade = Image.new('L', (s, s), 0)
    ImageDraw.Draw(shade).rectangle((0, 0, s, int(0.30 * s)), fill=90)
    shade = shade.filter(ImageFilter.GaussianBlur(60 * SS))
    c.alpha_composite(Image.merge('RGBA', (*[Image.new('L', (s, s), v) for v in (0x08, 0x12, 0x2B)], shade)))
    logo = svg(ROOT / 'src/logos/windows.svg', 168 * SS)
    c.alpha_composite(logo, ((s - logo.width) // 2, 78 * SS))
    return finish_card(c, 'Windows', '11', INK, (0xA9, 0xCB, 0xF0))


def background():
    """Graphite split down the meridian: Arch's navy on the left, Fluent's
    indigo-blue on the right, meeting in a soft seam at x = 960, with grain."""
    x = np.linspace(-1, 1, W)[None, :, None]
    y = np.linspace(-1, 1, H)[:, None, None]
    left = np.array([0x0B, 0x1D, 0x2C], np.float32)
    right = np.array([0x14, 0x13, 0x36], np.float32)
    t = 1 / (1 + np.exp(-x / 0.06))           # the seam, about 200 px wide
    img = left * (1 - t) + right * t
    # a gentle vignette keeps the eye on the centre row
    img = img * (1 - 0.45 * (x ** 2 * 0.35 + y ** 2))
    img = img + grain((W, H), 2.2, 7)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB')


def selection(tile, card, radius, ring=3, gap=10):
    """A focus ring a hair outside the card. Nothing else: the card is the subject."""
    s = tile * SS
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    off = ((tile - card) // 2 - gap) * SS
    ImageDraw.Draw(im).rounded_rectangle(
        (off, off, s - off - 1, s - off - 1), (radius + gap) * SS,
        outline=(0xF2, 0xF5, 0xF8, 235), width=ring * SS)
    return im.resize((tile, tile), Image.LANCZOS)


THEME_CONF = """\
# Meridian: rEFInd theme for a two-system machine (see README.md).
banner themes/meridian/background.png
banner_scale noscale
icons_dir themes/meridian/icons
big_icon_size {card}
small_icon_size 48
selection_big themes/meridian/selection_big.png
selection_small themes/meridian/selection_small.png
hideui singleuser,hints,arrows,label,badges
"""


def main():
    (OUT / 'icons').mkdir(parents=True, exist_ok=True)
    background().save(OUT / 'background.png', optimize=True)
    arch_card().save(OUT / 'icons/os_arch.png', optimize=True)
    windows_card().save(OUT / 'icons/os_win.png', optimize=True)
    selection(TILE, CARD, RADIUS).save(OUT / 'selection_big.png', optimize=True)
    selection(64, 48, 10, ring=2, gap=4).save(OUT / 'selection_small.png', optimize=True)
    (OUT / 'theme.conf').write_text(THEME_CONF.format(card=CARD))
    for p in sorted(OUT.rglob('*.png')):
        print(f'{p.relative_to(OUT)}  {p.stat().st_size // 1024} KiB')


if __name__ == '__main__':
    main()
