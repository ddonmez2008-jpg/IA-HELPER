"""Plain student style ("full-screen, simple, clean").

The look of a good student IA video, made cleaner:
- every shot fills the whole frame (footage, a real document, a survey chart, or a plain card);
- one small section label top-left, white with a thin dark outline;
- one line of plain white subtitles at the bottom, thin dark outline, no box, no word highlight;
- real source pages full screen, scrolled slowly, with a highlighter sweep on the key line
  and a large "Source A" tag bottom-right;
- plain black title cards for the inquiry question, plain white diagrams for the system;
- hard cuts (a short crossfade only between sections), no grain, no vignette, no progress bar.

Shot makers return fn(c, t, S, img) like engine_core.foot(), so they drop into S.add().
"""
import math
import skia
from lib import W, H, paint, clamp, font
from design2 import text_w
from motion import smooth, lerp

# ---------------------------------------------------------------- tokens
WHITE = 0xFFFFFFFF
BLACK = 0xFF000000
INK = 0xFF15171A          # text on white cards
PAPER = 0xFFFFFFFF        # white cards / documents
DIM = 0xFF6B7078          # secondary text on white
LINE = 0xFF1C1F24         # diagram strokes
HL = 0xFF8EC5FF           # highlighter (light blue, multiplied)
HL_ALT = 0xFFFFE066       # optional yellow highlighter
FILL = 0xFFFFF4BF         # active diagram node

LABEL_SIZE = 34
SUB_SIZE = 42
SUB_BASE = 1018           # subtitle baseline
SUB_MAXCH = 42
VIEW_H = 900              # documents scroll inside 0..900; the band below holds subtitles
SAFE_BOTTOM = 900         # keep graphics above this

# scene id -> section label shown top-left (edit per video; plain words, no numbering tricks)
SCENE_LABEL = {}


def _outlined(c, s, x, y, size, weight='SemiBold', fill=WHITE, stroke=BLACK, sw=None, a=1.0, align='left'):
    f = font(size, weight, False)
    if align == 'center':
        x -= f.measureText(s) / 2
    elif align == 'right':
        x -= f.measureText(s)
    sw = sw if sw is not None else max(2.0, size * 0.09)
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=sw,
                   StrokeJoin=skia.Paint.kRound_Join, Color=stroke)
    p.setAlphaf(a * 0.9)
    c.drawString(s, x, y, f, p)
    q = skia.Paint(AntiAlias=True, Color=fill)
    q.setAlphaf(a)
    c.drawString(s, x, y, f, q)
    return f.measureText(s)


def _plain(c, s, x, y, size, weight='Medium', color=INK, a=1.0, align='left'):
    f = font(size, weight, False)
    if align == 'center':
        x -= f.measureText(s) / 2
    elif align == 'right':
        x -= f.measureText(s)
    q = skia.Paint(AntiAlias=True, Color=color)
    q.setAlphaf(a)
    c.drawString(s, x, y, f, q)


def _wrap(s, size, maxw, weight='Medium'):
    f = font(size, weight, False)
    out, cur = [], ''
    for w in s.split():
        nxt = (cur + ' ' + w).strip()
        if f.measureText(nxt) > maxw and cur:
            out.append(cur)
            cur = w
        else:
            cur = nxt
    if cur:
        out.append(cur)
    return out


# ---------------------------------------------------------------- overlays drawn by render()
def _light(fn):
    return bool(getattr(fn, 'light', False))


def light(fn):
    """Mark a shot maker's fn as a light (white) shot: label and subtitles switch to ink."""
    fn.light = True
    return fn


def section_label(c, sid, t, on_light=False):
    s = SCENE_LABEL.get(sid)
    if s:
        if on_light:
            _plain(c, s, 30, 56, LABEL_SIZE, 'SemiBold', INK)
        else:
            _outlined(c, s, 30, 56, LABEL_SIZE, 'SemiBold')


def draw_subs(c, chunks, t, surf=None, luma=None, on_light=False):
    """One plain line, instant on/off, no box, no karaoke.
    Footage/black: white with a thin dark outline. White shots: ink, no outline."""
    for ch in chunks:
        if ch['t0'] <= t < ch['t1']:
            s = ' '.join(ch['words'])
            if on_light:
                _plain(c, s, W / 2, SUB_BASE, SUB_SIZE, 'SemiBold', INK, 1.0, 'center')
            else:
                _outlined(c, s, W / 2, SUB_BASE, SUB_SIZE, 'SemiBold', sw=4.5, align='center')
            return


