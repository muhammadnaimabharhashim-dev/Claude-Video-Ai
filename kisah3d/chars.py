"""Low-poly blocky characters: rig, styles, poses, moods, hand props."""
import numpy as np, math
from engine import MeshBuilder, T, S, R, Rx, Ry, Rz, taper_mesh
from palette import C

# ---------------------------------------------------------------- styles
# gender: m/f ; hat: turban kopiah songkok hair cap tudung ; short: short sleeves ; long: robe to ankle
STYLES = {
    'pakleh':  dict(desc='Lelaki 50an, berisi, singlet putih, kain pelikat biru, songkok, misai kelabu', g='m',
                    robe='#e8e2d0', pants='#3d4f7a', skin='#a8704a', hair='#8a8680', hat='songkok', hatc='#1a1a1c', wide=1.2, short=True, beard='mustache'),
    'din':     dict(desc='Lelaki muda 20an, t-shirt biru, seluar gelap, rambut hitam', g='m',
                    robe='#2f6fa8', pants='#2a3040', skin='#b47a50', hair='#161210', hat='hair', wide=0.95, short=True),
    'ayah':    dict(desc='Lelaki 40an, baju kemeja hijau zaitun lengan panjang, kopiah putih, janggut pendek', g='m',
                    robe='#6b7a4a', pants='#2e2e30', skin='#a87048', hair='#1e1814', hat='kopiah', hatc='#f2efe6', wide=1.05, beard='short'),
    'atuk':    dict(desc='Lelaki tua 70an, baju Melayu putih, kain sarung coklat, kopiah putih, janggut putih', g='m',
                    robe='#efece4', pants='#6a4a34', skin='#9c6844', hair='#e8e6e0', hat='kopiah', hatc='#ffffff', wide=1.0, beard='long', long=True),
    'ustaz':   dict(desc='Lelaki 30an, jubah hijau lembut, kopiah putih, janggut', g='m',
                    robe='#8a9470', pants='#3b3a33', skin='#a86f48', hair='#3a2a1e', hat='kopiah', hatc='#f2efe6', wide=0.96, beard='short', long=True),
    'kaya':    dict(desc='Lelaki kaya, jubah merah marun bersulam emas, serban', g='m',
                    robe='#7a1f2b', pants='#2a2320', skin='#b07850', hair='#1e1612', hat='turban', hatc='#efe6d0', wide=1.12, beard='full', trim='#c99a2e'),
    'kawan':   dict(desc='Lelaki 30an, t-shirt oren, topi kelabu', g='m',
                    robe='#d9822b', pants='#3a3a3a', skin='#9c6844', hair='#1e1814', hat='cap', hatc='#c8c0b0', wide=1.0, short=True),
    'remaja':  dict(desc='Remaja lelaki 15 tahun, hoodie merah, rambut hitam', g='m', scale=0.88,
                    robe='#b8323a', pants='#2a2f3a', skin='#b47a50', hair='#161210', hat='hair', wide=0.92),
    'budak':   dict(desc='Budak lelaki 8 tahun, baju kuning, seluar pendek biru', g='m', scale=0.68, child=True,
                    robe='#f0c03a', pants='#3a5a9a', skin='#b47a50', hair='#161210', hat='hair', wide=0.95, short=True),
    'mak':     dict(desc='Wanita 50an, baju kurung ungu, tudung krim', g='f',
                    robe='#7a4a8a', pants='#5a3a6a', skin='#b07850', hat='tudung', hatc='#e6dcc8', wide=1.05, long=True),
    'isteri':  dict(desc='Wanita 30an, baju kurung biru laut, tudung merah jambu lembut', g='f',
                    robe='#2f6a8a', pants='#244f68', skin='#b98058', hat='tudung', hatc='#e8a8b0', wide=0.95, long=True),
    'nenek':   dict(desc='Wanita tua 70an, baju kurung coklat, tudung putih', g='f',
                    robe='#8a6a4a', pants='#6a5038', skin='#9c6844', hat='tudung', hatc='#f4f2ec', wide=1.0, long=True),
    'gadis':   dict(desc='Remaja perempuan 16 tahun, baju kurung hijau pudina, tudung hitam', g='f', scale=0.9,
                    robe='#6fb89a', pants='#4f9a7a', skin='#b98058', hat='tudung', hatc='#202022', wide=0.9, long=True),
    'cikgu':   dict(desc='Wanita 40an guru, baju kurung kuning air, tudung biru, cermin mata', g='f',
                    robe='#d8b86a', pants='#b89a50', skin='#a87048', hat='tudung', hatc='#3a5a8a', wide=1.0, long=True, glasses=True),
    'budakpr': dict(desc='Budak perempuan 7 tahun, baju kurung merah jambu, tudung putih', g='f', scale=0.66, child=True,
                    robe='#e87a9a', pants='#d86a8a', skin='#b98058', hat='tudung', hatc='#ffffff', wide=0.95, long=True),
}

