import numpy as np, moderngl, math

# ---------------- math ----------------
def T(x, y, z):
    m = np.eye(4, dtype='f4'); m[:3, 3] = (x, y, z); return m
def S(x, y=None, z=None):
    if y is None: y = z = x
    return np.diag([x, y, z, 1]).astype('f4')
def Rx(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4, dtype='f4'); m[1, 1] = c; m[1, 2] = -s; m[2, 1] = s; m[2, 2] = c; return m
def Ry(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4, dtype='f4'); m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c; return m
def Rz(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4, dtype='f4'); m[0, 0] = c; m[0, 1] = -s; m[1, 0] = s; m[1, 1] = c; return m
def R(rx=0, ry=0, rz=0):
    return Rz(rz) @ Rx(rx) @ Ry(ry)

def look_at(eye, tgt, up=(0, 0, 1)):
    eye = np.array(eye, 'f4'); tgt = np.array(tgt, 'f4'); up = np.array(up, 'f4')
    f = tgt - eye; f /= np.linalg.norm(f)
    s = np.cross(f, up); s /= np.linalg.norm(s)
    u = np.cross(s, f)
    m = np.eye(4, dtype='f4')
    m[0, :3] = s; m[1, :3] = u; m[2, :3] = -f
    m[:3, 3] = -m[:3, :3] @ eye
    return m
def persp(fov_deg, aspect, n, f):
    t = 1 / math.tan(math.radians(fov_deg) / 2)
    m = np.zeros((4, 4), 'f4')
    m[0, 0] = t / aspect; m[1, 1] = t; m[2, 2] = (f + n) / (n - f); m[2, 3] = 2 * f * n / (n - f); m[3, 2] = -1
    return m
def ortho(l, r, b, t, n, f):
    m = np.eye(4, dtype='f4')
    m[0, 0] = 2 / (r - l); m[1, 1] = 2 / (t - b); m[2, 2] = -2 / (f - n)
    m[0, 3] = -(r + l) / (r - l); m[1, 3] = -(t + b) / (t - b); m[2, 3] = -(f + n) / (f - n)
    return m

# ---------------- meshes (flat shaded triangle soups) ----------------
def _tri_normals(p):
    a, b, c = p[0::3], p[1::3], p[2::3]
    n = np.cross(b - a, c - a); n /= (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
    return np.repeat(n, 3, axis=0)

def quads_to_tris(quads):
    out = []
    for q in quads:
        a, b, c, d = q
        out += [a, b, c, a, c, d]
    return np.array(out, 'f4')

def box_mesh():
    v = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)], 'f4')
    def P(i): return v[i]
    # index: x*4+y*2+z
    faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    q = [[P(i) for i in f] for f in faces]
    return quads_to_tris(q)

def taper_mesh(bw, bd, tw, td, h, z0=0.0):
    b = [(-bw/2, -bd/2, z0), (bw/2, -bd/2, z0), (bw/2, bd/2, z0), (-bw/2, bd/2, z0)]
    t = [(-tw/2, -td/2, z0+h), (tw/2, -td/2, z0+h), (tw/2, td/2, z0+h), (-tw/2, td/2, z0+h)]
    q = [(b[0], b[3], b[2], b[1]), (t[0], t[1], t[2], t[3])]
    for i in range(4):
        j = (i + 1) % 4
        q.append((b[i], b[j], t[j], t[i]))
    return quads_to_tris(q)

def cyl_mesh(n=8, r0=0.5, r1=0.5, h=1.0, z0=-0.5, caps=True, phase=None):
    if phase is None: phase = math.pi / n
    pts = []
    for i in range(n):
        a0 = 2 * math.pi * i / n + phase; a1 = 2 * math.pi * (i + 1) / n + phase
        b0 = (r0 * math.cos(a0), r0 * math.sin(a0), z0); b1 = (r0 * math.cos(a1), r0 * math.sin(a1), z0)
        t0 = (r1 * math.cos(a0), r1 * math.sin(a0), z0 + h); t1 = (r1 * math.cos(a1), r1 * math.sin(a1), z0 + h)
        pts += [b0, b1, t1, b0, t1, t0]
        if caps:
            pts += [(0, 0, z0), b1, b0]
            if r1 > 1e-5: pts += [(0, 0, z0 + h), t0, t1]
    return np.array(pts, 'f4')

