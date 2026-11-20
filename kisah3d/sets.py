"""All locations live in one world, far apart. Each location has named SPOTS and a camera 'front'."""
import numpy as np, math
from engine import MeshBuilder, T, S, R, Rx, Ry, Rz
from palette import C

DRAIN_Y0, DRAIN_Y1, DRAIN_FLOOR = 0.3, 1.3, -0.7
FENCE_Y = 2.55
HOUSE_Y = 8.0
HOUSES = [(-14.0, '#9a6a3c', '#2f6b8a'), (-4.5, '#9fc7a2', '#f2efe6'), (5.0, '#8a5a32', '#7a2a2a'), (14.5, '#e0c46a', '#2f5f9a')]
BIN = (-3.95, 1.85)
LAMPS = [(-9.5, -3.5), (0.5, -3.5), (10.0, -3.5), (-24.0, -3.5), (22.0, -3.5)]
SURAU_X = -30.0
WARUNG_X = 27.0
ROOMS = {'rumah': 300.0, 'bilik': 340.0, 'wad': 380.0, 'dalamsurau': 420.0, 'kelas': 460.0}

# ------------------------------------------------------------- spots
# (x, y, z, yaw)  yaw 0 = facing -y (towards the road / open side of rooms / camera side)
SPOTS = {}
for i, (hx, _, _) in enumerate(HOUSES, 1):
    SPOTS[f'rumah{i}_laman'] = (hx + 1.4, 1.95, 0.0, 0.0)          # strip between drain and fence, in front of house i
    SPOTS[f'rumah{i}_pagar'] = (hx, 3.2, 0.0, 0.0)                  # inside gate, at the foot of the stairs
    SPOTS[f'rumah{i}_beranda'] = (hx, 4.55, 1.35, 0.0)               # standing on verandah
    SPOTS[f'rumah{i}_beranda_duduk'] = (hx - 1.0, 4.9, 1.35, 0.0)    # sitting on verandah floor edge (use do:'sit')
    SPOTS[f'rumah{i}_tangga'] = (hx, 2.75, 0.0, 0.0)
SPOTS.update({
    'jalan_kiri': (-8.0, -1.6, 0.0, 0.0), 'jalan_tengah': (0.5, -1.6, 0.0, 0.0), 'jalan_kanan': (9.5, -1.6, 0.0, 0.0),
    'tepi_jalan': (0.5, -0.1, 0.0, 0.0), 'tong_sampah': (BIN[0], BIN[1] + 0.62, 0.0, 0.0),
    'surau_pintu': (SURAU_X, 2.9, 0.0, 0.0), 'surau_laman': (SURAU_X + 3.0, 2.0, 0.0, 0.0), 'surau_tangga': (SURAU_X, 2.3, 0.0, 0.0),
    'kubur_1': (SURAU_X - 9.35, 7.0, 0.0, math.pi / 2), 'kubur_2': (SURAU_X - 7.65, 7.0, 0.0, -math.pi / 2), 'kubur_nisan': (SURAU_X - 8.5, 7.3, 0.0, 0.0),
    'kubur_pintu': (SURAU_X - 8.5, 2.6, 0.0, math.pi),
    'warung_kerusi1': (WARUNG_X - 0.9, 3.4, 0.0, -math.pi / 2), 'warung_kerusi2': (WARUNG_X + 0.9, 3.4, 0.0, math.pi / 2),
    'warung_kerusi3': (WARUNG_X - 0.9, 5.0, 0.0, -math.pi / 2), 'warung_kerusi4': (WARUNG_X + 0.9, 5.0, 0.0, math.pi / 2),
    'warung_kaunter': (WARUNG_X + 2.6, 6.6, 0.0, 0.0), 'warung_depan': (WARUNG_X, 1.9, 0.0, 0.0),
})
X = ROOMS['rumah']
SPOTS.update({
    'rumah_sofa1': (X - 2.9, 2.0, 0.0, 0.0), 'rumah_sofa2': (X - 2.0, 2.0, 0.0, 0.0), 'rumah_sofa3': (X - 1.1, 2.0, 0.0, 0.0),
    'rumah_tengah': (X - 1.5, 0.2, 0.0, 0.0), 'rumah_pintu': (X + 4.0, -1.8, 0.0, math.pi / 2),
    'rumah_meja1': (X + 2.0, 0.55, 0.0, math.pi), 'rumah_meja2': (X + 3.2, 0.55, 0.0, math.pi), 'rumah_meja3': (X + 2.0, -1.15, 0.0, 0.0), 'rumah_meja4': (X + 3.2, -1.15, 0.0, 0.0),
    'rumah_dapur': (X + 2.6, 2.45, 0.0, math.pi), 'rumah_rak': (X + 4.1, 1.0, 0.0, -math.pi / 2), 'rumah_tv': (X - 4.0, 0.2, 0.0, math.pi / 2),
    'rumah_sejadah': (X - 1.6, -0.9, 0.0, math.pi),
})
X = ROOMS['bilik']
SPOTS.update({'bilik_katil': (X - 1.0, 0.95, 0.62, 0.0), 'bilik_katil_duduk': (X - 1.0, 1.0, 0.0, 0.0), 'bilik_tepi': (X + 0.6, 1.0, 0.0, math.pi / 2),
              'bilik_sejadah': (X + 2.4, 0.4, 0.0, math.pi), 'bilik_tingkap': (X + 0.8, 2.9, 0.0, math.pi), 'bilik_pintu': (X + 3.6, -1.6, 0.0, math.pi / 2)})
X = ROOMS['wad']
SPOTS.update({'wad_katil': (X - 0.8, 0.95, 0.72, 0.0), 'wad_kerusi': (X + 0.75, 1.6, 0.0, math.pi / 2), 'wad_tepi': (X + 0.7, 0.6, 0.0, math.pi / 2),
              'wad_kaki_katil': (X - 0.8, -0.4, 0.0, math.pi), 'wad_pintu': (X + 3.4, -1.6, 0.0, math.pi / 2)})