DEFAULT = dict(pos=(0, 0), z=0.0, yaw=0.0, bob=0.0, lean=0.0, twist=0.0, hp=0.0, hy=0.0, hr=0.0,
               shL=(0.0, 0.14, 0.0), shR=(0.0, 0.14, 0.0), elL=(-0.15, 0.0, 0.0), elR=(-0.15, 0.0, 0.0),
               legL=0.0, legR=0.0, brow=0.0, browraise=0.0, gaze=(0.0, 0.0), blink=0.0, mouth=0.0, smile=0.0, lid=0.0,
               kneel=0.0, sit=0.0, lie=0.0, propR=None, propL=None, tear=0.0)

def pose(**kw):
    d = dict(DEFAULT); d.update(kw); return d

def with_(base, *ds, **kw):
    q = dict(base)
    for d in ds: q.update(d)
    q.update(kw); return q

def _c(v): return C(v) if isinstance(v, str) else v

class Person:
    def __init__(self, r, style):
        self.r = r; st = dict(STYLES[style]); self.style = style
        for k in ('robe', 'pants', 'skin', 'hair', 'hatc', 'trim'):
            if k in st: st[k] = C(st[k])
        st.setdefault('trim', tuple(np.array(st['robe']) * 0.82))
        st['robe2'] = tuple(np.array(st['robe']) * 0.85)
        st.setdefault('hair', C('#161210')); st.setdefault('hatc', st['hair'])
        st['shoe'] = C('#2e2418')
        self.st = st; self.scale = st.get('scale', 1.0)
        w = st['wide']
        mb = MeshBuilder()
        if st.get('long'):
            mb.add(taper_mesh(0.74 * w, 0.48 * w, 0.56 * w, 0.36, 1.42, z0=-0.8), (1, 1, 1), jitter=0.0)
        else:
            mb.add(taper_mesh(0.66 * w, 0.42 * w, 0.56 * w, 0.36, 0.95, z0=-0.33), (1, 1, 1), jitter=0.0)
        self.robe = r.make_batch(mb)
        mb = MeshBuilder(); mb.add(taper_mesh(0.86 * w, 0.58, 0.42, 0.4, 0.42, z0=0.36), (1, 1, 1), jitter=0.0)
        self.cape = r.make_batch(mb)
        self.P = r.prims

    def head_pos(self, p):
        """approx world position of the face centre (for camera framing)"""
        x, y = p['pos']; s = self.scale
        if p.get('lie', 0) > 0.5:
            return np.array([x, y + 1.7 * s, p['z'] + 0.35])
        h = 0.86 * (1 - p['sit']) + 0.47 * p['sit'] - p['kneel'] * 0.55
        return np.array([x, y, p['z'] + (h + 0.62 + 0.29) * s])

    def items(self, p):
        st = self.st; P = self.P; out = []; s = self.scale
        def add(prim, col, M, emit=0.0):
            out.append((P[prim] if isinstance(prim, str) else prim, M, col, emit))
        x, y = p['pos']
        root = T(x, y, p['z']) @ Rz(p['yaw'])
        if p.get('lie', 0) > 0.5:
            root = root @ T(0, 0, 0.12) @ Rx(-math.pi / 2)
        root = root @ S(s)
        kn = p['kneel']; si = p['sit']
        hz = 0.86 * (1 - si) + 0.47 * si
        hips = root @ T(0, 0, hz + p['bob'] - kn * 0.55) @ Rx(p['lean'])
        chest = hips @ Rz(p['twist'])
        w = st['wide']
        robe_col = st['robe']
        seated = st.get('long') and (si > 0.5 or kn > 0.5)
        add(self.robe, robe_col, chest @ (T(0, 0, 0.218) @ S(1, 1, 0.648) if seated else np.eye(4, dtype='f4')))
        if not st.get('long'):
            add('box', st['trim'], chest @ T(0, 0, 0.08) @ S(0.62 * w + 0.02, 0.4 * w + 0.02, 0.09))
        add('box', st['robe2'], chest @ T(0, -0.215 * w, 0.3) @ S(0.06, 0.02, 0.5))
        if self.style == 'kaya':
            add('box', st['trim'], chest @ T(0, 0, 0.6) @ S(0.5, 0.34, 0.06))
        # head
        hd = chest @ T(0, 0, 0.62) @ Rz(p['hy']) @ Rx(p['hp']) @ Ry(p['hr'])
        sk = st['skin']
        add('box', sk, hd @ T(0, 0, 0.03) @ S(0.16, 0.16, 0.1))
        add('cyl8', sk, hd @ T(0, 0, 0.29) @ S(0.54, 0.5, 0.52))
        fem = st['g'] == 'f'
        for sx in (-1, 1):
            if not fem: add('box', sk, hd @ T(sx * 0.275, 0, 0.27) @ S(0.06, 0.11, 0.13))
            open_ = max(0.08, 1 - p['blink']) * (1 - 0.45 * p['lid'])
            add('box', C('#f4f1ea'), hd @ T(sx * 0.105, -0.232, 0.315) @ S(0.135, 0.03, 0.125 * open_), 0.15)
            gx, gz = p['gaze']
            add('box', C('#141010'), hd @ T(sx * 0.105 + gx * 0.035, -0.245, 0.315 + gz * 0.025 * open_) @ S(0.052, 0.02, 0.062 * open_))
            if p['lid'] > 0.01:
                add('box', sk, hd @ T(sx * 0.105, -0.236, 0.315 + 0.0625 * open_ + 0.02) @ S(0.15, 0.03, 0.05))
            bc = st['hair'] if not fem else C('#2a1e16')
            add('box', bc, hd @ T(sx * 0.105, -0.24, 0.41 + p['browraise'] * 0.03) @ Ry(-sx * p['brow'] * 0.45) @ S(0.15, 0.03, 0.03 if fem else 0.035))
            if fem:
                add('box', C('#1a1210'), hd @ T(sx * 0.105, -0.248, 0.315 + 0.065 * open_) @ S(0.15, 0.015, 0.018))
            if st.get('glasses'):
                add('box', C('#2a2a2a'), hd @ T(sx * 0.105, -0.255, 0.315) @ S(0.17, 0.01, 0.16))
                add('box', C('#cfe4ee'), hd @ T(sx * 0.105, -0.258, 0.315) @ S(0.14, 0.01, 0.13), 0.1)
            if p['tear'] > 0.01:
                add('box', C('#9fd0ff'), hd @ T(sx * 0.13, -0.25, 0.24 - 0.06 * ((p['tear'] * 3) % 1)) @ S(0.03, 0.02, 0.05), 0.5)
        if st.get('glasses'):
            add('box', C('#2a2a2a'), hd @ T(0, -0.255, 0.33) @ S(0.06, 0.01, 0.02))
        add('box', sk, hd @ T(0, -0.27, 0.215) @ S(0.08, 0.1, 0.12))
        mo = p['mouth']; sm = p['smile']
        add('box', C('#5e1e1e'), hd @ T(0, -0.236, 0.115 + 0.01 * sm - mo * 0.02) @ S(0.11 + 0.06 * sm, 0.02, 0.022 + 0.07 * mo))
        if mo > 0.25: add('box', C('#eee6d8'), hd @ T(0, -0.2385, 0.122 + 0.01 * sm) @ S(0.09, 0.02, 0.02))
        if fem: add('box', C('#c86a6a'), hd @ T(0, -0.235, 0.098 - mo * 0.04) @ S(0.1, 0.02, 0.015))
        bd = st['hair']; beard = st.get('beard')
        if beard == 'full':
            add('box', bd, hd @ T(0, -0.205, 0.035) @ S(0.44, 0.08, 0.1)); add('box', bd, hd @ T(0, -0.215, -0.02) @ S(0.24, 0.07, 0.1))
            add('box', bd, hd @ T(0, -0.247, 0.155) @ S(0.17, 0.03, 0.03))
            for sx in (-1, 1): add('box', bd, hd @ T(sx * 0.22, -0.12, 0.12) @ S(0.07, 0.2, 0.2))
        elif beard == 'short':
            add('box', bd, hd @ T(0, -0.205, 0.04) @ S(0.3, 0.06, 0.08)); add('box', bd, hd @ T(0, -0.21, -0.005) @ S(0.16, 0.06, 0.07))
        elif beard == 'long':
            add('box', bd, hd @ T(0, -0.205, 0.03) @ S(0.4, 0.08, 0.1)); add('box', bd, hd @ T(0, -0.215, -0.08) @ S(0.26, 0.08, 0.18))
            add('box', bd, hd @ T(0, -0.247, 0.158) @ S(0.2, 0.03, 0.035))
        elif beard == 'mustache':
            add('box', bd, hd @ T(0, -0.247, 0.16) @ S(0.2, 0.03, 0.04))
        hat = st['hat']; hc = st['hatc']
        if hat == 'turban':
            add('cyl10', hc, hd @ T(0, 0, 0.6) @ S(0.62, 0.58, 0.24)); add('cyl10', C('#e2d6bc'), hd @ T(0, 0, 0.73) @ S(0.5, 0.46, 0.13))
            add('box', C('#c0182a'), hd @ T(0, -0.29, 0.6) @ S(0.07, 0.03, 0.09), 0.4)
        elif hat == 'kopiah':
            add('box', st['hair'], hd @ T(0, 0.05, 0.47) @ S(0.56, 0.44, 0.1))
            add('cyl8', hc, hd @ T(0, 0, 0.565) @ S(0.555, 0.515, 0.13))
        elif hat == 'songkok':
            add('box', hc, hd @ T(0, 0.0, 0.6) @ S(0.5, 0.44, 0.17)); add('box', st['hair'], hd @ T(0, 0.05, 0.47) @ S(0.56, 0.44, 0.08))
        elif hat == 'hair':
            add('box', hc, hd @ T(0, 0.02, 0.57) @ S(0.56, 0.52, 0.12)); add('box', hc, hd @ T(0, 0.17, 0.42) @ S(0.56, 0.2, 0.3))
            for sx in (-1, 1): add('box', hc, hd @ T(sx * 0.265, 0.05, 0.43) @ S(0.05, 0.3, 0.18))
        elif hat == 'cap':
            add('box', hc, hd @ T(0, 0.0, 0.58) @ S(0.56, 0.52, 0.14)); add('box', hc, hd @ T(0, -0.33, 0.53) @ S(0.44, 0.22, 0.03))
        elif hat == 'tudung':
            add('box', hc, hd @ T(0, 0.01, 0.585) @ S(0.62, 0.58, 0.12))
            add('box', hc, hd @ T(0, -0.235, 0.5) @ S(0.6, 0.04, 0.07))
            for sx in (-1, 1): add('box', hc, hd @ T(sx * 0.3, 0.0, 0.3) @ S(0.07, 0.56, 0.62))
            add('box', hc, hd @ T(0, 0.27, 0.3) @ S(0.62, 0.08, 0.64))
            add('box', hc, hd @ T(0, -0.2, -0.02) @ S(0.56, 0.12, 0.1))
            add(self.cape, hc, chest)
        # arms
        hands = {}
        for side, sx in (('L', 1), ('R', -1)):
            sw, ab, tw = p['sh' + side]; ex, ey, ez = p['el' + side]
            sh = chest @ T(sx * 0.35 * w, 0, 0.5) @ Rz(sx * tw) @ Rx(sw) @ Ry(-sx * ab)
            if st.get('short') and self.style == 'pakleh':
                add('box', st['robe'], sh @ T(0, 0, -0.07) @ S(0.18, 0.18, 0.18)); add('box', sk, sh @ T(0, 0, -0.24) @ S(0.15, 0.15, 0.22))
            else:
                add('box', st['robe'], sh @ T(0, 0, -0.16) @ S(0.17, 0.17, 0.38))
            el = sh @ T(0, 0, -0.33) @ Rx(ex) @ Ry(-sx * ey) @ Rz(ez)
            if st.get('short'):
                add('box', sk, el @ T(0, 0, -0.13) @ S(0.135, 0.135, 0.3))
            else:
                add('box', st['robe'], el @ T(0, 0, -0.13) @ S(0.155, 0.155, 0.3))
                add('box', st['trim'], el @ T(0, 0, -0.27) @ S(0.165, 0.165, 0.05))
            add('box', sk, el @ T(0, 0, -0.36) @ S(0.13, 0.11, 0.14))
            add('box', sk, el @ T(sx * -0.04, -0.06, -0.33) @ S(0.05, 0.06, 0.06))
            hands[side] = el @ T(0, 0, -0.4)
        for side in ('L', 'R'):
            pr = p.get('prop' + side)
            if pr: out += prop_items(P, pr, hands[side])
        # legs
        for side, sx in (('L', 1), ('R', -1)):
            if kn > 0.01:
                lg = hips @ T(sx * 0.14, 0, 0) @ Rx(-kn * 1.4 + p['leg' + side])
                add('box', st['pants'], lg @ T(0, 0, -0.22) @ S(0.19, 0.21, 0.46))
                knee = lg @ T(0, 0, -0.44) @ Rx(kn * 2.9)
                add('box', st['pants'], knee @ T(0, 0, -0.2) @ S(0.19, 0.21, 0.42))
                add('box', st['shoe'], knee @ T(0, -0.0, -0.42) @ Rx(-kn * 1.2) @ S(0.21, 0.32, 0.1))
            elif si > 0.01:
                lg = hips @ T(sx * 0.14, 0, 0) @ Rx(-1.5 * si + p['leg' + side] * 0.3)
                add('box', st['robe'] if st.get('long') else st['pants'], lg @ T(0, 0, -0.22) @ S(0.2 if st.get('long') else 0.19, 0.22, 0.46))
                knee = lg @ T(0, 0, -0.44) @ Rx(1.5 * si)
                add('box', st['pants'], knee @ T(0, 0, -0.2) @ S(0.18, 0.2, 0.42))
                add('box', st['shoe'], knee @ T(0, -0.06, -0.42) @ S(0.21, 0.32, 0.1))
            else:
                lg = hips @ T(sx * 0.14, 0, 0) @ Rx(p['leg' + side])
                add('box', st['pants'], lg @ T(0, 0, -0.4) @ S(0.19, 0.21, 0.8))
                add('box', st['shoe'], lg @ T(0, -0.06, -0.81) @ S(0.21, 0.34, 0.1))
        return out

