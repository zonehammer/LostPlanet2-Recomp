"""Draws the HD button icon set into assets/hd_textures/<set>/.

The game's own icons (found with LP2_DUMP_UI_TEXTURES) are replaced by hash:
  - three 32x32 DXT5 icons (A, B, Y), drawn whole at 8x;
  - the menu font page (256x256 DXT5), whose first rows hold the button glyphs:
    an overlay_<hash>.png at 4x draws only those cells; the letters stay the
    game's own (the runtime enlarges them).
Only the project's own drawings are written - no game art.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = 'C:/Windows/Fonts/segoeuib.ttf'
SS = 4   # supersampling

ICONS_32 = {'A': 'B72D623C80CA893C', 'B': '84407D9149E4AF43', 'Y': 'D939DB19B7182199'}
FONT_PAGE = 'CCBCAE6943D35F14'
# The HUD's D-pad (64x64 DXT5): a disc 60 pixels across at the top left, with
# the HUD's lines leaving it right and down (kept: drawn as an overlay at 4x).
DPAD = 'FFBED5C504562797'
DPAD_DISC = 240   # at 4x
# Button glyph cells on the font page (x0, y0, x1, y1 inclusive, in its pixels).
FONT_CELLS = {
    'A': (0, 2, 20, 20), 'B': (22, 2, 42, 20), 'X': (44, 2, 64, 20), 'Y': (66, 2, 86, 20),
    'Start': (88, 2, 108, 20), 'Back': (110, 3, 130, 20), 'RS': (133, 2, 151, 21), 'LS': (155, 2, 174, 21),
    'RT': (177, 2, 195, 20), 'LT': (199, 2, 216, 20), 'RB': (1, 26, 20, 39), 'LB': (24, 26, 43, 39),
}

def text_centered(d, box, text, size, fill):
    f = ImageFont.truetype(FONT, int(size))
    bb = d.textbbox((0, 0), text, font=f)
    x0, y0, x1, y1 = box
    d.text(((x0 + x1 - (bb[2] - bb[0])) / 2 - bb[0], (y0 + y1 - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=fill)

XBOX_FACE = {'A': ((60, 170, 40), (120, 230, 90)), 'B': ((200, 30, 30), (255, 90, 80)),
             'X': ((30, 90, 210), (90, 160, 255)), 'Y': ((220, 180, 20), (255, 225, 70))}

def draw_xbox(name, W, H):
    """The icon drawn at W x H (final pixels), RGBA."""
    N, M = W * SS, H * SS
    im = Image.new('RGBA', (N, M), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = min(N, M)
    ox, oy = (N - s) / 2, (M - s) / 2
    def circ(inset, fill):
        d.ellipse([ox + inset * s, oy + inset * s, ox + s - inset * s, oy + s - inset * s], fill=fill)
    if name in XBOX_FACE:
        ring, light = XBOX_FACE[name]
        circ(0.02, (15, 15, 15, 255))
        circ(0.07, ring + (255,))
        circ(0.15, (22, 22, 22, 255))
        hl = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(hl).ellipse([ox + 0.2 * s, oy + 0.17 * s, ox + 0.8 * s, oy + 0.52 * s], fill=(255, 255, 255, 34))
        im.alpha_composite(hl)
        text_centered(d, (ox + s * 0.01, oy + s * 0.025, ox + s * 1.01, oy + s * 1.025), name, s * 0.54, (0, 0, 0, 170))
        text_centered(d, (ox, oy, ox + s, oy + s), name, s * 0.54, light + (255,))
    elif name in ('Start', 'Back', 'RS', 'LS'):
        circ(0.02, (15, 15, 15, 255))
        circ(0.09, (205, 205, 205, 255))
        circ(0.16, (62, 62, 62, 255))
        c = (ox + s / 2, oy + s / 2); r = s * 0.2
        if name == 'Start':
            d.polygon([(c[0] - r * 0.7, c[1] - r), (c[0] - r * 0.7, c[1] + r), (c[0] + r, c[1])], fill=(240, 240, 240, 255))
        elif name == 'Back':
            d.polygon([(c[0] + r * 0.7, c[1] - r), (c[0] + r * 0.7, c[1] + r), (c[0] - r, c[1])], fill=(240, 240, 240, 255))
        else:
            text_centered(d, (ox, oy, ox + s, oy + s), name[0], s * 0.5, (240, 240, 240, 255))
    else:   # RT LT RB LB: rounded plate filling the cell
        p = 0.03 * s
        d.rounded_rectangle([p, p, N - p, M - p], radius=min(N, M) * 0.24, fill=(15, 15, 15, 255))
        q = 0.11 * s
        d.rounded_rectangle([q, q, N - q, M - q], radius=min(N, M) * 0.18, fill=(218, 218, 218, 255))
        text_centered(d, (0, 0, N, M), name, min(M * 0.62, N * 0.42), (25, 25, 25, 255))
    return im.resize((W, H), Image.LANCZOS)

PS_SYM = {'A': ('cross', (124, 168, 232)), 'B': ('circle', (238, 98, 104)),
          'X': ('square', (226, 140, 200)), 'Y': ('triangle', (64, 200, 160))}
PS_TEXT = {'RT': 'R2', 'LT': 'L2', 'RB': 'R1', 'LB': 'L1', 'RS': 'R3', 'LS': 'L3'}

def draw_ps(name, W, H):
    """PlayStation icon for the Xbox button `name`, drawn at W x H."""
    N, M = W * SS, H * SS
    im = Image.new('RGBA', (N, M), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = min(N, M)
    ox, oy = (N - s) / 2, (M - s) / 2
    def circ(inset, fill):
        d.ellipse([ox + inset * s, oy + inset * s, ox + s - inset * s, oy + s - inset * s], fill=fill)
    cx, cy = ox + s / 2, oy + s / 2
    if name in PS_SYM:
        kind, col = PS_SYM[name]
        circ(0.02, (12, 12, 12, 255))
        circ(0.08, (58, 58, 58, 255))
        circ(0.12, (24, 24, 24, 255))
        hl = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(hl).ellipse([ox + 0.2 * s, oy + 0.16 * s, ox + 0.8 * s, oy + 0.5 * s], fill=(255, 255, 255, 26))
        im.alpha_composite(hl)
        lw = s * 0.085; r = s * 0.2; c = col + (255,)
        if kind == 'cross':
            for sx in (-1, 1):
                d.line([(cx - r, cy - sx * r), (cx + r, cy + sx * r)], fill=c, width=int(lw))
            for px_, py_ in ((cx - r, cy - r), (cx + r, cy + r), (cx - r, cy + r), (cx + r, cy - r)):
                d.ellipse([px_ - lw / 2, py_ - lw / 2, px_ + lw / 2, py_ + lw / 2], fill=c)
        elif kind == 'circle':
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=int(lw))
        elif kind == 'square':
            q = r * 0.88
            d.rounded_rectangle([cx - q, cy - q, cx + q, cy + q], radius=lw * 0.4, outline=c, width=int(lw))
        else:
            t = r * 1.12
            pts = [(cx, cy - t), (cx + t * 0.94, cy + t * 0.62), (cx - t * 0.94, cy + t * 0.62)]
            d.line(pts + [pts[0], pts[1]], fill=c, width=int(lw), joint='curve')
    elif name in ('Start', 'Back'):
        circ(0.02, (12, 12, 12, 255))
        circ(0.08, (58, 58, 58, 255))
        circ(0.12, (24, 24, 24, 255))
        w = (235, 235, 235, 255)
        if name == 'Start':   # the DualShock's Start: a triangle pointing right
            r = s * 0.2
            d.polygon([(cx - r * 0.75, cy - r * 0.8), (cx - r * 0.75, cy + r * 0.8), (cx + r * 0.95, cy)], fill=w)
        else:                 # Select: a flat bar
            d.rounded_rectangle([cx - s * 0.22, cy - s * 0.07, cx + s * 0.22, cy + s * 0.07], radius=s * 0.03, fill=w)
    elif name in ('RS', 'LS'):
        circ(0.02, (12, 12, 12, 255))
        circ(0.08, (58, 58, 58, 255))
        circ(0.12, (24, 24, 24, 255))
        text_centered(d, (ox, oy, ox + s, oy + s), PS_TEXT[name], s * 0.42, (235, 235, 235, 255))
    else:   # L1 R1 L2 R2: dark plate
        p = 0.03 * s
        d.rounded_rectangle([p, p, N - p, M - p], radius=min(N, M) * 0.24, fill=(12, 12, 12, 255))
        q = 0.1 * s
        d.rounded_rectangle([q, q, N - q, M - q], radius=min(N, M) * 0.18, fill=(48, 48, 48, 255))
        text_centered(d, (0, 0, N, M), PS_TEXT[name], min(M * 0.6, N * 0.44), (235, 235, 235, 255))
    return im.resize((W, H), Image.LANCZOS)

def dpad_disc(D):
    """The HUD's disc behind the D-pad: dark, with a light rim (D x D, supersampled)."""
    im = Image.new('RGBA', (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, D - 1, D - 1], fill=(205, 205, 210, 255))
    r = D * 0.035
    d.ellipse([r, r, D - 1 - r, D - 1 - r], fill=(38, 39, 43, 240))
    return im, d