X = ROOMS['dalamsurau']
SPOTS.update({'surau_imam': (X, 2.6, 0.0, math.pi), 'surau_saf1': (X - 0.8, 1.2, 0.0, math.pi), 'surau_saf2': (X + 0.8, 1.2, 0.0, math.pi),
              'surau_saf3': (X - 2.4, 1.2, 0.0, math.pi), 'surau_saf4': (X + 2.4, 1.2, 0.0, math.pi), 'surau_tengah': (X, -0.5, 0.0, 0.0),
              'surau_rehal': (X + 3.0, -0.6, 0.0, 0.0), 'surau_dalam_pintu': (X - 4.2, -1.8, 0.0, -math.pi / 2)})
X = ROOMS['kelas']
SPOTS.update({'kelas_cikgu': (X, 2.4, 0.0, 0.0), 'kelas_papan': (X - 1.2, 2.9, 0.0, math.pi), 'kelas_murid1': (X - 1.4, -0.3, 0.0, math.pi),
              'kelas_murid2': (X + 1.4, -0.3, 0.0, math.pi), 'kelas_murid3': (X - 1.4, -1.9, 0.0, math.pi), 'kelas_murid4': (X + 1.4, -1.9, 0.0, math.pi),
              'kelas_pintu': (X + 4.0, -1.6, 0.0, math.pi / 2)})

def region_of(x):
    for name, rx in ROOMS.items():
        if abs(x - rx) < 18: return name
    return 'luar'
# camera limits per region: (xmin, xmax, ymin, ymax, zmax); rooms are open towards -y
ROOM_HALF = {'rumah': (5.0, 3.5), 'bilik': (4.0, 3.2), 'wad': (4.0, 3.2), 'dalamsurau': (5.0, 3.6), 'kelas': (4.6, 3.6)}
def cam_bounds(x):
    reg = region_of(x)
    if reg == 'luar': return None
    hx, hy = ROOM_HALF[reg]; X = ROOMS[reg]
    return (X - hx + 0.35, X + hx - 0.35, -hy - 9.0, hy - 0.35, 2.9)

WIDE = {  # named wide camera presets (eye, target, fov)
    'kampung': ((5.0, -11.0, 3.2), (3.0, 4.0, 2.0), 50), 'kampung_tinggi': ((8.0, -16.0, 9.0), (0.0, 5.0, 0.0), 50),
    'longkang': ((5.4, -0.8, 1.7), (6.2, 0.8, -0.7), 48), 'surau': ((SURAU_X + 3.0, -9.0, 2.6), (SURAU_X, 5.0, 3.0), 50),
    'kubur': ((SURAU_X - 7.0, 1.2, 2.4), (SURAU_X - 8.5, 7.3, 0.7), 46), 'warung': ((WARUNG_X - 2.5, -4.5, 2.6), (WARUNG_X, 4.5, 1.2), 50),
    'rumah': ((ROOMS['rumah'], -8.5, 2.9), (ROOMS['rumah'], 1.0, 1.2), 48), 'bilik': ((ROOMS['bilik'], -7.0, 2.6), (ROOMS['bilik'], 1.0, 1.0), 48),
    'wad': ((ROOMS['wad'], -7.0, 2.6), (ROOMS['wad'], 1.0, 1.0), 48), 'dalamsurau': ((ROOMS['dalamsurau'], -8.0, 2.8), (ROOMS['dalamsurau'], 1.2, 1.1), 50),
    'kelas': ((ROOMS['kelas'], -8.0, 2.8), (ROOMS['kelas'], 1.0, 1.2), 50),
}

# ------------------------------------------------------------- builders
def coconut(mb, x, y, rng, h=None):
    h = h or rng.uniform(6.5, 9.0); nseg = 8; lean = rng.uniform(-0.25, 0.25, 2)
    px, py, pz = x, y, 0.0
    for i in range(nseg):
        sh = h / nseg; r0 = 0.2 - i * 0.008; bend = (i / nseg) ** 2
        M = T(px, py, pz + sh / 2) @ R(lean[1] * bend, lean[0] * bend, rng.uniform(0, 1)) @ S(r0 * 2, r0 * 2, sh * 1.05)
        mb.add('cyl6', C('#8a7458') if i % 2 else C('#7a6650'), M, jitter=0.04)
        px += lean[0] * sh * bend * 1.4; py += lean[1] * sh * bend * 1.4; pz += sh
    for k in range(12):
        yaw = k * 2 * math.pi / 12 + rng.uniform(-0.2, 0.2); pitch = rng.uniform(0.0, 0.5); ox, oy, oz = px, py, pz
        for s in range(4):
            L = 1.05; ang = pitch + s * 0.38
            dx = math.cos(yaw) * math.cos(ang); dy = math.sin(yaw) * math.cos(ang); dz = -math.sin(ang) + 0.45 * (s == 0)
            n = math.sqrt(dx * dx + dy * dy + dz * dz); dx, dy, dz = dx / n, dy / n, dz / n
            elev = math.asin(max(-1, min(1, dz)))
            mb.add('box', C('#5a8a2a') if s % 2 == 0 else C('#6c9a34'), T(ox + dx * L / 2, oy + dy * L / 2, oz + dz * L / 2) @ Rz(yaw) @ Ry(-elev) @ S(L, 0.6 - s * 0.11, 0.04), jitter=0.06)
            ox, oy, oz = ox + dx * L, oy + dy * L, oz + dz * L
    for k in range(5):
        a = rng.uniform(0, 6.28)
        mb.add('ico', C('#6a7a2a') if k % 2 else C('#7a5a2a'), T(px + 0.28 * math.cos(a), py + 0.28 * math.sin(a), pz - 0.3) @ S(0.3), jitter=0.05)

def banana(mb, x, y, rng):
    mb.add('cyl6', C('#7a8a3a'), T(x, y, 0.8) @ S(0.22, 0.22, 1.6))
    for k in range(7):
        yaw = k * 0.9 + rng.uniform(0, 0.3)
        mb.add('box', C('#4f8a2a') if k % 2 else C('#5f9a32'), T(x + 0.55 * math.cos(yaw), y + 0.55 * math.sin(yaw), 1.75) @ Rz(yaw) @ Ry(0.45) @ S(1.3, 0.45, 0.03), jitter=0.06)