# ---------------------------------------------------------------- images
_img = {}


def image(path):
    if path not in _img:
        _img[path] = skia.Image.open(path)
    return _img[path]


def _draw(c, img, x, y, w, h):
    c.drawImageRect(img, skia.Rect.MakeXYWH(x, y, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))


# ---------------------------------------------------------------- shot makers
def footage():
    """Full-bleed footage, nothing on top (label + subtitles come from render())."""
    def fn(c, t, S, img):
        pass
    return fn


def title_card(text, t_in=0.3, size=76, bg=BLACK, color=WHITE, sub=None):
    """Plain card: centred text on black (or white). Used for the inquiry question and section openers."""
    def fn(c, t, S, img):
        c.clear(bg)
        a = smooth(clamp((t - t_in) / 0.45))
        ls = _wrap(text, size, 1500, 'Medium')
        lh = size * 1.18
        y0 = H / 2 - (len(ls) - 1) * lh / 2 + size * 0.35 - (40 if sub else 0)
        for i, ln in enumerate(ls):
            _plain(c, ln, W / 2, y0 + i * lh, size, 'Medium', color, a, 'center')
        if sub:
            _plain(c, sub, W / 2, y0 + len(ls) * lh + 30, 36, 'Regular', DIM if bg != BLACK else 0xFFB9BDC4, a, 'center')
    return light(fn) if bg == PAPER else fn


def doc_page(path, stops=(0.0, 0.35), t_scroll=None, hl=(), tag=None, caption=None, width=1500, bg=0xFFF2F2F2):
    """A real source page, full screen and centred, scrolled slowly; highlighter sweeps; big source tag.

    path    : tall PNG of the page(s) (e.g. pdftoppm pages stacked).
    stops   : (start, end) scroll position as a fraction of the scrollable height.
    t_scroll: (t0, t1) scene time for the scroll; default = the whole shot.
    hl      : [(t0, x, y, w, h)] boxes in page pixels; each sweeps left to right from t0 over 0.6 s.
    tag     : e.g. "Source A", drawn bottom-right like a sticker of text.
    caption : small honest line bottom-left, e.g. "Pew Research Center (2025), p. 1".
    """
    def fn(c, t, S, img_):
        c.clear(bg)
        im = image(path)
        sc = width / im.width()
        ph = im.height() * sc
        x0 = (W - width) / 2
        span = max(0.0, ph - VIEW_H)
        a0, a1 = t_scroll if t_scroll else (S._shot.t0 + 0.6, S._shot.t1 - 0.3)
        u = 0.5 - 0.5 * math.cos(math.pi * clamp((t - a0) / max(0.1, a1 - a0)))
        pos = lerp(stops[0], stops[1], u) * span
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(0, 0, W, VIEW_H))
        c.translate(0, -pos)
        c.drawRect(skia.Rect.MakeXYWH(x0, 0, width, ph), paint(PAPER))
        _draw(c, im, x0, 0, width, ph)
        for (h0, hx, hy, hw, hh, *col) in hl:
            p = smooth(clamp((t - h0) / 0.6))
            if p > 0.01:
                hp = skia.Paint(AntiAlias=True, Color=(col[0] if col else HL), BlendMode=skia.BlendMode.kMultiply)
                c.drawRect(skia.Rect.MakeXYWH(x0 + hx * sc, hy * sc, hw * sc * p, hh * sc), hp)
        c.restore()
        c.drawRect(skia.Rect.MakeXYWH(0, VIEW_H, W, H - VIEW_H), paint(PAPER))
        c.drawRect(skia.Rect.MakeXYWH(0, VIEW_H, W, 2), paint(0xFFDADCE0))
        if tag:
            _tag(c, tag)
        if caption:
            _plain(c, caption, 30, VIEW_H + 44, 26, 'Regular', DIM)
    return light(fn)


def _tag(c, tag):
    """Big plain source tag, top-right, on a white chip so it reads over any page."""
    f = font(60, 'Medium', False)
    w = f.measureText(tag)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(W - 60 - w - 28, 96, w + 56, 92), 12, 12), paint(PAPER, 0.96))
    _plain(c, tag, W - 60, 164, 60, 'Medium', INK, 1.0, 'right')


