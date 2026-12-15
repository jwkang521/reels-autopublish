# Square wheel on inverted catenary road: exact kinematics + water-glass slosh.
# Units: wheel half-side a = 1 (side 2). Road profile on hump section: y = -cosh(u).
import numpy as np, json
P = 2*np.arcsinh(1.0)          # hump length = 1.76275
N = 31                          # humps per cycle
M = 17                          # flat quarter-turns per cycle (each advances 2)
H = N*P; F = 2*M; D = H + F
V = 4.0                         # car horizontal speed (units/s)
L = 2*P                         # wheelbase
T = D / V                       # loop length (s)
XF0 = -19.3                     # front axle x at t=0 (on flat, before humps at x=0)
R2 = np.sqrt(2.0)
G = 9.81/0.3                    # 1 unit = 0.3 m (side 60 cm)

def wheel(x):
    """axle height y, cumulative quarter turns Q, road-section flag (1=hump)."""
    c = np.floor(x/D); xm = x - c*D; base = c*(N+M)
    if xm < H:
        k = np.floor(xm/P); u = xm-(k+0.5)*P
        return 0.0, base+0.5+k+(np.arctan(np.sinh(u))+np.pi/4)/(np.pi/2), 1
    xf = xm-H; j = np.round(xf/2); al = np.arccos(np.clip((xf-2*j)/R2,-1,1))
    return -R2+R2*np.sin(al), base+N+j+(3*np.pi/4-al)/(np.pi/2), 0

def road_y(x):
    c = np.floor(x/D); xm = x-c*D
    if xm < H:
        k = np.floor(xm/P); return -np.cosh(xm-(k+0.5)*P)
    return -R2

def rear(xf, yf):
    xr = xf-L
    for _ in range(30):
        yr = wheel(xr)[0]; xr = xf-np.sqrt(L*L-(yf-yr)**2)
    return xr, wheel(xr)[0]

def state(t):
    xf = XF0+V*t; yf, qf, sf = wheel(xf); xr, yr = rear(xf, yf)
    _, qr, sr = wheel(xr)
    return xf, yf, qf, sf, xr, yr, qr, sr

# --- glass on roof (body frame offset from axle midpoint)
GL = np.array([-0.2, 2.55])
def glass_pos(st):
    xf, yf, _, _, xr, yr, _, _ = st
    mx, my = (xf+xr)/2, (yf+yr)/2; th = np.arctan2(yf-yr, xf-xr)
    c, s = np.cos(th), np.sin(th)
    return np.array([mx+c*GL[0]-s*GL[1], my+s*GL[0]+c*GL[1]]), th

# slosh: surface angle s (relative to glass), damped oscillator toward effective-gravity tilt
dt = 1/2000.; W0 = 2*np.pi*2.0; Z = 0.10; TAU = 0.015; GAIN = 1.4
ncyc = 3; nsteps = int(ncyc*T/dt)
s = 0.0; sv = 0.0; prev = None; pv = None; af = np.zeros(2)
rec_t = []; rec = []
for i in range(nsteps+1):
    t = i*dt - (ncyc-1)*T
    st = state(t); p, th = glass_pos(st)
    if prev is not None:
        v = (p-prev)/dt
        if pv is not None:
            a = (v-pv)/dt; af += (a-af)*(dt/TAU)
        pv = v
    prev = p
    eq = np.arctan2(-af[0], G+af[1]) - th
    eq = 0.36*np.tanh(GAIN*eq/0.36)
    sa = -W0*W0*(s-eq) - 2*Z*W0*sv
    sv += sa*dt; s += sv*dt; s = 0.42*np.tanh(s/0.42)
    if t >= -1e-9 and i % 20 == 0:       # store at 100 Hz for the final cycle
        rec_t.append(t); rec.append((s, sv, af[1]))
rec = np.array(rec)

FPS = 30; nf = int(round(T*FPS))
frames = []; events = []
lastq = None
for f in range(nf+1):
    t = f/FPS; st = state(t); p, th = glass_pos(st)
    sl = np.interp(t, rec_t, rec[:, 0]); slv = np.interp(t, rec_t, rec[:, 1])
    frames.append([round(v, 6) for v in (st[0], st[1], st[2], st[3], st[4], st[5], st[6], st[7], th, sl, slv)])
# impacts (face slaps) on flat: integer crossings of Q while not on hump
tt = np.arange(0, T, 1/4000.)
for w in (0, 1):
    q0 = None
    for t in tt:
        st = state(t); q = st[2] if w == 0 else st[6]; on = st[3] if w == 0 else st[7]
        if q0 is not None and np.floor(q) > np.floor(q0) and not on:
            events.append({'t': round(float(t), 4), 'w': w})
        q0 = q
events.sort(key=lambda e: e['t'])

# --- verification
xs = np.linspace(0, H, 20001)
dev = max(abs(wheel(x)[0]) for x in xs)
# rolling w/o slip check: arc length of one hump == side length 2
u = np.linspace(-P/2, P/2, 200001); arc = np.trapezoid(np.cosh(u), u)
# square never penetrates road: min distance check for sampled positions
pen = 0.0
for x in np.linspace(0.3, H-0.3, 400):
    y, q, _ = wheel(x); a = -q*np.pi/2
    for sx in np.linspace(-1, 1, 41):
        for (lx, ly) in [(sx, -1), (sx, 1), (-1, sx), (1, sx)]:
            wx = x+np.cos(a)*lx-np.sin(a)*ly; wy = y+np.sin(a)*lx+np.cos(a)*ly
            pen = max(pen, road_y(wx)-wy)
flat_range = [min(f[1] for f in frames if not f[3]), max(f[1] for f in frames if not f[3])]
info = dict(P=P, N=N, M=M, H=H, F=F, D=D, V=V, L=L, T=T, XF0=XF0, FPS=FPS, G=G, GL=list(GL),
            axle_dev_on_humps=dev, hump_arc=arc, max_penetration=pen, flat_axle_range=flat_range,
            slosh_max_flat=float(np.abs(rec[:, 0]).max()))
print(json.dumps(info, indent=1))
json.dump(dict(info=info, frames=frames, events=events), open('data.json', 'w'))
print('frames', len(frames), 'impacts', len(events))