def draw_dpad_xbox(W):
    """The 360's D-pad, as the game's: a broad cross with rounded inner corners
    filling the disc, dark hollows between its arms, a light edge round it."""
    from PIL import ImageFilter, ImageChops
    D = W * SS
    c = D / 2
    a, rc, line = D * 0.165, D * 0.14, int(D * 0.02) | 1
    cross = Image.new('L', (D, D), 0)
    d = ImageDraw.Draw(cross)
    d.rectangle([c - a, 0, c + a, D], fill=255)
    d.rectangle([0, c - a, D, c + a], fill=255)
    for sx in (-1, 1):   # fillets in the inner corners
        for sy in (-1, 1):
            x0, y0 = c + sx * a, c + sy * a
            d.rectangle([min(x0, x0 + sx * rc), min(y0, y0 + sy * rc), max(x0, x0 + sx * rc), max(y0, y0 + sy * rc)], fill=255)
            cx, cy = x0 + sx * rc, y0 + sy * rc
            d.ellipse([cx - rc, cy - rc, cx + rc, cy + rc], fill=0)
    edge = cross.filter(ImageFilter.MaxFilter(line))
    face = Image.new('RGBA', (D, D), (44, 46, 51, 255))
    face.paste((205, 205, 210, 255), (0, 0), edge)
    face.paste((84, 87, 94, 255), (0, 0), cross)
    im, _ = dpad_disc(D)
    mask = Image.new('L', (D, D), 0)
    ImageDraw.Draw(mask).ellipse([D * 0.035, D * 0.035, D * 0.965, D * 0.965], fill=255)
    im.paste(face, (0, 0), mask)
    return im.resize((W, W), Image.LANCZOS)