# ---------------------------------------------------------------- hand props
PROP_NAMES = ['phone', 'quran', 'plate', 'gift', 'money', 'bag', 'cup', 'book', 'flower', 'broom', 'tasbih', 'umbrella', 'envelope', 'food']
def prop_items(P, name, H):
    o = []
    def add(prim, col, M, emit=0.0): o.append((P[prim], H @ M, C(col), emit))
    if name == 'phone':
        add('box', '#1a1a1e', T(0, -0.06, -0.02) @ R(0.3, 0, 0) @ S(0.09, 0.02, 0.17))
        add('box', '#6ab8ff', T(0, -0.072, -0.02) @ R(0.3, 0, 0) @ S(0.075, 0.01, 0.14), 1.4)
    elif name in ('quran', 'book'):
        add('box', '#1f6a3a' if name == 'quran' else '#a83a2a', T(0, -0.12, -0.02) @ R(0.4, 0, 0) @ S(0.24, 0.05, 0.32))
        add('box', '#d8b84a', T(0, -0.148, -0.02) @ R(0.4, 0, 0) @ S(0.1, 0.01, 0.12))
    elif name == 'plate':
        add('cyl10', '#f2f0ea', T(0, -0.2, 0.0) @ S(0.36, 0.36, 0.03)); add('ico', '#c87a3a', T(0, -0.2, 0.05) @ S(0.18, 0.18, 0.08))
    elif name == 'food':
        add('cyl10', '#f2f0ea', T(0, -0.2, 0.0) @ S(0.34, 0.34, 0.03)); add('ico', '#f4f0e0', T(0, -0.2, 0.05) @ S(0.16, 0.16, 0.08)); add('box', '#b8402a', T(0.06, -0.24, 0.06) @ S(0.08, 0.06, 0.04))
    elif name == 'gift':
        add('box', '#c8283a', T(0, -0.16, -0.05) @ S(0.3, 0.26, 0.24)); add('box', '#f2d04a', T(0, -0.16, -0.05) @ S(0.06, 0.27, 0.25))
    elif name in ('money', 'envelope'):
        add('box', '#3a9a5a' if name == 'money' else '#f0e8d8', T(0, -0.08, -0.03) @ R(0.2, 0, 0) @ S(0.22, 0.02, 0.11))
    elif name == 'bag':
        add('ico', '#f2f0ea', T(0, -0.05, -0.18) @ S(0.36, 0.32, 0.3)); add('box', '#f2f0ea', T(0, -0.02, -0.02) @ S(0.08, 0.04, 0.12))
    elif name == 'cup':
        add('cyl8', '#f0ece4', T(0, -0.1, 0.0) @ S(0.11, 0.11, 0.13)); add('cyl8', '#6a3a1a', T(0, -0.1, 0.06) @ S(0.09, 0.09, 0.01))
    elif name == 'flower':
        add('box', '#3a7a2a', T(0, -0.06, 0.12) @ S(0.02, 0.02, 0.3)); add('ico', '#e84a6a', T(0, -0.06, 0.3) @ S(0.12))
    elif name == 'broom':
        add('box', '#8a6a3a', T(0, -0.05, -0.2) @ S(0.04, 0.04, 1.2)); add('cone6', '#c8a85a', T(0, -0.05, -0.85) @ Rx(math.pi) @ S(0.26, 0.26, 0.4))
    elif name == 'tasbih':
        for k in range(8):
            a = k / 8 * 6.28; add('ico', '#6a3a2a', T(0.06 * math.cos(a), -0.08, -0.08 + 0.06 * math.sin(a)) @ S(0.035))
    elif name == 'umbrella':
        add('box', '#2a2a2a', T(0, -0.05, 0.45) @ S(0.03, 0.03, 0.95)); add('cone6', '#2a4a8a', T(0, -0.05, 1.0) @ S(1.1, 1.1, 0.3))
    return o

