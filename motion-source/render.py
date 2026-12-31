"""Motion studies built from the original artwork in ./frames.
  python motion-source/render.py sheet            contact sheets to check timing
  python motion-source/render.py render [name..]  MP4 + poster into public/motion
Every clip lifts regions off a clean background plate, animates them in, and
settles on the untouched original design. Portraits only move as whole layers."""
import sys, os, subprocess, math
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'public', 'motion'); FPS = 30
FONT = 'C:/Windows/Fonts/'; UF = os.path.expanduser('~/AppData/Local/Microsoft/Windows/Fonts/')

load = lambda n: np.array(Image.open(f'{HERE}/frames/{n}.png').convert('RGB')).astype(np.float32)
clamp = lambda x: max(0., min(1., x))
P = lambda t, a, d: clamp((t - a) / d)
out = lambda x: 1 - (1 - x) ** 4
io = lambda x: 4*x**3 if x < .5 else 1 - (-2*x + 2)**3 / 2
back = lambda x, k=1.7: 1 + (k+1)*(x-1)**3 + k*(x-1)**2

def poly(shape, pts):
    m = np.zeros(shape[:2], np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 255, cv2.LINE_AA); return m.astype(np.float32)/255
def disc(shape, c, r):
    m = np.zeros(shape[:2], np.uint8); cv2.circle(m, (int(c[0]*8), int(c[1]*8)), int(r*8), 255, -1, cv2.LINE_AA, 3); return m.astype(np.float32)/255
def matte(img, plate, lo=16, hi=48, fill=True):
    a = np.clip((np.abs(img - plate).max(2) - lo) / (hi - lo), 0, 1)
    if fill:
        b = np.pad((a > .35).astype(np.uint8), 1); f = b.copy(); cv2.floodFill(f, None, (0, 0), 2); a[(f == 0)[1:-1, 1:-1]] = 1
    return a
