#!/usr/bin/env python3
"""Kisah3D director: story JSON -> narrated 3D low-poly vertical video.

usage:  python3 make.py story.json --stills      # contact sheet only (fast) -> out/<slug>/stills.jpg
        python3 make.py story.json               # full render -> out/<slug>/<file>.mp4
        python3 make.py story.json --only 3,5    # re-render shots 3 and 5 then re-join
"""
import sys, os, json, math, re, wave, subprocess, time, hashlib, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import Renderer, T, S
import chars as CH
from chars import Person, pose, with_, ACTIONS, MOODS, STYLES, walk, idle, gesture
import sets as SE
from looks import env_of, LOOKS

W, H, FPS = 720, 1280, 30
ARM_LOCK = {'phone', 'read', 'dua', 'carry', 'hold', 'give', 'receive', 'wring', 'cry', 'headhand', 'facepalm', 'hug', 'sweep', 'qiyam',
            'sujud', 'rukuk', 'takbir', 'armscross', 'hips', 'boast', 'wave', 'point', 'pointup', 'pointdown', 'thumb', 'handshake', 'chest', 'shrug', 'open', 'dismiss', 'lie', 'sleep', 'shock'}

def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def lerp(a, b, k): return tuple(float(x) + (float(y) - float(x)) * k for x, y in zip(a, b))