def draw_dpad_ps(W):
    D = W * SS
    im, d = dpad_disc(D)
    c = D / 2
    for ang in (0, 90, 180, 270):   # four separate pointed pads
        t = Image.new('RGBA', im.size, (0, 0, 0, 0))
        td = ImageDraw.Draw(t)
        w, tip, end = D * 0.13, D * 0.09, D * 0.41
        td.polygon([(c, c - tip), (c - w, c - tip - w), (c - w, c - end), (c + w, c - end), (c + w, c - tip - w)],
                   fill=(92, 94, 101, 255))
        td.polygon([(c, c - end + D * 0.05), (c - D * 0.05, c - end + D * 0.12), (c + D * 0.05, c - end + D * 0.12)],
                   fill=(36, 37, 41, 255))
        im.alpha_composite(t.rotate(ang, center=(c, c), resample=Image.BICUBIC))
    return im.resize((W, W), Image.LANCZOS)

def dpad_overlay(draw_dpad):
    """The D-pad texture at 4x: the disc replaced (alpha 1 = cleared), the lines kept."""
    page = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    mask = Image.new('L', (DPAD_DISC, DPAD_DISC), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, DPAD_DISC - 1, DPAD_DISC - 1], fill=255)
    page.paste(Image.new('RGBA', (DPAD_DISC, DPAD_DISC), (0, 0, 0, 1)), (0, 0), mask)
    icon = draw_dpad(DPAD_DISC)
    px = icon.load()
    for yy in range(icon.height):
        for xx in range(icon.width):
            if px[xx, yy][3] == 1:
                px[xx, yy] = px[xx, yy][:3] + (2,)
    page.paste(icon, (0, 0), icon.split()[3].point(lambda a: 255 if a else 0))
    return page