def inpaint(img, mask, r=9):
    k = 4; h, w = mask.shape; m = cv2.dilate((mask > .02).astype(np.uint8), np.ones((r, r), np.uint8))
    s = cv2.resize(img, (w//k, h//k), interpolation=cv2.INTER_AREA).clip(0, 255).astype(np.uint8)
    ms = (cv2.resize(m*255, (w//k, h//k), interpolation=cv2.INTER_LINEAR) > 0).astype(np.uint8)
    f = cv2.GaussianBlur(cv2.inpaint(s, ms, 5, cv2.INPAINT_TELEA), (0, 0), 3); f = cv2.resize(f, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)[..., None]; return img*(1-a) + f*a

class L:
    def __init__(s, img, a, box):
        h, w = a.shape; x0, y0, x1, y1 = [int(v) for v in box]; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
        s.x, s.y = x0, y0; s.a = a[y0:y1, x0:x1].astype(np.float32).copy(); s.rgb = img[y0:y1, x0:x1]*s.a[..., None]; s.h, s.w = s.a.shape
        s.c = (x0 + s.w/2, y0 + s.h/2)
    def draw(s, cv, dx=0, dy=0, sc=1, rot=0, o=1, wipe=None, mask=None, clip=None, sy=None, about=None):
        if o <= 0 or sc <= 0: return
        rgb, a = s.rgb, s.a
        if wipe is not None:
            e = wipe*(s.w + 30); g = np.clip((e - np.arange(s.w))/30, 0, 1)[None].astype(np.float32); rgb, a = rgb*g[..., None], a*g
        if mask is not None: rgb, a = rgb*mask[..., None], a*mask
        H, W = cv.shape[:2]; cx, cy = about or s.c; sy = sc if sy is None else sy; th = math.radians(rot); co, si = math.cos(th), math.sin(th)
        A = np.array([[co*sc, -si*sy], [si*sc, co*sy]]); p = np.array([cx + dx, cy + dy]) - A @ np.array([cx - s.x, cy - s.y])
        cs = np.array([[0, 0], [s.w, 0], [0, s.h], [s.w, s.h]]) @ A.T + p
        x0, y0 = np.floor(cs.min(0)).astype(int) - 1; x1, y1 = np.ceil(cs.max(0)).astype(int) + 1
        if clip: x0, y0, x1, y1 = max(x0, clip[0]), max(y0, clip[1]), min(x1, clip[2]), min(y1, clip[3])
        x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(W, int(x1)), min(H, int(y1))
        if x1 <= x0 or y1 <= y0: return
        M = np.hstack([A, (p - [x0, y0])[:, None]]).astype(np.float32); sz = (x1-x0, y1-y0)
        r = cv2.warpAffine(rgb, M, sz, flags=cv2.INTER_LINEAR); al = cv2.warpAffine(a, M, sz, flags=cv2.INTER_LINEAR)
        d = cv[y0:y1, x0:x1]; d *= (1 - al*o)[..., None]; d += r*o
    def rise(s, cv, p, frm=1):           # text rising from behind its own baseline
        if p > 0: s.draw(cv, dy=(1-out(p))*(s.h+6)*frm, clip=(0, s.y-4, 9999, s.y+s.h+4))
    def pop(s, cv, p, rot=0, k=1.7):
        if p > 0: s.draw(cv, sc=max(.01, back(p, k)), rot=rot*(1-out(p)), o=clamp(p*5))
    def angle(s, c, p, start=-90):       # clockwise radial reveal mask
        yy, xx = np.mgrid[0:s.h, 0:s.w]; an = (np.degrees(np.arctan2(yy+s.y-c[1], xx+s.x-c[0])) - start) % 360
        return np.clip((p*364 - an)/4, 0, 1).astype(np.float32)
def settle(cv, img, p):
    if p > 0: cv *= 1-p; cv += img*p
def solid(w, h, c): return np.full((h, w, 3), c, np.float32)
def grid(img, plate, boxes, **k):
    a = matte(img, plate, **k); return {n: L(img, a, b) for n, b in boxes.items()}
def panel(cv, c, p, slant=220):          # diagonal colour wipe, left to right
    if p <= 0: return
    H, W = cv.shape[:2]; x = io(p)*(W+slant*2) - slant; m = poly(cv.shape, [(-slant*3, 0), (x+slant/2, 0), (x-slant/2, H), (-slant*3, H)])[..., None]
    cv *= 1-m; cv += np.array(c, np.float32)*m
OR, RD, GR, YE, PU, PK = (247, 148, 29), (200, 24, 32), (0, 104, 56), (253, 190, 20), (124, 40, 126), (236, 24, 110)

# ---------------------------------------------------------------- AMACE
def amace_parts():
    src = load('amacelogo'); im = solid(1280, 720, 255); im[122:597, 204:1080] = src[288:763, 188:1064]; white = solid(1280, 720, 255)
    T = lambda pts: [(x+16, y-166) for x, y in pts]
    a = matte(im, white, 8, 40); sh = im.shape
    africa = poly(sh, T([(262,440),(328,360),(392,350),(449,394),(512,394),(562,456),(594,494),(622,515),(604,562),(576,584),(588,684),(532,699),(498,744),(478,756),(448,744),(420,690),(432,648),(414,650),(400,600),(395,552),(370,539),(290,540),(264,500)]))
    mic = poly(sh, T([(255,440),(330,355),(395,345),(452,396),(412,462),(370,541),(288,543),(262,505)])); film = poly(sh, T([(415,650),(455,632),(520,600),(572,582),(592,590),(592,690),(490,760),(440,748),(415,692)]))*africa
    mic *= africa*(1-film); mask = africa*(1-mic)*(1-film); full = np.maximum(a, africa)
    B = (200, 122, 716, 600); lay = {'splat': L(im, a*(1-africa), B), 'mic': L(im, mic, T([(255,345)])[0]+T([(455,545)])[0]), 'mask': L(im, mask, T([(365,390)])[0]+T([(625,655)])[0]), 'film': L(im, film, T([(412,578)])[0]+T([(595,762)])[0]), 'icon': L(im, full, B)}
    for n, (y0, y1) in dict(africa=(360,406), music=(410,549), art=(556,622), exh=(628,666), lus=(670,732)).items(): lay[n] = L(im, a, (726, y0-166, 1076, y1-166))
    return im, lay
def splash(l, c, p):
    yy, xx = np.mgrid[0:l.h, 0:l.w].astype(np.float32); dx, dy = xx+l.x-c[0], yy+l.y-c[1]; r = np.hypot(dx, dy); th = np.arctan2(dy, dx)
    return np.clip((p*330*(1+.22*np.sin(th*7+1)+.14*np.sin(th*13)) - r)/26, 0, 1).astype(np.float32)
def amace_logo():
    im, l = amace_parts(); c = (460, 372); D = 7
    def f(t):
        cv = solid(1280, 720, OR)
        for i, col in enumerate([GR, RD, YE, (255, 255, 255)]): panel(cv, col, P(t, .05+i*.2, .75))
        p = out(P(t, 1.05, .7))
        if p > 0: l['splat'].draw(cv, sc=.55+.45*p, rot=-14*(1-p), mask=splash(l['splat'], c, p), about=c)
        for n, s, r in (('mic', 1.0, -30), ('mask', 1.14, 24), ('film', 1.28, 40)): l[n].pop(cv, P(t, s, .55), r)
        for i, n in enumerate(['africa', 'music', 'art', 'exh', 'lus']): l[n].rise(cv, P(t, 1.45+i*.1, .65))
        settle(cv, im, P(t, 2.5, .2)*(t < 5.3))
        if 2.7 < t < 5.4:                  # slow push while the logo holds
            s = 1+.035*math.sin(math.pi*P(t, 2.7, 2.7)); cv[:] = cv2.warpAffine(cv, np.float32([[s, 0, 640*(1-s)], [0, s, 360*(1-s)]]), (1280, 720), borderValue=(255,)*3)
        for i, col in enumerate([PU, PK, OR]): panel(cv, col, P(t, 5.7+i*.17, .8))
        return cv
    return f, D, 4
def amace_type():
    W = 900; fn = ImageFont.truetype(FONT+'x' if 0 else next(p for d in (UF, FONT) for p in [d+'BebasNeue-Bold.ttf'] if os.path.exists(p)), 330)
    sc = [('MUSIC', OR, (20, 20, 20)), ('ART', RD, (255, 255, 255)), ('CULTURE', GR, YE), ('LUSAKA', YE, PU)]; strips = []
    for w, bg, fg in sc:
        ln = int(fn.getlength(w)+70); im = Image.new('RGB', (ln, 300), bg); ImageDraw.Draw(im).text((35, 150), w, fill=fg, font=fn, anchor='lm'); a = np.array(im).astype(np.float32); strips.append(np.tile(a, (1, 2+(W*2)//ln, 1)) if 1 else a)
    lens = [int(fn.getlength(w)+70) for w, *_ in sc]; S = 1.5; D = S*4
    def scene(i, u):                       # u: seconds since the scene started
        cv = np.zeros((W, W, 3), np.float32)
        for r in range(3):
            o = int((u*260*(1 if r % 2 else -1) + r*170) % lens[i]); s = strips[i][:, o:o+W]
            cv[r*300:r*300+300] = s if r == 1 else s*.0+np.array(sc[i][1])*.0+s
        return cv
    def f(t):
        t %= D; i = int(t//S); u = t-i*S; cv = scene(i, u)
        if u > S-.45:                      # next scene slides in, one row after another
            n = scene((i+1) % 4, u-S)
            for r in range(3):
                x = int(W*io(P(u, S-.45+r*.07, .31)))
                if x: 
                    y = slice(r*300, r*300+300)
                    if r % 2: cv[y, :x] = n[y, W-x:]
                    else: cv[y, W-x:] = n[y, :x]
        return cv
    return f, D, .7
def skyline_strip():
    im = load('register'); s = im[468:624, 20:829]; a = matte(s, solid(809, 156, (240, 240, 242)), 26, 60, False); return s, a
def amace_skyline():
    W = 900; s, a = skyline_strip(); k = 1.75; w2, h2 = 1416, int(156*k); s = cv2.resize(s, (w2, h2), interpolation=cv2.INTER_CUBIC); a = cv2.resize(a, (w2, h2)); D = 8
    s2, a2 = np.tile(s, (1, 2, 1)), np.tile(a, (1, 2)); im, l = amace_parts(); ic = l['icon']; spl = l['splat']
    def f(t):
        u = t/D; cv = solid(W, W, np.array(YE)*(.5+.5*math.cos(2*math.pi*u)) + np.array(OR)*(.5-.5*math.cos(2*math.pi*u)))
        up = out(P(t, .2, 1.5))-io(P(t, 6.6, 1.2)); cy = 1130-760*up; c = (450, cy)
        yy, xx = np.mgrid[0:W, 0:W]; an = np.arctan2(yy-cy, xx-450); rays = (np.sin(an*14+2*math.pi*u*2) > 0)*22.*up; cv += rays[..., None].astype(np.float32)
        m = disc(cv.shape, c, 318)[..., None]; cv *= 1-m; cv += 255*m
        for q in (ic,): q.draw(cv, dx=450-458, dy=cy-q.c[1], sc=1.02+.02*math.sin(4*math.pi*u), rot=3*math.sin(2*math.pi*u))
        o = int(u*w2) % w2; st, at = s2[:, o:o+W], a2[:, o:o+W, None]; r = cv[W-h2:]; r *= 1-at; r += st*at
        return cv
    return f, D, 3.5
def amace_concert():
    im = load('concert'); H, W = im.shape[:2]; c = (1000, 328)
    head = poly(im.shape, [(880,190),(893,130),(908,60),(945,14),(1010,8),(1065,22),(1095,60),(1110,130),(1125,190),(900,190)]); hd = poly(im.shape, [(804,180),(818,156),(836,162),(848,155),(866,163),(868,214),(904,194),(930,204),(926,220),(884,275),(872,320),(818,335),(806,260)]); head = np.maximum(head, hd)
    ring = np.clip(disc(im.shape, c, 300)-disc(im.shape, c, 197), 0, 1)*(1-head); box = poly(im.shape, [(0, 14), (770, 14), (770, 90), (716, 90), (716, 548), (0, 548)])
    base = im.copy(); base[575:, 890:1110] = im[575:, 510:730]
    flat = cv2.GaussianBlur(cv2.medianBlur(im.astype(np.uint8), 5).astype(np.float32), (0, 0), 1); g = solid(W, H, (241, 241, 243))
    ta = matte(im, g, 26, 60); m = np.maximum(ta*box, np.maximum(disc(im.shape, c, 292)*(np.mgrid[0:H, 0:W][0] < 575), head*(ta > 0))); m[575:] = 0
    plate = inpaint(base, np.maximum(m, 0), 7); sky = L(base, matte(base, g, 26, 60, False), (0, 578, W, H)); under = plate.copy(); under[575:] = plate[485:575][::-1][:89]; ramp = np.clip((np.arange(W)-560)/220, 0, 1)[None, :, None].astype(np.float32); under = under*(1-ramp)+np.array((241, 241, 243), np.float32)*ramp
    yy, xx = np.mgrid[0:H, 0:W]; keep = np.where((yy < 210) & (xx < 940), matte(im, g, 40, 80, False), 1)   # no white sliver beside the hand
    keep = keep*(1-((yy > 572) & (im[..., 1] < im[..., 2]-8)))                                          # no skyline stuck to the bottom drum
    dr = L(im, matte(im, np.where(yy[..., None] >= 575, base, g), 26, 60)*ring*keep.astype(np.float32), (690, 20, 1258, 640))
    who = L(im, np.maximum(disc(im.shape, c, 198), np.maximum(head*ta, hd*ta)), (795, 0, 1205, 530))
    B = dict(logos=(170,16,765,88), amace=(38,96,325,248), theme=(60,250,345,278), aa=(50,298,356,346), M=(46,349,127,472), U=(127,349,191,472), S=(191,349,242,472), clef=(242,344,300,489), C=(300,349,356,472), conc=(42,491,350,544), div=(383,118,393,548), perf=(406,164,674,203), name=(398,208,708,343), cal=(412,358,462,410), date=(465,356,622,411), pin=(414,432,450,480), ven=(467,436,646,495), tags=(404,510,714,538), rule=(44,474,242,488))
    l = {n: L(im, ta, b) for n, b in B.items()}; D = 7
    def f(t):
        cv = under.copy(); q = io(P(t, 6.35, .55)); sky.draw(cv, dy=100*(1-out(P(t, .1, .7)))+100*q)
        if t < 6.95:
            k = 1-q; b = 1+abs(math.sin(max(0, t-2.6)*math.pi*2))*.022*P(t, 2.6, .3)*(1-P(t, 5.8, .4))
            p = P(t, .45, .75)
            if p > 0: dr.draw(cv, sc=max(.02, back(p, 1.3))*max(.02, k)*b, rot=-150*(1-out(p))+80*q, about=c)
            if p > 0: who.draw(cv, sc=max(.02, back(p, 1.3))*max(.02, k)*b, about=c)
            o = 1-P(t, 6.3, .35); l['logos'].draw(cv, dy=-20*(1-out(P(t, .5, .6))), o=P(t, .5, .4)*o); 
            if o == 1:
                l['amace'].pop(cv, P(t, .6, .6), -10); l['theme'].draw(cv, wipe=out(P(t, .9, .7))); l['aa'].rise(cv, P(t, 1.0, .6))
                for i, n in enumerate(['M', 'U', 'S', 'clef', 'C']):
                    h = -13*abs(math.sin((t-2.6)*math.pi*2+i*.9))*P(t, 2.6, .3)*(1-P(t, 5.6, .5)); p = P(t, 1.1+i*.08, .55)
                    if p > 0: l[n].draw(cv, dy=h-150*(1-back(p, 1.4)), o=clamp(p*4))
                l['rule'].draw(cv, wipe=out(P(t, 1.5, .5))); l['conc'].rise(cv, P(t, 1.5, .6)); l['div'].draw(cv, o=P(t, 1.3, .5)); l['perf'].draw(cv, dx=-60*(1-out(P(t, 1.5, .6))), o=P(t, 1.5, .3))
                p = P(t, 1.75, .4); l['name'].draw(cv, sc=1+.9*(1-out(p)), rot=-5*(1-out(p)), o=clamp(p*3))
                l['cal'].pop(cv, P(t, 2.0, .5)); l['date'].draw(cv, wipe=out(P(t, 2.05, .6))); l['pin'].pop(cv, P(t, 2.15, .5)); l['ven'].draw(cv, wipe=out(P(t, 2.2, .6))); l['tags'].draw(cv, wipe=out(P(t, 2.35, .6)))
            else:
                w = np.concatenate
                for n in B:
                    if n != 'logos': l[n].draw(cv, dx=-50*(1-o), o=o)
        return cv
    return f, D, 4.6
def amace_register():
    im = load('register'); H, W = im.shape[:2]; k = .6211; g = solid(W, H, (240, 240, 242)); s, a = skyline_strip(); sky = L(np.tile(s, (1, 3, 1)), np.tile(a, (1, 3)), (0, 0, 9999, 999)); sky.x, sky.y = -789, 468; sky.c = (0, 546)
    ph = poly(im.shape, [(x*k, y*k) for x, y in [(2090,124),(2340,124),(2366,150),(2368,382),(2402,366),(2440,470),(2482,560),(2487,760),(2470,860),(2497,945),(2120,945),(2070,760),(2050,725),(2012,685),(2005,560),(2008,440),(2058,405),(2058,150)]])
    ta = matte(im, g, 24, 58); spm = poly(im.shape, [(1070,55),(1600,55),(1600,560),(1250,560),(1250,330),(1070,300)])*(1-ph)*(1-poly(im.shape, [(1150,300),(1252,300),(1252,408),(1150,408)]))
    allm = np.maximum(ta, np.maximum(ph, spm*(matte(im, g, 9, 20, False) > 0))); allm[468:] = 1; plate = inpaint(im, allm, 9); plate[468:] = plate[312:468][::-1]
    sp = L(im, matte(im, g, 12, 40)*spm, (1070, 40, 1600, 565)); phone = L(im, ph, (1235, 70, 1560, 590))
    cur = poly(im.shape, [(x*k, y*k) for x, y in [(1862,494),(1965,494),(1965,556),(2010,585),(2010,650),(1950,650),(1895,600),(1893,575),(1862,590)]])
    red = (204, 50, 54); bt = im.copy(); bt[cur > .01] = red; ba = np.zeros((H, W), np.float32); ba[314:365, 609:1192] = 1
    btn = L(bt, ba, (609, 314, 1192, 365)); hand = L(im, cur*matte(np.where(np.abs(im-red).max(2, keepdims=True) < 60, g, im), g, 20, 60), (1155, 305, 1250, 405))
    l = {n: L(im, ta, b) for n, b in dict(logos=(300,8,1130,104), icon=(146,122,380,348), txt=(388,155,556,338), date=(222,352,445,389), ven=(225,394,540,446), reg=(605,245,1000,308), tags=(605,384,978,411), soc=(603,420,1222,446)).items()}; D = 7; pc = (1385, 330)
    def f(t):
        cv = plate.copy(); q = io(P(t, 6.3, .6)); o = 1-P(t, 6.25, .4)
        p = out(P(t, .5, .9))
        if p > 0: sp.draw(cv, sc=(.35+.65*p), rot=-20*(1-p), o=clamp(p*3)*(1-q), about=pc)
        phone.draw(cv, dy=590*(1-out(P(t, .35, .95)))+590*q+5*math.sin(max(0, t-1.4)*1.8)*P(t, 1.4, .5), rot=9*(1-out(P(t, .35, .95))))
        sky.draw(cv, dx=0, dy=170*(1-out(P(t, .1, .8)))+170*q)
        l['logos'].draw(cv, dy=-24*(1-out(P(t, .6, .6))), o=P(t, .6, .4)*o)
        if o == 1:
            l['icon'].pop(cv, P(t, .7, .6), -18); l['txt'].draw(cv, wipe=out(P(t, .95, .7)))
        else: l['icon'].draw(cv, o=o); l['txt'].draw(cv, o=o)
        for i, n in enumerate(['date', 'ven']): l[n].draw(cv, dx=-50*(1-out(P(t, 1.2+i*.12, .6))), o=P(t, 1.2+i*.12, .4)*o)
        if o == 1: l['reg'].rise(cv, P(t, 1.3, .6))
        else: l['reg'].draw(cv, o=o)
        tap = sum(math.sin(math.pi*P(t, s, .26)) for s in (3.1, 4.5)); btn.draw(cv, wipe=io(P(t, 1.55, .6)), sc=1-.03*tap, o=o)
        for s in (3.18, 4.58):             # ripple from the tap
            r = P(t, s, .55)
            if 0 < r < 1:
                m = np.zeros((H, W), np.uint8); cv2.circle(m, (1186, 338), int(14+80*out(r)), 255, 3, cv2.LINE_AA); m = (m/255.*(1-r))[..., None].astype(np.float32); cv *= 1-m; cv += np.array(red, np.float32)*m
        p = out(P(t, 2.2, .7)); hand.draw(cv, dx=150*(1-p)+120*q, dy=170*(1-p)+120*q, sc=1-.14*tap, o=clamp(p*4)*o)
        l['tags'].draw(cv, wipe=out(P(t, 1.9, .6)), o=o); l['soc'].draw(cv, o=P(t, 2.1, .5)*o)
        return cv
    return f, D, 4

# ---------------------------------------------------------------- YouthConnekt
def youthconnekt():
    b = load('ycband'); W, H = 1280, 720; D = 6; org = np.array((242, 91, 44), np.float32); grn = np.array((17, 97, 76), np.float32)
    ys = np.where((np.abs(b[:, 700]-org).max(1) < 40))[0]; top = [y for y in ys if y > 400][0]; bot = [y for y in ys if y > 400][-1]
    o = b[top+1:bot, 255:1099].copy(); g = b[bot+14:bot+130, 154:1191].copy(); o, g = cv2.resize(o, (640, 86)), cv2.resize(g, (786, 88)); tile = lambda a: np.tile(a, (1, 5, 1))
    O, G = tile(o), tile(g); lg = np.array(Image.open(f'{HERE}/frames/yclogo.png').convert('RGBA')).astype(np.float32); k = 1.45; lg = cv2.resize(lg, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC).clip(0, 255); h, w = lg.shape[:2]
    X, Y = (W-w)//2, (H-h)//2; im = solid(W, H, 255); a = np.zeros((H, W), np.float32); im[Y:Y+h, X:X+w] = lg[..., :3]; a[Y:Y+h, X:X+w] = lg[..., 3]/255
    R = lambda x0, y0, x1, y1: L(im, a, (X+x0*w, Y+y0*h, X+x1*w, Y+y1*h)); globe, vee, rib, af, su, gh = R(0,0,.225,.485), R(0,.485,.245,.8), R(.245,0,1,.87), R(.245,.55,.65,.77), R(.245,.77,.65,.905), R(.245,.905,.65,1)
    rib.a[int(.55*h):, :int(.40*w)] = 0; rib.rgb[int(.55*h):, :int(.40*w)] = 0
    def bands(cv, side, p, u):
        st = np.full((330, 1500, 3), 255., np.float32); y = 14
        for r, (s, L0) in enumerate([(G, 786), (O, 640), (G, 786)]):
            off = int((u*L0*(1 if r % 2 else -1)) % L0); st[y:y+s.shape[0]] = s[:, off:off+1500]; y += 104
        x = -1; ang = 48.83; th = math.radians(ang); A = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]]); c = np.array([1130, 150.] if side > 0 else [150, 570.]); n = np.array([math.sin(th), -math.cos(th)])*side
        c = c + n*420*(1-p); M = np.hstack([A, (c - A @ np.array([750, 163]))[:, None]]).astype(np.float32)
        al = cv2.warpAffine(np.ones(st.shape[:2], np.float32), M, (W, H)); r = cv2.warpAffine(st, M, (W, H)); cv *= 1-al[..., None]; cv += r
    def f(t):
        cv = solid(W, H, 255); u = t/D; e = io(P(t, 5.3, .65)); p = out(P(t, .05, .9))*(1-e); bands(cv, 1, p, u); bands(cv, -1, p, -u); q = 1-P(t, 5.2, .45)
        if q == 1:
            globe.pop(cv, P(t, .5, .65), -160); vee.draw(cv, dy=-60*(1-out(P(t, .8, .5))), o=P(t, .8, .25)); rib.draw(cv, wipe=io(P(t, .95, .75))); af.rise(cv, P(t, 1.4, .55)); su.rise(cv, P(t, 1.52, .55)); gh.rise(cv, P(t, 1.64, .5))
        else:
            for x in (globe, vee, rib, af, su, gh): x.draw(cv, sc=.9+.1*q, o=q, about=(640, 360))
        return cv
    return f, D, 3.5

# ---------------------------------------------------------------- Logos
def stillwaters():
    im = load('still'); W, H = 1280, 720; w = solid(W, H, 255); a = matte(im, w, 20, 160, False); c = (640, 430); D = 6.5
    l = {n: L(im, a, b) for n, b in dict(d1=(618,140,662,182), d2=(612,184,668,226), up=(490,226,790,348), txt=(436,349,844,447), tag=(436,448,844,482), low=(490,484,790,580)).items()}; rc = (640, 430)
    def f(t):
        cv = solid(W, H, 12); y = -40+470*P(t, .1, .5)**2
        if t < .6: 
            m = disc(cv.shape, (640, y), 19)[..., None]; cv += 243*m
        r = 780*io(P(t, .58, .9)); m = disc(cv.shape, c, r)[..., None] if t > .58 else 0
        if t > .58: cv = cv*(1-m)+255*m
        for i in range(3):                 # ripples
            p = P(t, .7+i*.22, 1.3)
            if 0 < p < 1:
                e = np.zeros((H, W), np.uint8); cv2.ellipse(e, c, (int(40+520*out(p)), int(14+190*out(p))), 0, 0, 360, 255, 2, cv2.LINE_AA); e = (e/255.*(1-p)*.45)[..., None].astype(np.float32); cv = cv*(1-e)
        if t > 1.1:
            p = io(P(t, 1.1, .9)); l['low'].draw(cv, mask=l['low'].angle((640, 440), p*.5+.001, 0)); l['up'].draw(cv, mask=np.maximum(l['up'].angle((640, 440), p*.3, 180), l['up'].angle((640, 440), 1, 180)*(p >= 1)) if p < 1 else None, wipe=None)
            l['txt'].rise(cv, P(t, 1.7, .75)); l['tag'].draw(cv, wipe=out(P(t, 2.1, .8)))
            for n, s, h in (('d2', 1.95, 60), ('d1', 2.08, 100)):
                p = P(t, s, .6); b = -7*math.sin((t-2.8)*2.6)*P(t, 2.8, .4)*(1-P(t, 5, .5)); l[n].draw(cv, dy=h*(1-back(p, 2.2))+(b if n == 'd1' else b*.4), o=clamp(p*4))
        if t > 5.5:
            m = disc(cv.shape, c, 800*io(P(t, 5.5, .95)))[..., None]; cv = cv*(1-m)+12*m
        return cv
    return f, D, 3.6
def asys():
    im = load('asys'); w = solid(1280, 720, 255); a = matte(im, w, 8, 50); red = np.clip((im[..., 0]-im[..., 2]-60)/60, 0, 1); mk = np.zeros_like(a); mk[186:428, 270:506] = 1; ink = matte(im, w, 8, 50, False)
    inner = poly(im.shape, [(300,258),(372,258),(420,240),(470,262),(490,320),(470,385),(430,392),(300,398)]); ten = L(im, np.where(inner > .5, np.maximum(red, matte(im, w, 8, 50)*(im.min(2) > 200)*1), red*ink)*mk, (270, 186, 506, 428)); teal = L(im, ink*mk*(1-red), (270, 186, 506, 428))
    l = {n: L(im, ink, b) for n, b in dict(aasu=(428,48,852,160), asys=(512,204,892,312), yr=(894,206,1006,312), sm=(512,314,1006,349), ln=(512,350,1006,362), th=(512,363,1010,416)).items()}
    ys = [432, 530, 612, 690, 720]; rows = [L(im, matte(im, w, 2, 22, False), (0, ys[i], 1280, ys[i+1])) for i in range(4)]; D = 6
    def f(t):
        cv = w.copy(); q = io(P(t, 5.2, .7)); o = 1-P(t, 5.15, .4)
        for i, r in enumerate(rows):
            p = out(P(t, .1+(3-i)*.12, .9)); s = 1 if i % 2 else -1
            r.draw(cv, dx=s*1280*(1-p)-s*1280*q)
        if o == 1:
            teal.pop(cv, P(t, .6, .65), -40); ten.pop(cv, P(t, .85, .6), 25); l['asys'].rise(cv, P(t, 1.05, .6))
            p = P(t, 1.3, .6); l['yr'].draw(cv, dy=-90*(1-back(p, 1.5)), o=clamp(p*4)); l['ln'].draw(cv, wipe=io(P(t, 1.5, .6))); l['sm'].draw(cv, wipe=out(P(t, 1.45, .7))); l['th'].draw(cv, wipe=out(P(t, 1.7, .8))); l['aasu'].draw(cv, dy=-24*(1-out(P(t, 1.8, .6))), o=P(t, 1.8, .4)); settle(cv, im, P(t, 2.7, .25))
        else:
            for x in [teal, ten]+list(l.values()): x.draw(cv, dy=-30*(1-o), o=o)
        return cv
    return f, D, 3.8
def kravinz():
    im = load('kravinz'); W, H = 1280, 720; bg = np.median(im[:100, :200].reshape(-1, 3), 0); g = solid(W, H, bg); a = matte(im, g, 26, 70, False)
    bowl = poly(im.shape, [(552,440),(560,420),(600,404),(630,380),(668,372),(700,364),(752,366),(800,388),(840,402),(884,424),(900,445),(896,490),(872,548),(880,580),(800,606),(640,606),(585,550),(560,496)]); 
    c, r = (642, 271), 135; oc = np.median(im[300:340, 700:740].reshape(-1, 3), 0); dk = disc(im.shape, c, r); near = (np.abs(im-oc).max(2) < 34)*(np.mgrid[0:H, 0:W][0] < 408); near = cv2.morphologyEx(near.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); bowl = cv2.GaussianBlur(bowl*(1-near), (0, 0), 1.2); hatp = poly(im.shape, [(496,190),(500,150),(528,118),(590,116),(640,150),(642,186),(606,200),(600,232),(528,240),(526,212)])
    non = np.clip((np.abs(im-oc).max(2)-40)/50, 0, 1); hat = np.where(dk > .5, matte(im, solid(W, H, oc), 40, 90)*hatp, a*hatp*np.clip((np.abs(im-oc).max(2)-50)/40, 0, 1)); disk_im = solid(W, H, oc); plateL = L(disk_im, dk, (500, 130, 784, 412))
    ink = non*dk*(1-hatp)*(1-bowl); word = L(im, ink, (508, 196, 774, 352)); smile = L(im, ink, (560, 352, 730, 400)); hatL = L(im, hat, (494, 112, 646, 242)); bow = L(im, bowl, (548, 358, 904, 610)); fork = L(im, a, (434, 140, 496, 402)); sp = im.copy(); sa = a*(1-bowl)*np.clip((70-np.abs(im-oc).max(2))/20, 0, 1); spoon = L(im, sa, (786, 140, 858, 381)); D = 6
    def f(t):
        cv = g.copy(); q = io(P(t, 5.3, .6)); k = max(.01, 1-q); p = P(t, .1, .65); o = 1-q
        if p > 0: plateL.draw(cv, sc=max(.01, back(p))*k)
        for x, s, d in ((fork, .5, -1), (spoon, .6, 1)):
            p = P(t, s, .7); sw = 3*math.sin((t-2.4)*4)*P(t, 2.4, .4)*(1-P(t, 4.9, .4)); x.draw(cv, dx=d*260*(1-back(p, 1.3)), rot=d*(200*(1-out(p))+sw), o=clamp(p*4)*o)
        word.draw(cv, wipe=io(P(t, 1.0, .9)), o=o, sc=k, about=c); smile.draw(cv, wipe=out(P(t, 1.6, .5)), o=o, sc=k, about=c)
        p = P(t, 1.2, .6); hatL.draw(cv, dy=-260*(1-back(p, 1.2)), rot=-26*(1-out(p)), o=clamp(p*4)*o)
        p = P(t, 1.5, .75); bow.draw(cv, dy=330*(1-back(p, 1.2))+360*q, o=1 if p > 0 else 0)
        if 2.2 < t < 5.3:                  # steam
            for i in range(3):
                u = ((t-2.2)*.42+i/3) % 1; e = np.zeros((H, W), np.uint8); pts = [(int(690+i*42+10*math.sin(v*.09+t*2+i)), int(372-u*110-v)) for v in range(0, 56, 4)]; cv2.polylines(e, [np.array(pts)], False, 255, 7, cv2.LINE_AA)
                e = cv2.GaussianBlur(e, (0, 0), 6)/255.*math.sin(math.pi*u)*.55*P(t, 2.2, .5)*(1-P(t, 4.8, .5)); e = e[..., None].astype(np.float32); cv = cv*(1-e)+255*e
        return cv
    return f, D, 3.6
def ododoc():
    im = load('ododoc'); W, H = 1280, 720; bg = np.median(im[:100, :200].reshape(-1, 3), 0); g = solid(W, H, bg); a = matte(im, g, 14, 60, False); c, R = (632, 272), 130
    yy, xx = np.mgrid[0:H, 0:W]; rr = np.hypot(xx-c[0], yy-c[1]); fig = np.clip(((rr < 97) | ((np.abs(xx-c[0]-2) < 24) & (yy > c[1]+80) & (rr < 116)))*1., 0, 1).astype(np.float32); fig[425:] = 0; ys2, _ = np.where(a[425:] > .5); y0 = 425+ys2.min()
    prof = (a[425:].max(1) > .5); gaps = [i+425 for i in range(1, len(prof)) if prof[i] and not prof[i-1]]+[600]; ring = L(im, a*(1-fig)*(yy < 424), (0, 60, W, 424)); fg = L(im, a*fig, (c[0]-R, c[1]-R, c[0]+R, c[1]+R+4))
    rowsb = [(gaps[i]-3, gaps[i+1]-3) for i in range(len(gaps)-1)]; txt = [L(im, a, (380, r0, 920, r1)) for r0, r1 in rowsb]; D = 6
    rng = np.random.default_rng(4); pt = rng.random((46, 4))
    def f(t):
        cv = g.copy(); q = io(P(t, 5.3, .6)); o = 1-q
        for x, y, z, s in pt:              # drifting gold dust
            u = (t/D*(1 if s < .5 else 2)+z) % 1; b = math.sin(math.pi*u)*.5; m = (int(x*W), int((y*1.2-u*.18)*H))
            if 0 <= m[1] < H: cv2.circle(cv, m, 1+int(s*2), tuple(float(v) for v in bg+(np.array((214, 170, 80))-bg)*b), -1, cv2.LINE_AA)
        p = io(P(t, .15, 1.2))
        if p > 0: ring.draw(cv, mask=ring.angle(c, p, 60) if p < 1 else None, o=o)
        p = P(t, .85, .9); fg.draw(cv, dy=90*(1-out(p)), sy=.4+.6*out(p) if p < 1 else 1, sc=1, o=clamp(p*2.5)*o, about=(c[0], c[1]+R))
        for i, x in enumerate(txt):
            if i == 0 and o == 1: x.rise(cv, P(t, 1.35, .7))
            else: x.draw(cv, wipe=out(P(t, 1.5+i*.18, .8)), o=o)
        s = P(t, 2.7, 1.1)
        if 0 < s < 1:                      # light sweep across the gold only
            b = np.exp(-((xx+yy*.5-(300+s*950))/46.)**2)*150; cv += (b*a)[..., None].astype(np.float32)*np.array((1, .92, .7), np.float32)
        return np.clip(cv, 0, 255)
    return f, D, 3.9

# ---------------------------------------------------------------- Flyers
def teranga():
    im = load('teranga'); W = 1000; oc = np.median(im[560:640, 40:200].reshape(-1, 3), 0); g = solid(W, W, oc); a = matte(im, g, 46, 100, False)
    tray = poly(im.shape, [(690,478),(735,482),(1000,628),(1000,1000),(845,1000),(552,808),(528,770),(530,728)]); r1 = poly(im.shape, [(860,395),(1000,395),(1000,624),(860,552)])*(1-tray); r2 = poly(im.shape, [(462,835),(590,832),(850,1000),(462,1000)])*(1-tray)
    f0 = matte(im, g, 60, 110); food = np.maximum(tray, np.maximum(r1, r2)*f0); B = dict(logo=(380,16,596,212), we=(290,244,682,304), bolt=(126,308,362,494), amp=(396,366,466,438), glovo=(482,322,870,460), order=(68,671,271,733), ph=(62,742,328,838), soc=(66,846,332,968)); m = food.copy()
    for b in B.values(): m[b[1]:b[3], b[0]:b[2]] = np.maximum(m[b[1]:b[3], b[0]:b[2]], (np.abs(im-oc).max(2) > 38)[b[1]:b[3], b[0]:b[2]])
    m = cv2.dilate(m, np.ones((21, 21))); m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]; plate = im*(1-m)+g*m; l = {n: L(im, a, b) for n, b in B.items()}; l['order'].a[:] = 1; l['order'].rgb = im[671:733, 68:271]; T = L(im, tray, (520, 470, 1000, 1000)); V1 = L(im, r1*f0, (856, 390, 1000, 628)); V2 = L(im, r2*f0, (460, 830, 852, 1000)); D = 6.5
    def f(t):
        cv = plate.copy(); q = io(P(t, 5.8, .6)); o = 1-P(t, 5.75, .4); fl = 7*math.sin((t-2)*2.2)*P(t, 2, .5)*(1-P(t, 5.2, .5))
        p = P(t, .1, 1.0); T.draw(cv, dx=560*(1-back(p, .9))+620*q, dy=480*(1-back(p, .9))+520*q, rot=70*(1-out(p))+30*q, about=(800, 780))
        for v, s, d in ((V1, .75, (30, -30)), (V2, .9, (-30, 30))): p = P(t, s, .6); v.draw(cv, sc=max(.01, back(p, 2))*max(.01, 1-q), dy=fl if v is V1 else -fl*.6, rot=(1-out(p))*60, o=clamp(p*4))
        if o == 1:
            l['logo'].draw(cv, wipe=io(P(t, .5, .9))); l['we'].rise(cv, P(t, .95, .55)); l['bolt'].pop(cv, P(t, 1.2, .55), -12); l['amp'].pop(cv, P(t, 1.45, .5), 90); l['glovo'].pop(cv, P(t, 1.6, .55), 8)
            b = 1+.05*math.sin(max(0, t-3)*5)**2*P(t, 3, .2)*(1-P(t, 5, .5)); p = P(t, 1.95, .5); l['order'].draw(cv, sc=max(.01, back(p))*b, o=clamp(p*4)); l['ph'].draw(cv, wipe=out(P(t, 2.15, .6))); l['soc'].draw(cv, wipe=out(P(t, 2.35, .7)))
        else:
            for x in l.values(): x.draw(cv, dx=-40*(1-o), o=o)
        return cv
    return f, D, 3.8
def grasag():
    im = load('grasag'); W = 1000; B = dict(logos=(82,204,612,262), lv=(88,288,612,322), corp=(82,326,614,418), din=(76,420,616,560), aw=(80,562,612,676), ant=(82,682,590,880)); bl = cv2.medianBlur(im.astype(np.uint8), 5).astype(np.float32); loc = cv2.GaussianBlur(cv2.erode(bl, np.ones((25, 25))), (0, 0), 14)
    d = (im-loc)[..., 1]; a = np.clip((d-26)/34, 0, 1); m = np.zeros_like(a)
    for b in B.values(): m[b[1]:b[3], b[0]:b[2]] = a[b[1]:b[3], b[0]:b[2]]
    plate = inpaint(im, m, 13); l = {n: L(im, m, b) for n, b in B.items()}; yy, xx = np.mgrid[0:W, 0:W].astype(np.float32); gold = np.clip((im[..., 1]-70)/90, 0, 1)*(xx > 610); pt = np.random.default_rng(7).random((70, 4)); D = 7
    def f(t):
        cv = plate.copy(); o = 1-P(t, 6.1, .5)
        l['logos'].draw(cv, o=P(t, 1.0, .6)*o); l['lv'].draw(cv, wipe=out(P(t, 1.1, .8)), o=o)
        for i, n in enumerate(['corp', 'din', 'aw']):
            if o == 1: l[n].rise(cv, P(t, 1.3+i*.18, .8))
            else: l[n].draw(cv, o=o)
        l['ant'].draw(cv, wipe=io(P(t, 2.1, 1.2)), o=o); settle(cv, im, P(t, 3.4, .3)*(o == 1)) 
        s = P(t, 3.3, 1.3)
        for s, area in ((P(t, .7, 1.4), gold), (P(t, 3.5, 1.4), np.maximum(gold, m))):
            if 0 < s < 1: cv += (np.exp(-((xx+yy*.45-(s*1900-150))/60.)**2)*130*area)[..., None]*np.array((1, .9, .62), np.float32)
        glow = np.zeros((W, W), np.float32)
        for x, y, z, k in pt:
            u = (t/D*(1 if k < .6 else 2)+z) % 1; q = (int((x+.03*math.sin(6.28*(u+z)))*W), int((1.1*y-u*.25+.1)*W))
            if 0 <= q[1] < W: cv2.circle(glow, q, 1+int(k*3), float(math.sin(math.pi*u)*.75), -1, cv2.LINE_AA)
        glow = cv2.GaussianBlur(glow, (0, 0), 1.3); cv += glow[..., None]*np.array((255, 200, 110), np.float32)
        lit = .12+.88*io(P(t, .1, 1.2))*(1-io(P(t, 6.3, .7))); s = 1+.045*(1-out(P(t, 0, 5)))*1.; cv = cv*lit
        return cv2.warpAffine(np.clip(cv, 0, 255), np.float32([[s, 0, 700*(1-s)], [0, s, 500*(1-s)]]), (W, W), borderMode=cv2.BORDER_REPLICATE)
    return f, D, 5.6

# ---------------------------------------------------------------- FIE 2023
NV, GO = (18, 26, 66), (247, 178, 45)
def sweep(cv, area, p, w=55):            # gold light passing over lit artwork
    if 0 < p < 1:
        H, W = area.shape; yy, xx = np.mgrid[0:H, 0:W]; cv += (np.exp(-((xx+yy*.45-(p*(W*1.7)-200))/w)**2)*120*area)[..., None]*np.array((1, .9, .62), np.float32)
def fie_logo():
    im = load('fielogo'); bg = np.median(im[:150].reshape(-1, 3), 0); a = matte(im, solid(1280, 720, bg), 14, 60, False); aw = poly(im.shape, [(581,345),(703,345),(703,384),(581,384)]); t = a*(1-aw); D = 7
    sl, sr = L(im, a, (262,185,428,490)), L(im, a, (856,185,1018,490)); fin, inn, ent = L(im, t, (436,196,860,284)), L(im, t, (436,284,860,352)), L(im, t, (436,352,860,446)); an = L(im, aw, (578,342,708,388)); conf = L(im, a, (436,448,846,478)); tag = L(im, a, (290,505,985,545))
    def f(t):
        cv = solid(1280, 720, NV); panel(cv, GO, P(t, .05, .75)); panel(cv, bg, P(t, .25, .75)); p = P(t, .8, .9); sw = 2.2*math.sin((t-1.7)*1.9)*P(t, 1.7, .5)*(1-P(t, 5, .4))
        if p > 0:
            for st, d in ((sl, 1), (sr, -1)): st.draw(cv, dx=d*300*(1-back(p, 1.1)), sc=max(.02, back(p, 1.1)), rot=-d*170*(1-out(p))+d*sw, o=clamp(p*4))
        for l, b in ((fin, 1.15), (inn, 1.27), (ent, 1.39)): l.rise(cv, P(t, b, .65))
        an.draw(cv, wipe=out(P(t, 1.75, .45))) if t > 1.75 else None; conf.draw(cv, wipe=out(P(t, 1.8, .7))); tag.draw(cv, wipe=io(P(t, 2.1, .9)))
        sweep(cv, a, P(t, 3.2, 1.3)); panel(cv, GO, P(t, 5.8, .8)); panel(cv, NV, P(t, 6.0, .8)); return cv
    return f, D, 3.1
def fie_poster(name, boxes, lo=16, hi=60, band=None):
    im = load(name); H, W = im.shape[:2]; m = np.zeros((H, W), np.float32)
    for x0, y0, x1, y1 in boxes.values(): m[y0:y1, x0:x1] = 1
    plate = inpaint(im, m, 5)
    if band: plate[band-2:] = plate[band-3]
    a = matte(im, plate, lo, hi, False); return im, plate, a, {n: L(im, a, b) for n, b in boxes.items()}
def fie_today():
    X = [165, 264, 409, 561, 707, 858, 932]; B = dict(par=(90,38,1000,110), logo=(112,156,502,346), theme=(518,165,1020,348), it=(452,404,618,486), hap=(294,498,786,594), today=(150,606,950,900))
    im, plate, a, l = fie_poster('fietoday', B, 12, 52, 957); W = 1080; ch = [L(im, a, (X[i], 606, X[i+1], 868)) for i in range(6)]; bar = L(im, np.ones((W, W), np.float32), (0, 957, W, W)); g = a*(np.mgrid[0:W, 0:W][0] > 600); D = 6.5
    def f(t):
        cv = plate.copy(); q = P(t, 5.7, .5); o = 1-q; bar.draw(cv, dy=126*(1-out(P(t, .2, .7)))+126*io(P(t, 5.7, .6)))
        l['par'].draw(cv, wipe=out(P(t, .3, .8)), o=o); l['logo'].draw(cv, sc=.9+.1*out(P(t, .35, .7)), o=P(t, .35, .4)*o); l['theme'].draw(cv, wipe=out(P(t, .7, .8)), o=o)
        if q == 0: l['it'].rise(cv, P(t, 1.1, .5)); l['hap'].rise(cv, P(t, 1.3, .55))
        else: l['it'].draw(cv, o=o); l['hap'].draw(cv, o=o)
        for i, c in enumerate(ch):
            p = P(t, 1.75+i*.1, .6); hop = abs(math.sin(math.pi*P(t, 3.1+i*.09, .42)))*26; c.draw(cv, dy=-150*(1-back(p, 1.6))-hop, rot=(-14 if i % 2 else 14)*(1-out(p)), o=clamp(p*4)*o)
        settle(cv, im, P(t, 4.1, .25)*(q == 0)); sweep(cv, g, P(t, 4.3, 1.1)); return cv
    return f, D, 4.4
def fie_thanks():
    B = dict(logo=(220,72,826,308), tag=(236,332,806,360), thank=(236,424,806,650), you=(236,650,806,892), par=(70,968,1015,1044)); im, plate, a, l = fie_poster('fiethanks', B, 12, 50); W = 1080; g = np.zeros((W, W), np.float32); g[424:892, 236:806] = a[424:892, 236:806]; rn = np.random.default_rng(3).random((46, 4)); script = L(im, g, (236, 424, 806, 892)); D = 6.5
    def f(t):
        cv = plate.copy(); o = 1-P(t, 5.7, .55); p = P(t, .2, .8); l['logo'].draw(cv, sc=max(.01, .86+.14*back(p)), o=clamp(p*3)*o); l['tag'].draw(cv, wipe=io(P(t, .7, .8)), o=o); l['par'].draw(cv, wipe=out(P(t, .9, .9)), o=o)
        script.draw(cv, wipe=io(P(t, 1.2, 1.7)), o=o); settle(cv, im, P(t, 3, .3)*(o == 1)); sweep(cv, g*o, P(t, 3.3, 1.4)); glow = np.zeros((W, W), np.float32)
        for x, y, z, k in rn: u = (t/D+z) % 1; cv2.circle(glow, (int(x*W), int(W*(.35+y*.6-u*.12))), 1+int(k*3), float(math.sin(math.pi*u)**2*.8), -1, cv2.LINE_AA)
        cv += cv2.GaussianBlur(glow, (0, 0), 1.2)[..., None]*np.array((255, 205, 110), np.float32); return cv
    return f, D, 3.1
def fie_speakers():
    T = [(x, 368, x+188, 657) for x in (145, 345, 545, 745)]+[(x, 675, x+188, 964) for x in (50, 250, 450, 650, 847)]; B = dict(par=(125,18,965,86), logo=(140,118,480,288), theme=(508,125,960,288), sp=(125,308,965,342)); W = 1080
    im, plate, a, l = fie_poster('fiespeakers', {**B, **{f't{i}': (b[0]-3, b[1]-3, b[2]+3, b[3]+3) for i, b in enumerate(T)}}, 14, 56, 993); one = np.ones((W, W), np.float32); tl = [L(im, one, b) for b in T]; bar = L(im, one, (0, 993, W, W)); D = 7
    def f(t):                              # portraits move only as whole cards
        cv = plate.copy(); o = 1-P(t, 6.2, .5); bar.draw(cv, dy=90*(1-out(P(t, .2, .7)))+90*io(P(t, 6.2, .6)))
        l['par'].draw(cv, wipe=out(P(t, .2, .8)), o=o); l['logo'].draw(cv, sc=.9+.1*out(P(t, .3, .7)), o=P(t, .3, .4)*o); l['theme'].draw(cv, wipe=out(P(t, .6, .8)), o=o); l['sp'].draw(cv, wipe=io(P(t, .9, .8)), o=o)
        for i, c in enumerate(tl): p = P(t, 1.3+i*.13, .7); c.draw(cv, dy=130*(1-out(p)), sc=max(.05, .8+.2*back(p)), rot=(5 if i % 2 else -5)*(1-out(p)), o=clamp(p*3)*o)
        settle(cv, im, P(t, 3.6, .25)*(o == 1)); return cv
    return f, D, 4.5

# ---------------------------------------------------------------- Retail & food: The Jeans Shop GH, Kravinz, The Bag Shop GH
def over(cv, m, c): m = m[..., None]; cv *= 1-m; cv += np.array(c, np.float32)*m
def swing(t, a, k=1.3, w=5.2): return a*math.exp(-k*t)*math.cos(w*t) if t > 0 else a
def jeans_break():
    im = load('jeansbreak'); W = 1080; c = (523, 38); strip = im[:, :176]; row = np.hstack([strip, strip[:, ::-1]]); fill = np.tile(row, (1, 4, 1))[:, :W]
    sign = poly(im.shape, [(281,240),(284,232),(292,228),(716,178),(728,179),(736,190),(763,432),(762,443),(752,450),(328,500),(316,499),(309,488)]); ln = np.zeros((W, W), np.uint8)
    for b, e in (((506, 44), (421, 226)), ((543, 46), (594, 206))): cv2.line(ln, b, e, 255, 11, cv2.LINE_AA)
    lite = np.clip((im.min(2)-105)/50, 0, 1); sa = np.maximum(sign, ln/255.*lite*(1-disc(im.shape, c, 20))); knob = L(im, disc(im.shape, c, 21.5), (495, 10, 550, 66)); S = L(im, sa, (270, 30, 775, 510)); sh = cv2.GaussianBlur(sign, (0, 0), 14); SH = L(solid(W, W, 0), sh, (225, 130, 825, 560))
    B = dict(dear=(175,555,495,610), off=(175,618,785,660), d1=(175,680,470,772), to=(500,704,548,738), d2=(565,680,872,772), rule=(180,810,908,820), res=(180,842,908,880), both=(180,896,790,928)); a = np.zeros((W, W), np.float32); m = np.clip((cv2.GaussianBlur(im, (0, 0), .8).max(2)-120)/70, 0, 1)
    for x0, y0, x1, y1 in B.values(): a[y0:y1, x0:x1] = m[y0:y1, x0:x1]
    hide = np.clip(cv2.GaussianBlur(cv2.dilate(np.maximum(a, np.maximum(sa, disc(im.shape, c, 24))), np.ones((11, 11))), (0, 0), 2)+np.clip(sh*1.6, 0, 1), 0, 1)[..., None]; plate = im*(1-hide)+fill*hide; l = {n: L(im, a, b) for n, b in B.items()}; D = 7
    def f(t):
        cv = plate.copy(); q = io(P(t, 6.2, .65)); o = 1-P(t, 6.1, .5); p = P(t, .35, .5); dy = -560*(1-out(p))-600*q; r = swing(t-.55, 17)*(1 if t > .35 else 0)
        SH.draw(cv, dx=6, dy=dy+14, rot=r, o=.62, about=c); S.draw(cv, dy=dy, rot=r, about=c); knob.pop(cv, P(t, .05, .4)*(1-q)) if q < 1 else None
        for n, b, d in (('dear', 1.5, .5), ('off', 1.7, .7), ('d1', 2.0, .6), ('to', 2.3, .3), ('d2', 2.35, .6), ('rule', 2.7, .6), ('res', 2.9, .7), ('both', 3.15, .7)): l[n].draw(cv, wipe=out(P(t, b, d)) if P(t, b, d) < 1 else None, o=o*(t > b))
        return cv
    return f, D, 5.6
def jeans_clearance():
    im = load('jeansclearance'); W = 1080; H = W; tg = poly(im.shape, [(792,282),(893,350),(888,374),(768,531),(692,538),(676,530),(660,490),(660,464)]); tex = poly(im.shape, [(335,272),(540,243),(715,212),(715,395),(700,400),(660,462),(600,468),(365,506)])*(1-cv2.dilate(tg, np.ones((13, 13)))); low = poly(im.shape, [(268,720),(290,680),(340,655),(340,560),(368,512),(600,470),(662,466),(735,590),(735,650),(835,660),(832,800),(700,800),(552,850),(290,815)])*(1-tg)
    lid = poly(im.shape, [(340,140),(430,120),(425,70),(500,28),(600,28),(660,75),(655,120),(740,145),(740,212),(540,242),(340,208)]); m = np.zeros((H, W), np.float32); m[22:225, 325:755] = 1; m[215:890, 262:925] = 1; m[880:1042, 250:835] = 1; plate = inpaint(im, m, 5); full = matte(im, plate, 26, 80); ink = matte(im, plate, 26, 90, False)
    b = dict(lid=(335,22,745,245), low=(262,462,838,852)); lidL = L(im, full*lid, b['lid']); box = L(im, np.maximum(full, 0)*low, b['low']); tagL = L(im, tg, (655, 278, 896, 541)); tagS = L(solid(W, H, (110, 70, 0)), cv2.GaussianBlur(tg, (0, 0), 9)*.6, (630, 255, 930, 570)); ta = ink*tex; T = L(im, ta, (340, 215, 718, 508)); sh = np.zeros((H, W), np.float32); cv2.ellipse(sh, (548, 835), (215, 22), 0, 0, 360, .42, -1); sh = L(solid(W, H, (120, 70, 0)), cv2.GaussianBlur(sh, (0, 0), 14), (270, 770, 830, 900))
    l = {n: L(im, ink, x) for n, x in dict(a=(255,888,832,926), b=(255,928,588,985), c=(588,926,816,990), d=(320,1002,750,1040)).items()}; D = 7
    def f(t):
        cv = plate.copy(); q = io(P(t, 6.25, .6)); o = 1-P(t, 6.15, .45); rise = 640*(1-out(P(t, .1, .7)))+640*q; sq = .05*math.sin(math.pi*P(t, 1.15, .3)); op = P(t, 1.4, .75); shut = 330*(1-back(op, 1.5)); hov = 6*math.sin((t-2.2)*2)*P(t, 2.2, .5)*(1-P(t, 5, .4)); sh.draw(cv, o=(1-q)*P(t, .5, .4))
        p = P(t, 1.5, .7)
        if p > 0: T.draw(cv, dy=230*(1-back(p, 1.4)), sc=max(.05, .25+.75*back(p, 1.4)), o=clamp(p*3)*o)
        box.draw(cv, dy=rise+rise*0, sc=1+sq, sy=1-sq, about=(548, 842)); lidL.draw(cv, dy=rise+shut+hov+sq*300*(op == 0)-0*q, rot=-7*math.sin(math.pi*op))
        p = P(t, 2.25, .5); r = swing(t-2.35, -26, 1.5, 6)*(t > 2.35) if p > 0 else 0
        for x, k in ((tagS, 8), (tagL, 0)): x.draw(cv, dx=k, dy=k+rise*(q > 0), sc=max(.01, back(p)), rot=r, o=clamp(p*4), about=(697, 510))
        for n, s in (('a', 2.7), ('b', 2.9), ('d', 3.4)): l[n].draw(cv, wipe=out(P(t, s, .7)), o=o)
        p = P(t, 3.15, .5); l['c'].draw(cv, sc=max(.01, back(p)), o=clamp(p*4)*o); settle(cv, im, P(t, 5, .25)*(1-P(t, 5.9, .2))); return cv
    return f, D, 5.5
def jeans_anniversary():
    im = load('jeansanniversary'); W = 1080; zone = poly(im.shape, [(0,300),(415,168),(450,190),(510,395),(480,470),(300,520),(75,560),(40,520),(0,400)]); m = np.zeros((W, W), np.float32); B = dict(enj=(82,568,168,592), pink=(82,595,470,715), all=(82,724,528,762), st=(82,828,308,853), dt=(82,862,530,890)); one = m.copy()
    for x0, y0, x1, y1 in B.values(): m[y0:y1, x0:x1] = 1
    src = im.copy(); src[200:1018, :50] = np.median(im[560:900, 50:80].reshape(-1, 3), 0); plate = inpaint(src, np.maximum(m, zone), 3); plate[:, :47] = im[600:640, :46].mean((0, 1)); keep = (1-np.maximum(m, zone))[..., None]; plate = np.where(keep > .99, im, plate); g = np.clip((im[..., 1]-im[..., 0]+8)/22, 0, 1)*zone; b = np.pad((g > .4).astype(np.uint8), 1); b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); fl = b.copy(); cv2.floodFill(fl, None, (0, 0), 2); tk = cv2.GaussianBlur(((fl != 2)[1:-1, 1:-1]).astype(np.float32), (0, 0), .8)
    cut = poly(im.shape, [(324,150),(700,150),(700,600),(402,435),(324,218)]); main = L(im, tk*(1-cut), (0, 165, 420, 560)); stub = L(im, tk*cut, (318, 165, 515, 445)); shd = L(solid(W, W, (90, 55, 0)), cv2.GaussianBlur(tk, (0, 0), 12)*.45, (0, 140, 550, 600)); ink = matte(im, plate, 40, 110, False); l = {n: L(im, ink, x) for n, x in B.items() if n != 'pink'}; one[595:715, 82:470] = np.clip((np.abs(im-plate).max(2)-30)/50, 0, 1)[595:715, 82:470]; pk = L(im, one, B['pink']); rn = np.random.default_rng(5).random((34, 6)); COL = [(0, 104, 56), (222, 27, 95), (45, 60, 160), (245, 140, 30)]; D = 7; piv = (362, 322)
    def f(t):
        cv = plate.copy(); q = io(P(t, 6.2, .6)); o = 1-P(t, 6.15, .45); p = P(t, .2, .8); dx = -620*(1-back(p, 1.1))-620*q; r = -24*(1-out(p)); tear = math.sin(math.pi*P(t, 3.7, 1.1)); jig = 1.2*math.sin(t*40)*(1 if 3.5 < t < 3.75 else 0)
        for x, y, z, k, w, c in rn:        # ticket confetti, behind the ticket and copy
            u = P(t, .7+z*1.4, 2.4+k)
            if 0 < u < 1:
                e = cv2.boxPoints(((x*520, -30+1150*u), (10+14*w, (7+9*w)*abs(math.cos(u*9+c*6))+1), 360*u*(c-.5)*3)); mk = poly(im.shape, e*1.); over(cv, mk, COL[int(c*4)])
        shd.draw(cv, dx=dx+8, dy=16, rot=r, about=piv); main.draw(cv, dx=dx, rot=r+jig, about=piv); stub.draw(cv, dx=dx+30*tear, dy=-10*tear, rot=r+jig+9*tear, about=piv if tear == 0 else (402, 432))
        l['enj'].draw(cv, wipe=out(P(t, 1.0, .4)), o=o); p = P(t, 1.15, .6); pk.draw(cv, sc=max(.01, back(p)), o=clamp(p*4)*o)
        for n, s in (('all', 1.6), ('st', 1.95), ('dt', 2.15)): l[n].draw(cv, wipe=out(P(t, s, .7)), o=o)
        return cv
    return f, D, 5.6
def kravinz_event():
    im = load('kravinzsecond'); W = 1080; c, R = (535.5, 336), 176; B = dict(lg=(365,22,650,122), fk=(266,170,344,496), sp=(724,170,814,496), ed=(305,530,772,620), da=(218,628,538,722), lo=(598,628,884,722), ar=(822,444,888,524)); F = [(48,138,128,212), (0,285,72,392), (995,138,1080,284), (942,382,992,446), (36,526,112,598), (972,512,1036,572)]; m = np.zeros((W, W), np.float32)
    for x0, y0, x1, y1 in list(B.values())+F: m[y0:y1, x0:x1] = 1
    dk = disc(im.shape, c, R); hp = poly(im.shape, [(348,205),(350,165),(385,138),(445,136),(470,160),(528,170),(532,215),(505,248),(482,264),(440,266),(402,282),(384,292),(386,245),(350,235)]); leaf = poly(im.shape, [(648,488),(662,462),(690,456),(696,478),(684,512),(652,516)]); m = np.maximum(m, np.maximum(cv2.dilate(dk, np.ones((9, 9))), np.maximum(hp, leaf))); plate = inpaint(im, m, 7); a = matte(im, plate, 26, 80, False); soft = matte(im, plate, 10, 60, False)
    yel = np.median(im[430:438, 380:440].reshape(-1, 3), 0); ink = np.clip((np.abs(im-yel).max(2)-34)/60, 0, 1); disk = L(solid(W, W, yel), dk, (355, 155, 716, 516)); word = L(im, ink*dk*(1-hp)*(1-leaf), (370, 262, 690, 425)); smile = L(im, ink*dk*(1-leaf), (440, 432, 636, 496)); hat = L(im, np.where(dk > .5, ink, a)*hp, (346, 134, 534, 294)); lf = L(im, np.where(dk > .5, ink, a)*leaf, (646, 454, 698, 518)); l = {n: L(im, a, b) for n, b in B.items()}; fl = [L(im, soft, b) for b in F]+[lf]; yy = np.mgrid[0:W, 0:W][0]; low = np.clip((yy-690)/90, 0, 1)[..., None].astype(np.float32); D = 7
    def f(t):
        cv = plate.copy(); lit = .12+.88*io(P(t, 2.0, 1.1))*(1-P(t, 6.4, .5)); cv *= 1-low*(1-lit); q = io(P(t, 6.2, .6)); o = 1-P(t, 6.2, .4); k = max(.01, 1-q); l['lg'].draw(cv, dy=-30*(1-out(P(t, .1, .6))), o=P(t, .1, .5)*o); p = P(t, .3, .65)
        if p > 0: disk.draw(cv, sc=max(.01, back(p))*k)
        for n, s, d in (('fk', .7, -1), ('sp', .8, 1)): p = P(t, s, .7); l[n].draw(cv, dx=d*330*(1-back(p, 1.3)), rot=d*(200*(1-out(p))+3*math.sin((t-2.6)*4)*P(t, 2.6, .4)*(1-P(t, 5.4, .4))), o=clamp(p*4)*o)
        word.draw(cv, wipe=io(P(t, 1.2, .9)), o=o, sc=k, about=c); smile.draw(cv, wipe=out(P(t, 1.8, .5)), o=o, sc=k, about=c); p = P(t, 1.4, .6); hat.draw(cv, dy=-330*(1-back(p, 1.2)), rot=-26*(1-out(p)), o=clamp(p*4)*o)
        for i, x in enumerate(fl): p = P(t, 1.7+i*.08, .8); x.draw(cv, dx=(x.c[0]-540)*.35*(1-out(p)), dy=-160*(1-out(p))+9*math.sin(t*1.7+i*1.3)*P(t, 2.6, .6)*(1-P(t, 5.4, .4)), rot=(70*(1-out(p))+8*math.sin(t*1.3+i)*P(t, 2.6, .6)*(1-P(t, 5.4, .4)))*(1 if i % 2 else -1), o=clamp(p*3)*o)
        l['ed'].draw(cv, wipe=io(P(t, 2.1, .9)), o=o); l['da'].draw(cv, wipe=out(P(t, 2.6, .6)), o=o); l['lo'].draw(cv, wipe=out(P(t, 2.85, .6)), o=o); l['ar'].draw(cv, wipe=out(P(t, 3.1, .4)), o=o); return cv
    return f, D, 5.9
def bag_december():
    im = load('bagflyer1'); W = 1080; tree = poly(im.shape, [(533,0),(548,0),(712,337),(679,372),(818,615),(744,668),(828,893),(613,893),(613,1015),(448,1015),(448,895),(197,895),(309,668),(205,612),(341,360),(313,341)]); B = dict(star=(466,228,566,328), big=(436,366,570,464), dec=(302,466,702,532), sub=(308,533,702,556), ph=(284,586,748,646), rule=(398,694,628,712), info=(412,742,618,796), con=(262,814,784,870)); tm = np.zeros((W, W), np.float32)
    for x0, y0, x1, y1 in B.values(): tm[y0:y1, x0:x1] = 1
    fm = tm.copy(); fm[765:905, 515:640] = 1; red = inpaint(im, np.maximum(fm, 1-tree), 9); flat = np.median(im[720:740, 420:600].reshape(-1, 3), 0); yy, xx = np.mgrid[0:W, 0:W]; bg = flat*(1.06-.3*np.hypot((xx-540)/760, (yy-560)/760)**2)[..., None].astype(np.float32); a = matte(im, red, 22, 80, False); l = {n: L(im, a, b) for n, b in B.items()}; one = 1-tree; left = one.copy(); parts = []
    G = [([(-9,-9),(541,-9),(313,342),(0,168)], (-1, -.5)), ([(541,-9),(1090,-9),(1090,424),(950,214),(712,338)], (1, -.5)), ([(-9,160),(313,338),(345,360),(207,614),(-9,520)], (-1, .1)), ([(712,335),(950,212),(1090,422),(1090,530),(818,613),(676,365)], (1, .1)), ([(-9,518),(207,612),(312,668),(166,944),(-9,868)], (-1, .3)), ([(1090,528),(818,612),(740,668),(850,950),(1090,866)], (1, .3)), ([(-9,860),(166,944),(202,962),(130,1090),(-9,1090)], (-1, .8)), ([(1090,860),(850,950),(838,962),(905,1090),(1090,1090)], (1, .8)), ([(-9,-9),(1090,-9),(1090,1090),(-9,1090)], (0, 1))]
    for pts, d in G:
        m = np.minimum(poly(im.shape, pts), left); left = left-m; ys, xs = np.where(m > .02); bx = (xs.min(), ys.min(), xs.max()+1, ys.max()+1); s = cv2.GaussianBlur(m, (0, 0), 12)*.55; parts.append((L(im, m, bx), L(solid(W, W, (45, 0, 8)), s, (bx[0]-36, bx[1]-36, bx[2]+36, bx[3]+36)), d))
    goldA = np.zeros((W, W), np.float32); goldA[228:532, 302:702] = (a*tree)[228:532, 302:702]; D = 7
    def f(t):
        cv = bg.copy(); o = 1-P(t, 6.1, .4)
        for i, (x, s, d) in enumerate(parts):
            p = 1-out(P(t, .1+i*.13, .95)); e = io(P(t, 6.2+(8-i)*.02, .6)); v = 680*(p+e)
            s.draw(cv, dx=d[0]*v, dy=d[1]*v+8, rot=d[0]*10*(p+e)); x.draw(cv, dx=d[0]*v, dy=d[1]*v, rot=d[0]*10*(p+e))
        settle(cv, im*(1-fm[..., None])+red*fm[..., None], P(t, 1.75, .6)*(1-P(t, 5.95, .3))); p = P(t, 1.7, .8); l['star'].draw(cv, dy=-300*(1-back(p, 1.3)), rot=200*(1-out(p)), o=clamp(p*4)*o)
        l['big'].draw(cv, dy=22*(1-out(P(t, 2.4, .7))), o=P(t, 2.4, .5)*o); l['dec'].draw(cv, wipe=io(P(t, 2.6, .9)), o=o)
        for n, s in (('sub', 3.1), ('ph', 3.3), ('rule', 3.6), ('con', 3.9)): l[n].draw(cv, wipe=out(P(t, s, .8)), o=o)
        p = P(t, 3.7, .5); l['info'].draw(cv, sc=max(.01, back(p)), o=clamp(p*4)*o); settle(cv, im, P(t, 4.7, .3)*(1-P(t, 5.95, .25))); sweep(cv, goldA*o, P(t, 4.8, 1.1)); return cv
    return f, D, 5.9

# ---------------------------------------------------------------- GRASAG-UPSA & Democrat Union of Africa
def grasag_pattern():
    im = load('grasaghex'); H, W = im.shape[:2]; bg = np.median(im[300:400].reshape(-1, 3), 0); g = cv2.GaussianBlur(im[280:410], (0, 0), 1); plate = solid(W, H, bg); a = matte(im, plate, 14, 60, False); C = [(8,700),(152,665),(301,630),(450,603),(600,566),(742,536),(867,532),(83,813),(238,778),(386,750),(532,716),(681,684),(814,663),(20,962),(171,926),(876,792),(96,1077),(250,1045),(322,895),(470,861),(618,827),(757,804),(404,1005),(556,962),(698,935)]
    m = np.zeros((H, W), np.float32)
    for x, y in C: cv2.fillPoly(m, [np.array([(x-32,y-56),(x+36,y-56),(x+36,y-38),(x+30,y+54),(x-36,y+54),(x-36,y-38)], np.int32)], 1.)
    sy = [L(im, a*m, (x-42, y-60, x+42, y+60)) for x, y in C]; pat = a*(1-m); pat[:400] = 0; pat[985:1100, 480:805] = 0; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); dist = xx*.8+(H-yy)*.75; ds = [x*.8+(H-y)*.75 for x, y in C]
    l = {n: L(im, a, b) for n, b in dict(sh=(98,118,220,264), b1=(225,120,236,252), seal=(240,112,374,262), b2=(386,120,397,252), nm=(408,130,782,180), s1=(408,184,805,212), s2=(408,212,805,242), yr=(570,1016,714,1072), r1=(482,1038,562,1052), r2=(724,1036,802,1052)).items()}; ink = a*(im[..., 0] > im[..., 2]); D = 7
    def f(t):
        cv = plate.copy(); o = 1-P(t, 6.2, .5); w = 150+1350*io(P(t, .1, 2.2)); e = 1500*io(P(t, 5.9, 1.0)); mk = pat*np.clip((w-dist)/70, 0, 1)*np.clip((dist-e)/70, 0, 1) if e else pat*np.clip((w-dist)/70, 0, 1); cv = cv*(1-mk[..., None])+im*mk[..., None]
        for x, d in zip(sy, ds):
            p = clamp((w-d)/230) if t < 5.9 else 1-clamp((e-d+90)/180); x.pop(cv, p, -40 if t < 5.9 else 0)
        l['sh'].pop(cv, P(t, 1.6, .6)*(o == 1) or 0) if o == 1 else l['sh'].draw(cv, o=o); l['seal'].pop(cv, P(t, 1.8, .6), 60) if o == 1 else l['seal'].draw(cv, o=o)
        for n, s in (('b1', 1.9), ('b2', 2.1)): l[n].draw(cv, sc=1, sy=max(.01, out(P(t, s, .5))), o=o*(t > s))
        if o == 1: l['nm'].rise(cv, P(t, 2.2, .6)); l['yr'].rise(cv, P(t, 2.9, .6))
        else: l['nm'].draw(cv, o=o); l['yr'].draw(cv, o=o)
        for n, s in (('s1', 2.5), ('s2', 2.65), ('r1', 3.1), ('r2', 3.1)): l[n].draw(cv, wipe=out(P(t, s, .7)), o=o)
        s = P(t, 3.6, 1.8)
        if 0 < s < 1: cv += (np.exp(-((dist-s*1700)/70)**2)*110*ink)[..., None]*np.array((1, .9, .6), np.float32)
        return cv
    return f, D, 5.6
def dua_conference():
    im = load('duaconference'); W, H = 1280, 720; B = dict(org=(440,298,842,319), ttl=(330,319,950,360), city=(440,362,840,382), th=(580,389,694,413), l1=(465,417,806,440), l2=(545,440,730,459), dt=(430,496,584,561), ve=(598,496,850,561), par=(432,598,848,664), soc=(216,684,1064,706)); m = np.zeros((H, W), np.float32)
    for x0, y0, x1, y1 in B.values(): m[y0:y1, x0:x1] = 1
    plate = inpaint(im, m, 5); a = matte(im, plate, 18, 70, False); l = {n: L(im, a, b) for n, b in B.items()}; full = np.ones((H, W), np.float32)
    for n in ('dt', 've', 'par'): l[n] = L(im, full, B[n])
    em = np.maximum(disc(im.shape, (641, 212), 95)*(np.mgrid[0:H, 0:W][0] < 268), poly(im.shape, [(566,272),(600,250),(650,240),(732,240),(728,262),(700,280),(664,287),(620,278)])); E = L(im, em, (540, 112, 742, 292)); c = (641, 212); nv = (16, 30, 72); D = 7
    def f(t):
        cv = solid(W, H, nv); q = io(P(t, 6.2, .6)); o = 1-P(t, 6.1, .3)
        for col, s in (((9, 66, 206), .75), ((226, 40, 40), .87), ((4, 134, 66), .99)): r = 1000*io(P(t, s, .9)); over(cv, disc(cv.shape, c, r), col) if r > 1 and t < 2.2 else None
        r = 1000*io(P(t, 1.12, .95))*(1-q); mk = disc(cv.shape, c, r)[..., None] if r > 1 else 0; cv = cv*(1-mk)+plate*mk
        p = P(t, .15, .7); E.draw(cv, sc=max(.01, back(p))*(1+.35*(1-io(P(t, .9, .8))))*max(.01, 1-q), rot=-50*(1-out(p)), o=clamp(p*4))
        for n, s in (('org', 1.9), ('city', 2.4), ('l1', 2.85), ('l2', 3.0), ('soc', 3.9)): l[n].draw(cv, wipe=out(P(t, s, .7)), o=o)
        if o == 1: l['ttl'].rise(cv, P(t, 2.0, .7))
        else: l['ttl'].draw(cv, o=o)
        p = P(t, 2.6, .5); l['th'].draw(cv, sc=max(.01, back(p)), o=clamp(p*4)*o)
        for n, s, d in (('dt', 3.2, -1), ('ve', 3.35, 1)): p = P(t, s, .6); l[n].draw(cv, dx=d*60*(1-out(p)), o=clamp(p*2)*o)
        p = P(t, 3.6, .6); l['par'].draw(cv, dy=26*(1-out(p)), o=clamp(p*2)*o); return cv
    return f, D, 5.5
def dua_forum():
    im = load('duaforum'); W, H = 1280, 720; bg = np.median(im[:40].reshape(-1, 3), 0); g = solid(W, H, bg); a = matte(im, g, 8, 40, False); fp = poly(im.shape, [(492,440),(506,416),(522,396),(560,353),(600,337),(640,333),(690,345),(740,372),(800,391),(842,384),(832,404),(800,440),(745,470),(690,480),(640,470),(580,440),(530,430)]); sol = np.maximum(a, disc(im.shape, (640, 281), 208)*(1-fp))*(np.mgrid[0:H, 0:W][0] < 482); wh = np.clip((im.min(2)-150)/60, 0, 1)*(1-fp); wh[:160] = 0; wh[362:] = 0
    base = np.where(cv2.dilate(fp, np.ones((9, 9)))[..., None] > .02, np.array((51, 133, 250), np.float32), im); base = inpaint(base, cv2.dilate(wh, np.ones((7, 7))), 3); emb = L(base, sol*(1-fp), (414, 56, 866, 446)); pod = L(im, wh, (505, 165, 778, 362)); FL = L(im, np.maximum(a, .0)*fp, (486, 326, 848, 486)); l = {n: L(im, a, b) for n, b in dict(org=(244,498,1052,526), dua=(236,540,446,622), forum=(460,540,810,622), yr=(816,540,1050,622), city=(534,638,750,664), ll=(226,642,508,658), lr=(788,642,1056,658)).items()}; yy, xx = np.mgrid[0:FL.h, 0:FL.w].astype(np.float32); D = 6.5; c = (640, 280)
    def f(t):
        cv = g.copy(); q = io(P(t, 5.7, .55)); o = 1-P(t, 5.6, .45); k = max(.01, 1-q); p = P(t, .1, .75)
        if p > 0: emb.draw(cv, sc=max(.01, back(p, 1.3))*k, rot=-30*(1-out(p)), about=c)
        p = P(t, .45, .6)
        if p > 0: pod.draw(cv, dy=120*(1-back(p, 1.2)), o=clamp(p*3)*o, sc=k, about=c)
        p = P(t, .9, .8)
        if p > 0:                          # flag cloth: a travelling vertical wave, still at the end
            A = (13*(1-P(t, 1.2, 2.2))+3.2*P(t, 1.2, 1))*(1-P(t, 4.4, .8)); dy = A*np.sin(xx/46-t*5); sv = FL.rgb, FL.a; FL.rgb, FL.a = (cv2.remap(z, xx, yy+dy, cv2.INTER_LINEAR, borderValue=0) for z in sv); FL.draw(cv, wipe=out(p), o=o, sc=k, about=c); FL.rgb, FL.a = sv
        l['org'].draw(cv, wipe=io(P(t, 1.4, .8)), o=o)
        for n, s in (('dua', 1.6), ('forum', 1.75)): l[n].rise(cv, P(t, s, .65)) if o == 1 else l[n].draw(cv, o=o)
        p = P(t, 2.1, .55); l['yr'].draw(cv, sc=max(.01, back(p, 2)), o=clamp(p*4)*o); l['city'].draw(cv, o=P(t, 2.5, .5)*o); p = out(P(t, 2.6, .7)); l['ll'].draw(cv, dx=60*(1-p), o=p*o); l['lr'].draw(cv, dx=-60*(1-p), o=p*o); return cv
    return f, D, 5.3

def reel():                              # studio showreel: identity clips joined by a pink diagonal wipe
    W, H, X = 1280, 720, .55
    def src(fn, a, k): f = fn()[0]; return lambda u: f(a + u*k)
    def cards(*fs):                      # two square flyers side by side, uncropped
        def f(u):
            cv = solid(W, H, (18, 18, 20))
            for i, g in enumerate(fs):
                im = cv2.resize(np.clip(g(max(0, u - i*.15)), 0, 255).astype(np.float32), (600, 600), interpolation=cv2.INTER_AREA)
                y = round(60 + (1 - out(P(u, i*.15, .8)))*200); x = 28 + i*624; h = min(600, H - y); cv[y:y+h, x:x+600] = im[:h]
            return cv
        return f
    def comb(g):                         # full-bleed honeycomb, drifting down the notepad cover
        def f(u):
            y = 400 + 22*u; im = np.clip(g(u), 0, 255).astype(np.float32)
            return cv2.warpAffine(im, np.float32([[W/900, 0, 0], [0, W/900, -y*W/900]]), (W, H), flags=cv2.INTER_LINEAR)
        return f
    lg = Image.open(f'{HERE}/../public/butterfly - logo.png').convert('RGBA'); lg = np.array(lg.resize((880, round(880*lg.height/lg.width)), Image.LANCZOS)).astype(np.float32)
    lh = lg.shape[0]; rgb = solid(W, H, 0); al = np.zeros((H, W), np.float32); ox, oy = (W-880)//2, (H-lh)//2
    rgb[oy:oy+lh, ox:ox+880] = lg[..., :3]; al[oy:oy+lh, ox:ox+880] = lg[..., 3]/255; cut = ox + 96
    rgb[:, cut:] = 255; wing = L(rgb, al, (ox, oy, cut, oy+lh)); word = L(rgb, al, (cut, oy, ox+880, oy+lh)); hinge = (cut - 6, H/2)
    def logo(u):
        cv = solid(W, H, (10, 10, 10)); p = P(u, .35, .5)
        flap = 1 - .75*abs(math.sin(3*math.pi*P(u, .4, 1.1)))*(1 - P(u, .4, 1.1)*.6)      # wing folds about its body
        if p > 0: wing.draw(cv, sc=max(.02, out(p)*flap), sy=out(p), o=clamp(p*4), about=hinge)
        word.draw(cv, wipe=io(P(u, .8, .9)), dx=(1-out(P(u, .8, .9)))*24); return cv
    S = [(src(amace_logo, .25, 1.35), 2.6), (src(fie_logo, .6, 1.3), 2.4), (src(youthconnekt, .2, 1.3), 2.3),
         (cards(src(jeans_anniversary, .15, 1.15), src(bag_december, .3, 1.3)), 3.4), (src(kravinz, .1, 1.25), 2.4),
         (comb(src(grasag_pattern, .45, 1.6)), 2.3), (src(dua_forum, .2, 1.4), 2.5), (logo, 3.1)]
    T = [sum(d for _, d in S[:i]) for i in range(len(S))]; D = sum(d for _, d in S)
    def f(t):
        t %= D; i = max(k for k in range(len(S)) if T[k] <= t + 1e-6); u = t - T[i]; cur = S[i][0](u)
        if u >= X: return cur
        prev = np.array(S[i-1][0](S[i-1][1] + u), np.float32); e = io(u/X); sl = 220       # next scene enters behind the stripe
        def m(x): return poly(prev.shape, [(-sl*3, 0), (x+sl/2, 0), (x-sl/2, H), (-sl*3, H)])
        x = e*(W + sl*2 + 160) - sl; over(prev, m(x), PK); a = m(x - 160*math.sin(math.pi*e) if e < 1 else 9999)[..., None]
        return prev*(1-a) + cur*a
    return f, D, T[3] + 3.1

CLIPS = {'studio-reel': reel, 'grasag-pattern': grasag_pattern, 'dua-conference': dua_conference, 'dua-forum': dua_forum, 'jeans-break': jeans_break, 'jeans-clearance': jeans_clearance, 'jeans-anniversary': jeans_anniversary, 'kravinz-event': kravinz_event, 'bag-december': bag_december, 'fie-logo': fie_logo, 'fie-today': fie_today, 'fie-thanks': fie_thanks, 'fie-speakers': fie_speakers, 'amace-logo': amace_logo, 'amace-type': amace_type, 'amace-skyline': amace_skyline, 'amace-concert': amace_concert, 'amace-register': amace_register, 'youthconnekt': youthconnekt, 'stillwaters': stillwaters, 'asys': asys, 'kravinz': kravinz, 'ododoc': ododoc, 'teranga': teranga, 'grasag': grasag}
u8 = lambda c: np.clip(c, 0, 255).astype(np.uint8)
def sheet(n):
    f, D, _ = CLIPS[n](); fr = [u8(f(D*i/12)) for i in range(12)]; h, w = fr[0].shape[:2]; k = 400/w; fr = [cv2.resize(x, (400, int(h*k)), interpolation=cv2.INTER_AREA) for x in fr]
    Image.fromarray(np.vstack([np.hstack(fr[r*4:r*4+4]) for r in range(3)])).save(f'{sys.argv[2]}/m_{n}.jpg'); return n
def render(n):
    os.makedirs(OUT, exist_ok=True); f, D, still = CLIPS[n](); first = u8(f(0)); h, w = first.shape[:2]
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-threads', '2', '-c:v', 'libx264', '-crf', '21', '-preset', 'medium', '-vf', 'scale=out_color_matrix=bt709', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{OUT}/{n}.mp4'], stdin=subprocess.PIPE)
    for i in range(round(D*FPS)): p.stdin.write(u8(f(i/FPS)).tobytes())
    p.stdin.close(); assert p.wait() == 0; Image.fromarray(u8(f(still))).save(f'{OUT}/{n}.webp', quality=84); return f'{n} {w}x{h} {D}s {os.path.getsize(f"{OUT}/{n}.mp4")//1024}KB'
if __name__ == '__main__':
    mode = sys.argv[1]; names = sys.argv[3 if mode == 'sheet' else 2:] or list(CLIPS)
    with ProcessPoolExecutor(4) as ex:
        for fu, n in [(ex.submit(sheet if mode == 'sheet' else render, n), n) for n in names]:
            try: print(fu.result(), flush=True)
            except Exception as e: print('FAILED', n, repr(e), flush=True)