def ico_mesh():
    t = (1 + 5 ** .5) / 2
    v = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
                  (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], 'f4')
    v /= np.linalg.norm(v[0]) * 2
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    return np.array([v[i] for tri in f for i in tri], 'f4')

PRIM = {'box': box_mesh(), 'cyl6': cyl_mesh(6), 'cyl8': cyl_mesh(8), 'cyl10': cyl_mesh(10), 'cone6': cyl_mesh(6, 0.5, 0.0),
        'ico': ico_mesh(), 'cone4': cyl_mesh(4, 0.5, 0.0, phase=math.pi/4)}

class MeshBuilder:
    """Accumulate transformed, coloured triangle soups into one batch."""
    def __init__(self, rng=None):
        self.p = []; self.n = []; self.c = []
        self.rng = rng or np.random.default_rng(1)
    def add(self, tris, color, M=None, jitter=0.04):
        tris = PRIM[tris] if isinstance(tris, str) else tris
        p = tris
        if M is not None:
            p = (np.c_[tris, np.ones(len(tris), 'f4')] @ M.T)[:, :3]
        n = _tri_normals(p.astype('f4'))
        col = np.tile(np.array(color, 'f4'), (len(p), 1))
        if jitter:
            nf = len(p) // 3
            j = 1 + self.rng.uniform(-jitter, jitter, (nf, 1)).astype('f4')
            col = col * np.repeat(j, 3, axis=0)
        self.p.append(p.astype('f4')); self.n.append(n); self.c.append(col.astype('f4'))
    def arrays(self):
        if not self.p: return None
        return np.concatenate(self.p), np.concatenate(self.n), np.concatenate(self.c)
    def ntris(self):
        return sum(len(x) for x in self.p) // 3

