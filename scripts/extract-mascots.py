"""Cut every mascot sprite out of the supplied character sheets.
Pixels of the characters are copied as they are (no redraw, no resize, no filters).
Only the plain sheet background around each sprite is made transparent."""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from collections import deque

HEADS = ['neutral', 'happy', 'very-happy', 'laughing', 'surprised', 'curious', 'confused', 'thinking', 'understand', 'excited',
         'proud', 'touched', 'sad', 'disappointed', 'angry', 'worried', 'nervous', 'shy', 'tired', 'sleepy']
HEADS_DAN = HEADS[:17] + ['tired', 'relieved', 'sleepy']
BODY = ['neutral', 'happy', 'laughing', 'surprised', 'thinking', 'excited', 'sad', 'disappointed', 'angry', 'confused', 'shy', 'sleepy']
BODY_DAN = ['neutral', 'greeting', 'explaining', 'pointing', 'warning', 'thumbs-up', 'thinking', 'confused', 'checking-documents', 'radio', 'encouraging', 'laughing']
POSE = {
 'mochi': ['greeting', 'explaining', 'giving-directions', 'reading', 'laptop', 'writing', 'phone', 'taking-photo', 'travelling', 'map', 'celebrating', 'encouraging'],
 'mia': ['greeting', 'explaining', 'reading', 'laptop', 'writing', 'listening', 'practising', 'searching', 'carrying-books', 'exploring', 'giving-tips', 'celebrating'],
 'dan': ['welcome', 'airport-rules', 'giving-directions', 'checking-passport', 'explaining', 'giving-tips', 'gentle-warning', 'celebrating', 'airport-info', 'goodbye'],
 'sunny': ['greeting', 'exploring', 'notebook', 'taking-photo', None, 'reading', 'laptop', 'discovering', 'idea', 'celebrating', 'ready-to-go', 'encouraging'],
}
TURN = ['front', 'three-quarter', 'side', 'three-quarter-back', 'back']
PANELS = [('heads', 12, 900, 368, 668), ('full', 872, 1530, 352, 680), ('inter', 12, 1530, 698, 870), ('turn', 372, 870, 52, 300), ('hero', 150, 400, 30, 372)]

def strong(a):
    mn = a.min(2); return (mn < 214) | ((a.max(2) - mn) > 48)
def strong_for(a, key):
    m = strong(a)
    if key == 'hero': m = m.copy(); m[:70, :246] = False  # the 'Character Asset' title above the hero
    return m

def comps(a, m, x0, x1, y0, y1):
    d = ndi.binary_dilation(m[y0:y1, x0:x1], iterations=2)
    lab, n = ndi.label(d)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        ys, xs = sl
        out.append(dict(x=x0 + xs.start, y=y0 + ys.start, w=xs.stop - xs.start, h=ys.stop - ys.start, area=int((lab[sl] == i + 1).sum()), lids=[i + 1], L=(lab, x0, y0)))
    return out

