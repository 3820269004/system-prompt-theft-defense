
import math
from PIL import Image, ImageDraw, ImageFont

K = 3
BLACK = "#111111"; GRAY = "#3f3f3f"; LIGHT = "#8a8a8a"
REG  = "C:/Windows/Fonts/msyh.ttc"
BOLD = "C:/Windows/Fonts/msyhbd.ttc"

def S(v): return v * K
def PX(v): return max(1, int(round(v * K)))
def new(w, h):
    img = Image.new("RGB", (w*K, h*K), "white")
    return img, ImageDraw.Draw(img)
def font(sz, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, int(round(sz*K)))
def text(d, x, y, t, f, fill=BLACK, anchor="la"):
    if t: d.text((S(x), S(y)), t, font=f, fill=fill, anchor=anchor)
def tw(d, t, f): return d.textlength(t, font=f) / K
def line(d, x1, y1, x2, y2, width=1.5, fill=BLACK):
    d.line([S(x1), S(y1), S(x2), S(y2)], fill=fill, width=PX(width))
def poly(d, pts, width=1.6, fill=BLACK):
    d.line([(S(a), S(b)) for a, b in pts], fill=fill, width=PX(width), joint="curve")
def dash(d, x1, y1, x2, y2, width=1.3, dl=4.5, gp=4.0, fill=BLACK):
    L = math.hypot(x2-x1, y2-y1)
    if L == 0: return
    ux, uy = (x2-x1)/L, (y2-y1)/L
    pos = 0.0
    while pos < L:
        e = min(pos+dl, L)
        d.line([S(x1+ux*pos), S(y1+uy*pos), S(x1+ux*e), S(y1+uy*e)], fill=fill, width=PX(width))
        pos = e + gp
def dash_poly(d, pts, dl=5.0, gp=4.0, width=1.3):
    on, rem = True, dl
    for i in range(len(pts)-1):
        (x1,y1), (x2,y2) = pts[i], pts[i+1]
        seg = math.hypot(x2-x1, y2-y1)
        if seg == 0: continue
        t = 0.0
        while t < seg:
            step = min(rem, seg-t)
            if on:
                a = (x1+(x2-x1)*t/seg, y1+(y2-y1)*t/seg)
                b = (x1+(x2-x1)*(t+step)/seg, y1+(y2-y1)*(t+step)/seg)
                line(d, a[0], a[1], b[0], b[1], width=width)
            t += step; rem -= step
            if rem <= 1e-9:
                on = not on; rem = dl if on else gp
def rrect(d, x, y, w, h, r=8, width=1.6, fill="white"):
    d.rounded_rectangle([S(x), S(y), S(x+w), S(y+h)], radius=S(r), fill=fill,
                        outline=BLACK, width=PX(width))
def rect(d, x, y, w, h, width=1.4, fill=None):
    d.rectangle([S(x), S(y), S(x+w), S(y+h)], fill=fill, outline=BLACK, width=PX(width))
def arrow(d, x1, y1, x2, y2, width=1.6, hl=9.0, hw=4.3):
    ang = math.atan2(y2-y1, x2-x1)
    bx, by = x2 - hl*math.cos(ang), y2 - hl*math.sin(ang)
    line(d, x1, y1, bx, by, width)
    p = [(x2, y2), (bx - hw*math.sin(ang), by + hw*math.cos(ang)),
                   (bx + hw*math.sin(ang), by - hw*math.cos(ang))]
    d.polygon([(S(a), S(b)) for a, b in p], fill=BLACK)
def marker(d, x, y, kind="filled", r=5.0, width=1.6, ring=4.0):
    if kind == "filled":
        d.ellipse([S(x-r), S(y-r), S(x+r), S(y+r)], fill=BLACK)
    elif kind == "hollow":
        d.ellipse([S(x-r), S(y-r), S(x+r), S(y+r)], fill="white", outline=BLACK, width=PX(width))
    elif kind == "square":
        d.rectangle([S(x-r), S(y-r), S(x+r), S(y+r)], fill=BLACK)
    elif kind == "ring":
        d.ellipse([S(x-r-ring), S(y-r-ring), S(x+r+ring), S(y+r+ring)],
                  outline=BLACK, width=PX(1.1))
def wrap(d, t, f, maxw):
    lines, cur = [], ""
    for ch in t:
        if d.textlength(cur+ch, font=f) <= S(maxw): cur += ch
        else: lines.append(cur); cur = ch
    if cur: lines.append(cur)
    return lines
def save(img, w, h, out, scale=2):
    img.resize((int(round(w*scale)), int(round(h*scale))), Image.LANCZOS).save(out, "PNG")
    print("saved", out.split(chr(92))[-1], (int(round(w*scale)), int(round(h*scale))))
