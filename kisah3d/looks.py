import numpy as np
from palette import C

def L(h, k=1.0): return C(h, k)

LOOKS = {
 'golden': dict(sun_dir=(-0.55, 0.45, 0.42), sun_col=tuple(np.array(L('#ffd9a0')) * 3.2), sky=tuple(np.array(L('#9fc0c8')) * 0.75),
                gnd=tuple(np.array(L('#7a6a48')) * 0.45), fog=L('#d9cfa8', 0.95), fog_d=0.0105, fog_h=0.06,
                zen=L('#6f9bb0'), hor=L('#efd9a8'), sun_glow=L('#ffcf8a'), cloud_emit=0.45,
                post=dict(exposure=1.05, lift=(0.03, 0.04, 0.035), gain=(1.0, 0.98, 0.93), sat=0.92, bloom=0.5)),
 'overcast': dict(sun_dir=(-0.5, 0.4, 0.55), sun_col=tuple(np.array(L('#c8c8b8')) * 1.2), sky=tuple(np.array(L('#8a9a98')) * 0.75),
                gnd=tuple(np.array(L('#5a5a48')) * 0.4), fog=L('#8a958a'), fog_d=0.014, fog_h=0.05,
                zen=L('#4a5658'), hor=L('#9aa69a'), sun_glow=(0.05, 0.05, 0.05), cloud_emit=0.05,
                post=dict(exposure=1.0, lift=(0.03, 0.04, 0.04), gain=(0.95, 0.98, 0.97), sat=0.75, bloom=0.3)),
 'storm': dict(sun_dir=(0.35, 0.45, 0.75), sun_col=tuple(np.array(L('#9ab0d8')) * 0.95), sky=tuple(np.array(L('#4a5a6c')) * 0.9),
                gnd=tuple(np.array(L('#2a2e34')) * 0.6), fog=L('#323e4a'), fog_d=0.013, fog_h=0.04,
                zen=L('#141c24'), hor=L('#3a4652'), sun_glow=(0.0, 0.0, 0.0), cloud_emit=0.02,
                post=dict(exposure=1.45, lift=(0.03, 0.045, 0.06), gain=(0.88, 0.96, 1.0), sat=0.7, bloom=0.6)),
 'dawn': dict(sun_dir=(0.2, 0.95, 0.16), sun_col=tuple(np.array(L('#ffc890')) * 2.4), sky=tuple(np.array(L('#a8b0c0')) * 0.6),
                gnd=tuple(np.array(L('#5a5048')) * 0.4), fog=L('#d8c0a8'), fog_d=0.016, fog_h=0.05,
                zen=L('#5a7088'), hor=L('#f0c8a0'), sun_glow=L('#ffb070', 1.4), cloud_emit=0.3,
                post=dict(exposure=1.05, lift=(0.04, 0.035, 0.04), gain=(1.0, 0.96, 0.92), sat=0.85, bloom=0.8)),
 'morning': dict(sun_dir=(0.45, -0.55, 0.62), sun_col=tuple(np.array(L('#fff0d8')) * 2.8), sky=tuple(np.array(L('#a8c8e0')) * 0.8),
                gnd=tuple(np.array(L('#6a7048')) * 0.45), fog=L('#d8e4e8'), fog_d=0.0085, fog_h=0.06,
                zen=L('#5a92c8'), hor=L('#d8e8ee'), sun_glow=L('#fff0c0', 0.6), cloud_emit=0.5,
                post=dict(exposure=1.05, lift=(0.03, 0.035, 0.04), gain=(1.0, 1.0, 0.98), sat=0.95, bloom=0.5)),
 'noon': dict(sun_dir=(0.3, -0.35, 0.88), sun_col=tuple(np.array(L('#fff6e8')) * 3.0), sky=tuple(np.array(L('#a8c8e8')) * 0.8),
                gnd=tuple(np.array(L('#6a7048')) * 0.45), fog=L('#dce8ee'), fog_d=0.008, fog_h=0.06,
                zen=L('#4a8ad0'), hor=L('#d8e8f0'), sun_glow=L('#fff8e0', 0.4), cloud_emit=0.5,
                post=dict(exposure=1.0, lift=(0.03, 0.035, 0.04), gain=(1.0, 1.0, 0.98), sat=0.95, bloom=0.4)),
 'night': dict(sun_dir=(0.4, -0.5, 0.75), sun_col=tuple(np.array(L('#8aa0d0')) * 0.75), sky=tuple(np.array(L('#3a4a6a')) * 0.8),
                gnd=tuple(np.array(L('#22262e')) * 0.5), fog=L('#1e2638'), fog_d=0.012, fog_h=0.05,
                zen=L('#0a1020'), hor=L('#2a3450'), sun_glow=L('#c8d8ff', 0.3), cloud_emit=0.02,
                post=dict(exposure=1.5, lift=(0.03, 0.04, 0.06), gain=(0.9, 0.95, 1.0), sat=0.75, bloom=0.7)),
 'indoor_day': dict(sun_dir=(0.35, -0.6, 0.72), sun_col=tuple(np.array(L('#fff0d8')) * 1.6), sky=tuple(np.array(L('#d8d0c0')) * 0.9),
                gnd=tuple(np.array(L('#8a7050')) * 0.55), fog=L('#e8e0d0'), fog_d=0.004, fog_h=0.05,
                zen=L('#9ac0dc'), hor=L('#e8e4d8'), sun_glow=(0.0, 0.0, 0.0), cloud_emit=0.5,
                post=dict(exposure=0.95, lift=(0.035, 0.035, 0.035), gain=(1.0, 0.98, 0.95), sat=0.95, bloom=0.4)),
 'indoor_night': dict(sun_dir=(0.3, -0.6, 0.75), sun_col=tuple(np.array(L('#ffd8a0')) * 0.9), sky=tuple(np.array(L('#5a4a3a')) * 0.7),
                gnd=tuple(np.array(L('#3a2a1e')) * 0.5), fog=L('#14161e'), fog_d=0.006, fog_h=0.05,
                zen=L('#0a1020'), hor=L('#1a2030'), sun_glow=(0.0, 0.0, 0.0), cloud_emit=0.02,
                post=dict(exposure=1.25, lift=(0.03, 0.03, 0.04), gain=(1.0, 0.95, 0.88), sat=0.85, bloom=0.7)),
}

def env_of(name, t, **over):
    e = dict(LOOKS[name]); e['time'] = t; e.update(over)
    post = dict(e.pop('post'));
    return e, post

def env_mix(a, b, k, t, **over):
    ea, pa = env_of(a, t); eb, pb = env_of(b, t)
    def mx(x, y):
        if isinstance(x, tuple): return tuple(u + (v - u) * k for u, v in zip(x, y))
        if isinstance(x, (int, float)): return x + (y - x) * k
        return y if k > 0.5 else x
    e = {key: mx(ea[key], eb[key]) for key in ea}
    p = {key: mx(pa[key], pb[key]) for key in pa}
    sd = np.array(e['sun_dir']); e['sun_dir'] = tuple(sd / np.linalg.norm(sd))
    e.update(over)
    return e, p