def house(mb, hx, wallc, shut):
    hy = HOUSE_Y; W, D = 6.4, 5.0; F = 1.2; wood = C('#5a4030')
    for sx in (-1, 0, 1):
        for sy in (-1, 0, 1):
            mb.add('box', wood, T(hx + sx * (W / 2 - 0.2), hy + sy * (D / 2 - 0.2), F / 2) @ S(0.2, 0.2, F))
    mb.add('box', C('#6a4a34'), T(hx, hy, F + 0.08) @ S(W + 0.2, D + 0.2, 0.16))
    wc = C(wallc)
    mb.add('box', wc, T(hx, hy, F + 1.3) @ S(W, D, 2.3))
    for k in range(6):
        mb.add('box', tuple(np.array(wc) * 0.85), T(hx, hy - D / 2 - 0.01, F + 0.35 + k * 0.38) @ S(W + 0.02, 0.02, 0.04), jitter=0)
    for wx in (-2.0, 2.0):
        mb.add('box', C('#1e1812'), T(hx + wx, hy - D / 2 - 0.02, F + 1.45) @ S(1.0, 0.03, 1.0))
        for sx in (-1, 1):
            mb.add('box', C(shut), T(hx + wx + sx * 0.78, hy - D / 2 - 0.05, F + 1.45) @ R(0, 0, sx * 0.5) @ S(0.55, 0.04, 1.0))
    mb.add('box', C('#3a2618'), T(hx, hy - D / 2 - 0.02, F + 1.05) @ S(1.0, 0.03, 1.95))
    mb.add('box', C('#6a4a34'), T(hx, hy - D / 2 - 0.9, F + 0.08) @ S(3.2, 1.8, 0.14))
    for sx in (-1, 1):
        mb.add('box', wood, T(hx + sx * 1.5, hy - D / 2 - 1.7, F / 2) @ S(0.16, 0.16, F))
        mb.add('box', wood, T(hx + sx * 1.5, hy - D / 2 - 1.7, F + 1.3) @ S(0.12, 0.12, 2.4))
        mb.add('box', wood, T(hx + sx * 1.0, hy - D / 2 - 1.75, F + 0.6) @ S(1.0, 0.08, 0.08))
    mb.add('box', C('#6a4a34'), T(hx, hy - D / 2 - 0.9, F + 2.55) @ S(3.4, 2.0, 0.1))
    for k in range(4):
        mb.add('box', C('#b8b2a8'), T(hx, hy - D / 2 - 1.95 - (3 - k) * 0.32, (k + 0.5) * F / 4) @ S(1.3, 0.34, F / 4), jitter=0.03)
    zinc = C('#9aa0a2'); rust = C('#8a6a54')
    for sy in (-1, 1):
        mb.add('box', zinc if sy < 0 else rust, T(hx, hy + sy * 1.45, F + 3.2) @ Rx(sy * 0.62) @ S(W + 1.0, 3.6, 0.08), jitter=0.05)
    mb.add('box', C('#7a7e80'), T(hx, hy, F + 4.25) @ S(W + 1.05, 0.2, 0.1))
    for sx in (-1, 1):
        tri = np.array([(hx + sx * W / 2, hy - D / 2, F + 2.45), (hx + sx * W / 2, hy + D / 2, F + 2.45), (hx + sx * W / 2, hy, F + 4.2)], 'f4')
        mb.add(np.concatenate([tri, tri[::-1]]), wc, jitter=0.0)

def surau(mb):
    x0, y0 = SURAU_X, 8.0; W, D, H = 9.0, 7.0, 3.6
    wc = C('#f2efe6')
    mb.add('box', C('#c8c2b8'), T(x0, y0, 0.25) @ S(W + 1.2, D + 1.2, 0.5))
    mb.add('box', wc, T(x0, y0, 0.5 + H / 2) @ S(W, D, H))
    for k in range(4):
        wx = x0 - 3.3 + k * 2.2
        if abs(wx - x0) < 1.2: continue
        mb.add('box', C('#2f6a4a'), T(wx, y0 - D / 2 - 0.02, 2.4) @ S(0.9, 0.04, 1.5))
        mb.add('cyl8', C('#2f6a4a'), T(wx, y0 - D / 2 - 0.02, 3.15) @ Rx(1.5708) @ S(0.9, 0.9, 0.04))
    mb.add('box', C('#6a4a2a'), T(x0, y0 - D / 2 - 0.02, 1.7) @ S(1.6, 0.05, 2.4))
    mb.add('cyl8', C('#6a4a2a'), T(x0, y0 - D / 2 - 0.02, 2.9) @ Rx(1.5708) @ S(1.6, 1.6, 0.05))
    for k in range(3):
        mb.add('box', C('#d8d2c8'), T(x0, y0 - D / 2 - 0.9 + k * 0.3, 0.1 + k * 0.15) @ S(3.0, 0.4, 0.2))
    green = C('#2f7a4a')
    for sy in (-1, 1):
        mb.add('box', green, T(x0, y0 + sy * 2.0, 0.5 + H + 0.95) @ Rx(sy * 0.6) @ S(W + 1.0, 4.6, 0.12), jitter=0.04)
    for sx in (-1, 1):
        tri = np.array([(x0 + sx * W / 2, y0 - D / 2, 0.5 + H), (x0 + sx * W / 2, y0 + D / 2, 0.5 + H), (x0 + sx * W / 2, y0, 0.5 + H + 2.2)], 'f4')
        mb.add(np.concatenate([tri, tri[::-1]]), wc, jitter=0)
    mb.add('cyl8', wc, T(x0, y0, 0.5 + H + 2.3) @ S(2.2, 2.2, 0.6))
    mb.add('ico', C('#d8b04a'), T(x0, y0, 0.5 + H + 3.0) @ S(2.2, 2.2, 1.7), jitter=0.04)
    mb.add('box', C('#d8b04a'), T(x0, y0, 0.5 + H + 4.0) @ S(0.06, 0.06, 0.6))
    mx, my = x0 + W / 2 + 1.2, y0 - D / 2 + 0.8   # minaret
    mb.add('cyl8', wc, T(mx, my, 3.5) @ S(1.0, 1.0, 7.0)); mb.add('cyl8', green, T(mx, my, 7.2) @ S(1.4, 1.4, 0.4))
    mb.add('cone6', C('#d8b04a'), T(mx, my, 8.2) @ S(1.1, 1.1, 1.6))
    mb.add('box', C('#2f6a4a'), T(x0, y0 - D / 2 - 0.05, 4.0) @ S(3.4, 0.05, 0.5))
    mb.add('box', C('#f2efe6'), T(x0, y0 - D / 2 - 0.08, 4.0) @ S(3.0, 0.02, 0.18), 0)

