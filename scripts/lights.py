"""Every lamp sits in a modelled fitting; the sky, the sun and the studio backdrop are the only other sources. Two states: day (0) and night (1)."""
from shell import *
import facade, shop, loft, venue, boh

BULB, WARM, SHOP_ = "#FFC68A", "#FFC08A", "#FFDCB8"


def spot(name, p, t, d, n, color=BULB, r=.03, cone=60, blend=.7, off=.056):
    q = Vector(p) + (Vector(t) - Vector(p)).normalized() * off; return light(name, "SPOT", tuple(q), d, n, color, r, target=t, spot=cone, blend=blend)


def down(name, x, y, z, d, n, color=BULB, r=.05, cone=150, blend=.9): return light(name, "SPOT", (x, y, z), d, n, color, r, rot=(0, 0, 0), spot=cone, blend=blend)

from shell import STAIR_LAMPS as P_STAIR


def sky():
    C = Vector((4.6, 8.0, 1.0)); el, az = math.radians(44), math.radians(32); sd = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))      # late morning: from the street, turned towards the open side
    light("Key_Sun", "SUN", tuple(C + sd * 40), 4.6, 0, "#FFEEDB", .9, target=C)
    light("Fill_Sky", "AREA", (34, -20, 24), 5200, 3000, "#DCE6F2", 18, target=C); light("Rim_Moon", "AREA", (-16, 32, 26), 1800, 5200, "#B4C4E0", 14, target=C); light("Night_Front", "AREA", (22, -34, 14), 700, 5600, "#AEBBD6", 14, target=C).visible_glossy = False        # must not stand as a white card in the panes over the door
    w = bpy.data.worlds.new("Studio"); scene.world = w; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    for f, k in NIGHT_KEYS:
        c = [a + (b - a) * k for a, b in zip(lin("#E3E1DE")[:3], lin("#33425C")[:3])]; bg.inputs[0].default_value = (*c, 1); bg.inputs[0].keyframe_insert("default_value", frame=f); bg.inputs[1].default_value = .80 + (.55 - .80) * k; bg.inputs[1].keyframe_insert("default_value", frame=f)
    nv = night_group().nodes["NIGHT"].outputs[0]
    for f, k in NIGHT_KEYS: nv.default_value = k; nv.keyframe_insert("default_value", frame=f)
    fl = BZ - .14; g = G(81); R0_, H = 78, 26; prof = [(1e-3, fl), (R0_, fl)] + [(R0_ + H * math.sin(math.radians(a)), fl + H * (1 - math.cos(math.radians(a)))) for a in range(6, 91, 6)] + [(R0_ + H, 78)]
    g.lathe(prof[::-1], "backdrop", T(4.6, 8.0, 0), 128); bd = g.obj("Studio_Sweep", C_SET, None, None, 180); bd.visible_shadow = False
    # two lamps of the photo studio: one evens out the backdrop on the side away from the sun, one draws the edge of the roof against the night; neither touches anything else
    only = bpy.data.collections.new("Backdrop_Only"); only.objects.link(bd)
    for k, da in enumerate((125, 235)):
        a = az + math.radians(da); e_ = math.radians(5); q = light(f"Backdrop_Fill_{k + 1}", "SUN", tuple(C + Vector((math.sin(a) * math.cos(e_), -math.cos(a) * math.cos(e_), math.sin(e_))) * 40), 2.5, 0, "#FFF1E2", 20, target=C); q.light_linking.receiver_collection = only; q.light_linking.blocker_collection = only
    light("Roof_Edge_Moon", "SUN", (2.0, 48, 20), 0, 1.6, "#B4C4E0", 3, target=(4.6, 4.0, 7.0)).light_linking.receiver_collection = C_ROOF