# ---------------- shaders ----------------
VS = """
#version 330
uniform mat4 u_vp; uniform mat4 u_model; uniform mat3 u_nmat; uniform mat4 u_lvp;
in vec3 in_pos; in vec3 in_norm; in vec3 in_col;
out vec3 v_w; out vec3 v_n; out vec3 v_c; out vec4 v_ls;
void main(){ vec4 w = u_model*vec4(in_pos,1.0); v_w=w.xyz; v_n=u_nmat*in_norm; v_c=in_col; v_ls=u_lvp*w; gl_Position=u_vp*w; }
"""
FS = """
#version 330
uniform vec3 u_tint; uniform vec3 u_sun_dir; uniform vec3 u_sun_col; uniform vec3 u_sky; uniform vec3 u_gnd;
uniform vec3 u_fog; uniform float u_fog_d; uniform float u_fog_h; uniform vec3 u_cam; uniform float u_emit;
uniform int u_water; uniform float u_time; uniform sampler2DShadow u_shadow; uniform float u_shadow_on;
uniform int u_npl; uniform vec3 u_pl_pos[4]; uniform vec3 u_pl_col[4];
uniform float u_wet;
in vec3 v_w; in vec3 v_n; in vec3 v_c; in vec4 v_ls;
out vec4 frag;
float shadowf(){
  vec3 p = v_ls.xyz/v_ls.w*0.5+0.5;
  if(p.x<0.0||p.x>1.0||p.y<0.0||p.y>1.0||p.z>1.0) return 1.0;
  float s=0.0; vec2 ts=vec2(1.0/2048.0);
  for(int x=-1;x<=1;x++) for(int y=-1;y<=1;y++) s+=texture(u_shadow, vec3(p.xy+vec2(x,y)*ts*1.3, p.z-0.0015));
  return s/9.0;
}
void main(){
  vec3 N = normalize(v_n); if(!gl_FrontFacing) N=-N;
  vec3 base = v_c*u_tint;
  vec3 V = normalize(u_cam - v_w);
  if(u_water==1){
     float s1 = sin(v_w.y*1.7 - u_time*2.6 + sin(v_w.x*2.3)*1.2);
     float s2 = sin(v_w.y*3.1 + v_w.x*1.3 - u_time*3.4);
     float st = smoothstep(0.82,1.0,s1)*0.6 + smoothstep(0.9,1.0,s2)*0.5;
     base = base*(0.85+0.15*s1) + vec3(st)*0.35;
  }
  float sh = mix(1.0, shadowf(), u_shadow_on);
  float d = max(dot(N, u_sun_dir),0.0)*sh;
  vec3 hemi = mix(u_gnd, u_sky, N.z*0.5+0.5);
  vec3 col = base*(u_sun_col*d + hemi);
  for(int i=0;i<u_npl;i++){ vec3 L=u_pl_pos[i]-v_w; float r=length(L); col += base*u_pl_col[i]*max(dot(N,L/r),0.0)/(1.0+r*r*0.6); }
  if(u_water==1 || u_wet>0.0){
     vec3 Hh = normalize(u_sun_dir+V); float sp = pow(max(dot(N,Hh),0.0), 60.0);
     col += u_sun_col*sp*(u_water==1?0.8:u_wet)*sh;
  }
  col += base*u_emit;
  float dist = length(v_w-u_cam);
  float f = 1.0-exp(-pow(dist*u_fog_d,1.6));
  float hf = exp(-max(v_w.z,0.0)*u_fog_h);
  f = clamp(f*(0.55+0.45*hf),0.0,1.0);
  col = mix(col, u_fog, f);
  frag = vec4(col,1.0);
}
"""
SHVS = """
#version 330
uniform mat4 u_lvp; uniform mat4 u_model; in vec3 in_pos;
void main(){ gl_Position = u_lvp*u_model*vec4(in_pos,1.0); }
"""
SHFS = """
#version 330
out vec4 o; void main(){ o=vec4(1.0); }
"""
SKYVS = """
#version 330
in vec2 in_pos; out vec2 v_uv; void main(){ v_uv=in_pos; gl_Position=vec4(in_pos,0.9999,1.0);}
"""
SKYFS = """
#version 330
uniform mat4 u_ivp; uniform vec3 u_zen; uniform vec3 u_hor; uniform vec3 u_sun_dir; uniform vec3 u_sun_glow; uniform vec3 u_fog;
in vec2 v_uv; out vec4 frag;
void main(){
  vec4 a = u_ivp*vec4(v_uv,1.0,1.0); vec4 b=u_ivp*vec4(v_uv,-1.0,1.0);
  vec3 d = normalize(a.xyz/a.w - b.xyz/b.w);
  float h = clamp(d.z,0.0,1.0);
  vec3 c = mix(u_hor, u_zen, pow(h,0.55));
  float s = max(dot(d,u_sun_dir),0.0);
  c += u_sun_glow*(pow(s,8.0)*0.5 + pow(s,200.0)*3.0);
  if(d.z<0.0) c = u_fog;
  c = mix(u_fog, c, smoothstep(-0.02,0.12,d.z));
  frag=vec4(c,1.0);
}
"""
POSTFS = """
#version 330
uniform sampler2D u_tex; uniform float u_exposure; uniform float u_time; uniform float u_rain; uniform float u_flash;
uniform float u_fade; uniform vec3 u_lift; uniform vec3 u_gain; uniform float u_sat; uniform vec2 u_res; uniform float u_bloom;
in vec2 v_uv; out vec4 frag;
float hash(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
vec3 aces(vec3 x){ return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14),0.0,1.0); }
void main(){
  vec2 uv = v_uv*0.5+0.5;
  vec3 c = texture(u_tex, uv).rgb;
  vec3 bl = textureLod(u_tex, uv, 4.0).rgb*0.5 + textureLod(u_tex, uv, 6.0).rgb*0.5;
  c += max(bl-0.7,0.0)*u_bloom;
  c *= u_exposure;
  c += vec3(0.75,0.8,1.0)*u_flash;
  // rain streaks
  if(u_rain>0.0){
    vec2 p = uv*vec2(u_res.x/u_res.y,1.0);
    float r=0.0;
    for(int k=0;k<3;k++){
      float sc = 40.0+float(k)*35.0;
      vec2 q = vec2(p.x*sc + p.y*sc*0.12, p.y*sc*0.08 + u_time*(3.0+float(k)*1.3));
      vec2 id = floor(q); vec2 fq = fract(q);
      float h = hash(id+float(k)*13.1);
      float line = smoothstep(0.07,0.0,abs(fq.x-0.5))*smoothstep(0.0,0.2,fq.y)*smoothstep(1.0,0.5,fq.y);
      r += line*step(0.55,h)*(0.35-0.08*float(k));
    }
    c = mix(c, c+vec3(0.55,0.6,0.7), clamp(r*u_rain,0.0,1.0));
  }
  c = aces(c);
  c = pow(c, vec3(1.0/2.2));
  float l = dot(c, vec3(0.299,0.587,0.114));
  c = mix(vec3(l), c, u_sat);
  c = u_lift + c*(u_gain-u_lift);
  vec2 vv = uv-0.5; float vig = 1.0 - dot(vv*vec2(1.1,0.75),vv*vec2(1.1,0.75))*1.35;
  c *= clamp(vig,0.0,1.0);
  c += (hash(uv*u_res+fract(u_time)*91.0)-0.5)*0.025;
  c *= u_fade;
  frag = vec4(clamp(c,0.0,1.0),1.0);
}
"""