# ---------------------------------------------------------------- poses & moods
ACTIONS = {
    'idle': {},
    'hips': dict(shL=(0.25, 0.75, 0.0), shR=(0.25, 0.75, 0.0), elL=(-0.2, 1.7, 0.0), elR=(-0.2, 1.7, 0.0)),
    'boast': dict(shL=(-0.25, 1.15, 0.0), shR=(-0.25, 1.15, 0.0), elL=(-0.35, 0.0, 0.0), elR=(-0.35, 0.0, 0.0), lean=-0.06, hp=-0.12),
    'wave': dict(shR=(-0.3, 2.4, 0.0), elR=(-0.5, 0.0, 0.0)),
    'point': dict(shR=(-1.45, 0.15, 0.0), elR=(-0.1, 0.0, 0.0)),
    'pointup': dict(shR=(-2.75, 0.1, 0.0), elR=(-0.15, 0.0, 0.0), hp=-0.25),
    'pointdown': dict(shR=(-0.9, 0.25, 0.0), elR=(-0.2, 0.0, 0.0), hp=0.12),
    'explain': dict(shR=(-0.45, 0.2, 0.0), elR=(-1.15, 0.2, 0.0), shL=(-0.1, 0.18, 0.0), elL=(-0.4, 0.0, 0.0)),
    'open': dict(shR=(-0.7, 0.55, 0.0), elR=(-0.4, 0.0, 0.0), shL=(-0.7, 0.55, 0.0), elL=(-0.4, 0.0, 0.0)),
    'dismiss': dict(shR=(-0.5, 0.5, 0.0), elR=(-1.4, 0.3, 0.0)),
    'dua': dict(shL=(-0.55, 0.05, 0.0), shR=(-0.55, 0.05, 0.0), elL=(-1.25, -0.25, 0.0), elR=(-1.25, -0.25, 0.0), hp=0.12),
    'wring': dict(shL=(-0.6, -0.12, 0.0), shR=(-0.6, -0.12, 0.0), elL=(-1.05, -0.35, 0.0), elR=(-1.05, -0.35, 0.0), hp=0.3, lean=0.1),
    'headhand': dict(shR=(-2.2, 0.55, 0.0), elR=(-2.0, 0.4, 0.0), hp=0.15),
    'facepalm': dict(shR=(-1.7, 0.2, 0.0), elR=(-1.9, 0.3, 0.0), hp=0.3),
    'cry': dict(shL=(-1.6, 0.1, 0.0), shR=(-1.6, 0.1, 0.0), elL=(-1.95, -0.3, 0.0), elR=(-1.95, -0.3, 0.0), hp=0.35, lean=0.12),
    'phone': dict(shR=(-1.0, 0.15, 0.0), elR=(-1.45, 0.25, 0.0), hp=0.38, gaze=(0.0, -0.9), propR='phone'),
    'read': dict(shR=(-0.9, 0.1, 0.0), elR=(-1.4, 0.3, 0.0), shL=(-0.9, 0.1, 0.0), elL=(-1.4, 0.3, 0.0), hp=0.35, gaze=(0.0, -0.9), propR='quran'),
    'give': dict(shR=(-1.25, 0.1, 0.0), elR=(-0.35, 0.0, 0.0)),
    'receive': dict(shR=(-1.1, 0.1, 0.0), elR=(-0.5, 0.0, 0.0), shL=(-1.1, 0.1, 0.0), elL=(-0.5, 0.0, 0.0)),
    'hold': dict(shR=(-0.8, 0.15, 0.0), elR=(-0.9, 0.0, 0.0)),
    'carry': dict(shR=(-1.0, 0.1, 0.0), elR=(-1.0, 0.1, 0.0), shL=(-1.0, 0.1, 0.0), elL=(-1.0, 0.1, 0.0)),
    'thumb': dict(shL=(-0.9, 0.3, 0.0), elL=(-1.3, 0.0, 0.0)),
    'bend': dict(lean=0.75, hp=-0.45, shL=(-1.25, 0.15, 0.0), shR=(-1.25, 0.15, 0.0), elL=(-0.3, 0.0, 0.0), elR=(-0.3, 0.0, 0.0), bob=-0.1),
    'bow': dict(lean=0.35, hp=0.3),
    'handshake': dict(shR=(-1.0, 0.0, 0.0), elR=(-0.4, -0.2, 0.0)),
    'chest': dict(shR=(-0.5, -0.1, 0.0), elR=(-1.9, -0.6, 0.0), hp=0.1),
    'shrug': dict(shL=(-0.2, 0.5, 0.0), shR=(-0.2, 0.5, 0.0), elL=(-1.3, 0.6, 0.0), elR=(-1.3, 0.6, 0.0), hr=0.12),
    'armscross': dict(shL=(-0.5, -0.05, 0.0), shR=(-0.5, -0.05, 0.0), elL=(-1.6, -0.7, 0.0), elR=(-1.6, -0.7, 0.0)),
    'sweep': dict(lean=0.3, shR=(-0.9, 0.2, 0.0), elR=(-0.3, 0.0, 0.0), shL=(-0.7, 0.0, 0.0), elL=(-0.6, -0.3, 0.0), propR='broom'),
    'sit': dict(sit=1.0, shL=(-0.35, 0.1, 0.0), shR=(-0.35, 0.1, 0.0), elL=(-0.9, 0.0, 0.0), elR=(-0.9, 0.0, 0.0)),
    'kneel': dict(kneel=1.0),
    'lie': dict(lie=1.0, shL=(0.0, 0.15, 0.0), shR=(0.0, 0.15, 0.0)),
    'sujud': dict(kneel=1.0, lean=1.25, hp=0.3, shL=(-1.35, 0.2, 0.0), shR=(-1.35, 0.2, 0.0), elL=(-0.7, 0.0, 0.0), elR=(-0.7, 0.0, 0.0), bob=-0.1),
    'rukuk': dict(lean=1.45, hp=-0.6, shL=(-0.45, 0.05, 0.0), shR=(-0.45, 0.05, 0.0), elL=(0.0, 0.0, 0.0), elR=(0.0, 0.0, 0.0)),
    'qiyam': dict(shL=(-0.75, -0.15, 0.0), shR=(-0.75, -0.15, 0.0), elL=(-1.2, -0.55, 0.0), elR=(-1.2, -0.55, 0.0), hp=0.2),
    'takbir': dict(shL=(-0.6, 0.3, 0.0), shR=(-0.6, 0.3, 0.0), elL=(-2.2, 0.0, 0.0), elR=(-2.2, 0.0, 0.0)),
    'hug': dict(shL=(-1.3, 0.35, 0.0), shR=(-1.3, 0.35, 0.0), elL=(-0.9, -0.9, 0.0), elR=(-0.9, -0.9, 0.0), hp=0.1),
    'sleep': dict(blink=1.0, lie=1.0),
    'laugh': dict(hp=-0.2, smile=1.0, mouth=0.7, lean=-0.05),
    'shock': dict(shL=(-0.6, 0.4, 0.0), shR=(-0.6, 0.4, 0.0), elL=(-1.8, 0.3, 0.0), elR=(-1.8, 0.3, 0.0), browraise=1.0, mouth=0.6, lean=-0.06),
    'lookdown': dict(hp=0.45, gaze=(0.0, -0.8)),
    'lookup': dict(hp=-0.4, gaze=(0.0, 0.8)),
}
MOODS = {
    'neutral': {}, 'happy': dict(smile=0.75), 'calm': dict(smile=0.35, lid=0.15),
    'sad': dict(brow=-0.6, browraise=0.5, smile=0.0, lid=0.2), 'angry': dict(brow=0.7, smile=0.0),
    'smug': dict(smile=0.6, lid=0.45, brow=0.25), 'shock': dict(browraise=1.0, brow=-0.2), 'worried': dict(brow=-0.4, browraise=0.6),
    'tired': dict(lid=0.6, brow=-0.2), 'cry': dict(brow=-0.7, browraise=0.6, lid=0.35, tear=1.0),
}