# ------------------------------------------------------------------ fonts / captions
FONT_CANDIDATES = ['/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf', os.path.join(HERE, 'fonts', 'Montserrat[wght].ttf'),
                   '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
FONT = next((f for f in FONT_CANDIDATES if os.path.exists(f)), None)
def font(sz, wt='Bold'):
    f = ImageFont.truetype(FONT, sz)
    try: f.set_variation_by_name(wt)
    except Exception: pass
    return f
GOLD = (245, 197, 66); WHITE = (255, 255, 255)

def over(img, ov, cx, cy, alpha=1.0):
    h, w = ov.shape[:2]; x0 = int(cx - w / 2); y0 = int(cy - h / 2)
    x1, y1 = max(x0, 0), max(y0, 0); x2, y2 = min(x0 + w, W), min(y0 + h, H)
    o = ov[y1 - y0:y2 - y0, x1 - x0:x2 - x0]; a = o[..., 3:4] / 255 * alpha
    img[y1:y2, x1:x2] = (img[y1:y2, x1:x2].astype('f4') * (1 - a) + o[..., :3] * a).astype('u1')

class Captions:
    def __init__(self, lines, total, title):
        self.F = font(44, 'ExtraBold'); self.chunks = []; self.cache = {}; self.total = total
        for i, l in enumerate(lines):
            groups, cur = [], []
            for w in l['words']:
                txt = ' '.join(x[0].replace('*', '') for x in cur + [w])
                if cur and (len(cur) >= 3 or len(txt) > 19): groups.append(cur); cur = []
                cur.append(w)
            if cur: groups.append(cur)
            nxt = lines[i + 1]['start'] if i + 1 < len(lines) else total
            for gi, g in enumerate(groups):
                b = groups[gi + 1][0][1] if gi + 1 < len(groups) else min(l['end'] + 0.3, nxt - 0.02)
                self.chunks.append(dict(a=g[0][1], b=b, words=[x[0] for x in g]))
        im = Image.new('RGBA', (W, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        title = title or ['KISAH TELADAN', 'TAJUK']
        d.text((W / 2, 60), title[0], font=font(34, 'Bold'), fill=GOLD, anchor='mm', stroke_width=3, stroke_fill=(20, 24, 20))
        for k, tl in enumerate(title[1:3]):
            sz = 80 if len(tl) <= 12 else max(48, int(80 * 12 / len(tl)))
            d.text((W / 2, 128 + k * 84), tl, font=font(sz, 'Black'), fill=WHITE, anchor='mm', stroke_width=5, stroke_fill=(20, 24, 20))
        self.title = np.array(im).astype('f4')

    def img(self, words):
        key = tuple(words)
        if key in self.cache: return self.cache[key]
        toks = [(w.replace('*', ''), w.startswith('*') or w.endswith('*')) for w in words]
        d = ImageDraw.Draw(Image.new('RGBA', (10, 10))); sp = d.textlength(' ', font=self.F)
        ws = [d.textlength(t, font=self.F) for t, _ in toks]; tw = sum(ws) + sp * (len(toks) - 1)
        im = Image.new('RGBA', (int(tw + 40), 62), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((0, 0, im.width - 1, 61), radius=14, fill=(18, 24, 20, 205)); x = 20
        for (t, hl), w in zip(toks, ws):
            dd.text((x, 32), t, font=self.F, fill=GOLD if hl else WHITE, anchor='lm'); x += w + sp
        a = np.array(im).astype('f4'); self.cache[key] = a; return a

    def draw(self, img, t):
        img = img.copy()
        if t < 6.0:
            a = min(max((t - 0.4) / 0.6, 0), 1) * min(max((5.6 - t) / 0.5, 0), 1)
            if a > 0: over(img, self.title, W / 2, 260, a)
        for c in self.chunks:
            if c['a'] <= t < c['b']:
                over(img, self.img(c['words']), W / 2, int(H * 0.665), 0.4 + 0.6 * min((t - c['a']) / 0.08, 1.0))
        return img

# ------------------------------------------------------------------ story loading
def spot(v):
    if isinstance(v, str):
        if v not in SE.SPOTS: raise SystemExit(f'Unknown spot "{v}". Valid spots: {sorted(SE.SPOTS)}')
        return SE.SPOTS[v]
    v = list(v); return (v[0], v[1], v[2] if len(v) > 2 else 0.0, None)

def voice_for(actor_id, cast):
    if actor_id == 'N': return 'ardi', 1.0
    st = STYLES[cast[actor_id]]
    if st.get('child'): return 'gadis', 1.13
    if st['g'] == 'f': return 'gadis', 1.0
    if cast[actor_id] in ('atuk',): return 'wibowo', 0.94
    return 'wibowo', 1.0

def syl(w): return max(1, len(re.findall(r'[aeiouAEIOU]+', w)))

def build_timeline(story, wd):
    import voice
    os.makedirs(f'{wd}/tts', exist_ok=True)
    cast = story['cast']; lines = []; t = 1.2
    shots = story['shots']; prev = None
    for i, ln in enumerate(story['lines']):
        sid = ln['shot']
        if sid not in shots: raise SystemExit(f'line {i} uses unknown shot "{sid}"')
        if prev is not None and sid != prev: t += 0.55 + float(shots[sid].get('pause', 0.0)) + float(shots[prev].get('hold', 0.0))
        spk = ln.get('spk', 'N')
        if spk != 'N' and spk not in cast: raise SystemExit(f'line {i}: speaker "{spk}" not in cast')
        vname, pitch = voice_for(spk, cast)
        key = hashlib.md5(f'{ln["text"]}|{vname}|{pitch}'.encode()).hexdigest()[:10]
        raw = f'{wd}/tts/{key}_raw.wav'; f = f'{wd}/tts/{key}.wav'
        if not os.path.exists(f):
            voice.say(ln['text'], vname, raw)
            af = 'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,apad=pad_dur=0.05'
            if pitch != 1.0: af = f'asetrate=22050*{pitch},aresample=22050,atempo={1/pitch:.4f},' + af
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af, '-ar', '48000', '-ac', '1', '-sample_fmt', 's16', f], check=True)
        with wave.open(f) as w: d = w.getnframes() / w.getframerate()
        words = ln['text'].split(); ws = [syl(x) for x in words]; tot = sum(ws); acc = 0; wt = []
        for x, s in zip(words, ws):
            wt.append((x, t + d * acc / tot, t + d * (acc + s) / tot)); acc += s
        lines.append(dict(i=i, shot=sid, spk=spk, start=t, end=t + d, words=wt, wav=f))
        t += d + 0.3; prev = sid
    total = t + 0.3 + float(shots[prev].get('hold', 0.0)) + 1.6
    # shot spans in order of first appearance
    order = []
    for l in lines:
        if not order or order[-1]['id'] != l['shot']: order.append(dict(id=l['shot'], lines=[]))
        order[-1]['lines'].append(l)
    for k, s in enumerate(order):
        s['start'] = 0.0 if k == 0 else (order[k - 1]['lines'][-1]['end'] + s['lines'][0]['start']) / 2
    for k, s in enumerate(order):
        s['end'] = order[k + 1]['start'] if k + 1 < len(order) else total
        s['idx'] = k; s['spec'] = shots[s['id']]
    # mouth envelopes
    for l in lines:
        with wave.open(l['wav']) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), 'i2').astype('f4') / 32768; sr = w.getframerate()
        hop = sr // FPS; e = np.array([np.sqrt(np.mean(a[k:k + hop] ** 2)) for k in range(0, len(a), hop)])
        e = e / (np.percentile(e, 90) + 1e-6); l['env'] = np.convolve(e, np.ones(2) / 2, 'same')
    return lines, order, total

