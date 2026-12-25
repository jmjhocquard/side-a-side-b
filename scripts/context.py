"""What one sees through the windows: the houses across the street and behind the rear lane. Seen only in views from inside the building; it casts no shadow and bounces no light."""
from shell import *

C_CTX = col("17_Street_Context")
for n_, h_ in (("ctx_a", "#CFC6B4"), ("ctx_b", "#AEB7A9"), ("ctx_c", "#B9A58E"), ("ctx_d", "#D9D3C6"), ("ctx_e", "#8C8A84"), ("ctx_roof", "#4C5155"), ("ctx_road", "#77797A"), ("ctx_frame", "#5B5148")): glow(n_, h_, .62, .004)                                                  # daylight out there is far brighter than the rooms
glow("ctx_win", "#FFB56A", 0, .15, "#6F7E82"); glow("ctx_curtain", "#F0A968", 0, .055, "#8C8F88"); glow("ctx_off", "#7F93B0", 0, .010, "#6F7E82")                  # at night some rooms are lit, some behind a curtain, some dark


def house(g, x0, x1, y, h, wall, s, gable, rnd):
    """Front at y, facing the shop; s = 1 when the shop lies towards +Y. Two storeys, door, shop shutter or garden wall, eaves."""
    F = lambda a, b, d0, d1, z0, z1, m: g.span(a, b, *sorted((y + s * d0, y + s * d1)), z0, z1, m, 0); lot = random.Random(int(x0 * 10) + 7)
    F(x0, x1, -6, 0, -.1, h, wall); F(x0, x1, 0, .03, -.1, .45, "ctx_e"); n = max(2, int((x1 - x0) / 1.9)); bw = (x1 - x0) / n
    for k in range(n):
        c = x0 + (k + .5) * bw
        F(c - .62, c + .62, 0, .05, 3.55, 4.85, "ctx_frame"); m = lot.choice(("ctx_win", "ctx_off", "ctx_off", "ctx_curtain")); F(c - .56, c + .56, .05, .06, 3.61, 4.79, m); F(c - .56, c - .56 + (.30 if m == "ctx_win" else .16), .06, .066, 3.61, 4.79, "ctx_curtain" if m != "ctx_off" else "ctx_off"); F(c - .02, c + .02, .06, .08, 3.61, 4.79, "ctx_frame"); F(c - .70, c + .70, 0, .30, 3.42, 3.50, "ctx_e")
        if k == rnd.randrange(n): F(c - .45, c + .45, 0, .05, .0, 2.15, "ctx_frame"); F(c - .30, c + .30, .05, .06, .9, 2.0, "ctx_curtain")
        elif rnd.random() < .5: F(c - .75, c + .75, 0, .05, .75, 2.25, "ctx_frame"); F(c - .69, c + .69, .05, .06, .81, 2.19, lot.choice(("ctx_curtain", "ctx_off"))); [F(c - .69, c + .69, .06, .075, 1.0 + q * .24, 1.02 + q * .24, "ctx_frame") for q in range(5)]
        else: F(c - .85, c + .85, 0, .05, .05, 2.35, "ctx_e"); [F(c - .85, c + .85, .05, .06, .15 + q * .20, .17 + q * .20, "ctx_frame") for q in range(11)]
    F(x0 - .05, x1 + .05, -.1, .75, 2.75, 2.90, "ctx_roof"); F(x0 - .10, x1 + .10, -6, .60, h, h + .14, "ctx_roof")
    if gable: g.prism([(y - s * 6, h + .14), (y + s * .60, h + .14), (y - s * 2.7, h + 1.75)][::s], x1 - x0 + .2, "ctx_roof", T(x0 - .1) @ M_yz)


def build():
    rnd = random.Random(12); g = G(950); ys, yr = -9.4, P.LANE + 2.6
    g.span(-26, 36, ys, P.PAVE - .005, -.16, -.08, "ctx_road", 0); g.span(-26, 36, ys, ys + 1.3, -.08, .02, "ctx_e", 0); g.span(-26, 36, ys + 1.42, ys + 1.54, -.08, -.075, "ctx_d", 0); g.span(-26, 36, P.PAVE - .34, P.PAVE - .22, -.08, -.075, "ctx_d", 0); g.span(-26, 36, P.LANE + .005, yr, -.16, -.02, "ctx_road", 0)
    x = -24.4
    for w, h, m, r in ((5.8, 6.4, "ctx_c", 1), (5.6, 5.7, "ctx_b", 1), (5.2, 6.1, "ctx_a", 1), (4.4, 5.6, "ctx_e", 1), (6.0, 6.6, "ctx_d", 0), (4.6, 5.8, "ctx_b", 1), (5.4, 6.3, "ctx_c", 1), (5.0, 7.4, "ctx_a", 0), (5.6, 5.9, "ctx_d", 1), (5.4, 6.4, "ctx_b", 1), (5.8, 5.8, "ctx_c", 1)): house(g, x, x + w - .25, ys, h, m, 1, r, rnd); x += w
    x = -22.6
    for w, h, m, r in ((5.9, 6.3, "ctx_b", 1), (5.7, 5.7, "ctx_a", 1), (5.6, 5.8, "ctx_c", 1), (6.2, 6.2, "ctx_d", 1), (4.8, 5.6, "ctx_b", 1), (5.8, 6.4, "ctx_a", 0), (5.4, 5.8, "ctx_e", 1), (6.0, 6.5, "ctx_d", 1), (5.6, 5.9, "ctx_c", 1)): house(g, x, x + w - .3, yr, h, m, -1, r, rnd); x += w
    for px in (-3.2, 11.8):                                                          # poles and wires
        g.cyl((px, ys + 1.15, -.05), .15, 8.2, "ctx_e", 20, r2=.10); g.span(px - .75, px + .75, ys + 1.10, ys + 1.20, 7.1, 7.2, "ctx_frame", 0); g.cyl((px + .32, ys + 1.15, 5.9), .20, .62, "ctx_e", 20)
    for q in (-.65, 0, .65): g.tube([(-3.2 + q + (15.0) * t / 16, ys + 1.15, 7.22 - 1.6 * (t / 16) * (1 - t / 16)) for t in range(17)], .018, "ctx_frame", 6)
    for k, (vx, m) in enumerate(((2.35, "ctx_d"), (3.45, "terra"))): g.span(vx, vx + 1.0, ys + .05, ys + .75, .02, 1.88, m, .03); g.span(vx + .08, vx + .92, ys + .75, ys + .765, .85, 1.76, "ctx_win", 0); [g.cyl((vx + .16 + (q % 7) * .113, ys + .775, .95 + .28 * (q // 7)), .035, .15, ("terra", "sage_gloss", "cream", "indigo", "mustard")[(q * 3 + k) % 5], 10) for q in range(21)]       # drinks machines
    for q in range(5): px = 6.2 + q * .55; g.box((px, ys + .32, .20), (.40, .34, .36), ("ctx_c", "ctx_e")[q % 2], .02); plant(g, T(px, ys + .32, .36), .62 + .10 * (q % 3), 90, ("leaf", "leaf2")[q % 2], "soil", (.75, .5, .95)[q % 3], .05); plant(g, T(px, ys + .32, .36), .34, 60, ("leaf2", "leaf")[q % 2], "soil", 1.5, .04)
    ob = g.obj("Street_Context", C_CTX); ob.visible_shadow = ob.visible_diffuse = False; C_CTX.hide_render = C_CTX.hide_viewport = True