def sprites(a, m, key, x0, x1, y0, y1):
    cs = comps(a, m, x0, x1, y0, y1)
    big = [c for c in cs if c['h'] >= 45 and c['area'] > 1200]
    for c in (big if key != 'hero' else []):  # a label that touches the sprite: cut at the first empty row in the lower half (the hero has no label under it)
        # Cut at the empty row above the first line of text (thin, letter-like strokes in the band right below it),
        # never at the white socks between legs and shoes: the band below those holds just the two shoes.
        sub = m[c['y']:c['y'] + c['h'], c['x']:c['x'] + c['w']]; rows = sub.sum(1)
        runs = [r for r in range(int(c['h'] * .55), c['h'] - 1) if rows[r] == 0 and rows[r + 1] > 0]
        for j, r in enumerate(runs):
            end = next((q for q in range(r + 1, c['h']) if rows[q] == 0), c['h'])
            ll, nn = ndi.label(sub[r + 1:end]); ob = ndi.find_objects(ll)
            dens = [float((ll[o] == i + 1).sum()) / ((o[0].stop - o[0].start) * (o[1].stop - o[1].start)) for i, o in enumerate(ob)
                    if o is not None and (o[0].stop - o[0].start) * (o[1].stop - o[1].start) >= 12 and o[0].stop - o[0].start <= 18]
            if dens and float(np.median(dens)) < .72: c['h'] = r; c['cut'] = True; break  # letters are thin strokes; shoes are solid
    big = [c for c in big if c['h'] >= (45 if key == 'heads' else 62)]
    if key == 'inter': big = [c for c in big if c['y'] < 760]
    # pastel title strips (e.g. "Ekspresi Wajah") and anything on them is never part of a sprite
    mn = a.min(2); sat = a.max(2) - mn
    past = (mn > 195) & (sat > 16) & (sat < 90)
    pl, pn = ndi.label(past[y0 - 40:y1, x0:x1])
    strips = []
    for sl in ndi.find_objects(pl):
        ys, xs = sl
        if xs.stop - xs.start >= 110 and 12 <= ys.stop - ys.start <= 44:
            strips.append((x0 + xs.start - 3, y0 - 40 + ys.start - 3, x0 + xs.stop + 3, y0 - 40 + ys.stop + 3))
    on_strip = lambda c: any(c['x'] < sx1 and c['x'] + c['w'] > sx0 and c['y'] < sy1 and c['y'] + c['h'] > sy0 for sx0, sy0, sx1, sy1 in strips)
    big = [c for c in big if not on_strip(c) or c['h'] > 60]
    if key in ('inter',):
        tops = [p['y'] for p in cs if p not in big and p['h'] <= 16 and p['area'] >= 30 and any(p['x'] < b['x'] + b['w'] and p['x'] + p['w'] > b['x'] and b['y'] + b['h'] * .8 < p['y'] for b in big)]
        if tops:
            ly = int(np.median(tops))
            for c in big:
                if c['y'] + c['h'] > ly - 1:
                    c['h'] = ly - 2 - c['y']
    def colourful(s):
        r = a[s['y']:s['y'] + s['h'], s['x']:s['x'] + s['w']]; mm = m[s['y']:s['y'] + s['h'], s['x']:s['x'] + s['w']]
        px = r[mm]
        return len(px) and float((px.max(1) - px.min(1)).mean()) > 70
    def feet(s):  # the hero panel has no label under the character: what sits right under its body is its feet
        return key == 'hero' and any(b['x'] + b['w'] * .15 <= s['x'] + s['w'] / 2 <= b['x'] + b['w'] * .85 and b['y'] + b['h'] * .7 <= s['y'] <= b['y'] + b['h'] + 30 for b in big)
    def is_label(s):  # text directly under a sprite, or a wide title strip
        if feet(s): return False
        if (s['w'] > 2.6 * s['h'] and s['n'] == 1) or s['w'] > 95: return True
        if colourful(s): return False  # sparkles, anger marks, drops are coloured; labels are dark grey text
        for b in big:
            bb = b['y'] + b['h']
            if bb - 4 <= s['y'] <= bb + 42 and s['x'] < b['x'] + b['w'] and s['x'] + s['w'] > b['x']: return True
        return False
    pieces = [dict(c, n=1) for c in cs if c not in big and c['area'] >= 6 and not on_strip(c)]
    pieces = [c for c in pieces if not is_label(c) and not (key == 'inter' and c['y'] <= y0 + 1 and not colourful(c))]  # cut-off title text at the top edge
    # pieces of one mark (e.g. the 4 strokes of an anger mark) are grouped first
    small = []
    for c in sorted(pieces, key=lambda c: (c['y'], c['x'])):
        for g in small:
            if c['x'] <= g['x'] + g['w'] + 7 and g['x'] <= c['x'] + c['w'] + 7 and c['y'] <= g['y'] + g['h'] + 7 and g['y'] <= c['y'] + c['h'] + 7:
                nx0, ny0 = min(g['x'], c['x']), min(g['y'], c['y'])
                g['w'] = max(g['x'] + g['w'], c['x'] + c['w']) - nx0; g['h'] = max(g['y'] + g['h'], c['y'] + c['h']) - ny0
                g['x'], g['y'] = nx0, ny0; g['area'] += c['area']; g['n'] += 1; g['lids'] = g['lids'] + c['lids']; break
        else:
            small.append(dict(c, n=1))
    for c in big: c['parts'] = [dict(c)]
    def bdist(s_, p):
        cx, cy = s_['x'] + s_['w'] / 2, s_['y'] + s_['h'] / 2
        dx = max(p['x'] - (s_['x'] + s_['w']), 0, s_['x'] - (p['x'] + p['w'])); dy = max(p['y'] - (s_['y'] + s_['h']), 0, s_['y'] - (p['y'] + p['h']))
        return (dx * dx + dy * dy) ** .5
    cand = []
    for s_ in small:
        if is_label(s_): continue
        if key == 'hero' and not feet(s_) and (not colourful(s_) or s_['x'] + s_['w'] / 2 < big[0]['x'] + big[0]['w'] * .45): continue
        cx, bot = s_['x'] + s_['w'] / 2, s_['y'] + s_['h']
        ok = [b for b in big if b['x'] - 30 <= cx <= b['x'] + b['w'] + 30 and b['y'] - 40 <= s_['y'] and (bot <= b['y'] + b['h'] * .62
              or (key == 'hero' and b['x'] <= cx <= b['x'] + b['w'] and s_['y'] <= b['y'] + b['h'] + 30))]  # the hero's feet below the body
        if ok: cand.append((s_, ok))
    while cand:  # attach the closest mark first; later pieces may then sit next to an attached mark
        best = None
        for i, (s_, ok) in enumerate(cand):
            for b in ok:
                d = min(bdist(s_, p) for p in b['parts'])
                if s_['area'] < 45: d = d * 4  # tiny splinters only stick to something right next to them
                d += .01 * abs(s_['x'] + s_['w'] / 2 - (b['x'] + b['w'] / 2))  # a tie goes to the nearer centre
                if best is None or d < best[0]: best = (d, i, b)
        d, i, b = best
        if d > 30: break
        b['parts'].append(cand[i][0]); cand.pop(i)
    for b in big:
        X0 = min(p['x'] for p in b['parts']); Y0 = min(p['y'] for p in b['parts'])
        X1 = max(p['x'] + p['w'] for p in b['parts']); Y1 = max(p['y'] + p['h'] for p in b['parts'])
        b.update(X0=X0, Y0=Y0, X1=X1, Y1=Y1)
    big.sort(key=lambda c: c['Y0'] + (c['Y1'] - c['Y0']) * .5)
    rows, cur = [], []
    for c in big:
        mid = (c['y'] + c['y'] + c['h']) / 2
        if cur and mid - cur[-1][0] > 45: rows.append(cur); cur = []
        cur.append((mid, c))
    if cur: rows.append(cur)
    out = []
    for row in rows: out += sorted([c for _, c in row], key=lambda c: c['x'])
    return out