def build(set_name, draw):
    out = os.path.join(ROOT, 'assets', 'hd_textures', set_name)
    os.makedirs(out, exist_ok=True)
    icons = {}
    # 32x32 icons at 8x (content rows 1-31, as the game's).
    for name, h in ICONS_32.items():
        img = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
        img.alpha_composite(draw(name, 256, 248), (0, 8))
        img.save(os.path.join(out, f'{h}.png'))
        icons[name] = img
    # Font page overlay at 4x: each cell cleared (alpha 1), then the icon.
    S = 4
    page = Image.new('RGBA', (256 * S, 256 * S), (0, 0, 0, 0))
    for name, (x0, y0, x1, y1) in FONT_CELLS.items():
        W, H = (x1 - x0 + 1) * S, (y1 - y0 + 1) * S
        cell = Image.new('RGBA', (W + 2 * S, H + 2 * S), (0, 0, 0, 1))
        icon = draw(name, W, H)
        # Keep alpha >= 2 inside the icon so only the cleared area reads as alpha 1.
        px = icon.load()
        for yy in range(H):
            for xx in range(W):
                r, g, b, a = px[xx, yy]
                if a == 1:
                    px[xx, yy] = (r, g, b, 2)
        base = Image.new('RGBA', (W, H), (0, 0, 0, 1))
        base.paste(icon, (0, 0), icon)
        mask = icon.split()[3].point(lambda a: 255 if a > 0 else 0)
        region = Image.new('RGBA', (W, H), (0, 0, 0, 1))
        region.paste(icon, (0, 0), mask)
        cell.paste(region, (S, S))
        page.paste(cell, ((x0 - 1) * S, (y0 - 1) * S))
        icons.setdefault('font_' + name, icon)
    page.save(os.path.join(out, f'overlay_{FONT_PAGE}.png'))
    dp = dpad_overlay(draw_dpad_ps if set_name == 'playstation' else draw_dpad_xbox)
    dp.save(os.path.join(out, f'overlay_{DPAD}.png'))
    icons['dpad'] = dp
    return icons

# Keyboard / mouse: pictures of each key and mouse button, and where each pad
# button sits in the game's textures (layout.txt). The runtime draws the key or
# mouse button bound to each pad button into those places (prompts.cpp).
PAD_OF = {'A': 'A', 'B': 'B', 'X': 'X', 'Y': 'Y', 'Start': 'START', 'Back': 'BACK', 'RS': 'RTHUMB',
          'LS': 'LTHUMB', 'RT': 'RT', 'LT': 'LT', 'RB': 'RB', 'LB': 'LB'}
KEY_TEXT = {'SPACE': 'Space', 'ENTER': 'Enter', 'ESC': 'Esc', 'BACKSPACE': 'Bksp', 'TAB': 'Tab',
            'LSHIFT': 'Shift', 'RSHIFT': 'Shift', 'LCTRL': 'Ctrl', 'RCTRL': 'Ctrl', 'LALT': 'Alt', 'RALT': 'Alt',
            'CAPSLOCK': 'Caps', 'UP': '\u2191', 'DOWN': '\u2193', 'LEFT': '\u2190', 'RIGHT': '\u2192',
            'INSERT': 'Ins', 'DELETE': 'Del', 'HOME': 'Home', 'END': 'End', 'PAGEUP': 'PgUp', 'PAGEDOWN': 'PgDn',
            'MINUS': '-', 'EQUALS': '=', 'LBRACKET': '[', 'RBRACKET': ']', 'SEMICOLON': ';', 'APOSTROPHE': "'",
            'COMMA': ',', 'PERIOD': '.', 'SLASH': '/', 'BACKSLASH': '\\', 'GRAVE': '`'}