def kubur(mb, rng):
    x0, y0 = SURAU_X - 8.5, 7.5
    mb.add('box', C('#6a8a3a'), T(x0, y0, 0.01) @ S(9, 9, 0.02), jitter=0)
    for fx in np.arange(x0 - 4.5, x0 + 4.6, 0.5):
        for fy in (y0 - 4.5, y0 + 4.5):
            if abs(fx - x0) > 0.8 or fy > y0: mb.add('box', C('#e8e4d8'), T(fx, fy, 0.35) @ S(0.07, 0.07, 0.7))
    for fy in np.arange(y0 - 4.5, y0 + 4.6, 0.5):
        for fx in (x0 - 4.5, x0 + 4.5): mb.add('box', C('#e8e4d8'), T(fx, fy, 0.35) @ S(0.07, 0.07, 0.7))
    for gx in np.arange(x0 - 3.2, x0 + 3.3, 1.6):
        for gy in np.arange(y0 - 2.6, y0 + 3.4, 2.4):
            mb.add('box', C('#8a7a5a'), T(gx, gy, 0.12) @ S(0.8, 1.9, 0.24), jitter=0.05)
            for e in (-0.85, 0.85):
                mb.add('box', C('#f2f0ea'), T(gx, gy + e, 0.4) @ S(0.28, 0.1, 0.55))
                mb.add('cone4', C('#f2f0ea'), T(gx, gy + e, 0.73) @ S(0.3, 0.12, 0.16))
            if rng.random() < 0.5: mb.add('ico', C('#e8d84a'), T(gx + 0.2, gy, 0.28) @ S(0.15), jitter=0)
    mb.add('box', C('#3a6a2a'), T(x0 + 3.5, y0 + 3.6, 1.6) @ S(0.3, 0.3, 3.2))
    mb.add('ico', C('#3f7a2c'), T(x0 + 3.5, y0 + 3.6, 3.6) @ S(3.0, 3.0, 2.4), jitter=0.08)

