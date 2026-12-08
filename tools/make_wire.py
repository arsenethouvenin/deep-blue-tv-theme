# White logos for the grid tiles (wireframe_all), drawn by hand rules from each app's own banner so the logo
# sits where the banner has it. Banners were dumped from the TV at 640x360 (banners/), vector logos in dl/.
# Kept here as an example of how the bundled wire_*.png were made: it covers more apps than the patch ships, and
# needs your own banner dumps and logo downloads (sources are named next to each rule). Needs numpy, Pillow and
# rsvg-convert. Apps without a bundled logo get their banner's own logo in white, made on the TV.
# usage: python3 make_wire.py <out dir>
import sys
import subprocess
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

B = 'banners/'
W, H = 640, 360
out_dir = sys.argv[1]


def load(name):
    im = Image.open(B + name + '.png').convert('RGBA')
    return np.asarray(im).astype(np.float32)


def ramp(x, lo, hi):
    return np.clip((x - lo) / (hi - lo), 0, 1)


def dist(px, c):
    return np.abs(px[..., :3] - np.array(c, np.float32)).sum(-1)


def corner(px):
    return px[4, 4, :3]


def img(a):
    a8 = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., :3] = 255
    rgba[..., 3] = a8
    return Image.fromarray(rgba)


def mask_img(m):
    return Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8))


def erode(m, r):
    return np.asarray(mask_img(m).filter(ImageFilter.MinFilter(2 * r + 1))).astype(np.float32) / 255