def build():
    sky()
    # SIDE A, by day all sections are lit for reading; after closing the domes are dimmed and the checkout stays on
    for k, (x, y, z) in enumerate(shop.DOMES): down(f"Shop_Dome_{k + 1}", x, y, z + .02, 170, 175, SHOP_)
    for k, (x, y, z) in enumerate(shop.COUNTER_LAMPS): down(f"Shop_Counter_Lamp_{k + 1}", x, y, z + .02, 120, 130, SHOP_)
    for k, (p, t) in enumerate(shop.SPOTS): spot(f"Shop_Spot_{k + 1}", p, t, 120, 130, "#FFE2C2", .024, 62)
    for k, (p, t) in enumerate(shop.WALL_SPOTS): spot(f"Shop_Wall_Spot_{k + 1}", p, t, 90, 110, "#FFE2C2", .024, 88)
    for k, (x, y, z) in enumerate(shop.HALL_LAMPS): down(f"Hall_Lamp_{k + 1}", x, y, z - .055, 120, 130, SHOP_, .08)
    light("Hall_Stair_Head", "SPOT", (1.5, 4.18, 2.72), 80, 90, SHOP_, .05, target=(1.5, 5.6, .2), spot=120, blend=.9)
    light("Record_Window_Back", "AREA", (4.65, .03, 1.45), 2, 30, WARM, 1.8, rot=(math.radians(90), 0, 0))
    for k, (x, y, z) in enumerate(facade.EAVE_LAMPS): down(f"Eave_Lamp_{k + 1}", x, y, z - .01, 0, 75, BULB, .035, 110, .8)
    light("Main_Sign_Lamp", "AREA", (7.9, -.695, 3.975), 0, 15, "#FFC24A", 2.9, target=(7.9, -.37, 3.5), size_y=.03)
    light("Blade_Sign_Spill", "AREA", (facade.BLADE[0] + .10, facade.BLADE[1], facade.BLADE[2]), 0, 7, "#FFD48A", 1.0, rot=(0, math.radians(-90), 0), size_y=.34); light("Blade_Sign_Spill_2", "AREA", (facade.BLADE[0] - .10, facade.BLADE[1], facade.BLADE[2]), 0, 7, "#FFD48A", 1.0, rot=(0, math.radians(90), 0), size_y=.34)
    # daylight at the openings: an area light just inside the glass stands for the sky that the studio backdrop hides
    for k, (loc, w, h, rot, e) in enumerate((((4.0 - 2.2, .10, 1.35), 1.7, 2.2, 90, 120), ((7.87, .02, 1.97), 2.7, 1.06, 90, 170), ((1.5, 8.62, LF + 1.42), 1.9, .85, -90, 90), ((4.9, 8.62, LF + 1.42), 2.5, .85, -90, 130), ((7.95, 8.62, LF + 1.42), 2.4, .85, -90, 130), ((1.55, .06, LF + 1.4), 1.9, 1.0, 90, 80), ((4.65, .19, LF + 1.4), 1.8, 1.0, 90, 90), ((7.9, .06, LF + 1.4), 1.9, 1.0, 90, 90), ((7.6, D - .08, 1.8), 2.3, .9, -90, 80), ((8.87, D - .08, BF + 1.6), 1.1, 1.3, -90, 36))):
        light(f"Daylight_{k + 1}", "AREA", loc, e, 0, "#E9F0F5", w, rot=(math.radians(rot), 0, 0), size_y=h).visible_glossy = False                    # stands in for the sky, must not appear as a white card in the glass
    dc = light("Daylight_Court", "AREA", (7.2, 17.45, -.35), 120, 0, "#E9F0F5", 4.4, rot=(0, 0, 0), size_y=1.7); no = bpy.data.collections.new("LINK_Not_The_Maple"); no.objects.link(bpy.data.objects["Court_Maple"]); dc.light_linking.receiver_collection = dc.light_linking.blocker_collection = no; no.collection_objects[0].light_linking.link_state = "EXCLUDE"      # the crown passes through the plane of this lamp: sun and sky light the tree
                       # inside the pit, below the edge, so nothing at street level catches it
    light("Daylight_Skylight", "AREA", (6.9, 10.8, P.FLAT + .30), 260, 0, "#E9F0F5", 2.8, rot=(0, 0, 0), size_y=1.3).visible_glossy = False          # a white mirror image in the clear outer sleeves would bleach their print
    light("SideB_Banquette_Cove", "AREA", (3.245, 6.45, BF + 2.440), 90, 96, "#FFC892", 3.4, target=(3.14, 6.45, BF + 1.0), size_y=.03)
    # the yellow wall carries light down through all floors
    for k, (y, z, e) in enumerate(P_STAIR): light(f"Stair_Lamp_{k + 1}", "POINT", (.105, y, z + .035), e, e * 1.2, "#FFC48C" if k == 0 else "#FFD2A0", .035)
    from shell import WELL_LAMP; down("Stair_Well_Lamp", *WELL_LAMP[:2], WELL_LAMP[2] - .108, 210, 230, "#FFD2A0", .04, 118, .9)
    # loft
    light("Loft_Lantern_Light", "POINT", loft.LANTERN, 130, 190, "#FFDCB8", .42); light("Loft_Floor_Lamp", "POINT", loft.FLOOR_LAMP, 26, 48, "#FFC892", .05); light("Library_Lamp", "POINT", loft.SMALL[0], 80, 90, "#FFDCB8", .15); light("Tatami_Lamp", "POINT", loft.SMALL[1], 60, 70, "#FFDCB8", .15)
    # SIDE B: the same by day and by night, there are no windows
    for k, (x, y, z) in enumerate(venue.BAR_PENDANTS): down(f"SideB_Bar_Lamp_{k + 1}", x, y, z + .02, 120, 135, WARM, .045)
    for k, p in enumerate(venue.TABLE_LAMPS): light(f"SideB_Table_Lamp_{k + 1}", "POINT", p, 16, 18, "#FFA860", .022)
    for k, (p, t, c_) in enumerate(venue.STAGE_LAMPS): spot(f"SideB_Stage_Lamp_{k + 1}", p, t, 440, 480, c_, .085, 50, 1.0, .14)
    for k, (p, t, c_) in enumerate(venue.BACK_LAMPS): spot(f"SideB_Back_Lamp_{k + 1}", p, t, 190, 210, c_, .06, 46, .6, .14)
    for k, (x, y, z) in enumerate(venue.CEILING_LAMPS): down(f"SideB_Ceiling_{k + 1}", x, y, z - .108, *((130, 135) if k < 2 else (210, 220)), WARM, .04, 126 if x > 5 or y < 4.4 else 104, .9)
    light("SideB_Wall_Wash", "AREA", (W - .10, 5.9, BF + 2.500), 80, 84, "#FFC892", 6.4, target=(W - .01, 5.9, BF + 1.2), size_y=.03); light("SideB_Beam_Wash", "AREA", (W - .10, 5.9, BF + 2.56), 80, 84, "#FFC892", 6.4, target=(W - .75, 5.9, -P.SLAB), size_y=.03); light("SideB_Stage_Wash", "AREA", (W - .10, 11.2, BF + 2.500), 20, 22, "#FFC892", 3.0, target=(W - .01, 11.2, BF + 1.2), size_y=.03); light("SideB_Stage_Wash_Up", "AREA", (W - .10, 11.2, BF + 2.56), 34, 36, "#FFC892", 3.0, target=(W - .75, 11.2, -P.SLAB), size_y=.03)      # one long wall lamp, up and down
    light("SideB_Bar_Cove", "AREA", (.16, 10.67, BF + 2.235), 40, 42, "#FFC892", 4.2, target=(.75, 10.67, -P.SLAB), size_y=.03)                    # strip lying on top of the bottle shelves
    light("SideB_Selector_Lamp", "SPOT", (7.40, 1.76, BF + 1.57), 58, 60, "#FFC88F", .02, rot=(0, 0, 0), spot=130, blend=.8)
    for k, zz in enumerate((1.30, 1.74)): light(f"SideB_Shelf_Light_{k + 1}", "AREA", (.05, 10.67, BF + zz + .032), 22, 24, "#FFD2A2", 4.2, rot=(math.radians(180), 0, math.radians(90)), size_y=.02)
    light("SideB_Under_Shelf", "AREA", (.215, 10.67, BF + 1.286), 17, 18, "#FFD2A2", 4.3, rot=(0, 0, math.radians(90)), size_y=.02); light("SideB_Coat_Rail", "AREA", (3.90, 4.42, BF + 1.775), 9, 9.5, "#FFCB94", 1.4, rot=(math.radians(180), 0, 0), size_y=.02); light("SideB_Glass_Shelf", "AREA", (.05, 9.19, BF + 1.545), 8, 9, "#FFD2A2", 1.42, rot=(math.radians(180), 0, math.radians(90)), size_y=.02); light("SideB_Under_Counter", "AREA", (2.26, 10.50, BF + .985), 14, 15, "#FFE0B8", 2.2, rot=(0, 0, math.radians(90)), size_y=.02)      # strips: behind the upper layer of glasses, and under the edge of the counter over the sinks
    light("SideB_Bar_Work_Light", "AREA", (1.30, 10.6, -.70), 110, 115, "#FFD2A2", .20, rot=(0, 0, 0), size_y=3.8); light("SideB_Counter_Lip", "AREA", (2.61, 9.78, BF + .985), 16, 18, "#FFD2A2", 2.5, rot=(0, 0, math.radians(90)), size_y=.014); light("SideB_Stage_Step", "AREA", (7.24, 9.876, BF + P.STAGE[4] - .032), 2.6, 2.8, "#FFB870", 4.5, rot=(0, 0, 0), size_y=.012); light("SideB_Stage_Side", "AREA", (4.876, 11.38, BF + P.STAGE[4] - .032), 1.7, 1.8, "#FFB870", .012, rot=(0, 0, 0), size_y=2.9)
    light("SideB_Record_Shelf", "AREA", (7.45, .95, -.32), 104, 110, "#FFD2A2", 3.2, target=(7.45, .2, BF + 1.1), size_y=.06)
    for k, (x, y, z) in enumerate(boh.WASH_LAMPS): light(f"Washroom_Lamp_{k + 1}", "SPOT", (x, y, z - .06), 64 if k != 4 else 125, 64 if k != 4 else 125, "#FFE6C8", .11, rot=(0, 0, 0), spot=165, blend=.6)
    light("Washroom_Mirror_Lamp", "AREA", (.46, .045, BF + 1.995), 14, 14, "#FFE6C8", .74, rot=(0, 0, 0), size_y=.04)
    for k, (lv, x, y, z) in enumerate(boh.BOH_LAMPS):                       # the corridors behind the stage stay dimmer than the stage
        e = {0: 5.6, 1: 6.4, 4: 4.8, 2: 24, 5: 15}.get(k, 34); light(f"Service_Lamp_{k + 1}", "AREA", (x, y, z - .062), e, e, "#FFD9AE" if e < 34 else "#FFEBD2", .07, rot=(0, 0, math.radians(90) if boh.across(lv, y) else 0), size_y=.85)
    for s in (-1, 1): light(f"Green_Room_Mirror_{'L' if s < 0 else 'R'}", "AREA", (7.75 + s * .46, 15.885, BF + 1.42), 7, 7, "#FFD9AE", .06, rot=(math.radians(-90), 0, 0), size_y=.85)
    down("Rear_Door_Lamp", *facade.REAR_LAMP[:2], facade.REAR_LAMP[2] + .008, 0, 150, BULB, .04, 140); from street import COURT_LAMP; light("Court_Lamp", "POINT", COURT_LAMP, 0, 90, "#FFD2A0", .06)
    light("Court_Tree_Lamp", "SPOT", (8.30, 17.25, BF + .10), 0, 40, "#FFD2A0", .05, target=(9.0, 17.9, BF + 2.4), spot=90, blend=.9)
    kick = light("Vinyl_Kick", "AREA", (1.0, -3.6, 3.4), 40, 34, "#FFE2C0", .7, target=(4.65, -.17, 1.45)); rc = bpy.data.collections.new("LINK_Window_Record"); rc.objects.link(bpy.data.objects["Window_Record"]); kick.light_linking.receiver_collection = rc       # only the record in the window sees this one
