#!/usr/bin/env python3
"""Minimal ayat video engine (1080x1920, 30 fps).

Style: flat dark (#111) / cream backgrounds, Playfair Display text revealed word
by word with one key word in red, small header (surah · ayat) top-left, and a
white/black stick figure with simple props on a ground line.

Usage:
  python3 minimal.py story.json            -> out/<file>/<file>.mp4
  python3 minimal.py story.json --stills   -> out/<file>/stills.jpg (one frame per scene)
  python3 minimal.py story.json --audio voice.m4a   (mux a voice-over; video keeps its own timing)
See README.md for the story format.
"""
import sys, os, json, math, subprocess, re
import cairo

W, H, FPS = 1080, 1920, 30
CX, GY = 540, 1440
DARK = (17/255, 17/255, 17/255)
CREAM = (242/255, 234/255, 223/255)
RED = (0.84, 0.23, 0.22)
LIGHT_INK = (0.94, 0.93, 0.91)
DARK_INK = (0.07, 0.07, 0.07)
BOX = {"dark": (40/255, 40/255, 40/255), "cream": (229/255, 219/255, 205/255)}
SERIF, SANS = "Playfair Display", "Inter"
XFADE = 0.45
WORD_GAP = 0.30          # seconds between words
HOLD = 1.7               # seconds after the last word


# ------------------------------------------------------------------ helpers
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x):
    x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t
def mix(c1, c2, t): return tuple(lerp(a, b, t) for a, b in zip(c1, c2))

def pal(bg):
    if bg == "cream":
        return dict(bg=CREAM, ink=DARK_INK, txt=(0.10, 0.10, 0.10), dim=(0.55, 0.53, 0.50), box=BOX["cream"])
    return dict(bg=DARK, ink=LIGHT_INK, txt=(0.95, 0.94, 0.92), dim=(0.45, 0.45, 0.45), box=BOX["dark"])

def stroke(ctx, col, w, a=1.0):
    ctx.set_source_rgba(*col, a); ctx.set_line_width(w)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()

def fill(ctx, col, a=1.0):
    ctx.set_source_rgba(*col, a); ctx.fill()

def parse_words(text):
    """'Kau rasa *banyak?*' -> [(word, is_red)]"""
    res, inside = [], False
    for tok in text.split():
        red = inside
        for ch in tok:
            if ch == "*":
                inside = not inside; red = True
        res.append((tok.replace("*", ""), red))
    return res


