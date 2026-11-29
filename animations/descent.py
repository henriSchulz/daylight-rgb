"""Generates scenes/the-descent.scene.json: a three minute horror film, freely after "The Descent" (2005).

One scene, 3600 frames at 20 fps. The caves are dark: the rock is drawn almost black and lit again
inside moving "lamp windows" (pattern layers whose x and offset move together, so the lit rock lines up
with the dark rock).

    .venv/bin/python animations/descent.py
"""
import json
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from ko5g.scene import text_bitmap  # noqa: E402

W, H = 288, 16
OUT = os.path.join(ROOT, "scenes", "the-descent.scene.json")
rnd = random.Random(2005)


# -- helpers ------------------------------------------------------------------------------
def K(*pts, ease="linear", rep=0):
    d = {"keys": [list(p) for p in pts], "ease": ease}
    if rep:
        d["repeat"] = rep
    return d


def STEP(*pts, rep=0):
    return K(*pts, ease="step", rep=rep)


def shift(v, d):
    if isinstance(v, (int, float)):
        return v + d
    return {**v, "keys": [[t, x + d] for t, x in v["keys"]]}


def span(d, a, b):
    d["from"] = a
    if b is not None:
        d["to"] = b
    return d


def rect(x, y, w, h, c, a=0, b=None, **kw):
    return span({"type": "rect", "x": x, "y": y, "w": w, "h": h, "color": c, **kw}, a, b)


def text(s, c, a=0, b=None, scale=2, **kw):
    w = text_bitmap(s, scale)[0]
    limit = kw["region"][1] if "region" in kw else W
    assert w <= limit, f"text too wide ({w} > {limit}): {s}"
    return span({"type": "text", "text": s, "color": c, "scale": scale, **kw}, a, b)


def spr(name, x, y, a=0, b=None, **kw):
    return span({"type": "sprite", "sprite": name, "x": x, "y": y, **kw}, a, b)


def pat(rows, cmap, a=0, b=None, x=0, w=W, offset=None, **kw):
    return span({"type": "pattern", "x": x, "y": 0, "w": w, "h": H, "rows": rows, "colors": cmap,
                 "offset": x if offset is None else offset, **kw}, a, b)


def rgb(c):
    return tuple(bytes.fromhex(c[1:]))


def hexc(r, g, b):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in (r, g, b))


def tint(c, f):
    r, g, b = rgb(c)
    if f == "green":
        lum = .3 * r + .59 * g + .11 * b
        return hexc(lum * .5, lum * 1.3 + 80, lum * .6)
    return hexc(r * f[0], g * f[1], b * f[2])


def scale_c(c, k):
    return tint(c, (k, k, k))


def fade_text(s, color, a, b, steps=5, step=3, **kw):
    """Text that fades in after a and out before b."""
    out = [text(s, scale_c(color, i / steps), a + (i - 1) * step, b, **kw) for i in range(1, steps + 1)]
    out += [text(s, scale_c(color, i / steps), b - step * i, b, **kw) for i in range(steps - 1, 0, -1)]
    return out


def sub(line, a, b, color="#d8d8d8", line2=None, x0=0, w=W, **kw):
    """Subtitle: one line in a black bar at the top, or two lines in a black box."""
    if line2 is None:
        return [rect(x0, 0, w, 8, "#000000", a, b), text(line, color, a, b, scale=1, y=-4, region=[x0, w], **kw)]
    return [rect(x0, 0, w, 16, "#000000", a, b),
            text(line, color, a, b, scale=1, y=-4, region=[x0, w], **kw),
            text(line2, color, a, b, scale=1, y=4, region=[x0, w], **kw)]


def burst(x, y, a, dur, n, speed, cols, grav=0.04, flat=.45, stain=None):
    """Flying particles (blood, dust), one pixels layer per frame; optional stain left behind."""
    parts = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(.25, 1) * speed) for _ in range(n)]
    out, last = [], []
    for i in range(dur):
        col = cols[min(len(cols) - 1, int(i / dur * len(cols)))]
        pts = []
        for ang, v in parts:
            px = round(x + math.cos(ang) * v * i)
            py = round(y + math.sin(ang) * v * i * flat + grav * i * i)
            if 0 <= px < W and 0 <= py < H:
                pts.append([px, py, col])
        out.append({"type": "pixels", "x": 0, "y": 0, "points": pts, "from": a + i, "to": a + i + 1})
        last = pts
    if stain:
        out.append({"type": "pixels", "x": 0, "y": 0, "from": a + dur, "to": stain,
                    "points": [[p[0], min(15, p[1]), "#4a0000"] for p in last]})
    return out