# ------------------------------------------------------------------ direction
class Director:
    def __init__(self, story, lines, order, total):
        self.story = story; self.lines = lines; self.order = order; self.total = total; self.cast = story['cast']

    def mouth(self, t, who):
        for l in self.lines:
            if l['spk'] == who and l['start'] <= t < l['end']:
                k = int((t - l['start']) * FPS)
                if 0 <= k < len(l['env']): return float(np.clip((l['env'][k] - 0.2) * 0.95, 0, 1))
        return 0.0
    def speaking(self, t, who):
        return any(l['spk'] == who and l['start'] - 0.1 <= t < l['end'] + 0.15 for l in self.lines)

    def actor_state(self, a, s, t, k, positions):
        sx, sy, sz, syaw = spot(a['at'])
        off = a.get('off', [0, 0]); x, y, z = sx + off[0], sy + off[1], float(a.get('z', sz))
        yaw = syaw if syaw is not None else 0.0
        walking = False; wk = a.get('walk')
        if wk:
            t0, t1 = wk.get('t0', 0.0), wk.get('t1', 0.85)
            if 'from' in wk:
                fx, fy, fz, _ = spot(wk['from']); x, y = fx, fy
            tx, ty, tz, _ = spot(wk['to']); toff = wk.get('off', [0, 0]); tx += toff[0]; ty += toff[1]
            kk = min(max((k - t0) / max(t1 - t0, 1e-3), 0), 1)
            if 0 < kk < 1: walking = True
            yaw = math.atan2(tx - x, -(ty - y))
            x, y = x + (tx - x) * kk, y + (ty - y) * kk
        dos = list(a.get('do', [])); mood = a.get('mood', 'neutral')
        then = a.get('then')
        if then and k >= then.get('at', 0.5):
            dos = list(then.get('do', dos)); mood = then.get('mood', mood)
            if 'face' in then: a = dict(a, face=then['face'])
        p = pose(pos=(x, y), z=z, yaw=yaw)
        for d in dos:
            if d not in ACTIONS: raise SystemExit(f'Unknown action "{d}". Valid: {sorted(ACTIONS)}')
            p.update(ACTIONS[d])
        if mood not in MOODS: raise SystemExit(f'Unknown mood "{mood}". Valid: {sorted(MOODS)}')
        p.update(MOODS[mood])
        if a.get('prop'): p['propR'] = a['prop']
        gv = a.get('give')
        if gv:
            at = gv.get('at', 0.5)
            if k < at: p['propR'] = gv['prop']
            if at - 0.3 < k < at + 0.15: p.update(ACTIONS['give'])
        for other in s['spec'].get('actors', []):
            g2 = other.get('give')
            if g2 and g2.get('to') == a['id']:
                at = g2.get('at', 0.5)
                if k >= at - 0.05: p['propR'] = g2['prop']; p.update(ACTIONS['receive'] if k < at + 0.2 else ACTIONS['hold'])
        f = a.get('face')
        if not walking or f:
            if f == 'cam': p['yaw'] = None
            elif isinstance(f, (int, float)): p['yaw'] = math.radians(f)
            elif isinstance(f, str) and f in positions:
                ox, oy = positions[f]; p['yaw'] = math.atan2(ox - x, -(oy - y))
            elif isinstance(f, str) and f in SE.SPOTS:
                ox, oy = SE.SPOTS[f][:2]; p['yaw'] = math.atan2(ox - x, -(oy - y))
        if walking: p = walk(p, t, 0.95)
        seed = (sum(map(ord, a['id'])) % 17) * 0.37
        talking = self.speaking(t, a['id'])
        if talking:
            p['mouth'] = max(p['mouth'], self.mouth(t, a['id']))
            if not walking: p = gesture(p, t, 0.6, seed, arms=not (set(dos) & ARM_LOCK))
        if dos and dos[-1] == 'laugh': p['mouth'] = 0.4 + 0.3 * abs(math.sin(t * 9))
        p = idle(p, t, seed)
        if 'sweep' in dos: p['shR'] = (p['shR'][0] + 0.25 * math.sin(t * 5), p['shR'][1], 0)
        if 'wave' in dos: p['elR'] = (p['elR'][0], p['elR'][1], 0.5 * math.sin(t * 7))
        if 'wring' in dos:
            tw = math.sin(t * 4.0) * 0.6; p['elL'] = (p['elL'][0], p['elL'][1], tw); p['elR'] = (p['elR'][0], p['elR'][1], -tw)
        if 'bend' in dos:
            sw = 0.25 * math.sin(t * 3 + seed); p['shL'] = (p['shL'][0] + sw, p['shL'][1], 0); p['shR'] = (p['shR'][0] - sw, p['shR'][1], 0)
        return p

    def frame(self, s, t, people, cam_override=None):
        spec = s['spec']; dur = s['end'] - s['start']; k = (t - s['start']) / dur
        actors = spec.get('actors', [])
        # first pass positions (for facing)
        positions = {}
        for a in actors:
            sx, sy, _, _ = spot(a['at']); off = a.get('off', [0, 0]); positions[a['id']] = (sx + off[0], sy + off[1])
        states = {}
        for a in actors:
            if a['id'] not in self.cast: raise SystemExit(f'actor "{a["id"]}" not in cast')
            states[a['id']] = self.actor_state(a, s, t, k, positions)
        # camera
        li = 0
        for j, l in enumerate(s['lines']):
            if t >= l['start'] - 0.05: li = j
        cams = spec.get('cams') or [spec.get('cam', {'type': 'wide'})]
        cs = cam_override or cams[min(li, len(cams) - 1)]
        sub_t0 = s['start'] if li == 0 or len(cams) == 1 else (s['lines'][li - 1]['end'] + s['lines'][li]['start']) / 2
        sub_t1 = s['end'] if li >= len(cams) - 1 or li + 1 >= len(s['lines']) else (s['lines'][li]['end'] + s['lines'][li + 1]['start']) / 2
        kc = (t - sub_t0) / max(sub_t1 - sub_t0, 1e-3)
        cam = self.camera(cs, states, people, kc, spec)
        for aid, p in states.items():
            if p['yaw'] is None: p['yaw'] = math.atan2(cam['eye'][0] - p['pos'][0], -(cam['eye'][1] - p['pos'][1]))
        # look / fx
        fx = spec.get('fx', {}); look = spec.get('look', 'golden')
        if look not in LOOKS: raise SystemExit(f'Unknown look "{look}". Valid: {sorted(LOOKS)}')
        env, post = env_of(look, t)
        st = dict(trash=fx.get('trash', 0.0) + (fx.get('trash_to', fx.get('trash', 0.0)) - fx.get('trash', 0.0)) * ease(k),
                  flood=fx.get('flood', 0.0) + (fx.get('flood_to', fx.get('flood', 0.0)) - fx.get('flood', 0.0)) * ease(k),
                  dust=fx.get('dust', False), tv=fx.get('tv', False))
        dl = fx.get('drain'); dl2 = fx.get('drain_to', dl)
        if dl is not None: st['drain_level'] = SE.DRAIN_FLOOR + 0.12 + (dl + (dl2 - dl) * ease(k)) * 0.75
        if look in ('night', 'storm') or fx.get('lamps'):
            st['lamps'] = 2.5; env['pl'] = [((lx, ly + 1.15, 4.6), (2.2, 1.6, 0.9)) for lx, ly in SE.LAMPS[:4]]
        reg = SE.region_of(cam['eye'][0])
        if reg != 'luar':
            X = SE.ROOMS[reg]; lc = (1.6, 1.3, 0.9) if look == 'indoor_night' else (0.6, 0.55, 0.45)
            env['pl'] = [((X, 1.5, 2.8), lc), ((X - 2.5, 0.0, 2.6), tuple(c * 0.6 for c in lc))]
            if fx.get('tv'): env['pl'].append(((X - 4.2, 0.2, 1.1), (0.3, 0.6, 1.2)))
            phone_light = [st_ for st_ in states.values() if st_.get('propR') == 'phone']
            for ps in phone_light[:1]:
                hp = people[[a for a in states if states[a] is ps][0]].head_pos(ps); env['pl'].append((tuple(hp + np.array([0, -0.35, -0.2])), (0.25, 0.45, 0.9)))
        if fx.get('rain'): post['rain'] = float(fx['rain']); env['wet'] = 0.35
        fl = [s['start'] + f * dur for f in fx.get('flash', [])]
        fa = 0.0
        for tf in fl:
            d = t - tf
            if d >= 0: fa += math.exp(-d * 9) + 0.6 * math.exp(-max(d - 0.18, 0) * 14) * (d > 0.18)
        if fa > 0:
            fa = min(fa, 1.6); post['flash'] = 0.35 * fa
            env['sun_col'] = tuple(np.array(env['sun_col']) + np.array([2.2, 2.4, 3.0]) * fa)
        if fx.get('timelapse'):
            day = (k * 3.0) % 1.0
            post['fade'] = 0.45 + 0.55 * (0.5 + 0.5 * math.cos(day * 2 * math.pi)) ** 0.4
            env['sun_dir'] = (-0.6 + 1.2 * day, -0.5, 0.35 + 0.3 * math.sin(day * math.pi))
        env['shadow_center'] = cam['tgt']; env['shadow_r'] = cam.get('shadow_r', 14)
        if s['idx'] == 0: post['fade'] = min(post.get('fade', 1), ease(t / 0.8))
        if s['idx'] == len(self.order) - 1: post['fade'] = min(post.get('fade', 1), 1 - ease((t - (self.total - 1.6)) / 1.5))
        if fx.get('fade_in'): post['fade'] = min(post.get('fade', 1), ease((t - s['start']) / 0.8))
        st['flash_amt'] = fa
        return cam, env, post, st, states

    def camera(self, cs, states, people, k, spec):
        typ = cs.get('type', 'wide'); zoom = float(cs.get('zoom', 1.0)); side = float(cs.get('side', 1.0))
        def head(aid):
            if aid not in states: raise SystemExit(f'camera refers to "{aid}" who is not an actor in this shot')
            return people[aid].head_pos(states[aid])
        def fvec(aid):
            y = states[aid]['yaw']
            if y is None: return np.array([0.0, -1.0])
            return np.array([math.sin(y), -math.cos(y)])
        front = np.array([0.0, -1.0]); fov = 42; shadow_r = 12
        if typ == 'wide':
            if 'preset' in cs:
                e, tg, fov = SE.WIDE[cs['preset']]; eye, tgt = np.array(e, 'f4'), np.array(tg, 'f4')
            else:
                hs = [head(a) for a in states] or [np.array([0, 0, 1.5])]
                m = np.mean(hs, 0); spread = max([np.linalg.norm(h[:2] - m[:2]) for h in hs] + [1.0])
                eye = m + np.array([0.25 * side * spread, -(spread * 2.2 + 5.0) * zoom, 1.4]); tgt = m - np.array([0, 0, 0.6]); fov = 46
            shadow_r = 24
        elif typ in ('cu', 'med', 'low', 'top') and states[cs['who']].get('lie', 0) > 0.5:
            h = head(cs['who']); r_ = {'cu': 0.9, 'med': 1.3, 'low': 1.1, 'top': 1.2}[typ] * zoom
            eye = h + np.array([0.9 * side * r_, -1.7 * r_, 1.5 * r_]); tgt = h + np.array([0, -0.6 if typ != 'cu' else -0.2, -0.25]); fov = 44
        elif typ in ('cu', 'med', 'low', 'top'):
            h = head(cs['who']); f = fvec(cs['who']); d = f * 0.7 + front * 0.3; d /= np.linalg.norm(d)
            perp = np.array([-d[1], d[0]])
            if typ == 'cu': eye = h + np.r_[d * 2.3 * zoom + perp * 0.3 * side, 0.06]; tgt = h + np.array([0, 0, -0.12]); fov = 40
            elif typ == 'med': eye = h + np.r_[d * 3.4 * zoom + perp * 0.5 * side, -0.15]; tgt = h + np.array([0, 0, -0.55]); fov = 44
            elif typ == 'low': eye = h + np.r_[d * 2.5 * zoom + perp * 0.4 * side, -1.15]; tgt = h + np.array([0, 0, 0.15]); fov = 46
            else: eye = h + np.r_[d * 1.6 * zoom + perp * 0.3 * side, 2.6 * zoom]; tgt = h + np.array([0, 0, -0.9]); fov = 48
        elif typ == 'two':
            A, B = head(cs['a']), head(cs['b']); m = (A + B) / 2; ab = (B - A)[:2]; L = np.linalg.norm(ab) + 1e-6; ab /= L
            n = np.array([-ab[1], ab[0]])
            if np.dot(n, front) < 0: n = -n
            if SE.region_of(float(m[0])) != 'luar' and np.dot(n, front) < 0.6: n = n * 0.5 + front; n /= np.linalg.norm(n)
            dist = max(3.4, L * 2.2 + 2.6) * zoom
            eye = m + np.r_[n * dist + ab * 0.45 * side, 0.15]; tgt = m + np.array([0, 0, -0.45]); fov = 44
        elif typ == 'ots':
            A, B = head(cs['from']), head(cs['to']); ab = (B - A)[:2]; L = np.linalg.norm(ab) + 1e-6; ab /= L
            n = np.array([-ab[1], ab[0]])
            if np.dot(n, front) < 0: n = -n
            eye = A + np.r_[-ab * 1.3 * zoom + n * 0.6 * side, 0.3]; tgt = B + np.array([0, 0, -0.15]); fov = 40
        elif typ == 'group':
            hs = [head(a) for a in cs.get('who', list(states))]; m = np.mean(hs, 0)
            spread = max([np.linalg.norm(h[:2] - m[:2]) for h in hs] + [0.8])
            eye = m + np.array([0.6 * side, -(spread * 2.4 + 2.8) * zoom, 0.5]); tgt = m - np.array([0, 0, 0.5]); fov = 46
        elif typ == 'free':
            eye = np.array(cs['eye'], 'f4'); tgt = np.array(cs['tgt'], 'f4'); fov = cs.get('fov', 45)
            if 'eye2' in cs: eye = np.array(lerp(cs['eye'], cs['eye2'], ease(k)), 'f4')
            if 'tgt2' in cs: tgt = np.array(lerp(cs['tgt'], cs['tgt2'], ease(k)), 'f4')
        else:
            raise SystemExit(f'Unknown camera type "{typ}"')
        eye = np.array(eye, 'f4'); tgt = np.array(tgt, 'f4')
        if typ in ('cu', 'med', 'low', 'two', 'ots', 'group') and not cs.get('fixed'):
            subj = [cs.get('who')] if typ in ('cu', 'med', 'low') else ([cs['a'], cs['b']] if typ == 'two' else ([cs['to']] if typ == 'ots' else cs.get('who', list(states))))
            if isinstance(subj[0], list): subj = subj[0]
            eye = self.unblock(eye, tgt, subj if typ != 'ots' else [cs['to'], cs['from']], states, people, side, typ == 'ots')
        mv = cs.get('move', 'push' if typ in ('cu', 'med', 'two', 'wide', 'group') else 'none'); ke = ease(k)
        if mv == 'push': eye = eye + (tgt - eye) * 0.13 * ke
        elif mv == 'pull': eye = eye + (tgt - eye) * 0.13 * (1 - ke)
        elif mv == 'rise': eye = eye + np.array([0, 0, 1.2 * ke]); tgt = tgt + np.array([0, 0, 0.4 * ke])
        elif mv == 'orbit':
            a = math.radians(14) * (ke - 0.5) * side; v = eye - tgt
            eye = tgt + np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a), v[2]])
        elif mv == 'tilt_up': tgt = tgt + np.array([0, 2.0 * ke, 6.0 * ke])
        b = SE.cam_bounds(float(tgt[0]))
        if b:
            eye[0] = min(max(eye[0], b[0]), b[1]); eye[1] = min(max(eye[1], b[2]), b[3]); eye[2] = min(eye[2], b[4])
        eye[2] = max(eye[2], 0.35)
        return dict(eye=tuple(eye), tgt=tuple(tgt), fov=cs.get('fov', fov), shadow_r=cs.get('shadow_r', shadow_r))

    def unblock(self, eye, tgt, subj, states, people, side, ots=False):
        """rotate the camera around the target until no other actor blocks the view and it stays inside room walls"""
        others = [np.array(states[a]['pos'], 'f4') for a in states if a not in subj]
        if ots: others = [np.array(states[a]['pos'], 'f4') for a in states if a not in subj]
        b = SE.cam_bounds(float(tgt[0]))
        def ok(e):
            if b and not (b[0] <= e[0] <= b[1] and b[2] <= e[1] <= b[3]): return False
            for o in others:
                v = tgt[:2] - e[:2]; L2 = float(np.dot(v, v)) + 1e-6; u = float(np.dot(o - e[:2], v)) / L2
                if -0.15 < u < 0.97 and np.linalg.norm(e[:2] + v * u - o) < 0.45: return False
            return True
        if ok(eye): return eye
        rel = eye - tgt
        for deg in (25, 45, 70, 100, 135):
            for sg in (side, -side):
                a = math.radians(deg * sg); c, s_ = math.cos(a), math.sin(a)
                e = tgt + np.array([rel[0] * c - rel[1] * s_, rel[0] * s_ + rel[1] * c, rel[2]], 'f4')
                if ok(e): return e
        for sc in (0.8, 0.65, 0.5):
            e = tgt + rel * sc
            if ok(e): return e
        return eye