def warung(mb):
    x0, y0 = WARUNG_X, 4.5
    mb.add('box', C('#b8b0a0'), T(x0, y0, 0.02) @ S(7.5, 6.5, 0.04), jitter=0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.add('box', C('#5a4030'), T(x0 + sx * 3.4, y0 + sy * 2.9, 1.4) @ S(0.15, 0.15, 2.8))
    mb.add('box', C('#a8aeb0'), T(x0, y0, 2.95) @ Rx(-0.12) @ S(7.8, 6.8, 0.07), jitter=0.04)
    mb.add('box', C('#c8283a'), T(x0, y0 - 3.4, 2.65) @ S(7.6, 0.05, 0.5))
    mb.add('box', C('#f2efe6'), T(x0, y0 - 3.43, 2.65) @ S(3.2, 0.02, 0.3))
    for ty in (3.4, 5.0):
        mb.add('box', C('#e8e2d0'), T(x0, ty + 0.0, 0.75) @ S(1.1, 0.9, 0.05))
        mb.add('box', C('#7a5a3a'), T(x0, ty, 0.37) @ S(0.1, 0.1, 0.74))
        for sx in (-1, 1):
            mb.add('cyl8', C('#c8283a'), T(x0 + sx * 0.9, ty, 0.43) @ S(0.36, 0.36, 0.05))
            mb.add('box', C('#7a5a3a'), T(x0 + sx * 0.9, ty, 0.2) @ S(0.06, 0.06, 0.4))
        mb.add('cyl8', C('#f0ece4'), T(x0 - 0.25, ty, 0.83) @ S(0.1, 0.1, 0.12)); mb.add('cyl10', C('#f2f0ea'), T(x0 + 0.2, ty, 0.79) @ S(0.3, 0.3, 0.03))
    mb.add('box', C('#8a6a4a'), T(x0 + 2.4, y0 + 2.3, 0.55) @ S(2.2, 0.8, 1.1))
    mb.add('box', C('#c8c8c8'), T(x0 + 2.4, y0 + 2.3, 1.15) @ S(2.3, 0.85, 0.08))
    for k in range(5): mb.add('cyl8', C(['#e8c83a', '#c8283a', '#3a8a4a', '#f2f0ea', '#e86a2a'][k]), T(x0 + 1.6 + k * 0.38, y0 + 2.3, 1.3) @ S(0.22, 0.22, 0.22))

def room_shell(mb, X, half, wall, floor, back_window=True, door_right=True):
    hx, hy = half; H = 3.0
    mb.add('box', C('#7a9a4a'), T(X, -2, -0.06) @ S(30, 30, 0.1), jitter=0.0)
    mb.add('box', C(floor), T(X, 0, 0.0) @ S(2 * hx, 2 * hy, 0.06), jitter=0.02)
    for i in range(int(2 * hx)):
        mb.add('box', tuple(np.array(C(floor)) * 0.9), T(X - hx + i + 0.5, 0, 0.032) @ S(0.02, 2 * hy, 0.005), jitter=0)
    mb.add('box', C(wall), T(X, hy + 0.1, H / 2) @ S(2 * hx + 0.4, 0.2, H))
    mb.add('box', C(wall, 0.92), T(X - hx - 0.1, 0, H / 2) @ S(0.2, 2 * hy, H))
    mb.add('box', C(wall, 0.92), T(X + hx + 0.1, 0, H / 2) @ S(0.2, 2 * hy, H))
    mb.add('box', C(wall, 0.75), T(X, hy - 0.01, 0.06) @ S(2 * hx, 0.04, 0.12));
    if back_window:
        mb.add('box', C('#9ad0e8'), T(X + 1.2, hy - 0.01, 1.7) @ S(1.4, 0.04, 1.1), 0.0)
        mb.add('box', C('#f2efe6'), T(X + 1.2, hy - 0.02, 1.7) @ S(1.55, 0.03, 0.08)); mb.add('box', C('#f2efe6'), T(X + 1.2, hy - 0.02, 1.7) @ S(0.08, 0.03, 1.2))
    if door_right:
        mb.add('box', C('#6a4a2a'), T(X + hx - 0.01, -1.6, 1.05) @ S(0.04, 1.0, 2.1))
    mb.add('box', C('#f6f2e8'), T(X, hy - 0.6, H - 0.02) @ S(0.8, 0.12, 0.04), 1.2)   # ceiling light bar

def rumah(mb, rng):
    X = ROOMS['rumah']; room_shell(mb, X, ROOM_HALF['rumah'], '#e8dcc0', '#a8784a')
    sofa = C('#8a3a2a')
    mb.add('box', sofa, T(X - 2.0, 2.15, 0.22) @ S(3.0, 0.9, 0.44)); mb.add('box', sofa, T(X - 2.0, 2.6, 0.7) @ S(3.0, 0.25, 0.7))
    for sx in (-1, 1): mb.add('box', sofa, T(X - 2.0 + sx * 1.55, 2.15, 0.5) @ S(0.22, 0.9, 0.55))
    for k in range(3): mb.add('box', C('#a84a3a'), T(X - 2.9 + k * 0.9, 2.1, 0.48) @ S(0.85, 0.75, 0.1))
    mb.add('box', C('#6a4a2a'), T(X - 2.0, 0.9, 0.35) @ S(1.4, 0.7, 0.06)); mb.add('box', C('#6a4a2a'), T(X - 2.0, 0.9, 0.17) @ S(1.2, 0.5, 0.34))
    mb.add('cyl8', C('#f0ece4'), T(X - 2.3, 0.9, 0.44) @ S(0.11, 0.11, 0.13)); mb.add('box', C('#c8b048'), T(X - 1.7, 0.9, 0.4) @ S(0.3, 0.2, 0.04))
    mb.add('box', C('#3a2a1e'), T(X - 4.65, 0.2, 0.3) @ S(0.5, 1.8, 0.6)); mb.add('box', C('#141416'), T(X - 4.6, 0.2, 1.15) @ S(0.08, 1.5, 0.9))
    mb.add('box', C('#c87a6a'), T(X - 2.0, -0.4, 0.035) @ S(2.6, 1.8, 0.01), jitter=0)
    # bookshelf with Quran on right wall
    mb.add('box', C('#6a4a2a'), T(X + 4.75, 1.0, 1.0) @ S(0.4, 1.4, 2.0))
    for k, z in enumerate((0.55, 1.05, 1.55)):
        mb.add('box', C('#8a6a4a'), T(X + 4.55, 1.0, z) @ S(0.04, 1.3, 0.04))
        for b in range(5): mb.add('box', C(['#a83a2a', '#2a5a8a', '#d8b84a', '#3a7a4a', '#7a3a7a'][(b + k) % 5]), T(X + 4.6, 0.5 + b * 0.22, z + 0.17) @ S(0.22, 0.14, 0.3))
    mb.add('box', C('#1f6a3a'), T(X + 4.58, 1.2, 1.98) @ S(0.26, 0.3, 0.05)); mb.add('box', C('#d8b84a'), T(X + 4.58, 1.2, 2.01) @ S(0.1, 0.12, 0.01))
    # dining & kitchen
    mb.add('box', C('#7a5a3a'), T(X + 2.6, -0.3, 0.75) @ S(1.9, 1.1, 0.06))
    for sx in (-1, 1):
        for sy in (-1, 1): mb.add('box', C('#5a4030'), T(X + 2.6 + sx * 0.85, -0.3 + sy * 0.45, 0.37) @ S(0.06, 0.06, 0.74))
    for cx, cy in ((2.0, 0.55), (3.2, 0.55), (2.0, -1.15), (3.2, -1.15)):
        mb.add('box', C('#6a4a30'), T(X + cx, cy, 0.45) @ S(0.45, 0.45, 0.05)); mb.add('box', C('#6a4a30'), T(X + cx, cy + (0.22 if cy > 0 else -0.22), 0.75) @ S(0.45, 0.05, 0.6))
    for k in range(3): mb.add('cyl10', C('#f2f0ea'), T(X + 2.0 + k * 0.6, -0.3, 0.79) @ S(0.28, 0.28, 0.02))
    mb.add('box', C('#d8d2c8'), T(X + 2.9, 3.15, 0.45) @ S(3.4, 0.7, 0.9)); mb.add('box', C('#8a8e90'), T(X + 2.9, 3.15, 0.91) @ S(3.45, 0.75, 0.04))
    mb.add('box', C('#b8c0c4'), T(X + 2.4, 3.15, 0.92) @ S(0.7, 0.5, 0.02)); mb.add('box', C('#2a2a2a'), T(X + 3.6, 3.15, 0.94) @ S(0.6, 0.5, 0.03))
    mb.add('cyl8', C('#9aa0a4'), T(X + 3.5, 3.1, 1.05) @ S(0.3, 0.3, 0.2)); mb.add('box', C('#e8e4dc'), T(X + 1.6, 3.2, 1.5) @ S(0.5, 0.5, 1.0))
    for k in range(4): mb.add('cyl10', C('#f2f0ea'), T(X + 2.25 + k * 0.05, 3.1, 0.96 + k * 0.03) @ S(0.24, 0.24, 0.02))
    mb.add('box', C('#e8e0d0'), T(X - 3.0, 3.48, 1.9) @ S(0.9, 0.03, 0.6)); mb.add('box', C('#1f6a3a'), T(X - 3.0, 3.47, 1.9) @ S(0.7, 0.03, 0.4))
    mb.add('box', C('#2f6a4a'), T(X - 1.6, -0.9, 0.04) @ S(0.75, 1.3, 0.01), jitter=0)  # sejadah

def bilik(mb, rng):
    X = ROOMS['bilik']; room_shell(mb, X, ROOM_HALF['bilik'], '#c8d8e8', '#b8946a')
    mb.add('box', C('#6a4a2a'), T(X - 1.0, 1.75, 0.28) @ S(1.7, 2.6, 0.36)); mb.add('box', C('#f2efe6'), T(X - 1.0, 1.75, 0.52) @ S(1.6, 2.5, 0.16))
    mb.add('box', C('#6a4a2a'), T(X - 1.0, 3.05, 0.7) @ S(1.8, 0.1, 1.2)); mb.add('box', C('#ffffff'), T(X - 1.0, 2.65, 0.66) @ S(1.0, 0.4, 0.14))
    mb.add('box', C('#5a7ab8'), T(X - 1.0, 1.2, 0.62) @ S(1.62, 1.4, 0.06))
    mb.add('box', C('#7a5a3a'), T(X + 0.4, 2.8, 0.3) @ S(0.5, 0.5, 0.6)); mb.add('cone6', C('#f2d89a'), T(X + 0.4, 2.8, 0.85) @ S(0.3, 0.3, 0.3), 0.6)
    mb.add('box', C('#7a5a3a'), T(X - 3.6, 2.4, 1.1) @ S(0.7, 1.6, 2.2))
    mb.add('box', C('#2f6a4a'), T(X + 2.4, 0.9, 0.04) @ S(0.75, 1.3, 0.01), jitter=0)

def wad(mb, rng):
    X = ROOMS['wad']; room_shell(mb, X, ROOM_HALF['wad'], '#e8f0f0', '#d8dcd8')
    mb.add('box', C('#c8ccd0'), T(X - 0.8, 1.75, 0.45) @ S(1.3, 2.4, 0.12)); mb.add('box', C('#f4f6f8'), T(X - 0.8, 1.75, 0.6) @ S(1.25, 2.35, 0.2))
    for sy in (0.6, 2.9):
        for sx in (-1, 1): mb.add('box', C('#9aa0a6'), T(X - 0.8 + sx * 0.6, sy, 0.25) @ S(0.06, 0.06, 0.5))
    mb.add('box', C('#9aa0a6'), T(X - 0.8, 3.0, 0.9) @ S(1.3, 0.06, 0.6)); mb.add('box', C('#ffffff'), T(X - 0.8, 2.6, 0.75) @ S(0.8, 0.4, 0.12))
    mb.add('box', C('#7ab0c8'), T(X - 0.8, 1.2, 0.72) @ S(1.27, 1.4, 0.06))
    for sx in (-1, 1): mb.add('box', C('#c0c6cc'), T(X - 0.8 + sx * 0.66, 1.6, 0.8) @ S(0.03, 1.2, 0.25))
    mb.add('box', C('#9aa0a6'), T(X - 2.0, 2.3, 1.0) @ S(0.04, 0.04, 2.0)); mb.add('box', C('#d8eef8'), T(X - 2.0, 2.3, 1.85) @ S(0.16, 0.08, 0.26), 0.3)
    mb.add('box', C('#8ab8c8'), T(X - 3.2, 1.5, 1.2) @ S(0.05, 2.6, 2.4))
    mb.add('box', C('#3a6a8a'), T(X + 0.75, 1.6, 0.45) @ S(0.5, 0.5, 0.06)); mb.add('box', C('#3a6a8a'), T(X + 1.0, 1.6, 0.75) @ S(0.05, 0.5, 0.6))
    mb.add('box', C('#e8e8e8'), T(X + 0.1, 2.9, 0.35) @ S(0.5, 0.45, 0.7)); mb.add('ico', C('#e86a2a'), T(X + 0.1, 2.9, 0.78) @ S(0.15))

def dalamsurau(mb, rng):
    X = ROOMS['dalamsurau']; room_shell(mb, X, ROOM_HALF['dalamsurau'], '#f2efe6', '#2f7a5a', back_window=False, door_right=False)
    for k in range(5):
        mb.add('box', C('#f2d88a'), T(X, 1.9 - k * 1.3, 0.036) @ S(9.8, 0.05, 0.005), jitter=0)
    mb.add('box', C('#d8c8a0'), T(X, 3.45, 1.4) @ S(1.6, 0.12, 2.8)); mb.add('box', C('#2f6a4a'), T(X, 3.38, 1.3) @ S(1.2, 0.1, 2.3))
    mb.add('box', C('#7a5a3a'), T(X + 1.5, 3.1, 0.6) @ S(0.8, 0.6, 1.2)); mb.add('box', C('#7a5a3a'), T(X + 1.5, 3.3, 1.5) @ S(0.8, 0.2, 1.0))
    mb.add('cyl10', C('#f2f0ea'), T(X - 2.5, 3.45, 2.3) @ Rx(1.5708) @ S(0.5, 0.5, 0.05)); mb.add('box', C('#2a2a2a'), T(X - 2.5, 3.42, 2.38) @ S(0.03, 0.01, 0.18))
    for k in range(3):
        mb.add('box', C('#8a6a4a'), T(X + 3.0 + k * 0.5, -0.4, 0.2) @ R(0, 0, 0) @ S(0.3, 0.25, 0.04)); mb.add('box', C('#1f6a3a'), T(X + 3.0 + k * 0.5, -0.4, 0.26) @ S(0.22, 0.3, 0.05))
    mb.add('box', C('#f2efe6'), T(X - 5.1, -1.8, 1.05) @ S(0.04, 1.0, 2.1))
    for wy in (-1.5, 1.2):
        mb.add('box', C('#9ad0e8'), T(X + 5.09, wy, 1.8) @ S(0.03, 1.0, 1.2))

def kelas(mb, rng):
    X = ROOMS['kelas']; room_shell(mb, X, ROOM_HALF['kelas'], '#f0e6c8', '#b0a890')
    mb.add('box', C('#2a4a3a'), T(X - 0.5, 3.48, 1.6) @ S(3.4, 0.05, 1.3)); mb.add('box', C('#8a6a4a'), T(X - 0.5, 3.46, 0.92) @ S(3.5, 0.1, 0.06))
    mb.add('box', C('#f2f0ea'), T(X - 1.4, 3.44, 1.8) @ S(1.2, 0.01, 0.05)); mb.add('box', C('#f2f0ea'), T(X - 0.6, 3.44, 1.55) @ S(1.8, 0.01, 0.05))
    mb.add('box', C('#7a5a3a'), T(X + 1.6, 2.6, 0.4) @ S(1.4, 0.7, 0.8))
    for (mx, my) in ((-1.4, -0.3), (1.4, -0.3), (-1.4, -1.9), (1.4, -1.9)):
        mb.add('box', C('#c8a878'), T(X + mx, my + 0.55, 0.62) @ S(0.9, 0.55, 0.05)); mb.add('box', C('#5a6a7a'), T(X + mx, my + 0.55, 0.3) @ S(0.06, 0.06, 0.6))
        mb.add('box', C('#3a6a9a'), T(X + mx, my, 0.45) @ S(0.42, 0.42, 0.05)); mb.add('box', C('#3a6a9a'), T(X + mx, my - 0.22, 0.75) @ S(0.42, 0.05, 0.6))

class World:
    def __init__(self, r):
        self.r = r; rng = np.random.default_rng(11)
        mb = MeshBuilder(rng)
        g1, g2 = C('#6f8a3e'), C('#7d9646')
        for i in range(-30, 30):
            for j, (y0, y1) in enumerate([(DRAIN_Y1 + 0.15, 4.0), (4.0, 16.0), (16.0, 40.0)]):
                mb.add('box', g1 if (i + j) % 2 else g2, T(i * 2 + 1, (y0 + y1) / 2, -0.05) @ S(2, y1 - y0, 0.1), jitter=0.06)
        mb.add('box', C('#2e3032'), T(0, -1.6, -0.03) @ S(140, 3.6, 0.06), jitter=0.0)
        for i in range(-30, 30): mb.add('box', C('#e8e4d8'), T(i * 4 + 1, -1.6, 0.005) @ S(1.6, 0.12, 0.01), jitter=0)
        mb.add('box', C('#6f8a3e'), T(0, -4.2, -0.05) @ S(140, 1.6, 0.1), jitter=0)
        for i in range(-20, 20):
            for j in range(6):
                mb.add('box', C('#9ab040') if (i + j) % 2 else C('#8aa83a'), T(i * 3.5, -8 - j * 6, -0.02) @ S(3.4, 5.8, 0.25), jitter=0.04)
        cc = C('#a8a49a')
        mb.add('box', C('#6a665c'), T(0, (DRAIN_Y0 + DRAIN_Y1) / 2, DRAIN_FLOOR - 0.05) @ S(140, DRAIN_Y1 - DRAIN_Y0, 0.1), jitter=0)
        for yy in (DRAIN_Y0 - 0.075, DRAIN_Y1 + 0.075):
            mb.add('box', cc, T(0, yy, (DRAIN_FLOOR + 0.08) / 2) @ S(140, 0.15, 0.08 - DRAIN_FLOOR), jitter=0.0)
            for i in range(-35, 35): mb.add('box', tuple(np.array(cc) * 0.85), T(i * 2.0, yy, 0.0) @ S(0.03, 0.16, 0.17), jitter=0)
        gates = [h[0] for h in HOUSES] + [SURAU_X, WARUNG_X]
        for gx in gates:
            mb.add('box', C('#b4b0a6'), T(gx, (DRAIN_Y0 + DRAIN_Y1) / 2, 0.06) @ S(1.6, DRAIN_Y1 - DRAIN_Y0 + 0.4, 0.12))
        for hx, wallc, shut in HOUSES:
            mb.add('box', C('#a89a80'), T(hx, (DRAIN_Y1 + HOUSE_Y - 5) / 2 + 0.4, 0.01) @ S(1.3, HOUSE_Y - 4.2 - DRAIN_Y1, 0.02), jitter=0)
            house(mb, hx, wallc, shut)
            for fx in np.arange(hx - 4.5, hx + 4.6, 0.5):
                if abs(fx - hx) < 1.0: continue
                mb.add('box', C('#e8e2d4'), T(fx, FENCE_Y, 0.45) @ S(0.08, 0.06, 0.9))
            for sx in (-1, 1):
                for zz in (0.65, 0.3): mb.add('box', C('#e8e2d4'), T(hx + sx * 2.75, FENCE_Y, zz) @ S(3.5, 0.05, 0.08))
        bx, by = BIN
        mb.add('box', C('#2a7a3a'), T(bx, by, 0.5) @ S(0.6, 0.6, 1.0)); mb.add('box', C('#22682f'), T(bx, by, 1.03) @ S(0.66, 0.66, 0.07))
        mb.add('box', C('#e8e4d8'), T(bx, by - 0.31, 0.6) @ S(0.3, 0.01, 0.3), jitter=0)
        surau(mb); kubur(mb, rng); warung(mb)
        busy = [(h[0], 4.0) for h in HOUSES] + [(SURAU_X, 6.0), (SURAU_X - 8.5, 5.5), (WARUNG_X, 4.5)]
        def free(x, y, m=1.5): return all(abs(x - bx_) > w + m or y > 13 for bx_, w in busy)
        for k in range(40):
            x = rng.uniform(-55, 50); y = rng.uniform(11, 32)
            if free(x, y, 0.5) or y > 14: coconut(mb, x, y, rng)
        for x in (-9.5, 0.2, 9.8, 19.0, -19.0, -23.5, 21.5, 33.0):
            coconut(mb, x + rng.uniform(-0.6, 0.6), rng.uniform(3.0, 5.0), rng)
        for k in range(16): coconut(mb, rng.uniform(-55, 55), rng.uniform(-40, -16), rng)
        for k in range(14):
            x = rng.uniform(-22, 22); y = rng.uniform(3.2, 5.5)
            if all(abs(x - h[0]) > 2.2 for h in HOUSES): banana(mb, x, y, rng)
        for k in range(40):
            x = rng.uniform(-24, 22); y = rng.uniform(3.0, 3.8)
            if any(abs(x - h[0]) < 1.2 for h in HOUSES): continue
            s = rng.uniform(0.5, 0.9); mb.add('ico', C('#3f7a2c'), T(x, y, s * 0.35) @ S(s, s, s * 0.8), jitter=0.08)
            if rng.random() < 0.5: mb.add('ico', C('#c8283a'), T(x + 0.15, y - 0.25, s * 0.6) @ S(0.14), jitter=0)
        for lx, ly in LAMPS:
            mb.add('box', C('#6a6e72'), T(lx, ly, 2.5) @ S(0.14, 0.14, 5.0)); mb.add('box', C('#6a6e72'), T(lx, ly + 0.6, 4.95) @ S(0.1, 1.3, 0.1))
        for k in range(50):
            a = k / 50 * 2 * math.pi; d = 120 + rng.uniform(-10, 10); hh = rng.uniform(6, 16)
            mb.add('cone6', C('#4f6a42'), T(d * math.cos(a), d * math.sin(a), hh / 2 - 1) @ Rz(rng.uniform(0, 3)) @ S(rng.uniform(40, 70), rng.uniform(40, 70), hh), jitter=0.05)
        self.outdoor = r.make_batch(mb)
        self.rooms = {}
        for name, fn in (('rumah', rumah), ('bilik', bilik), ('wad', wad), ('dalamsurau', dalamsurau), ('kelas', kelas)):
            m2 = MeshBuilder(rng); fn(m2, rng); self.rooms[name] = r.make_batch(m2)
        m3 = MeshBuilder(rng)
        for lx, ly in LAMPS: m3.add('box', (1, 1, 1), T(lx, ly + 1.15, 4.85) @ S(0.45, 0.3, 0.12), jitter=0)
        self.lamps = r.make_batch(m3)
        m4 = MeshBuilder(rng); m4.add('box', C('#4a6a5a'), T(0, (DRAIN_Y0 + DRAIN_Y1) / 2, 0) @ S(140, DRAIN_Y1 - DRAIN_Y0, 0.01), jitter=0)
        self.drainwater = r.make_batch(m4, water=True)
        m5 = MeshBuilder(rng); m5.add('box', C('#4a4430'), T(0, 0, 0) @ S(200, 200, 0.01), jitter=0)
        self.flood = r.make_batch(m5, water=True)
        m6 = MeshBuilder(rng); m6.add('box', C('#a8a49a'), T(ROOMS['rumah'] + 4.58, 1.2, 2.035) @ S(0.3, 0.34, 0.02), jitter=0.0)
        for k in range(6): m6.add('box', C('#b8b4aa'), T(ROOMS['rumah'] + 4.58 + rng.uniform(-.1, .1), 1.2 + rng.uniform(-.1, .1), 2.05) @ S(0.03, 0.03, 0.01), jitter=0)
        self.dust = r.make_batch(m6)
        m7 = MeshBuilder(rng); m7.add('box', C('#6ab8ff'), T(ROOMS['rumah'] - 4.55, 0.2, 1.15) @ S(0.02, 1.4, 0.8), jitter=0)
        self.tvscreen = r.make_batch(m7)
        # trash in drain (levels)
        cols = [C('#f2f0ea'), C('#d84a6a'), C('#202020'), C('#3a8ad8'), C('#2a9a4a'), C('#e8c83a'), C('#c0c8cc'), C('#e86a2a')]
        items = []
        for k in range(160):
            x = 5.0 + rng.normal(0, 2.2) + (k / 160) * rng.normal(0, 3)
            items.append((x, rng.uniform(DRAIN_Y0 + 0.1, DRAIN_Y1 - 0.1), rng.integers(3), cols[rng.integers(len(cols))], rng.uniform(0, 3)))
        self.trash = []; heights = {}; built = MeshBuilder(rng); levels = 12; per = len(items) // levels
        for L in range(levels + 1):
            if L > 0:
                for (x, y, kind, col, rot) in items[(L - 1) * per:L * per]:
                    key = int(x * 2); hb = heights.get(key, 0.0); z = DRAIN_FLOOR + 0.08 + hb
                    if kind == 0: built.add('ico', col, T(x, y, z + 0.1) @ Rz(rot) @ S(0.38, 0.32, 0.26), jitter=0.12); dh = 0.12
                    elif kind == 1: built.add('cyl6', col, T(x, y, z + 0.05) @ Rz(rot) @ Ry(1.57) @ S(0.1, 0.1, 0.3), jitter=0.05); dh = 0.05
                    else: built.add('box', col, T(x, y, z + 0.05) @ Rz(rot) @ S(0.25, 0.18, 0.1), jitter=0.1); dh = 0.06
                    heights[key] = min(hb + dh, 0.6)
            arr = built.arrays(); self.trash.append(r.make_batch(arr) if arr is not None else None)

    def items(self, st, cam_x):
        I = np.eye(4, dtype='f4'); reg = region_of(cam_x)
        out = []
        if reg == 'luar':
            out.append((self.outdoor, I, st.get('ground_tint', (1, 1, 1)), 0.0))
            lv = st.get('trash', 0.0); idx = int(round(min(max(lv, 0), 1) * (len(self.trash) - 1)))
            dw = st.get('drain_level', DRAIN_FLOOR + 0.12)
            if self.trash[idx] is not None:
                fz = max(0.0, dw - (DRAIN_FLOOR + 0.4))
                out.append((self.trash[idx], T(0, 0, fz), (1, 1, 1), 0.0))
            out.append((self.drainwater, T(0, 0, dw), (1, 1, 1), 0.0))
            if st.get('flood', 0) > 0.001: out.append((self.flood, T(0, 0, st['flood']), (1, 1, 1), 0.0))
            if st.get('lamps', 0) > 0: out.append((self.lamps, I, (1.0, 0.85, 0.55), st['lamps']))
        else:
            out.append((self.rooms[reg], I, (1, 1, 1), 0.0))
            if reg == 'rumah':
                if st.get('dust'): out.append((self.dust, I, (1, 1, 1), 0.0))
                if st.get('tv'): out.append((self.tvscreen, I, (1, 1, 1), 1.2))
        return out