def fill_holes(m):
    """Fills what the outside cannot reach, on a binary mask."""
    im = mask_img(m > 0.5)
    pad = Image.new('L', (W + 2, H + 2), 0)
    pad.paste(im, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    a = np.asarray(pad)[1:-1, 1:-1]
    return (a != 128).astype(np.float32)


def ring(cx, cy, r, w):
    """An antialiased circle outline, `w` px wide, on the outer edge of radius r."""
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot(xx + 0.5 - cx, yy + 0.5 - cy)
    return ramp(r + 0.5 - d, 0, 1) * ramp(d - (r - w) + 0.5, 0, 1)


def outline(m, w):
    m = (m > 0.5).astype(np.float32)
    # a slightly soft edge: average of a few erosion steps
    inner = erode(m, w)
    return np.clip(m - inner, 0, 1)


def place(svg_png, box):
    """A white copy of a rendered logo, fitted and centred in box (l, t, r, b)."""
    logo = Image.open(svg_png).convert('RGBA')
    logo = logo.crop(logo.getbbox())
    l, t, r, b = box
    s = min((r - l) / logo.width, (b - t) / logo.height)
    logo = logo.resize((round(logo.width * s), round(logo.height * s)), Image.LANCZOS)
    a = np.zeros((H, W), np.float32)
    x0 = l + ((r - l) - logo.width) // 2
    y0 = t + ((b - t) - logo.height) // 2
    a[y0:y0 + logo.height, x0:x0 + logo.width] = np.asarray(logo)[..., 3] / 255
    return a


def fit(svg_png, target):
    """place(), then nudged and rescaled so the logo covers the banner's own logo (target mask) at its best."""
    l, t, r, b = bbox(target)
    tgt = target > 0.5
    best, best_a = -1, None
    for k in np.arange(0.88, 1.125, 0.02):
        cx, cy, hw, hh = (l + r) / 2, (t + b) / 2, (r - l) * k / 2, (b - t) * k / 2
        base = place(svg_png, (round(cx - hw), round(cy - hh), round(cx + hw), round(cy + hh))) > 0.5
        for dy in range(-16, 17):
            for dx in range(-24, 25):
                sh = np.roll(np.roll(base, dy, 0), dx, 1)
                inter = np.count_nonzero(sh & tgt)
                iou = inter / max(1, np.count_nonzero(sh | tgt))
                if iou > best:
                    best, best_a = iou, (k, dx, dy)
    k, dx, dy = best_a
    cx, cy, hw, hh = (l + r) / 2, (t + b) / 2, (r - l) * k / 2, (b - t) * k / 2
    a = place(svg_png, (round(cx - hw), round(cy - hh), round(cx + hw), round(cy + hh)))
    print('  fit', svg_png, 'scale %.2f dx %d dy %d iou %.3f' % (k, dx, dy, best))
    return np.roll(np.roll(a, dy, 0), dx, 1)


def bbox(m):
    ys, xs = np.nonzero(m > 0.5)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def white(px, lo=170, hi=230):
    return ramp(px[..., :3].min(-1), lo, hi) * (px[..., 3] / 255)


# The four Sony banners share one template: their circle, measured on Timers & Clock (centre x, y, radius).
SONY_CIRCLE = (120, 183, 96)


def sony(name, th=8, fixed=None):
    """Sony banners: circle outline, the white symbol in it, the white text."""
    px = load(name)
    bg = corner(px)
    w = white(px)
    # the circle: its fill is only a little off the background. Measure it along the row and the column
    # through the symbol (the drop shadow only grows it downwards, so the top edge and the width set it).
    d = dist(px, bg)
    sym = np.nonzero(w[:, :W // 2] > 0.5)
    sy, sx = int(np.median(sym[0])), int(np.median(sym[1]))
    row = np.nonzero(d[sy, :W // 2 - 60] > th)[0]
    l, r = row.min(), row.max() + 1
    col = np.nonzero(d[:sy, sx] > th)[0]
    t = col.min()
    cx = (l + r) / 2
    rad = (r - l) / 2
    cy = t + rad
    if fixed: cx, cy, rad = fixed
    print(name, round(cx), round(cy), round(rad))
    ring_a = ring(cx, cy, rad - 2, 5)
    return np.maximum(ring_a, w)


def run(name, a):
    img(a).save(f'{out_dir}/wire_{name}.png', optimize=True)
    print(name)


# MLB: its white parts only.
px = load('com.bamnetworks.mobile.android.gameday.atbat_0')
run('mlb', white(px, 190, 235))

# Photos slideshow: the frame, the mountains and the sun; no sky, no background.
px = load('com.gathin.photodream_2')
sky = (px[..., 2] > 170) & (px[..., 0] < 140) & (px[..., 2] - px[..., 0] > 70)
a = ramp(dist(px, corner(px)), 40, 90) * (~sky)
run('photos', a)

# Game Day: the box's outline, then the two inner rectangles and the two dots.
px = load('io.github.justinnewman.gameday_0')
box = fill_holes((dist(px, corner(px)) > 18).astype(np.float32))
light = white(px, 170, 220)
dots = ramp(px[..., 1] - px[..., 0], 60, 110) * ramp(px[..., 1], 120, 170)
run('gameday', np.maximum(outline(box, 5), np.maximum(light, dots)))

# NordVPN: the official logo (Wikimedia Commons, NordVPN_logo.svg) in white, where the banner has its logo.
px = load('com.nordvpn.android_0')
run('nordvpn', fit('dl/NordVPN_logo.png', white(px)))

# Twitch: the black part of the banner's wordmark (outline and extrusion), in white.
px = load('tv.twitch.android.app_0')
run('twitch', ramp(90 - px[..., :3].max(-1), 0, 40))

run('mediaplayer', sony('com.sony.dtv.smartmediaapp_0', fixed=SONY_CIRCLE))
run('timers', sony('com.sony.dtv.timers_0', fixed=SONY_CIRCLE))
run('notifications', sony('com.sony.dtv.notificationcenter_0', fixed=SONY_CIRCLE))
run('eco', sony('com.sony.dtv.ecodashboard_0', fixed=SONY_CIRCLE))

# BrowseHere: the logo solid, with the text.
px = load('com.tcl.browser_0')
run('browsehere', ramp(px[..., 0] - px[8:9, :, 0], 30, 50))   # lighter than the gradient above it

# Capacity: the bars only.
px = load('com.lionlev.tv.capacity_2')
run('capacity', ramp(dist(px, corner(px)), 50, 100))

# Weather: the cloud and the sun.
px = load('io.github.sumyabazar1.weather_2')
cloud = white(px, 200, 240)
sun = ramp(px[..., 0], 190, 230) * ramp(px[..., 0] - px[..., 2], 80, 130)
# a transparent gap round the cloud, between it and the sun
gap = np.asarray(mask_img(cloud).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1))) / 255
run('weather', np.maximum(cloud, sun * (1 - gap)))

# HBO Max: the official wordmark (Wikimedia Commons, HBO_Max_(2025).svg) in white, where the banner has it.
px = load('com.wbd.stream_0')
run('hbomax', place('dl/HBO_Max_(2025).png', bbox(white(px, 150, 200) * (np.mgrid[0:H, 0:W][0] > 20))))

# Play Store: the Google Play mark (Wikimedia Commons, Google_Play_2022_icon.svg) solid white, with a thin
# transparent line where its colours meet, over the banner's mark; and the banner's text.
def seams(src):
    a = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3]
    d = np.zeros(al.shape, np.float32)
    for dy, dx in [(0, 1), (1, 0)]:
        sh, shal = np.roll(np.roll(rgb, dy, 0), dx, 1), np.roll(np.roll(al, dy, 0), dx, 1)
        d = np.maximum(d, ((np.abs(rgb - sh).sum(-1) > 90) & (al > 200) & (shal > 200)).astype(np.float32))
    seam = np.asarray(Image.fromarray((d * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13))
                      .filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32) / 255
    o = np.zeros(a.shape, np.uint8)
    o[..., :3] = 255
    o[..., 3] = np.clip(al * (1 - seam), 0, 255).astype(np.uint8)
    out = src.replace('.png', '_seams.png')
    Image.fromarray(o).save(out)
    return out


px = load('com.android.vending_0')
sat = px[..., :3].max(-1) - px[..., :3].min(-1)
tri = (sat > 60).astype(np.float32)
text = ramp(150 - px[..., :3].max(-1), 0, 40) * (sat < 40)
run('playstore', np.maximum(fit(seams('dl/gplay2022.png'), tri), text))

# Hami Video: the white mascot from Hami Video's own site (hamivideo.hinet.net, ic_logo_home.svg) over the banner's
# mascot, and the banner's black text in white.
px = load('hami.androidtv_0')
ink = ramp(dist(px, (255, 255, 255)), 60, 120) * (px[..., 3] / 255)
dark = ramp(150 - px[..., :3].max(-1), 0, 40)
mascot = np.zeros((H, W), np.float32)
mascot[:, :W * 4 // 10] = 1
run('hamivideo', np.maximum(fit('dl/hami/home.png', ink * mascot), dark * (1 - mascot)))

# World clock: the blue-green parts only.
px = load('io.github.savioronezero.worldclock_2')
run('worldclock', ramp(px[..., 1], 150, 190) * ramp(px[..., 2], 150, 190) * ramp(px[..., 1] - px[..., 0], 40, 80))

# analiti: only the grey and the green bands of the colour logo, and the text, in white.
px = load('com.analiti.fastest.android_0')
mx, mn = px[..., :3].max(-1), px[..., :3].min(-1)
sat = mx - mn
left = np.zeros((H, W), np.float32)
left[:, :W * 45 // 100] = 1
grey = ramp(40 - sat, 0, 20) * ramp(215 - mx, 0, 25) * left
green = ramp(px[..., 1] - np.maximum(px[..., 0], px[..., 2]), 40, 80) * left
text = ramp(215 - mx, 0, 25) * ramp(40 - sat, 0, 20) * (1 - left)
run('analiti', np.maximum(np.maximum(grey, green), text))

# LINE TV: LINE TV's own logo (linetv.tw, linetv_logo_horizontal.svg) in white, where the banner has it.
px = load('com.chocolabs.app.chocotv.tv_0')
sat = px[..., :3].max(-1) - px[..., :3].min(-1)
run('linetv', place('dl/linetv.png', bbox(np.maximum(ramp(150 - px[..., :3].max(-1), 0, 40), ramp(sat, 60, 100)))))

# TED: the official logo (Wikimedia Commons, TED_three_letter_logo.svg) in white, over the banner's red letters.
px = load('com.ted.android.tv_0')
run('ted', fit('dl/ted.png', ramp(px[..., 0] - px[..., 1], 80, 120)))

# Canal+, Prime Video, Disney+: the logos from ../logos (Wikimedia Commons SVGs, rendered white: Canal+ keeps its
# light parts only, its black box gone), fitted over the banners' own white logos.
def white_src(name, light):
    a = np.asarray(Image.open(f'dl/{name}.png').convert('RGBA')).astype(np.float32)
    v = a[..., 3] * (a[..., :3].mean(-1) / 255 if light else 1)
    o = np.zeros(a.shape, np.uint8)
    o[..., :3] = 255
    o[..., 3] = v.astype(np.uint8)
    Image.fromarray(o).save(f'dl/{name}_white.png')
    return f'dl/{name}_white.png'


for out, svg, banner, light in [('canal', 'Logo_Canal+_1995', 'com.canal.android.canal_0', True),
                                ('prime', 'Prime_Video_logo_(2024)', 'com.amazon.amazonvideo.livingroom_0', False),
                                ('disney', 'Disney+_2024', 'com.disney.disneyplus_0', False)]:
    subprocess.run(['rsvg-convert', '-w', '1400', f'../logos/{svg}.svg', '-o', f'dl/{svg}.png'], check=True)
    px = load(banner)
    if out == 'prime':
        # the SVG's smile sits differently from the banner's: the banner's own white, which lines up by definition
        run(out, white(px, 170, 230))
        continue
    run(out, fit(white_src(svg, light), white(px, 200, 240)))