# ------------------------------------------------------------------ audio
def build_audio(lines, order, total, wd, out_m4a):
    from scipy.signal import butter, sosfilt
    SR = 48000; N = int(total * SR) + SR; rng = np.random.default_rng(3); t = np.arange(N) / SR
    def bp(x, lo=None, hi=None):
        sos = butter(2, [lo, hi], 'band', fs=SR, output='sos') if lo and hi else butter(2, lo or hi, 'high' if lo else 'low', fs=SR, output='sos')
        return sosfilt(sos, x)
    def norm(x): return x / (np.max(np.abs(x)) + 1e-9)
    def rmod(step, lo, hi):
        xp = np.arange(0, N / SR + 2, step); return np.interp(t, xp, rng.uniform(lo, hi, len(xp)))
    nar = np.zeros(N)
    for l in lines:
        with wave.open(l['wav']) as w: a = np.frombuffer(w.readframes(w.getnframes()), 'i2').astype('f4') / 32768
        k = int(l['start'] * SR); nar[k:k + len(a)] += a[:N - k]
    nar = norm(bp(bp(nar, 100, None), None, 7500)) * 0.9
    white = rng.standard_normal(N); brown = norm(bp(np.cumsum(rng.standard_normal(N)), 20, None))
    beds = dict(wind=norm(bp(brown, None, 500)) * rmod(2.0, 0.5, 1.0), rain=norm(bp(white, 1200, 9000)) * rmod(0.05, 0.7, 1.0),
                water=norm(bp(white, 400, 2500) * rmod(0.07, 0.4, 1.0)), room=norm(bp(brown, None, 200)))
    cr = np.sin(2 * np.pi * 4700 * t) * (rmod(0.045, 0, 1) > 0.55) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t)) ** 2
    beds['crickets'] = norm(bp(cr, 3000, 7000))
    birds = np.zeros(N)
    for k in range(int(total / 2.5)):
        t0 = rng.uniform(0, total); L = int(rng.uniform(0.08, 0.2) * SR); tt = np.arange(L) / SR
        f0 = rng.uniform(2500, 4200); ch = np.sin(2 * np.pi * (f0 * tt + rng.uniform(-3000, 3000) * tt ** 2)) * np.sin(np.pi * tt / tt[-1])
        for rep in range(rng.integers(1, 4)):
            k0 = int((t0 + rep * 0.18) * SR)
            if k0 + L < N: birds[k0:k0 + L] += ch
    beds['birds'] = norm(birds)
    lv = {b: np.zeros(N) for b in beds}
    thunder = []
    for s in order:
        sp = s['spec']; look = sp.get('look', 'golden'); fx = sp.get('fx', {})
        a, b = int(s['start'] * SR), int(s['end'] * SR)
        indoor = look.startswith('indoor')
        g = dict(wind=0.0, rain=0.0, water=0.0, room=0.0, crickets=0.0, birds=0.0)
        if indoor: g['room'] = 0.03
        else: g['wind'] = 0.08
        if look in ('golden', 'morning', 'noon', 'dawn') and not fx.get('rain'): g['birds'] = 0.035
        if look in ('night', 'indoor_night') and not fx.get('rain'): g['crickets'] = 0.025 if look == 'night' else 0.012
        if fx.get('rain'): g['rain'] = 0.055 * float(fx['rain']) * (0.5 if indoor else 1.0)
        if fx.get('flood_to', fx.get('flood', 0)) > 0 or fx.get('drain_to', fx.get('drain', 0)) and fx.get('drain_to', 0) > 0.6: g['water'] = 0.12
        for kk, v in g.items(): lv[kk][a:b] = v
        dur = s['end'] - s['start']
        for f in fx.get('flash', []): thunder.append(s['start'] + f * dur)
    amb = np.zeros(N); kern = np.ones(int(0.4 * SR)) / int(0.4 * SR)
    for kk in beds: amb += beds[kk] * np.convolve(lv[kk], kern, 'same')
    for tf in thunder:
        L = int(4.0 * SR); k0 = int(tf * SR)
        if k0 >= N: continue
        tt = np.arange(L) / SR
        s_ = norm(norm(bp(rng.standard_normal(L), 800, 6000) * np.exp(-tt * 18)) * 0.35 + norm(bp(rng.standard_normal(L), None, 180) * (1 - np.exp(-tt * 25)) * np.exp(-tt * 1.1)) * 0.9
                  + norm(bp(rng.standard_normal(L), 60, 400) * np.exp(-tt * 0.8)) * 0.45) * 0.2
        e = min(N, k0 + L); amb[k0:e] += s_[:e - k0]
    fade = np.interp(t, [0, 0.8, total - 1.8, total - 0.1, total + 1], [0, 1, 1, 0, 0])
    mix = (nar + amb * fade)[:int(total * SR)]; mix = mix / max(1.0, np.max(np.abs(mix)) / 0.97)
    st = np.stack([mix, mix], 1)
    with wave.open(f'{wd}/mix_raw.wav', 'w') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{wd}/mix_raw.wav', '-af', 'acompressor=threshold=-20dB:ratio=3:attack=10:release=200,loudnorm=I=-15:TP=-1.5:LRA=11',
                    '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', out_m4a], check=True)

# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('story'); ap.add_argument('--stills', action='store_true'); ap.add_argument('--only', default='')
    args = ap.parse_args()
    story = json.load(open(args.story))
    slug = re.sub(r'[^A-Za-z0-9_]+', '_', story.get('file', 'Video_Kisah'))
    wd = os.path.join(os.path.dirname(os.path.abspath(args.story)), 'out', slug); os.makedirs(wd, exist_ok=True)
    for aid, sty in story['cast'].items():
        if sty not in STYLES: raise SystemExit(f'cast "{aid}" uses unknown style "{sty}". Valid: {sorted(STYLES)}')
    lines, order, total = build_timeline(story, wd)
    D = Director(story, lines, order, total)
    caps = Captions(lines, total, story.get('title'))
    r = Renderer(W, H); world = SE.World(r)
    people = {aid: Person(r, sty) for aid, sty in story['cast'].items()}
    def render_at(s, t, cam_override=None):
        cam, env, post, st, states = D.frame(s, t, people, cam_override)
        items = world.items(st, cam['tgt'][0])
        for aid, p in states.items(): items += people[aid].items(p)
        return caps.draw(r.render(items, cam, env, post), t)
    print(f'total {total:.1f}s, {len(order)} shots', flush=True)
    if args.stills:
        ims = []
        for s in order:
            n = max(1, len(s['spec'].get('cams', [1])))
            ts = [((l['start'] + l['end']) / 2) for l in s['lines']][:n] if n > 1 else [(s['start'] + s['end']) / 2]
            for t in ts:
                im = Image.fromarray(render_at(s, t)).resize((360, 640)); d = ImageDraw.Draw(im)
                d.rectangle((0, 0, 360, 26), fill=(0, 0, 0)); d.text((6, 4), f"#{s['idx']} {s['id']} t={t:.1f}", fill=(255, 255, 0), font=font(16))
                ims.append(im)
        cols = 4; rows = (len(ims) + cols - 1) // cols; c = Image.new('RGB', (360 * cols, 640 * rows))
        for i, im in enumerate(ims): c.paste(im, ((i % cols) * 360, (i // cols) * 640))
        c.save(f'{wd}/stills.jpg', quality=85); print('stills ->', f'{wd}/stills.jpg'); return
    os.makedirs(f'{wd}/segs', exist_ok=True)
    only = [int(x) for x in args.only.split(',') if x.strip()]
    for s in order:
        out = f"{wd}/segs/s{s['idx']:02d}.mp4"
        if only and s['idx'] not in only and os.path.exists(out): continue
        if not only and os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(args.story): continue
        tmp = f"{wd}/segs/tmp_s{s['idx']:02d}.mp4"; t0 = time.time()
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
        fr = range(int(round(s['start'] * FPS)), int(round(s['end'] * FPS)))
        for f in fr: p.stdin.write(render_at(s, f / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, out)
        print(f"shot {s['idx']} {s['id']}: {len(fr)} frames {time.time() - t0:.0f}s", flush=True)
    with open(f'{wd}/list.txt', 'w') as f:
        for s in order: f.write(f"file 'segs/s{s['idx']:02d}.mp4'\n")
    build_audio(lines, order, total, wd, f'{wd}/mix.m4a')
    final = f"{wd}/{slug}.mp4"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{wd}/list.txt', '-c', 'copy', f'{wd}/video_only.mp4'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{wd}/video_only.mp4', '-i', f'{wd}/mix.m4a', '-map', '0:v', '-map', '1:a', '-c', 'copy', '-shortest',
                    '-movflags', '+faststart', final], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', final, '-vf', 'fps=1/3,scale=180:-1,tile=8x3', '-frames:v', '1', f'{wd}/check.jpg'])
    print('DONE', final, f'{total:.1f}s')

if __name__ == '__main__':
    main()