class Batch:
    def __init__(self, r, arrays, water=False):
        p, n, c = arrays
        data = np.concatenate([p, n, c], axis=1).astype('f4')
        self.vbo = r.ctx.buffer(data.tobytes())
        self.vao = r.ctx.vertex_array(r.prog, [(self.vbo, '3f 3f 3f', 'in_pos', 'in_norm', 'in_col')])
        self.svao = r.ctx.vertex_array(r.sprog, [(self.vbo, '3f 24x', 'in_pos')])
        self.water = water
        self.n = len(p)

class Renderer:
    def __init__(self, W, H, ss=1):
        self.W, self.H = W, H
        ctx = moderngl.create_standalone_context(backend='egl')
        self.ctx = ctx
        self.prog = ctx.program(vertex_shader=VS, fragment_shader=FS)
        self.sprog = ctx.program(vertex_shader=SHVS, fragment_shader=SHFS)
        self.skyprog = ctx.program(vertex_shader=SKYVS, fragment_shader=SKYFS)
        self.postprog = ctx.program(vertex_shader=SKYVS, fragment_shader=POSTFS)
        quad = ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4').tobytes())
        self.skyvao = ctx.vertex_array(self.skyprog, [(quad, '2f', 'in_pos')])
        self.postvao = ctx.vertex_array(self.postprog, [(quad, '2f', 'in_pos')])
        self.msfbo = ctx.framebuffer(color_attachments=[ctx.renderbuffer((W, H), 4, samples=4, dtype='f2')],
                                     depth_attachment=ctx.depth_renderbuffer((W, H), samples=4))
        self.rtex = ctx.texture((W, H), 4, dtype='f2'); self.rtex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        self.rfbo = ctx.framebuffer(color_attachments=[self.rtex])
        self.otex = ctx.texture((W, H), 4)
        self.ofbo = ctx.framebuffer(color_attachments=[self.otex])
        self.SM = 2048
        self.stex = ctx.depth_texture((self.SM, self.SM)); self.stex.compare_func = '<='; self.stex.repeat_x = False; self.stex.repeat_y = False
        self.sfbo = ctx.framebuffer(depth_attachment=self.stex)
        self.prims = {k: Batch(self, (v, _tri_normals(v), np.ones_like(v))) for k, v in PRIM.items()}

    def make_batch(self, mb, water=False):
        a = mb.arrays() if isinstance(mb, MeshBuilder) else mb
        return Batch(self, a, water) if a is not None else None

    def render(self, items, cam, env, post):
        """items: list of (batch, model4x4, tint, emit)"""
        ctx = self.ctx
        eye, tgt, fov = cam['eye'], cam['tgt'], cam.get('fov', 40)
        V = look_at(eye, tgt, cam.get('up', (0, 0, 1)))
        P = persp(fov, self.W / self.H, 0.1, 400)
        VP = P @ V
        sd = np.array(env['sun_dir'], 'f4'); sd /= np.linalg.norm(sd)
        # shadow
        c = np.array(env.get('shadow_center', tgt), 'f4'); Rr = env.get('shadow_r', 30)
        LV = look_at(c + sd * 80, c, (0, 0, 1) if abs(sd[2]) < 0.99 else (0, 1, 0))
        LVP = ortho(-Rr, Rr, -Rr, Rr, 1, 200) @ LV
        self.sfbo.use(); self.sfbo.clear(depth=1.0)
        ctx.enable(moderngl.DEPTH_TEST); ctx.disable(moderngl.CULL_FACE)
        self.sprog['u_lvp'].write(LVP.T.copy().tobytes())
        for b, M, tint, emit in items:
            if b is None or emit > 0.2: continue
            self.sprog['u_model'].write(M.T.copy().tobytes()); b.svao.render()
        # main
        self.msfbo.use(); ctx.viewport = (0, 0, self.W, self.H)
        self.msfbo.clear(0, 0, 0, 1, depth=1.0)
        ctx.disable(moderngl.DEPTH_TEST)
        sp = self.skyprog
        sp['u_ivp'].write(np.linalg.inv(VP).T.astype('f4').copy().tobytes())
        sp['u_zen'].value = tuple(env['zen']); sp['u_hor'].value = tuple(env['hor']); sp['u_sun_dir'].value = tuple(sd)
        sp['u_sun_glow'].value = tuple(env['sun_glow']); sp['u_fog'].value = tuple(env['fog'])
        self.skyvao.render()
        ctx.enable(moderngl.DEPTH_TEST)
        p = self.prog
        p['u_vp'].write(VP.T.copy().tobytes()); p['u_lvp'].write(LVP.T.copy().tobytes())
        p['u_sun_dir'].value = tuple(sd); p['u_sun_col'].value = tuple(env['sun_col'])
        p['u_sky'].value = tuple(env['sky']); p['u_gnd'].value = tuple(env['gnd']); p['u_fog'].value = tuple(env['fog'])
        p['u_fog_d'].value = env['fog_d']; p['u_fog_h'].value = env.get('fog_h', 0.15); p['u_cam'].value = tuple(eye)
        p['u_time'].value = env.get('time', 0.0); p['u_shadow_on'].value = env.get('shadow_on', 1.0)
        p['u_wet'].value = env.get('wet', 0.0)
        pls = env.get('pl', [])
        p['u_npl'].value = len(pls)
        if pls:
            pp = [x[0] for x in pls] + [(0, 0, 0)] * (4 - len(pls)); pc = [x[1] for x in pls] + [(0, 0, 0)] * (4 - len(pls))
            p['u_pl_pos'].write(np.array(pp, 'f4').tobytes()); p['u_pl_col'].write(np.array(pc, 'f4').tobytes())
        self.stex.use(0); p['u_shadow'].value = 0
        for b, M, tint, emit in items:
            if b is None: continue
            p['u_model'].write(M.T.copy().tobytes())
            nm = np.linalg.inv(M[:3, :3]).T.astype('f4')
            p['u_nmat'].write(nm.T.copy().tobytes())
            p['u_tint'].value = tuple(tint); p['u_emit'].value = emit; p['u_water'].value = 1 if b.water else 0
            b.vao.render()
        ctx.copy_framebuffer(self.rfbo, self.msfbo)
        self.rtex.build_mipmaps()
        # post
        self.ofbo.use(); ctx.disable(moderngl.DEPTH_TEST)
        self.rtex.use(0); q = self.postprog; q['u_tex'].value = 0
        q['u_exposure'].value = post.get('exposure', 1.0); q['u_time'].value = env.get('time', 0.0)
        q['u_rain'].value = post.get('rain', 0.0); q['u_flash'].value = post.get('flash', 0.0); q['u_fade'].value = post.get('fade', 1.0)
        q['u_lift'].value = tuple(post.get('lift', (0.02, 0.035, 0.03))); q['u_gain'].value = tuple(post.get('gain', (1, 1, 1)))
        q['u_sat'].value = post.get('sat', 0.9); q['u_res'].value = (self.W, self.H); q['u_bloom'].value = post.get('bloom', 0.6)
        self.postvao.render()
        img = np.frombuffer(self.ofbo.read(components=3), 'u1').reshape(self.H, self.W, 3)[::-1]
        return img