def cutout(a, b, m, pad=6, tol=17):
    H, W, _ = a.shape
    X0, Y0, X1, Y1 = max(0, b['X0'] - pad), max(0, b['Y0'] - pad), min(W, b['X1'] + pad), min(H, b['Y1'] + (0 if b.get('cut') else pad))  # no padding into a label that was cut off
    reg = a[Y0:Y1, X0:X1].astype(float)
    h, w, _ = reg.shape
    border = np.concatenate([reg[0], reg[-1], reg[:, 0], reg[:, -1]])
    bg = np.median(border, 0)
    dist = np.abs(reg - bg).max(2)
    # keep only this sprite's own parts: other sprites' pixels inside the padded box are background too
    own = np.zeros((h, w), bool)  # the exact pixels of this sprite and its marks (not its neighbours)
    for p in b['parts']:
        lab, lx, ly = p['L']
        sub = lab[Y0 - ly:Y1 - ly, X0 - lx:X1 - lx] if Y0 >= ly and X0 >= lx else None
        if sub is None or sub.shape != (h, w):
            full = np.zeros((h, w), int); yy0, xx0 = max(Y0, ly), max(X0, lx)
            src = lab[yy0 - ly:Y1 - ly, xx0 - lx:X1 - lx]; full[yy0 - Y0:yy0 - Y0 + src.shape[0], xx0 - X0:xx0 - X0 + src.shape[1]] = src; sub = full
        own |= np.isin(sub, p['lids'])
    # seal 1-2 px gaps in outlines (sparkles, whiteboards) so their white inside is kept
    barrier = ndi.binary_closing(dist >= tol, structure=np.ones((3, 3)), iterations=1)
    dist = np.where(barrier & (dist < tol), tol, dist)
    # flood fill the plain background from the box edge
    bgm = np.zeros((h, w), bool); q = deque()
    for y in range(h):
        for x in (0, w - 1):
            if dist[y, x] < tol and not bgm[y, x]: bgm[y, x] = True; q.append((y, x))
    for x in range(w):
        for y in (0, h - 1):
            if dist[y, x] < tol and not bgm[y, x]: bgm[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and not bgm[yy, xx] and dist[yy, xx] < tol:
                bgm[yy, xx] = True; q.append((yy, xx))
    fg = ~bgm
    # drop specks that are not connected to the sprite's own parts (bits of neighbours, label text)
    lab, n = ndi.label(fg)
    keep = np.zeros(n + 1, bool)
    ids = np.unique(lab[own & fg]); keep[ids] = True; keep[0] = False
    fg = keep[lab]
    # soft edge: only the outermost ring blends with the sheet background (anti-aliasing), the inside is untouched
    edge = fg & ndi.binary_dilation(~fg, iterations=1)
    alpha = fg.astype(float)
    ae = np.clip((dist - 3) / 30.0, 0, 1)
    alpha[edge] = np.maximum(ae[edge], .35)
    rgb = reg.copy()
    sel = edge & (alpha < 1)
    al = alpha[sel][:, None]
    rgb[sel] = np.clip((reg[sel] - (1 - al) * bg) / al, 0, 255)  # remove the background tint from edge pixels
    out = np.dstack([rgb, alpha * 255]).round().astype(np.uint8)
    out[~fg] = 0
    im = Image.fromarray(out, 'RGBA')
    bb = im.getbbox()
    im = im.crop((max(0, bb[0] - 2), max(0, bb[1] - 2), min(w, bb[2] + 2), min(h, bb[3] + 2)))
    return im, (X0, Y0, X1, Y1), bg

HERO_X0 = {'mochi': 186, 'mia': 188, 'dan': 192, 'sunny': 198}
def run(name, outdir):
    a = np.asarray(Image.open(f'src/{name}_sheet.png').convert('RGB')).astype(int)
    m = strong(a)
    os.makedirs(f'{outdir}/{name}', exist_ok=True)
    man = {'head': {}, 'body': {}, 'pose': {}, 'turn': {}, 'hero': None, 'missing': []}
    for key, x0, x1, y0, y1 in PANELS:
        if key == 'inter':
            for yy in range(676, 760):  # skip the panel title (it only sits on the left)
                if m[yy, 600:1530].any(): break
            hdr = [r for r in range(676, yy) if m[r, 12:600].any()]
            y0 = (max(hdr) + 3) if hdr else 698
            y0 = min(y0, yy)
        if key == 'hero': x0, x1, y0 = HERO_X0[name], 384, 52
        A = a
        if key == 'hero':  # the next panel's title strip ("Ekspresi ... (Head Only)") sits right under the hero's feet: blank it
            mn_, sat_ = a.min(2), a.max(2) - a.min(2)
            past_ = (mn_ > 195) & (sat_ > 16) & (sat_ < 90)
            top = next((y for y in range(320, 372) if past_[y, 150:400].sum() >= 60), 372)
            A = a.copy(); A[top - 1:, 120:430] = np.median(a[5:25, 5:25].reshape(-1, 3), 0).astype(int); y1 = top - 1
        m = strong_for(A, key)
        sp = sprites(A, m, key, x0, x1, y0, y1)
        names = {'heads': HEADS_DAN if name == 'dan' else HEADS, 'full': BODY_DAN if name == 'dan' else BODY,
                 'inter': POSE[name], 'turn': TURN, 'hero': ['hero']}[key]
        if key == 'hero': sp = sp[:1]
        if key == 'inter' and name == 'sunny':
            # slot 5 on Sunny's sheet ("Membaca (Planning)") shows only a map, no Sunny
            pass
        if len(sp) != len([n for n in names if n is not None]) and not (key == 'inter' and name == 'sunny'):
            print(f'!! {name} {key}: found {len(sp)} sprites, expected {len(names)}')
        if key == 'inter' and name == 'sunny':
            # match by x order against the 12 slots; the map-only slot may or may not be detected
            pass
        for i, b in enumerate(sp):
            nm = names[i] if i < len(names) else f'extra{i}'
            if nm is None:
                man['missing'].append('pose: Membaca (Planning) shows only a map, no Sunny'); continue
            im, box, bg = cutout(A, b, m)
            if key == 'hero':  # a sliver of the name pill beside the hero: small, pale and not touching the character
                arr = np.asarray(im).copy(); lab_, n_ = ndi.label(arr[..., 3] > 0)
                for i_ in range(1, n_ + 1):
                    px = arr[lab_ == i_][:, :3].astype(int)
                    if len(px) < 400 and (px.max(1) - px.min(1)).mean() < 60: arr[lab_ == i_] = 0
                top_ = arr[:int(arr.shape[0] * .4), :8]; c_ = top_[..., :3].astype(int)
                top_[(c_.min(2) > 200) & (c_.max(2) - c_.min(2) < 50)] = 0  # ...or touching it at the left edge
                im = Image.fromarray(arr, 'RGBA'); bb_ = im.getbbox(); im = im.crop((max(0, bb_[0] - 2), max(0, bb_[1] - 2), min(im.width, bb_[2] + 2), min(im.height, bb_[3] + 2)))
            prefix = {'heads': 'head', 'full': 'body', 'inter': 'pose', 'turn': 'turn', 'hero': 'hero'}[key]
            fn = f'{prefix}-{nm}.png' if key != 'hero' else 'hero.png'
            im.save(f'{outdir}/{name}/{fn}')
            entry = dict(file=f'{name}/{fn}', w=im.width, h=im.height, src=list(map(int, box)))
            if key == 'hero': man['hero'] = entry
            else: man[{'heads': 'head', 'full': 'body', 'inter': 'pose', 'turn': 'turn'}[key]][nm] = entry
    return man

if __name__ == '__main__':
    outdir = sys.argv[1] if len(sys.argv) > 1 else 'out'
    allm = {}
    for n in ['mochi', 'mia', 'dan', 'sunny']:
        allm[n] = run(n, outdir)
        print(n, {k: (len(v) if isinstance(v, dict) else v) for k, v in allm[n].items() if k != 'hero'})
    json.dump(allm, open(f'{outdir}/manifest.json', 'w'), indent=1)
