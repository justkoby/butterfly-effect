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

CLIPS = {'amace-logo': amace_logo, 'amace-type': amace_type, 'amace-skyline': amace_skyline, 'amace-concert': amace_concert, 'amace-register': amace_register, 'youthconnekt': youthconnekt, 'stillwaters': stillwaters, 'asys': asys, 'kravinz': kravinz, 'ododoc': ododoc, 'teranga': teranga, 'grasag': grasag}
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