def walk(p, t, speed=1.0, amp=1.0):
    ph = t * 2 * math.pi * 0.95 * speed; s = math.sin(ph); q = dict(p)
    q['legL'] = 0.42 * s * amp; q['legR'] = -0.42 * s * amp
    if q.get('propR') is None:
        sl, sr = q['shL'], q['shR']
        q['shL'] = (sl[0] - 0.35 * s * amp, sl[1], sl[2]); q['shR'] = (sr[0] + 0.35 * s * amp, sr[1], sr[2])
    q['bob'] = q['bob'] + 0.04 * abs(math.cos(ph)) * amp; q['twist'] = q['twist'] + 0.06 * s * amp
    return q

def idle(p, t, seed=0.0):
    q = dict(p)
    q['bob'] = q['bob'] + 0.008 * math.sin(t * 1.7 + seed)
    q['hp'] = q['hp'] + 0.03 * math.sin(t * 0.9 + seed); q['hy'] = q['hy'] + 0.04 * math.sin(t * 0.6 + seed * 2)
    bt = (t + seed * 3.1) % 3.7
    q['blink'] = max(q['blink'], 1.0 if bt < 0.12 else 0.0)
    if q['tear'] > 0: q['tear'] = 1.0 + t
    return q

def gesture(p, t, energy=1.0, seed=0.0, arms=True):
    q = dict(p)
    b = math.sin(t * 3.1 + seed) * 0.5 + math.sin(t * 1.7 + seed * 2) * 0.5
    if arms:
        sw, ab, tw = q['shR']; ex, ey, ez = q['elR']
        q['shR'] = (sw - 0.12 * energy * b, ab, tw); q['elR'] = (ex - 0.25 * energy * b, ey, ez)
    q['hp'] = q['hp'] + 0.05 * energy * math.sin(t * 4.3 + seed); q['hr'] = q['hr'] + 0.04 * energy * math.sin(t * 2.1 + seed)
    return q