BLOOD = ["#ff3030", "#e00000", "#b00000", "#800000", "#500000"]
DUST = ["#b0a090", "#8a7a6a", "#605448", "#403830"]

# -- colours of the rock --------------------------------------------------------------------
ROCK = {
    "dim": {"a": "#140e0a", "b": "#0d0907", "c": "#000000", "q": "#000000"},
    "mid0": {"a": "#22180f", "b": "#18110b", "c": "#060403", "q": "#1a0904"},
    "mid": {"a": "#3a2c22", "b": "#281e16", "c": "#140e09", "q": "#3a1408"},
    "lit": {"a": "#7a6250", "b": "#544234", "c": "#2e2218", "q": "#b04018"},
    "red": {"a": "#6a160e", "b": "#460c06", "c": "#1a0303", "q": "#a02c10"},
    "red2": {"a": "#8a2416", "b": "#5c140c", "c": "#260606", "q": "#c03818"},
    "reddim": {"a": "#2a0806", "b": "#1a0504", "c": "#000000", "q": "#000000"},
    "green": {"a": "#123a18", "b": "#0c2810", "c": "#041006", "q": "#2a7a34"},
    "fire": {"a": "#6a3410", "b": "#48220a", "c": "#1c0c04", "q": "#80300c"},
    "fire2": {"a": "#8a4818", "b": "#5e300e", "c": "#261206", "q": "#a04010"},
    "firedim": {"a": "#2a1406", "b": "#1c0e04", "c": "#080402", "q": "#100602"},
}