# ------------------------------------------------------------------ text
def layout(ctx, words, face, slant, size, maxw):
    ctx.select_font_face(face, slant, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    space = ctx.text_extents(" ").x_advance or size * 0.28
    lines, cur, curw = [], [], 0
    for i, (w, red) in enumerate(words):
        ww = ctx.text_extents(w).x_advance
        need = ww if not cur else curw + space + ww
        if cur and need > maxw:
            lines.append((cur, curw)); cur, curw = [], 0; need = ww
        cur.append((i, w, red, ww)); curw = need
    if cur: lines.append((cur, curw))
    return lines, space

def draw_text(ctx, text, t, p, y, size=78, face=SERIF, italic=False, maxw=900, align="center",
              x0=None, gap=WORD_GAP, start=0.3, alpha=1.0, color=None, lh=1.3):
    """Word-by-word reveal. Returns time when the last word is fully shown."""
    words = parse_words(text)
    slant = cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL
    lines, space = layout(ctx, words, face, slant, size, maxw)
    base = color or p["txt"]
    for li, (ln, lw) in enumerate(lines):
        x = (CX - lw / 2) if align == "center" else x0
        yy = y + li * size * lh
        for (i, w, red, ww) in ln:
            k = ease((t - start - i * gap) / 0.28)
            if k > 0:
                col = RED if red else base
                ctx.move_to(x, yy + (1 - k) * 10)
                ctx.set_source_rgba(*col, k * alpha); ctx.show_text(w)
            x += ww + space
    return start + (len(words) - 1) * gap + 0.28, len(lines) * size * lh

def text_height(ctx, text, size, italic=False, maxw=900, lh=1.3, face=SERIF):
    slant = cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL
    lines, _ = layout(ctx, parse_words(text), face, slant, size, maxw)
    return len(lines) * size * lh

def header(ctx, label, p, a=1.0):
    ctx.select_font_face(SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(25)
    x = 75
    for ch in label:
        ctx.move_to(x, 150); ctx.set_source_rgba(*p["txt"], 0.85 * a); ctx.show_text(ch)
        x += ctx.text_extents(ch).x_advance + 3.2
    ctx.rectangle(75, 172, 34, 4); fill(ctx, RED, a)


# ------------------------------------------------------------------ figure
POSES = {
    #        head        neck       hip       kneeL     kneeR     footL     footR     elbL       elbR       handL      handR
    "stand":  [(0,-252), (0,-218), (0,-120), (-7,-60), (7,-60), (-12,0), (12,0), (-15,-168), (15,-168), (-19,-115), (19,-115)],
    "tunduk": [(16,-240), (6,-214), (0,-120), (-7,-60), (7,-60), (-12,0), (12,0), (-2,-166), (12,-166), (4,-114), (20,-116)],
    "doa":    [(4,-252), (2,-218), (0,-120), (-7,-60), (7,-60), (-12,0), (12,0), (26,-166), (30,-164), (46,-196), (52,-192)],
    "sit":    [(-8,-146), (-6,-112), (0,-14), (42,-62), (48,-58), (78,0), (86,0), (14,-66), (20,-64), (40,-66), (46,-62)],
    "sujud":  [(80,-28), (52,-50), (-20,-82), (0,0), (8,0), (-70,0), (-62,0), (40,-10), (48,-10), (70,0), (78,0)],
    "duduk":  [(0,-178), (0,-144), (0,-50), (-46,-6), (46,-6), (-26,0), (26,0), (-30,-100), (30,-100), (-26,-58), (26,-58)],
    "fall":   [(60,-60), (40,-70), (-40,-50), (-70,-20), (-60,-10), (-110,0), (-100,0), (60,-40), (30,-30), (90,-10), (50,0)],
}

def pose_lerp(a, b, k):
    return [(lerp(p[0], q[0], k), lerp(p[1], q[1], k)) for p, q in zip(POSES[a], POSES[b])]

def walk_pose(phase):
    j = [list(v) for v in POSES["stand"]]
    s = math.sin(phase)
    j[3] = [-7 + 14 * s, -60]; j[4] = [7 - 14 * s, -60]
    j[5] = [-14 + 34 * s, 0 - max(0, s) * 8]; j[6] = [14 - 34 * s, 0 - max(0, -s) * 8]
    j[9] = [-19 - 22 * s, -115]; j[10] = [19 + 22 * s, -115]
    j[7] = [-15 - 10 * s, -168]; j[8] = [15 + 10 * s, -168]
    j[0] = [4, -252]
    return j

def figure(ctx, x, joints, col, a=1.0, scale=1.0, flip=False):
    if a <= 0: return
    f = -1 if flip else 1
    P = [(x + f * jx * scale, GY + jy * scale) for jx, jy in joints]
    head, neck, hip, kL, kR, fL, fR, eL, eR, hL, hR = P
    ctx.move_to(*neck); ctx.line_to(*hip)
    for k, ft in ((kL, fL), (kR, fR)): ctx.move_to(*hip); ctx.line_to(*k); ctx.line_to(*ft)
    sh = (lerp(neck[0], hip[0], 0.12), lerp(neck[1], hip[1], 0.12))
    for e, h in ((eL, hL), (eR, hR)): ctx.move_to(*sh); ctx.line_to(*e); ctx.line_to(*h)
    stroke(ctx, col, 7 * scale, a)
    r = 26 * scale
    ctx.arc(head[0], head[1], r, 0, 2 * math.pi)
    ctx.set_source_rgba(*ctx_bg[0], a); ctx.fill_preserve(); stroke(ctx, col, 7 * scale, a)

ctx_bg = [DARK]

def ground(ctx, col, a=1.0, x0=290, x1=790):
    ctx.move_to(x0, GY + 2); ctx.line_to(x1, GY + 2); stroke(ctx, col, 3, 0.55 * a)
    ctx.set_dash([10, 10]); ctx.move_to(x0, GY + 14); ctx.line_to(x1, GY + 14); stroke(ctx, col, 2, 0.3 * a); ctx.set_dash([])


# ------------------------------------------------------------------ props
def p_stones(ctx, o, t, d, p, a):
    n = o.get("n", 6); x = CX + o.get("x", 110); mode = o.get("mode", "full")
    spots = [(-60, 0, 32), (4, 0, 30), (64, 0, 28), (-28, 1, 28), (34, 1, 26), (3, 2, 25), (-110, 0, 22), (110, 0, 20)][:n]
    for i, (dx, row, r) in enumerate(spots):
        if mode == "grow": k = ease((t - 0.4 - i * (d * 0.6 / n)) / 0.35)
        elif mode == "vanish": k = 1 - ease((t - o.get("at", 0.8) - (n - 1 - i) * 0.45) / 0.4)
        else: k = 1.0
        if k <= 0: continue
        cx_, cy_ = x + dx, GY - r - row * 50 - (row > 0) * 6
        ctx.save(); ctx.translate(cx_, cy_ + r * (1 - k)); ctx.scale(k, k)
        ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.set_source_rgba(*p["bg"], a); ctx.fill_preserve()
        stroke(ctx, p["ink"], 6, a); ctx.restore()

def p_mat(ctx, o, t, d, p, a):
    x = CX + o.get("x", 120); glow = o.get("glow", 0)
    if glow:
        g = ease(t / 1.5) * (0.85 + 0.15 * math.sin(t * 2.5))
        rg = cairo.RadialGradient(x, GY - 10, 5, x, GY - 10, 260)
        rg.add_color_stop_rgba(0, *RED, 0.45 * g * a); rg.add_color_stop_rgba(1, *RED, 0)
        ctx.set_source(rg); ctx.arc(x, GY - 10, 260, 0, 2 * math.pi); ctx.fill()
    ctx.move_to(x - 170, GY + 3); ctx.line_to(x + 200, GY + 3); ctx.line_to(x + 170, GY - 18); ctx.line_to(x - 140, GY - 18)
    ctx.close_path(); ctx.set_source_rgba(*RED, 0.9 * a); ctx.fill_preserve(); stroke(ctx, p["ink"], 4, a)
    ctx.move_to(x + 150, GY - 1); ctx.curve_to(x + 154, GY - 16, x + 170, GY - 16, x + 174, GY - 1); stroke(ctx, p["ink"], 3, a)

def p_door(ctx, o, t, d, p, a):
    x = CX + o.get("x", 120); w, h = 120, 200; mode = o.get("mode", "closed")
    if mode == "open": k = ease((t - o.get("at", 0.8)) / 1.2)
    elif mode == "lit": k = 1.0
    elif mode == "close": k = 1 - ease((t - o.get("at", 0.8)) / 1.2)
    else: k = 0.0
    if k > 0:
        lg = cairo.LinearGradient(x, GY - h, x, GY)
        lg.add_color_stop_rgba(0, 0.95, 0.80, 0.62, a * k); lg.add_color_stop_rgba(1, *RED, a * k)
        ctx.rectangle(x - w / 2, GY - h, w, h); ctx.set_source(lg); ctx.fill()
        rg = cairo.RadialGradient(x, GY - h / 2, 10, x, GY - h / 2, 300)
        rg.add_color_stop_rgba(0, *RED, 0.25 * k * a); rg.add_color_stop_rgba(1, *RED, 0)
        ctx.set_source(rg); ctx.rectangle(x - 300, GY - h - 150, 600, h + 150); ctx.fill()
    ctx.rectangle(x - w / 2, GY - h, w, h); stroke(ctx, p["ink"], 5, a)
    lw = w * (1 - 0.72 * k)   # door leaf swings open to the right
    ctx.rectangle(x + w / 2 - lw, GY - h, lw, h)
    ctx.set_source_rgba(*p["bg"], a * (1 if k < 1 else 0.0)); ctx.fill_preserve(); stroke(ctx, p["ink"], 5, a)
    ctx.arc(x + w / 2 - lw + 14, GY - h / 2, 5, 0, 2 * math.pi); fill(ctx, p["ink"], a)

def heart_path(ctx, x, y, s):
    ctx.move_to(x, y + 0.9 * s)
    ctx.curve_to(x - 1.3 * s, y - 0.1 * s, x - 0.7 * s, y - 1.0 * s, x, y - 0.35 * s)
    ctx.curve_to(x + 0.7 * s, y - 1.0 * s, x + 1.3 * s, y - 0.1 * s, x, y + 0.9 * s); ctx.close_path()

def p_heart(ctx, o, t, d, p, a):
    x = CX + o.get("x", 90); y = GY - o.get("h", 160); k = ease(t / 0.6)
    beat = 1 + 0.12 * max(0, math.sin(t * 6)) ** 8 if o.get("beat", True) else 1
    s = 24 * k * beat * o.get("size", 1.0)
    if o.get("broken"):
        heart_path(ctx, x, y, s); fill(ctx, RED, a)
        ctx.move_to(x, y - 0.3 * s); ctx.line_to(x - 6, y); ctx.line_to(x + 6, y + 0.3 * s); ctx.line_to(x, y + 0.85 * s)
        stroke(ctx, p["bg"], 4, a)
    else:
        heart_path(ctx, x, y, s); fill(ctx, RED, a)

def p_hourglass(ctx, o, t, d, p, a):
    x = CX + o.get("x", 0); y = GY - 110; w, h = 70, 110
    k = clamp(t / max(d, 0.1)) if o.get("run", True) else o.get("level", 0.5)
    ctx.move_to(x - w / 2, y - h / 2); ctx.line_to(x + w / 2, y - h / 2); ctx.line_to(x, y); ctx.close_path()
    ctx.move_to(x - w / 2, y + h / 2); ctx.line_to(x + w / 2, y + h / 2); ctx.line_to(x, y); ctx.close_path()
    stroke(ctx, p["ink"], 5, a)
    top = 1 - k
    if top > 0.02:
        hh = h / 2 * top; ww = w * top / 2 * 0.9
        ctx.move_to(x - ww, y - hh); ctx.line_to(x + ww, y - hh); ctx.line_to(x, y - 2); ctx.close_path(); fill(ctx, RED, a)
    if k > 0.02:
        hh = h / 2 * k * 0.9
        ctx.move_to(x - w / 2 + 6, y + h / 2 - 3); ctx.line_to(x + w / 2 - 6, y + h / 2 - 3)
        ctx.line_to(x + (w / 2 - 6) * (1 - k * 0.6), y + h / 2 - hh); ctx.line_to(x - (w / 2 - 6) * (1 - k * 0.6), y + h / 2 - hh)
        ctx.close_path(); fill(ctx, RED, a)
        ctx.move_to(x, y); ctx.line_to(x, y + h / 2 - hh); stroke(ctx, RED, 2.5, a)
    for yy in (y - h / 2 - 6, y + h / 2 + 6):
        ctx.move_to(x - w / 2 - 12, yy); ctx.line_to(x + w / 2 + 12, yy); stroke(ctx, p["ink"], 6, a)

def p_phone(ctx, o, t, d, p, a):
    x = CX + o.get("x", 40); y = GY - o.get("h", 150); w, h = 44, 78
    ctx.rectangle(x - w / 2, y - h / 2, w, h); ctx.set_source_rgba(*RED, 0.85 * a); ctx.fill_preserve(); stroke(ctx, p["ink"], 4, a)
    rg = cairo.RadialGradient(x, y, 5, x, y, 160)
    rg.add_color_stop_rgba(0, *RED, 0.25 * a); rg.add_color_stop_rgba(1, *RED, 0)
    ctx.set_source(rg); ctx.arc(x, y, 160, 0, 2 * math.pi); ctx.fill()

def p_book(ctx, o, t, d, p, a):
    x = CX + o.get("x", 110); y = GY - o.get("h", 0); k = ease((t - o.get("at", 0.6)) / 1.0) if o.get("open") else 0
    if k < 0.5:
        ctx.rectangle(x - 45, y - 26, 90, 26); ctx.set_source_rgba(*RED, a); ctx.fill_preserve(); stroke(ctx, p["ink"], 4, a)
        ctx.move_to(x - 40, y - 8); ctx.line_to(x + 40, y - 8); stroke(ctx, p["bg"], 2, a)
        if o.get("dust"):
            for i in range(5):
                ctx.arc(x - 30 + i * 15, y - 34 - (i % 2) * 6, 2.5, 0, 2 * math.pi); fill(ctx, p["dim"], a)
    else:
        s = ease((k - 0.5) * 2)
        for sgn in (-1, 1):
            ctx.move_to(x, y - 10); ctx.curve_to(x + sgn * 30, y - 10 - 20 * s, x + sgn * 60, y - 10 - 10 * s, x + sgn * 80, y - 6)
            ctx.line_to(x + sgn * 80, y); ctx.curve_to(x + sgn * 50, y - 6, x + sgn * 25, y - 4, x, y)
            ctx.close_path(); ctx.set_source_rgba(*p["bg"], a); ctx.fill_preserve(); stroke(ctx, p["ink"], 4, a)
        rg = cairo.RadialGradient(x, y - 20, 5, x, y - 20, 200)
        rg.add_color_stop_rgba(0, *RED, 0.3 * s * a); rg.add_color_stop_rgba(1, *RED, 0)
        ctx.set_source(rg); ctx.arc(x, y - 20, 200, 0, 2 * math.pi); ctx.fill()

def p_moon(ctx, o, t, d, p, a):
    x = CX + o.get("x", 230); y = GY - o.get("h", 420)
    ctx.arc(x, y, 40, 0, 2 * math.pi); fill(ctx, p["ink"], a * ease(t / 0.8))
    ctx.arc(x + 20, y - 12, 36, 0, 2 * math.pi); fill(ctx, p["bg"], a)
    for i, (sx, sy) in enumerate(((-150, -40), (-80, 50), (60, -70))):
        tw = 0.5 + 0.5 * math.sin(t * 3 + i * 2)
        ctx.arc(x + sx, y + sy, 3.5, 0, 2 * math.pi); fill(ctx, p["ink"], a * tw)

def p_sun(ctx, o, t, d, p, a):
    x = CX + o.get("x", 230); y = GY - o.get("h", 420) + 60 * (1 - ease(t / 2.0)) * o.get("rise", 1)
    ctx.arc(x, y, 40, 0, 2 * math.pi); fill(ctx, RED, a)
    for i in range(8):
        ang = i * math.pi / 4 + t * 0.3
        ctx.move_to(x + 58 * math.cos(ang), y + 58 * math.sin(ang)); ctx.line_to(x + 76 * math.cos(ang), y + 76 * math.sin(ang))
    stroke(ctx, RED, 5, a)

def p_clock(ctx, o, t, d, p, a):
    x = CX + o.get("x", 0); y = GY - o.get("h", 330); sp = o.get("speed", 1.0)
    ctx.arc(x, y, 62, 0, 2 * math.pi); stroke(ctx, p["ink"], 5, a)
    for i in range(12):
        ang = i * math.pi / 6
        ctx.move_to(x + 50 * math.cos(ang), y + 50 * math.sin(ang)); ctx.line_to(x + 56 * math.cos(ang), y + 56 * math.sin(ang))
    stroke(ctx, p["ink"], 3, a)
    m = t * 2.2 * sp; hh = m / 12
    ctx.move_to(x, y); ctx.line_to(x + 44 * math.sin(m), y - 44 * math.cos(m)); stroke(ctx, RED, 4, a)
    ctx.move_to(x, y); ctx.line_to(x + 28 * math.sin(hh), y - 28 * math.cos(hh)); stroke(ctx, p["ink"], 5, a)

def p_rain(ctx, o, t, d, p, a):
    x = CX + o.get("x", 0); y = GY - o.get("h", 420)
    for dx, r in ((-50, 34), (0, 46), (50, 36)): ctx.arc(x + dx, y, r, 0, 2 * math.pi)
    ctx.set_source_rgba(*p["bg"], a); ctx.fill_preserve(); stroke(ctx, p["ink"], 5, a)
    for dx, r in ((-50, 34), (0, 46), (50, 36)):   # hide inner overlaps
        ctx.arc(x + dx, y, r - 3, 0, 2 * math.pi); fill(ctx, p["bg"], a)
    for i in range(9):
        ph = (t * 1.6 + i * 0.37) % 1
        xx = x - 70 + i * 17; yy = y + 50 + ph * 220
        ctx.move_to(xx, yy); ctx.line_to(xx - 4, yy + 18); stroke(ctx, p["ink"], 3, a * (1 - ph))

def p_plant(ctx, o, t, d, p, a):
    x = CX + o.get("x", 110); k = ease((t - o.get("at", 0.5)) / max(d * 0.7, 0.5)) if o.get("grow", True) else 1.0
    ctx.move_to(x - 40, GY); ctx.curve_to(x - 20, GY - 18, x + 20, GY - 18, x + 40, GY); stroke(ctx, p["ink"], 5, a)
    if k <= 0: return
    hgt = 150 * k
    ctx.move_to(x, GY - 10); ctx.line_to(x, GY - 10 - hgt); stroke(ctx, p["ink"], 5, a)
    for i, lv in enumerate((0.35, 0.65, 0.95)):
        lk = clamp((k - lv * 0.7) / 0.3)
        if lk <= 0: continue
        sgn = -1 if i % 2 == 0 else 1; ly = GY - 10 - hgt * lv
        ctx.move_to(x, ly); ctx.curve_to(x + sgn * 30 * lk, ly - 30 * lk, x + sgn * 55 * lk, ly - 10 * lk, x + sgn * 60 * lk, ly - 30 * lk)
        ctx.curve_to(x + sgn * 40 * lk, ly + 5 * lk, x + sgn * 15 * lk, ly + 5 * lk, x, ly); ctx.close_path(); fill(ctx, RED, a)
    if o.get("flower") and k > 0.9:
        ctx.arc(x, GY - 10 - hgt - 14, 14 * ease((k - 0.9) * 10), 0, 2 * math.pi); fill(ctx, RED, a)

def p_house(ctx, o, t, d, p, a):
    x = CX + o.get("x", 150); w, h = 180, 140
    ctx.rectangle(x - w / 2, GY - h, w, h); ctx.set_source_rgba(*p["bg"], a); ctx.fill_preserve(); stroke(ctx, p["ink"], 5, a)
    ctx.move_to(x - w / 2 - 20, GY - h); ctx.line_to(x, GY - h - 90); ctx.line_to(x + w / 2 + 20, GY - h); stroke(ctx, p["ink"], 5, a)
    lit = o.get("lit", 1) * ease(t / 1.0)
    ctx.rectangle(x - 55, GY - h + 30, 44, 40); ctx.set_source_rgba(*RED, a * lit); ctx.fill_preserve(); stroke(ctx, p["ink"], 4, a)
    ctx.rectangle(x + 15, GY - 80, 40, 80); stroke(ctx, p["ink"], 4, a)

def p_grave(ctx, o, t, d, p, a):
    x = CX + o.get("x", 130)
    ctx.move_to(x - 110, GY); ctx.curve_to(x - 70, GY - 34, x + 70, GY - 34, x + 110, GY); stroke(ctx, p["ink"], 5, a)
    for dx in (-70, 70):
        ctx.move_to(x + dx - 14, GY - 20); ctx.line_to(x + dx - 14, GY - 80); ctx.curve_to(x + dx - 14, GY - 100, x + dx + 14, GY - 100, x + dx + 14, GY - 80)
        ctx.line_to(x + dx + 14, GY - 20); ctx.close_path(); ctx.set_source_rgba(*p["bg"], a); ctx.fill_preserve(); stroke(ctx, p["ink"], 5, a)

def p_coins(ctx, o, t, d, p, a):
    x = CX + o.get("x", 60); n = o.get("n", 3)
    for i in range(n):
        k = ease((t - 0.5 - i * 0.35) / 0.4) if o.get("drop", True) else 1
        if k <= 0: continue
        y = GY - 12 - i * 14 - (1 - k) * 160
        ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.4); ctx.arc(0, 0, 26, 0, 2 * math.pi); ctx.restore()
        ctx.set_source_rgba(*RED, a); ctx.fill_preserve(); stroke(ctx, p["ink"], 3, a)

def p_bed(ctx, o, t, d, p, a):
    x = CX + o.get("x", 0)
    ctx.rectangle(x - 150, GY - 70, 300, 34); ctx.set_source_rgba(*p["bg"], a); ctx.fill_preserve(); stroke(ctx, p["ink"], 5, a)
    ctx.move_to(x - 150, GY - 110); ctx.line_to(x - 150, GY); ctx.move_to(x + 150, GY - 80); ctx.line_to(x + 150, GY); stroke(ctx, p["ink"], 5, a)
    ctx.rectangle(x - 136, GY - 92, 56, 22); fill(ctx, RED, a)

def p_zzz(ctx, o, t, d, p, a):
    x = CX + o.get("x", -60); y = GY - o.get("h", 150)
    ctx.select_font_face(SERIF, cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD)
    for i in range(3):
        ph = (t * 0.6 + i / 3) % 1
        ctx.set_font_size(26 + i * 8); ctx.move_to(x + i * 26 + ph * 20, y - i * 34 - ph * 40)
        ctx.set_source_rgba(*p["dim"], a * (1 - ph)); ctx.show_text("z")

def p_mic(ctx, o, t, d, p, a):   # speech bubble with dots (talking / mengumpat)
    x = CX + o.get("x", 0); y = GY - o.get("h", 330); k = ease(t / 0.5)
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    ctx.move_to(-70, -40); ctx.line_to(70, -40); ctx.line_to(70, 30); ctx.line_to(-10, 30); ctx.line_to(-30, 55); ctx.line_to(-30, 30)
    ctx.line_to(-70, 30); ctx.close_path(); ctx.set_source_rgba(*p["bg"], a); ctx.fill_preserve(); stroke(ctx, p["ink"], 5, a)
    for i in range(3):
        on = 0.3 + 0.7 * (math.sin(t * 5 - i) > 0)
        ctx.arc(-30 + i * 30, -5, 8, 0, 2 * math.pi); fill(ctx, RED if o.get("red") else p["ink"], a * on)
    ctx.restore()

def p_tear(ctx, o, t, d, p, a):
    x = CX + o.get("x", 0) + 24; ph = (t * 0.7) % 1; y = GY - o.get("h", 245) + ph * 60
    ctx.move_to(x, y - 12); ctx.curve_to(x + 8, y, x + 8, y + 8, x, y + 8); ctx.curve_to(x - 8, y + 8, x - 8, y, x, y - 12); fill(ctx, RED, a * (1 - ph))

def p_light(ctx, o, t, d, p, a):   # soft red glow at a point
    x = CX + o.get("x", 0); y = GY - o.get("h", 120); r = o.get("r", 240)
    g = ease(t / 1.2) * (0.85 + 0.15 * math.sin(t * 2.2))
    rg = cairo.RadialGradient(x, y, 5, x, y, r)
    rg.add_color_stop_rgba(0, *RED, 0.4 * g * a); rg.add_color_stop_rgba(1, *RED, 0)
    ctx.set_source(rg); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()

def p_stairs(ctx, o, t, d, p, a):
    x = CX + o.get("x", 60); n = o.get("n", 5)
    ctx.move_to(x, GY)
    for i in range(n): ctx.line_to(x + i * 50, GY - (i + 1) * 40); ctx.line_to(x + (i + 1) * 50, GY - (i + 1) * 40)
    stroke(ctx, p["ink"], 5, a)
    ctx.arc(x + n * 50 - 10, GY - n * 40 - 30, 10, 0, 2 * math.pi); fill(ctx, RED, a * (0.6 + 0.4 * math.sin(t * 3)))

def p_tree(ctx, o, t, d, p, a):
    x = CX + o.get("x", 200)
    ctx.move_to(x, GY); ctx.line_to(x, GY - 170); stroke(ctx, p["ink"], 7, a)
    ctx.arc(x, GY - 220, 70, 0, 2 * math.pi); ctx.set_source_rgba(*p["bg"], a); ctx.fill_preserve(); stroke(ctx, p["ink"], 5, a)
    if o.get("fruit"):
        for dx, dy in ((-25, -230), (20, -200), (10, -250)):
            ctx.arc(x + dx, GY + dy, 9, 0, 2 * math.pi); fill(ctx, RED, a)

def p_bowl(ctx, o, t, d, p, a):   # pinggan / makanan
    x = CX + o.get("x", 100); y = GY - o.get("h", 0)
    ctx.move_to(x - 60, y - 30); ctx.curve_to(x - 50, y, x + 50, y, x + 60, y - 30); ctx.close_path()
    ctx.set_source_rgba(*p["bg"], a); ctx.fill_preserve(); stroke(ctx, p["ink"], 5, a)
    full = o.get("full", 1.0)
    if full > 0:
        ctx.save(); ctx.rectangle(x - 60, y - 30 - 40 * full, 120, 40 * full); ctx.clip()
        ctx.arc(x, y - 30, 48, math.pi, 2 * math.pi); fill(ctx, RED, a); ctx.restore()

PROPS = dict(stones=p_stones, mat=p_mat, door=p_door, heart=p_heart, hourglass=p_hourglass, phone=p_phone,
             book=p_book, moon=p_moon, sun=p_sun, clock=p_clock, rain=p_rain, plant=p_plant, house=p_house,
             grave=p_grave, coins=p_coins, bed=p_bed, zzz=p_zzz, bubble=p_mic, tear=p_tear, light=p_light,
             stairs=p_stairs, tree=p_tree, bowl=p_bowl)


# ------------------------------------------------------------------ scene
def figure_joints(f, t):
    if "walk" in f:
        return walk_pose(t * 7.0)
    pose = f.get("pose", "stand")
    if "to" in f:
        k = ease((t - f.get("at", 1.0)) / f.get("dur", 0.8))
        return pose_lerp(pose, f["to"], k)
    return [tuple(v) for v in POSES[pose]]

def figure_x(f, t, d):
    x = CX + f.get("x", -110)
    if "walk" in f:
        w = f["walk"]; k = clamp((t - w.get("at", 0.3)) / w.get("dur", max(d - 0.8, 1.0)))
        x = CX + lerp(w.get("from", -260), w.get("to", 40), k)
    return x

def draw_scene(ctx, sc, t, label):
    d = sc["_dur"]; p = pal(sc.get("bg", "dark")); ctx_bg[0] = p["bg"]
    ctx.set_source_rgb(*p["bg"]); ctx.paint()
    # fade out content at scene end (transition handles background)
    if "end" in sc:
        y = 860
        hgt = text_height(ctx, sc["end"], 52, italic=True, maxw=820)
        draw_text(ctx, sc["end"], t, p, y, size=52, italic=True, maxw=820, start=0.3)
        k = ease((t - 0.3 - len(sc["end"].split()) * WORD_GAP) / 0.5)
        ctx.rectangle(CX - 20, y + hgt + 10, 40, 4); fill(ctx, RED, k)
        ctx.select_font_face(SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(22)
        tw = sum(ctx.text_extents(c).x_advance + 3 for c in label)
        x = CX - tw / 2
        for ch in label:
            ctx.move_to(x, y + hgt + 70); ctx.set_source_rgba(*p["txt"], 0.85 * k); ctx.show_text(ch); x += ctx.text_extents(ch).x_advance + 3
        return
    header(ctx, label, p)
    size = 44 if sc.get("small") else sc.get("size", 78)
    y = 350 if not sc.get("small") else 330
    t_end, hgt = draw_text(ctx, sc.get("text", ""), t, p, y, size=size, maxw=900 if not sc.get("small") else 820)
    if sc.get("quote"):
        q = sc["quote"]; qs = 44; top = y + hgt + 10
        qh = text_height(ctx, q, qs, italic=True, maxw=780, lh=1.35)
        k = ease((t - t_end + 0.1) / 0.4)
        ctx.rectangle(75, top, 930, qh + 70); ctx.set_source_rgba(*p["box"], k); ctx.fill()
        ctx.rectangle(75, top, 7, qh + 70); fill(ctx, RED, k)
        draw_text(ctx, q, t, p, top + 70, size=qs, italic=True, maxw=780, align="left", x0=130,
                  start=t_end + 0.3, gap=WORD_GAP * 0.9, lh=1.35)
    # stage
    ground(ctx, p["ink"])
    for o in sc.get("props", []):
        PROPS[o["type"]](ctx, o, t, d, p, o.get("alpha", 1.0))
    figs = sc.get("figures", [sc["figure"]] if "figure" in sc else [])
    for f in figs:
        col = RED if f.get("red") else p["ink"]
        figure(ctx, figure_x(f, t, d), figure_joints(f, t), col, f.get("alpha", 1.0), f.get("scale", 1.0), f.get("flip", False))
    for o in sc.get("front", []):
        PROPS[o["type"]](ctx, o, t, d, p, o.get("alpha", 1.0))

def scene_duration(sc):
    n = len(sc.get("text", sc.get("end", "")).split()) + len(sc.get("quote", "").split())
    need = 0.3 + n * WORD_GAP + (0.6 if sc.get("quote") else 0) + HOLD + (1.0 if "end" in sc else 0)
    return max(sc.get("dur", 0), need)


# ------------------------------------------------------------------ render
def build(story):
    t0 = 0.0
    for sc in story["scenes"]:
        sc["_dur"] = scene_duration(sc); sc["_t0"] = t0; t0 += sc["_dur"]
    return t0

def frame(ctx, story, T, scratch):
    scs = story["scenes"]; label = story.get("header", "")
    for i, sc in enumerate(scs):
        if sc["_t0"] <= T < sc["_t0"] + sc["_dur"] or i == len(scs) - 1:
            break
    t = T - sc["_t0"]
    draw_scene(ctx, sc, t, label)
    # crossfade into next scene during the last XFADE seconds
    if i + 1 < len(scs) and t > sc["_dur"] - XFADE:
        k = ease((t - (sc["_dur"] - XFADE)) / XFADE)
        sctx = cairo.Context(scratch)
        draw_scene(sctx, scs[i + 1], 0.0, label)
        ctx.set_source_surface(scratch, 0, 0); ctx.paint_with_alpha(k)
    # fade in at very start
    if T < 0.3:
        ctx.set_source_rgba(*pal(scs[0].get("bg", "dark"))["bg"], 1 - T / 0.3); ctx.paint()

def main():
    args = sys.argv[1:]
    path = args[0]; stills = "--stills" in args
    audio = args[args.index("--audio") + 1] if "--audio" in args else None
    story = json.load(open(path))
    total = build(story)
    name = story.get("file", "Video")
    out = os.path.join(os.path.dirname(os.path.abspath(path)), "out", name); os.makedirs(out, exist_ok=True)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); scratch = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    if stills:
        files = []
        for i, sc in enumerate(story["scenes"]):
            T = sc["_t0"] + sc["_dur"] - XFADE - 0.15
            frame(ctx, story, T, scratch); f = os.path.join(out, f"st{i:02d}.png"); surf.write_to_png(f); files.append(f)
        cols = min(5, len(files)); rows = math.ceil(len(files) / cols)
        cmd = ["ffmpeg", "-v", "error", "-y"] + sum([["-i", f] for f in files], []) + \
              ["-filter_complex", "".join(f"[{i}]scale=324:576[s{i}];" for i in range(len(files))) +
               "".join(f"[s{i}]" for i in range(len(files))) + f"xstack=inputs={len(files)}:layout=" +
               "|".join(f"{(i % cols) * 324}_{(i // cols) * 576}" for i in range(len(files))) + f":fill=gray",
               os.path.join(out, "stills.jpg")] if len(files) > 1 else ["cp", files[0], os.path.join(out, "stills.jpg")]
        subprocess.run(cmd, check=True)
        print("stills", os.path.join(out, "stills.jpg"), f"total {total:.1f}s")
        return
    mp4 = os.path.join(out, name + ".mp4")
    a_in = ["-i", audio] if audio else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-"] + a_in + ["-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.3f}", "-movflags", "+faststart", mp4],
                          stdin=subprocess.PIPE)
    n = int(total * FPS)
    for fi in range(n):
        frame(ctx, story, fi / FPS, scratch); surf.flush()
        ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()
    print("video done", mp4, f"{total:.1f}s")

if __name__ == "__main__":
    main()