def chart(path, tag=None, caption=None, bg=PAPER, push=0.03):
    """A survey chart or screenshot, centred on white, slow push, optional source tag."""
    def fn(c, t, S, img_):
        c.clear(bg)
        im = image(path)
        maxw, maxh = 1640, 820
        sc = min(maxw / im.width(), maxh / im.height())
        u = smooth(clamp((t - S._shot.t0) / max(0.5, S._shot.t1 - S._shot.t0)))
        sc *= 1.0 + push * u
        w, h = im.width() * sc, im.height() * sc
        _draw(c, im, (W - w) / 2, 90 + (maxh - h) / 2, w, h)
        if tag:
            _tag(c, tag)
        if caption:
            _plain(c, caption, 30, VIEW_H + 44, 26, 'Regular', DIM)
    return light(fn) if bg == PAPER else fn


def diagram(nodes, edges, active=(), caption=None, title=None):
    """Plain white system diagram: dark outlined boxes, arrows that draw on, active node tinted.

    nodes : {key: (label, cx, cy, t_in)}  centre in px, label may contain '\\n'
    edges : [(a, b, t_in)]
    active: [(key, t0, t1)] node tinted while it is being explained
    """
    def box(key):
        lab, cx, cy, _ = nodes[key]
        ls = lab.split('\n')
        w = max(text_w(l, 40, 'Medium', False, 0) for l in ls) + 80
        h = 48 * len(ls) + 56
        return cx - w / 2, cy - h / 2, w, h, ls

    def fn(c, t, S, img_):
        c.clear(PAPER)
        if title:
            _plain(c, title, W / 2, 150, 54, 'SemiBold', INK, 1.0, 'center')
        for a, b, t0 in edges:
            p = smooth(clamp((t - t0) / 0.5))
            if p <= 0.01:
                continue
            ax, ay, aw, ah, _ = box(a)
            bx, by, bw, bh, _ = box(b)
            x0, y0 = ax + aw / 2, ay + ah / 2
            x1, y1 = bx + bw / 2, by + bh / 2
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy) or 1
            ux, uy = dx / L, dy / L
            # start/end on box edges (approx.)
            sx, sy = x0 + ux * (aw / 2 if abs(ux) > abs(uy) else ah / 2 / max(abs(uy), 1e-3) * abs(uy)), y0 + uy * (ah / 2 + 6)
            ex, ey = x1 - ux * (bw / 2 + 14 if abs(ux) > abs(uy) else 0), y1 - uy * (bh / 2 + 14 if abs(uy) >= abs(ux) else 0)
            mx, my = lerp(sx, ex, p), lerp(sy, ey, p)
            pp = skia.Paint(AntiAlias=True, Color=LINE, Style=skia.Paint.kStroke_Style, StrokeWidth=4, StrokeCap=skia.Paint.kRound_Cap)
            c.drawLine(sx, sy, mx, my, pp)
            if p > 0.95:
                hx, hy = -ux, -uy
                for s in (0.45, -0.45):
                    cs, sn = math.cos(s), math.sin(s)
                    c.drawLine(ex, ey, ex + 22 * (hx * cs - hy * sn), ey + 22 * (hx * sn + hy * cs), pp)
        for key, (lab, cx, cy, t0) in nodes.items():
            a = smooth(clamp((t - t0) / 0.35))
            if a <= 0.01:
                continue
            x, y, w, h, ls = box(key)
            on = any(k == key and a0 <= t < a1 for k, a0, a1 in active)
            r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 14, 14)
            fp = skia.Paint(AntiAlias=True, Color=FILL if on else PAPER)
            fp.setAlphaf(a)
            c.drawRRect(r, fp)
            sp = skia.Paint(AntiAlias=True, Color=LINE, Style=skia.Paint.kStroke_Style, StrokeWidth=4 if on else 3)
            sp.setAlphaf(a)
            c.drawRRect(r, sp)
            for i, l in enumerate(ls):
                _plain(c, l, cx, y + 56 + i * 48 + 8, 40, 'Medium', INK, a, 'center')
        if caption:
            _plain(c, caption, 30, VIEW_H + 44, 26, 'Regular', DIM)
    return light(fn)


def end_card(heading, lines, size=30):
    """Black references / credits card, plain white list."""
    def fn(c, t, S, img_):
        c.clear(BLACK)
        _plain(c, heading, 120, 150, 56, 'SemiBold', WHITE)
        y = 240
        for ln in lines:
            for i, part in enumerate(_wrap(ln, size, 1660, 'Regular')):
                _plain(c, part, 120 + (40 if i else 0), y, size, 'Regular', 0xFFD6D8DC)
                y += size * 1.35
            y += 10
    return fn