def lamp(world, cx, a, b, w=(64, 26), tones=None, **kw):
    """Light around cx (V): nested windows, from wide and dim to narrow and bright."""
    if tones is None:
        w, tones = (w[0], (w[0] + w[1]) // 2, w[1]), ("mid0", "mid", "lit")
    return [pat(world, ROCK[t], a, b, x=shift(cx, -(ww // 2)), w=ww, **kw) for t, ww in zip(tones, w)]


# -- sprites ---------------------------------------------------------------------------------
SPRITES = {}


def sprite(name, frames, colors):
    w = max(len(r) for f in frames for r in f)
    h = max(len(f) for f in frames)
    SPRITES[name] = {"frames": [[r.ljust(w, ".") for r in f] + ["." * w] * (h - len(f)) for f in frames],
                     "colors": colors}


WOMAN_C = {"h": "#c03020", "y": "#fff4a0", "s": "#e0a080", "c": "#3060a0", "j": "#303040"}
sprite("woman", [[".hh.", "hhhy", ".ss.", "cccc", ".cc.", ".jj.", "j..j"],
                 [".hh.", "hhhy", ".ss.", "cccc", ".cc.", ".jj.", ".jj."]], WOMAN_C)
sprite("crawl", [["....hhy", "jjcccss", "j.c..c."], ["....hhy", "jjcccss", ".jc.c.."]], WOMAN_C)
sprite("lying", [["hhscccj", "yhs.cjj"]], WOMAN_C)
sprite("sit", [[".hh..", "hhhy.", ".ss..", "ccccc", "jjjj."]], WOMAN_C)
CRAWLER_C = {"p": "#d8d0c0", "P": "#8a8272", "k": "#100808", "w": "#f0f0e0"}
sprite("crawler", [["..ppp...", ".pkpPp..", "ppkpppp.", ".wppPPpp", "..p.p..p", ".p..p..p"],
                   ["..ppp...", ".pkpPp..", "ppkpppp.", ".wppPPpp", ".p..p.p.", "p...p.p."]], CRAWLER_C)
sprite("stander", [[".pp..", "pkkp.", "ppwp.", ".pp..", "pPpPp", "p.p.p", "..p..", ".p.p.", ".p.p."]], CRAWLER_C)
_half = ["....pppp", "..pppppp", ".ppPPppp", ".pkkkPpp", "ppkkkkpp", "ppPkkPpp", "pppPPppp", "pppppPpp",
         "ppPppppp", "pPPkkkkk", "pPkwkwkw", "pPkkkkkk", ".Pkwkwkw", ".PPkkkkk", "..PPpppp", "....PPPP"]
sprite("face", [[r + r[::-1] for r in _half]], CRAWLER_C)
sprite("axe", [["..GG", "..g.", ".g..", ".g..", "g...", "....", "....", "...."],
               ["....", "....", "....", "....", "gggG", "...G", "....", "...."]],
       {"g": "#8a6a40", "G": "#c8c8d0"})
sprite("bloody", [[".RR...", "RRRR..", ".ee...", "rrrr..", ".rr...", ".RR...", "R..R.."],
                  [".RR...", "RRRR..", ".ee...", "rrrrww", ".rr...", ".RR...", "R..R.."]],
       {"R": "#5a0000", "r": "#8a0808", "e": "#ffffff", "w": "#e0d8c0"})
sprite("pebble", [["aab", "bba"]], {"a": "#7a6250", "b": "#544234"})
sprite("jeep", [[".....gggggg.....", "....gwwwwwwg....", "gggggggggggggggy", "gggggggggggggggg",
                 "..KK.......KK...", "..KK.......KK..."]],
       {"g": "#2a3a2a", "w": "#30486a", "y": "#ffe080", "K": "#2a2a2a"})
sprite("cake", [[".y.y.y.", ".w.w.w.", "ppppppp", "PPPPPPP", "ppppppp", "PPPPPPP"],
                [".o.y.o.", ".w.w.w.", "ppppppp", "PPPPPPP", "ppppppp", "PPPPPPP"]],
       {"y": "#ffd040", "o": "#ff8020", "w": "#f0f0f0", "p": "#e080a0", "P": "#fff0f0"})
sprite("girl", [[".o.", "oso", ".d.", "ddd", ".d.", "d.d"]],
       {"o": "#e0c060", "s": "#f0c0a0", "d": "#d0d0ff"})


def wall_sprite(name):
    rows = []
    for y in range(32):
        rows.append("".join("." if rnd.random() < x / 14 else rnd.choice("aab") for x in range(10)))
    sprite(name, [rows], {"a": "#3a2c22", "b": "#281e16"})


wall_sprite("wall")

WOMEN = {
    "sarah": {"h": "#d0d0d0", "c": "#3a5a8a", "j": "#2a2a3a"},
    "juno": {"h": "#d03020", "c": "#a03030", "j": "#3a2a2a"},
    "beth": {"h": "#e0a020", "c": "#7a6040", "j": "#3a3020"},
    "holly": {"h": "#30a0d0", "c": "#40a040", "j": "#203a20"},
    "sam": {"h": "#e0e040", "c": "#c08020", "j": "#3a3020"},
    "rebecca": {"h": "#a040c0", "c": "#6a3a8a", "j": "#2a203a"},
}
ORDER = ["juno", "sarah", "beth", "holly", "sam", "rebecca"]
RED_T, DARK_T, FIRE_T = (1.0, .38, .32), (.16, .15, .14), (1.0, .62, .4)


def colors_of(base, over=None, t=None):
    cm = {**base, **(over or {})}
    return {k: tint(v, t) for k, v in cm.items()} if t else cm


def woman(who, x, y, a, b, t=None, walk=0, sprite_name="woman", **kw):
    L = spr(sprite_name, x, y, a, b, colors=colors_of(WOMAN_C, WOMEN[who], t), **kw)
    if walk:
        L["cycle"] = {"seq": [0, 1], "every": walk}
    return L


def crawler(x, y, a, b, t=None, walk=3, name="crawler", **kw):
    L = spr(name, x, y, a, b, colors=colors_of(CRAWLER_C, None, t), **kw)
    if walk and name == "crawler":
        L["cycle"] = {"seq": [0, 1], "every": walk}
    return L


# -- worlds (288 x 16 character maps) ----------------------------------------------------------
def grid():
    return [["."] * W for _ in range(H)]


def rock():
    return "a" if rnd.random() < .6 else "b"


def rows_of(g):
    return ["".join(r) for r in g]


def speckle(g, p=.1):
    for y in range(H):
        for x in range(W):
            if g[y][x] == "." and rnd.random() < p:
                g[y][x] = "c"


def tunnel_map():
    g = grid()
    for x in range(W):
        tight = 128 < x < 182
        top = 6 if tight else round(3 + math.sin(x / 7) + rnd.random() * .8)
        bot = 10 if tight else round(11.5 + math.sin(x / 9 + 1) + rnd.random() * .8)
        for y in range(H):
            if y <= top or y >= bot:
                g[y][x] = rock()
    speckle(g, .06)
    return rows_of(g)


PAINT = ["..q.....q.....qq.........q....qqq.......",
         ".qqq...qqq...q..q.......qqq..q...q..qq..",
         "..q.....q....qqqq..qqq...q...q.qqq..qqq.",
         ".q.q...q.q..q.q..q...q..q.q...q.....q..q",
         "..............q..q...qq.......q.....qqqq"]


def cavern_map():
    g = grid()
    for x in range(W):
        ceil = 1 + (math.sin(x / 11) > .3) + (rnd.random() < .3)
        for y in range(ceil + 1):
            g[y][x] = rock()
        g[15][x] = rock()
        if rnd.random() < .2:
            g[14][x] = rock()
    x = 3
    while x < W - 3:
        n = rnd.randint(2, 5)
        for y in range(n + 2):
            hw = (n + 1 - y) // 2
            for dx in range(-hw, hw + 1):
                g[y][x + dx] = rock()
        x += rnd.randint(9, 18)
    speckle(g, .16)
    for j, row in enumerate(PAINT):
        for i, ch in enumerate(row):
            if ch == "q" and g[3 + j][224 + i] in ".c":
                g[3 + j][224 + i] = "q"
    return rows_of(g)


def bones_map():
    g = grid()
    surface = []
    for x in range(W):
        top = 15 - round(2 + 9 * x / (W - 1) + rnd.random() * 1.2)
        surface.append(top)
        for y in range(H):
            d = x - (236 - 6 * y)
            if y >= top:
                g[y][x] = "e" if rnd.random() < .45 else "f" if rnd.random() < .8 else "."
            elif 0 <= d < 16:
                g[y][x] = "L" if 4 <= d < 12 else "l"
    return rows_of(g), surface


TUNNEL, CAVE = tunnel_map(), cavern_map()
BONES, SURFACE = bones_map()


def mountains():
    g = [["."] * 96 for _ in range(H)]
    for x in range(96):
        hgt = round(6 + 3 * math.sin(2 * math.pi * x / 48) + 1.5 * math.sin(2 * math.pi * x / 19))
        for y in range(16 - hgt, 15):
            g[y][x] = "m"
    return ["".join(r) for r in g]


def forest():
    g = [["."] * 31 for _ in range(H)]
    for cx, hgt in ((4, 9), (15, 7), (24, 11)):
        g[14][cx] = "T"
        for r in range(hgt):
            y = 13 - r
            hw = min(2, (hgt - r) // 3)
            for dx in range(-hw, hw + 1):
                g[y][cx + dx] = "t"
    return ["".join(r) for r in g]


# -- the film --------------------------------------------------------------------------------
def act_title(n=160):
    L = fade_text("FREI NACH THE DESCENT (2005)", "#a0a0a0", 10, 64, scale=1)
    L += fade_text("THE DESCENT", "#e00000", 72, 152, steps=6)
    for x in range(0, W, 3):
        st, du = 106 + rnd.randrange(26), 10 + rnd.randrange(22)
        L.append(rect(x, 0, 3, K((st, 0), (st + du, 16)), rnd.choice(["#a00000", "#880000"]), st, 150))
    L += [rect(0, 0, W, H, c, a, a + 4) for c, a in (("#600000", 148), ("#300000", 152), ("#100000", 156))]
    return n, L


def act_drive(n=240):
    L = [rect(0, 0, W, H, "#03040c")]
    L.append({"type": "pixels", "x": 0, "y": 0,
              "points": [[rnd.randrange(W), rnd.randrange(7), rnd.choice(["#303040", "#606070"])] for _ in range(26)]})
    L.append({"type": "pixels", "x": 250, "y": 1, "points": [[dx, dy, "#d8d8c0"] for dx in range(-2, 3)
                                                             for dy in range(0, 5) if dx * dx + (dy - 2) ** 2 <= 5]})
    L.append(pat(mountains(), {"m": "#0a0d1c"}, offset=K((0, 0), (n, 40))))
    L.append(pat(forest(), {"t": "#05160a", "T": "#140c06"}, offset=K((0, 0), (n, 520))))
    L.append(rect(0, 15, W, 1, "#141414"))
    L.append(pat(["...."] * 15 + ["##.."], {"#": "#3a3a2a"}, offset=K((0, 0), (n, 960))))
    L += [rect(126, 11, 52, 2, "#262008"), rect(126, 11, 22, 2, "#4a4010")]
    L.append(spr("jeep", 110, STEP((0, 9), (9, 10), (11, 9), rep=17)))
    L += sub("NORTH CAROLINA, USA", 20, 110, "#9090a0", x0=150, w=138)
    L += sub("EIN JAHR NACH DEM UNFALL", 125, 225, "#9090a0", x0=140, w=148)
    return n, L


def act_descent(n=300):
    L = [rect(0, 0, W, 13, "#03040c", 0, 100),
         pat(forest(), {"t": "#04100a", "T": "#100a05"}, 0, 100),
         rect(0, 13, W, 3, "#1c1410", 0, 100), rect(0, 13, W, 1, "#1e3a14", 0, 100),
         rect(172, 13, 40, 3, "#000000", 0, 100)]
    for i, who in enumerate(ORDER):
        L.append(woman(who, K((0, -6 - 8 * i), (80, 160 - 8 * i)), 6, 0, 80, walk=4))
        L.append(woman(who, 160 - 8 * i, 6, 80, 100))
    L += sub("JUNO: VERTRAUT MIR.", 20, 92, x0=0, w=150)
    # the shaft
    L += [rect(143, 0, 1, H, "#8a7a50", 100)]
    for i, who in enumerate(ORDER):
        t = 110 + i * 30
        y = K((t, -8), (t + 42, 17))
        L += [rect(124, shift(y, 1), 10, 3, "#4a3818", t, t + 42), rect(154, shift(y, 1), 10, 3, "#4a3818", t, t + 42),
              woman(who, 141, y, t, t + 42)]
    for x, flip in ((124, 0), (154, 1)):
        L += [spr("wall", x, K((0, 0), (32, -32), rep=32), 100, flip=flip),
              spr("wall", x, K((0, 32), (32, 0), rep=32), 100, flip=flip)]
    for i, d in enumerate(("-10 M", "-35 M", "-60 M", "-90 M", "-120 M")):
        L.append(text(d, "#505060", 110 + 40 * i, 150 + 40 * i, region=[0, 120]))
    L += [text("SARAH, JUNO, BETH,", "#8080a0", 125, 290, scale=1, y=-4, region=[170, 118]),
          text("HOLLY, SAM, REBECCA", "#8080a0", 145, 290, scale=1, y=4, region=[170, 118])]
    return n, L


def act_tunnel(n=440):
    L = [rect(0, 0, W, H, "#3a0000", 200, 300, blink=[3, 9]), pat(TUNNEL, ROCK["dim"], 0, 300)]
    sx = K((0, -10), (200, 150), (300, 150), (345, 200))
    bx = K((0, -40), (200, 120), (300, 120), (345, 170))
    flick = STEP((0, 1), (5, 0), (7, 1), (16, 0), (17, 1), rep=23)
    L += lamp(TUNNEL, shift(bx, 12), 0, 300, w=(56, 22))
    L += lamp(TUNNEL, shift(sx, 14), 0, 230, w=(56, 22))
    L += lamp(TUNNEL, shift(sx, 14), 230, 300, w=(56, 22), visible=flick)
    # collapse: everything shakes
    shake = STEP((0, 0), (1, 2), (2, -1), (3, 1), rep=4)
    L += [pat(TUNNEL, ROCK["mid"], 300, 345, offset=shake)]
    L += [woman("sarah", sx, 7, 0, 345, sprite_name="crawl", cycle={"seq": [0, 1], "every": 4}),
          woman("beth", bx, 7, 0, 345, sprite_name="crawl", cycle={"seq": [0, 1], "every": 4})]
    for _ in range(46):
        t = 300 + rnd.randrange(42)
        L.append(spr("pebble", 30 + rnd.randrange(90), K((t, -2), (t + 7, 4 + rnd.randrange(6))), t, 345))
    L += burst(80, 7, 318, 27, 50, 4, DUST, grav=0)
    L += [rect(0, 0, W, H, c, a, a + 8) for c, a in
          (("#4a4038", 345), ("#2e2822", 353), ("#1a1612", 361), ("#0c0a08", 369))]
    L += sub("SARAH:", 210, 260, x0=0, w=116, line2="ICH STECKE FEST!")
    L += sub("BETH:", 262, 300, x0=0, w=116, line2="ATME. GANZ RUHIG.")
    L += fade_text("DER WEG ZURÜCK IST VERSCHÜTTET.", "#d0d0d0", 382, 440, scale=1)
    return n, L


def act_cave(n=460):
    lead = K((0, -10), (320, 205))
    L = [pat(CAVE, ROCK["dim"])]
    L += lamp(CAVE, shift(lead, -20), 0, n, w=(110, 44))
    L += lamp(CAVE, 246, 330, 420, w=(70, 48))
    for i, who in enumerate(ORDER):
        L += [woman(who, shift(lead, -7 * i), 8, 0, 320, walk=4), woman(who, 205 - 7 * i, 8, 320, n)]
    L.append(crawler(K((425, 300), (452, 262)), 9, 425, 452, t=DARK_T))
    L += sub("SARAH: WO IST DER AUSGANG?", 40, 130)
    L += sub("JUNO: DIESE HÖHLE STEHT AUF KEINER KARTE.", 150, 250)
    L += sub("DIE ZEICHNUNGEN ZEIGEN EINEN AUSGANG", 340, 410)
    L += sub("...WAS WAR DAS?", 425, 460, "#ff6060")
    return n, L


def act_flare(n=400):
    pos = {who: 150 - 7 * i for i, who in enumerate(ORDER)}
    L = [pat(CAVE, ROCK["dim"]), *lamp(CAVE, 140, 0, 40, w=(80, 34)),
         pat(CAVE, ROCK["red"], 40, 300), pat(CAVE, ROCK["red2"], 40, 300, blink=[2, 3])]
    turn = STEP((0, 0), (200, 1), (262, 0))
    for who, x in pos.items():
        L += [woman(who, x, 8, 0, 40), woman(who, x, 8, 40, 300, t=RED_T, flip=turn)]
    sx = pos["sarah"]
    L += [rect(0, 0, W, H, "#a01808", 40, 42),
          {"type": "pixels", "x": sx + 4, "y": 9, "from": 40, "to": 300, "points": [[0, 0, "#ffffff"], [0, 1, "#ff4020"]]},
          {"type": "pixels", "x": sx + 4, "y": 7, "from": 40, "to": 300, "blink": [1, 2],
           "points": [[1, 0, "#ffa060"], [-1, -1, "#ff6030"], [2, 1, "#ffe0a0"]]},
          {"type": "pixels", "x": sx + 4, "y": 7, "from": 41, "to": 300, "blink": [1, 2],
           "points": [[0, -1, "#ffe0a0"], [-2, 1, "#ffa060"], [1, -2, "#ff6030"]]}]
    L.append(crawler(64, 6, 110, 170, t=(1.0, .6, .55), name="stander", walk=0))
    L.append(crawler(K((250, 244), (280, 168)), 9, 250, 282, t=(1.0, .6, .55)))
    # jump scare
    L += [rect(0, 0, W, H, "#ffffff", 280, 282), rect(0, 0, W, H, "#3a0000", 282, 300),
          spr("face", STEP((0, 135), (1, 137), (2, 136), rep=3), 0, 282, 300)]
    # the flare falls, everybody runs
    L += [pat(CAVE, ROCK["dim"], 300), *lamp(CAVE, 152, 300, n, w=(30, 12), tones=("red", "red2"),
                                            visible=STEP((0, 1), (3, 0), (4, 1), rep=9)),
          rect(152, 14, 2, 1, "#ff3020", 300, n, blink=[2, 1])]
    targets = [330, 290, -40, 250, -20, 20]
    for (who, x), tx in zip(pos.items(), targets):
        xs = K((300, x), (345, tx))
        L += lamp(CAVE, shift(xs, 4), 300, 345, w=(30, 12), visible=STEP((0, 1), (5, 0), (6, 1), rep=11))
        L.append(woman(who, xs, 8, 300, 345, walk=2, flip=1 if tx < x else 0))
    for i in range(3):
        a = 320 + 18 * i
        L.append(crawler(K((a, -10 if i % 2 else 300), (a + 25, 300 if i % 2 else -10)), 9, a, a + 25,
                         t=DARK_T, walk=2, flip=i % 2))
    L += sub("LAUFT!!!", 305, 360, "#ff2020")
    L[-1]["blink"] = [4, 3]
    return n, L


def act_attack(n=560):
    L = [pat(CAVE, ROCK["dim"])]
    jflick = STEP((0, 1), (9, 0), (10, 1), (21, 0), (23, 1), rep=29)
    L += lamp(CAVE, 66, 0, 100, w=(70, 30), visible=jflick)
    L += lamp(CAVE, 64, 100, n, w=(18, 6))                         # Holly's lamp on the floor
    L += lamp(CAVE, 190, 110, 420, w=(80, 34), visible=jflick)     # Juno
    L += lamp(CAVE, K((420, 190), (470, 320)), 420, 470, w=(80, 34))
    L += lamp(CAVE, 176, 300, 480, w=(26, 10))                     # Beth's lamp
    L += lamp(CAVE, 176, 480, 540, w=(26, 10), visible=STEP((0, 1), (4, 0), (5, 1), (9, 0), (13, 1), rep=17))
    # Holly is taken
    L += [woman("holly", 60, 8, 0, 100, flash=STEP((80, 0), (84, 1), (86, 0), (90, 1), (92, 0))),
          crawler(K((20, 150), (80, 66)), 9, 20, 100),
          woman("holly", K((100, 60), (160, -10)), 13, 100, 160, sprite_name="lying"),
          crawler(K((100, 66), (160, -4)), 9, 100, 160, walk=2),
          rect(K((100, 62), (160, -8)), 14, K((100, 2), (160, 70)), 1, "#6a0000", 100, n)]
    L += burst(64, 10, 92, 22, 36, 3, BLOOD, stain=n)
    # Juno fights
    hits = (160, 210, 260)
    keys = [[0, 0]]
    for h in hits:
        keys += [[h - 6, 0], [h - 2, 1], [h + 4, 0]]
    L.append(woman("juno", 180, 8, 110, 286))
    L.append(spr("axe", 183, 7, 110, 286, frame={"keys": keys, "ease": "step"}))
    for h in hits:
        a = h - 40
        L.append(crawler(K((a, 300), (h - 2, 187)), K((h, 9), (h + 15, 17)), a, h + 18,
                         flash=STEP((0, 0), (h, 1), (h + 3, 0))))
        L += burst(189, 11, h, 18, 28, 3, BLOOD, stain=n)
    # ...and hits Beth
    L += [woman("beth", K((245, 120), (282, 172)), 8, 245, 292, walk=4, flash=STEP((0, 0), (292, 1), (294, 0))),
          woman("juno", 180, 8, 286, 420, flip=1),
          spr("axe", 176, 7, 286, 420, flip=1, frame=STEP((286, 0), (290, 1), (300, 0))),
          rect(0, 0, W, H, "#500000", 291, 293),
          woman("beth", 168, 13, 294, n, sprite_name="lying")]
    L += burst(174, 10, 292, 24, 40, 3.2, BLOOD, stain=n)
    L += [woman("juno", K((420, 180), (470, 320)), 8, 420, 470, walk=2)]
    L += sub("BETH: ...JUNO?", 305, 370, "#e0c0c0")
    L += sub("JUNO LÄSST BETH ZURÜCK.", 470, 530, "#a0a0a0")
    for i in range(4):
        start = -10 if i % 2 == 0 else 300
        end = 150 - 6 * i if i % 2 == 0 else 196 + 6 * i
        L.append(crawler(K((440 + 10 * i, start), (530, end)), 9, 440 + 10 * i, 540, t=DARK_T, flip=1 - i % 2))
    return n, L


def act_nightvision(n=360):
    L = [pat(CAVE, ROCK["green"], 0, 290),
         pat(["".join(rnd.choice("..........n") for _ in range(47)) for _ in range(H)], {"n": "#2a6a30"}, 0, 290,
             offset=STEP((0, 0), (1, 17), (2, 31), (3, 5), rep=4))]
    looking = STEP((0, 0), (60, 1), (130, 0), (200, 1))
    L.append(woman("rebecca", 140, 8, 0, 290, t="green", flip=looking))
    L.append(crawler(K((60, 300), (130, 200), (200, 200), (280, 160), (284, 146)), 9, 60, 290, t="green"))
    L.append(crawler(K((220, -10), (280, 112)), 9, 220, 290, t="green", flip=1))
    L += [text("REC", "#ff2020", 0, 290, scale=1, y=-4, align="left", region=[3, 40], blink=[10, 10]),
          rect(22, 1, 3, 3, "#ff2020", 0, 290, blink=[10, 10])]
    for s in range(15):
        L.append(text("00:47:%02d" % (13 + s), "#c0ffc0", s * 20, min(290, s * 20 + 20), scale=1, y=-4,
                      align="right", region=[200, 85]))
    L += sub("SAM: NICHT BEWEGEN. SIE SIND BLIND.", 140, 200, "#c0ffc0")
    L += [rect(0, 0, W, H, "#e0ffe0", 286, 290)]
    noise = ["".join(rnd.choice("123..") for _ in range(61)) for _ in range(H)]
    L.append(pat(noise, {"1": "#d0d0d0", "2": "#808080", "3": "#404040"}, 290, 330,
                 offset=STEP((0, 0), (1, 23), (2, 7), (3, 41), (4, 13), rep=5)))
    L += [text("KEIN SIGNAL", "#808080", 334, n, scale=1, blink=[8, 6])]
    return n, L


def act_blood(n=260):
    L = [pat(CAVE, ROCK["reddim"]), *lamp(CAVE, 145, 0, n, w=(100, 40), tones=("reddim", "red"))]
    L.append(crawler(K((140, -10), (186, 128)), K((190, 9), (214, 17)), 140, 216, flash=STEP((0, 0), (190, 1), (194, 0))))
    L.append(spr("bloody", 140, K((60, 16), (120, 8), ease="smooth"), 60, n,
                 frame=STEP((0, 0), (186, 1), (196, 0))))
    L += [rect(100, 12, 90, 4, "#3a0000"),
          pat(["rRrrRrRRrrrR"] + ["." * 12] * 15, {"r": "#6a0000", "R": "#8a0a0a"}, x=100, w=90,
              offset=K((0, 0), (n, 60)))]
    for i in range(12):
        t = 4 + i * 5
        L.append(rect(102 + rnd.randrange(86), K((t, 15), (t + 6, 12)), 1, 1, "#c01010", t, t + 7))
    L += [rect(0, 0, W, H, "#ffffff", 190, 192)]
    L += burst(132, 10, 190, 26, 50, 3.6, BLOOD)
    L.append(rect(0, 0, W, H, "#000000", 236, 238))
    L += sub("SIE IST NICHT MEHR DIESELBE.", 205, n, "#b00000")
    return n, L


def act_escape(n=180):
    L = [pat(BONES, {"e": "#7a7260", "f": "#4a4438", "l": "#2a2820", "L": "#4a4636"}, 0, 160)]
    keys = []
    for t in range(0, 151, 10):
        x = round(10 + 236 * t / 150)
        keys.append((t, x, SURFACE[min(W - 1, x + 2)] - 7))
    L.append(spr("bloody", K(*[(t, x) for t, x, _ in keys]), K(*[(t, y) for t, _, y in keys]), 0, 160))
    L += [rect(0, 0, W, H, c, a, a + 8) for c, a in
          (("#2a2820", 120), ("#5a5640", 128), ("#a09a78", 136), ("#e8e4c8", 144), ("#fffbe0", 152))]
    L += [rect(0, 0, W, 12, "#80c0ff", 160), rect(0, 12, W, 4, "#3a8a2a", 160),
          rect(250, 2, 5, 5, "#fff4a0", 160), spr("bloody", 140, 6, 160)]
    return n, L


def act_twist(n=240):
    cx = 146
    L = [pat(CAVE, ROCK["firedim"], 15, 205)]
    L += lamp(CAVE, cx, 15, 130, w=(70, 34), tones=("fire", "fire2"))
    for tone, (w0, w1) in (("fire", (70, 16)), ("fire2", (34, 6))):
        x = K((130, cx - w0 // 2), (200, cx - w1 // 2))
        L.append(pat(CAVE, ROCK[tone], 130, 205, x=x, w=K((130, w0), (200, w1))))
    L += [spr("sit", 138, 10, 15, 205,
                colors={"h": "#5a0000", "y": "#3a0000", "s": "#a01010", "c": "#5a0000", "j": "#400000"}),
          rect(cx + 1, 12, 1, 3, "#5a3a1a", 15, 205),
          {"type": "pixels", "x": cx + 1, "y": 9, "from": 15, "to": 205, "blink": [2, 2],
           "points": [[0, 2, "#ffd040"], [0, 1, "#ff8020"], [0, 0, "#ff4010"]]},
          {"type": "pixels", "x": cx + 1, "y": 9, "from": 17, "to": 205, "blink": [2, 2],
           "points": [[0, 2, "#fff0a0"], [-1, 1, "#ffb030"], [0, 1, "#ffd040"], [1, 0, "#ff6010"]]}]
    L += [spr("cake", 154, 10, 40, 130, cycle={"seq": [0, 1], "every": 3}),
          spr("girl", 164, 9, 50, 130)]
    L += sub("ALLES GUTE ZUM GEBURTSTAG, MAMA.", 60, 125, "#e0c0c0")
    for i in range(6):
        left = i % 2 == 0
        start = (-12 - 14 * i) if left else (300 + 14 * i)
        end = (98 + 8 * (i // 2)) if left else (186 - 8 * (i // 2))
        L.append(crawler(K((130, start), (200, end)), 9, 130, 205, t=DARK_T, flip=1 if left else 0))
    L += fade_text("ENDE", "#a00000", 212, n, steps=6)
    return n, L


ACTS = [act_title, act_drive, act_descent, act_tunnel, act_cave, act_flare, act_attack,
        act_nightvision, act_blood, act_escape, act_twist]


def merge(acts):
    """Joins all acts into one scene: shifts their frames and keyframes."""
    layers, start = [], 0
    for act in acts:
        n, part = act()
        end = start + n
        for layer in part:
            d = {}
            for k, v in layer.items():
                if isinstance(v, dict) and "keys" in v and not v.get("repeat"):
                    v = {**v, "keys": [[t + start, x] for t, x in v["keys"]]}
                d[k] = v
            d["from"] = start + layer.get("from", 0)
            d["to"] = min(end, start + layer.get("to", n))
            if d["from"] < d["to"]:
                layers.append(d)
        start = end
    return {"name": "The Descent", "frames": start, "layers": layers}


doc = {"format": "ko5g-scene", "version": 1, "title": "Horrorfilm: The Descent", "fps": 20,
       "sprites": SPRITES, "mode": "manual_spots", "scenes": [merge(ACTS)]}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
print(OUT, os.path.getsize(OUT), "bytes,", doc["scenes"][0]["frames"], "frames,",
      len(doc["scenes"][0]["layers"]), "layers")