SYMBOL_FONT = 'C:/Windows/Fonts/seguisym.ttf'

def key_names():
    import re
    text = open(os.path.join(ROOT, 'runtime', 'src', 'keybinds.h')).read()
    block = text[text.index('kKeys[] = {'):]
    block = block[:block.index('};')]
    return re.findall(r'\{ "([A-Z0-9]+)",', block)

def draw_key(label, H=160):
    """A keycap with `label`, H pixels high (wider for long labels)."""
    arrow = len(label) == 1 and ord(label) > 0x2000
    font = ImageFont.truetype(SYMBOL_FONT if arrow else FONT, int(H * SS * (0.62 if len(label) == 1 else 0.44)))
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bb = tmp.textbbox((0, 0), label, font=font)
    W = max(H, int((bb[2] - bb[0]) / SS + H * 0.5))
    N, M = W * SS, H * SS
    im = Image.new('RGBA', (N, M), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = M * 0.03
    d.rounded_rectangle([p, p, N - p, M - p], radius=M * 0.2, fill=(15, 15, 15, 255))
    q = M * 0.1
    d.rounded_rectangle([q, q, N - q, M - q * 1.6], radius=M * 0.14, fill=(232, 232, 232, 255))
    d.rounded_rectangle([q, M - q * 1.9, N - q, M - q], radius=M * 0.1, fill=(160, 160, 160, 255))
    d.rounded_rectangle([q, q, N - q, M - q * 1.6], radius=M * 0.14, fill=(232, 232, 232, 255))
    box = (q, q, N - q, M - q * 1.6)
    x = (box[0] + box[2] - (bb[2] - bb[0])) / 2 - bb[0]
    y = (box[1] + box[3] - (bb[3] - bb[1])) / 2 - bb[1]
    d.text((x, y), label, font=font, fill=(25, 25, 25, 255))
    return im.resize((W, H), Image.LANCZOS)

def draw_mouse(button, H=160):
    """A mouse with button 0 left, 1 right, 2 middle, 3 back, 4 forward lit."""
    W = int(H * 0.78)
    N, M = W * SS, H * SS
    im = Image.new('RGBA', (N, M), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lit, body, line = (255, 120, 40, 255), (232, 232, 232, 255), (15, 15, 15, 255)
    x0, y0, x1, y1 = N * 0.06, M * 0.03, N * 0.94, M * 0.97
    d.rounded_rectangle([x0, y0, x1, y1], radius=(x1 - x0) * 0.48, fill=line)
    t = N * 0.06
    d.rounded_rectangle([x0 + t, y0 + t, x1 - t, y1 - t], radius=(x1 - x0) * 0.42, fill=body)
    split = M * 0.45
    if button in (0, 1):
        mask = Image.new('L', (N, M), 0)
        md = ImageDraw.Draw(mask)
        md.rounded_rectangle([x0 + t, y0 + t, x1 - t, y1 - t], radius=(x1 - x0) * 0.42, fill=255)
        half = Image.new('L', (N, M), 0)
        hx0, hx1 = (x0, N / 2) if button == 0 else (N / 2, x1)
        ImageDraw.Draw(half).rectangle([hx0, y0, hx1, split], fill=255)
        from PIL import ImageChops
        im.paste(Image.new('RGBA', (N, M), lit), (0, 0), ImageChops.multiply(mask, half))
    d.line([(x0 + t, split), (x1 - t, split)], fill=line, width=int(t * 0.8))
    d.line([(N / 2, y0 + t), (N / 2, split)], fill=line, width=int(t * 0.8))
    ww = N * 0.1
    d.rounded_rectangle([N / 2 - ww, M * 0.13, N / 2 + ww, M * 0.33], radius=ww, fill=lit if button == 2 else line)
    if button in (3, 4):
        f = ImageFont.truetype(FONT, int(M * 0.3))
        text_centered(d, (x0, split, x1, y1), 'M4' if button == 3 else 'M5', M * 0.24, lit)
    return im.resize((W, H), Image.LANCZOS)

def build_keyboard(fallback_draw):
    out = os.path.join(ROOT, 'assets', 'hd_textures', 'keyboard')
    os.makedirs(out, exist_ok=True)
    pics = {}
    for name in key_names():
        pics['key_' + name] = draw_key(KEY_TEXT.get(name, name))
    for b in range(5):
        pics[f'mouse_{b}'] = draw_mouse(b)
    disc, _ = dpad_disc(DPAD_DISC * SS)
    pics['dpad_disc'] = disc.resize((DPAD_DISC, DPAD_DISC), Image.LANCZOS)
    for pad, arrow in (('DPAD_UP', '\u2191'), ('DPAD_DOWN', '\u2193'), ('DPAD_LEFT', '\u2190'), ('DPAD_RIGHT', '\u2192')):
        pics['pad_' + pad] = draw_key(arrow)
    for name, pad in PAD_OF.items():   # unbound: the Xbox button
        pics['pad_' + pad] = fallback_draw(name, 160, 160) if name not in ('RT', 'LT', 'RB', 'LB') else fallback_draw(name, 200, 140)
    for k, im in pics.items():
        im.save(os.path.join(out, k + '.png'))
    lines = ['# <icon|overlay> HASH width height [margin], then: rect PAD x y w h (pixels of the HD texture)']
    for name, h in ICONS_32.items():
        lines.append(f'icon {h} 256 256')
        lines.append(f'rect {PAD_OF[name]} 0 8 256 248')
    lines.append(f'overlay {FONT_PAGE} 1024 1024 4')
    for name, (x0, y0, x1, y1) in FONT_CELLS.items():
        lines.append(f'rect {PAD_OF[name]} {x0 * 4} {y0 * 4} {(x1 - x0 + 1) * 4} {(y1 - y0 + 1) * 4}')
    k, g = 78, 8   # D-pad keys: size, gap from the disc's edge
    lines.append(f'overlay {DPAD} 256 256 0')
    lines.append(f'rect @dpad_disc 0 0 {DPAD_DISC} {DPAD_DISC}')
    m = (DPAD_DISC - k) // 2
    lines += [f'rect DPAD_UP {m} {g + 6} {k} {k}', f'rect DPAD_DOWN {m} {DPAD_DISC - g - 6 - k} {k} {k}',
              f'rect DPAD_LEFT {g + 6} {m} {k} {k}', f'rect DPAD_RIGHT {DPAD_DISC - g - 6 - k} {m} {k} {k}']
    open(os.path.join(out, 'layout.txt'), 'w', newline='\n').write('\n'.join(lines) + '\n')
    return pics

def preview(icons, path):
    names = [k for k in icons if not k.startswith('font_')] + [k for k in icons if k.startswith('font_')]
    W = Image.new('RGBA', (len(names) * 110 + 10, 150), (70, 70, 70, 255))
    d = ImageDraw.Draw(W)
    for i, k in enumerate(names):
        im = icons[k].copy(); im.thumbnail((96, 96), Image.LANCZOS)
        W.alpha_composite(im, (10 + i * 110, 10))
        d.text((10 + i * 110, 120), k, fill=(255, 255, 0, 255))
    W.convert('RGB').save(path)

if __name__ == '__main__':
    icons = build('xbox', draw_xbox)
    ps = build('playstation', draw_ps)
    kb = build_keyboard(draw_xbox)
    if len(sys.argv) > 1:
        sel = {k: kb[k] for k in ['key_SPACE', 'key_ESC', 'key_X', 'key_Y', 'key_ENTER', 'key_BACKSPACE', 'key_LSHIFT',
                                  'key_V', 'mouse_0', 'mouse_1', 'mouse_2', 'mouse_3', 'mouse_4', 'key_Q', 'key_E', 'key_UP']}
        preview(sel, sys.argv[1] + '_keyboard.png')
        preview(icons, sys.argv[1] + '_xbox.png')
        preview(ps, sys.argv[1] + '_playstation.png')
