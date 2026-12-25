"""SIDE A / SIDE B, version 3: the building as measured data. No Blender needed.

Drawings (draw_plan.py), checks (check_plan.py) and the 3D model (build.py) all read this file, so they cannot disagree.
Metres. x: 0 = left party wall .. W = right party wall (the section plane). y: 0 = street front .. D = rear wall. z: 0 = shop floor = pavement.
"""
import math

W, D = 9.60, 16.00                       # clear interior
TW, TF, TP, TR = .25, .20, .10, .30      # party wall, front and rear wall, partition, retaining walls against the ground
B, G, L = -3.45, 0.0, 3.10               # finished floors: SIDE B, SIDE A, listening loft
FLOOR = {"B": B, "G": G, "L": L}
SLAB, BEAM = .25, .40                    # concrete ground slab with finish, beams below it
XS = 3.00                                # stair and service strip: x 0 .. XS, wall XS .. XS + TP
XR = XS + TP                             # left edge of the open rooms
YF = (0.0, 4.40, 8.70, 13.00, 16.00)     # structural frames
LOFT_Y, LOFT_T = 6.30, .30               # loft edge over the shop, loft floor thickness
EAVE, PITCH, RIDGE_Y = L + 2.25, .45, 4.35     # loft wall plate, roof slope (rise / run), ridge line
FLAT, FLAT_T = 3.00, .45                 # ceiling and thickness of the flat roof over the rear part
COURT = (3.00, W, D + TF, 18.60)         # sunken court behind the building
BRIDGE = (3.00, 4.70)                    # bridge from the rear door to the lane; the court stair arrives on it
PAVE, LANE = -1.80, 20.00                # front edge of the pavement, rear edge of the lane
STAGE = (4.90, 9.58, 9.90, 12.90, .36)   # x0, x1, y0, y1, height
BASE = -4.35                             # underside of the model
PENT = (-1.00, 2.75, .36, .13)           # tiled pent roof over the street front: outer edge y, underside z there, slope, thickness
EAVES = (-.80, 9.50)                     # outer edges of the main roof


def roof_z(y): return EAVE + PITCH * (RIDGE_Y - abs(y - RIDGE_Y))      # underside of the main roof


def clear(level, x, y):
    """Free height above the finished floor, or None outside the building."""
    if level == "B": return -SLAB - B
    if level == "L": return roof_z(y) - L
    if y > YF[2]: return FLAT
    if x > XS and y > LOFT_Y or x < XS and YF[1] < y: return roof_z(y)
    return L - LOFT_T


# ---------------------------------------------------------------- stairs: flights of equal risers
class Flight:
    def __init__(s, name, x0, x1, y0, y1, z0, z1, risers, axis="y"):      # from the foot (start) to the top (end) along `axis`; the far landing is the last riser
        s.name, s.x0, s.x1, s.y0, s.y1, s.z0, s.z1, s.n, s.axis = name, x0, x1, y0, y1, z0, z1, risers, axis

    @property
    def riser(s): return (s.z1 - s.z0) / s.n
    @property
    def going(s): return abs(s.y1 - s.y0 if s.axis == "y" else s.x1 - s.x0) / (s.n - 1)
    @property
    def width(s): return abs(s.x1 - s.x0) if s.axis == "y" else abs(s.y1 - s.y0)

    def treads(s):
        """(x0, x1, y0, y1, z) of every tread below the top landing."""
        out = []
        for k in range(s.n - 1):
            a, b = k / (s.n - 1), (k + 1) / (s.n - 1); z = s.z0 + s.riser * (k + 1)
            if s.axis == "y": p, q = s.y0 + (s.y1 - s.y0) * a, s.y0 + (s.y1 - s.y0) * b; out.append((s.x0, s.x1, min(p, q), max(p, q), z))
            else: p, q = s.x0 + (s.x1 - s.x0) * a, s.x0 + (s.x1 - s.x0) * b; out.append((min(p, q), max(p, q), s.y0, s.y1, z))
        return out


SW = 1.40                                                                     # clear width of the main stair
LA, LB = (XS - SW - .06, XS - .06), (.0, SW)                                  # lane A beside the shop, lane B along the party wall
Y0 = YF[1]; GO = .28
DN_L, UP_L = Y0 + 9 * GO, Y0 + 8 * GO                                         # start of the half landings
MEMBERS = {   # name: span, load kN/m, breadth, depth, section modulus cm3, second moment cm4, modulus kN/mm2, limit N/mm2, creep factor. Hand figures that show sizes to be plausible, not engineering.
    "Loft beam, steel H 300 x 150": (6.5, 12.6, .15, .30, 481, 7210, 205, 156, 1), "Loft edge beam, glulam 150 x 450": (6.5, 6.3, .15, .45, 5063, 113906, 10.5, 10, 2), "Clerestory beam, steel H 400 x 200": (6.5, 13.3, .20, .40, 1170, 23500, 205, 156, 1),
    "Step chest bearer, steel channel 100 x 50": (2.24, 1.4, .05, .10, 21, 106, 205, 156, 1), "Roof beam, steel H 294 x 200": (6.5, 11.4, .20, .30, 756, 11100, 205, 156, 1), "Ridge beam, glulam 150 x 450": (6.5, 5.2, .15, .45, 5063, 113906, 10.5, 10, 2), "Loft joists, 100 x 220 at 0.48": (4.4, 2.0, .10, .22, 807, 8873, 10.5, 10, 1.2)}   # joists carry mostly people, who do not stay for years
FLIGHTS = [
    Flight("SIDE B, upper flight", *LB, DN_L, Y0, B / 2, G, 10), Flight("SIDE B, lower flight", *LA, Y0, DN_L, B, B / 2, 10),
    Flight("Loft, lower flight", *LA, Y0, UP_L, G, L / 2, 9), Flight("Loft, upper flight", *LB, UP_L, Y0, L / 2, L, 9),
    Flight("Court, lower flight", 4.70, 7.04, 16.40, 17.40, B, B / 2, 10, "x"), Flight("Court, upper flight", 7.04, 4.70, 17.55, 18.55, B / 2, G, 10, "x")]
LANDINGS = [("SIDE B half landing", 0, LA[1], DN_L, DN_L + SW, B / 2), ("Loft half landing", 0, LA[1], UP_L, UP_L + SW, L / 2), ("Court half landing", 7.04, 8.24, 16.40, 18.55, B / 2)]
WELL = (0, XS, Y0, DN_L + SW)                                                 # opening in the ground slab
LIFT = (0.0, 1.60, 14.45, 15.95)                                             # platform lift, SIDE B and SIDE A; the shaft is open through the slab
CAR = (.10, 1.50, 14.72, 15.82)                                              # its car, 1.40 deep and 1.10 wide inside; the guide rails stand beside it
REFUGE = (1.80, 2.70, 14.45, 15.85)                                          # waiting place for a wheelchair user in SIDE B, with a call point: a lift is not used in a fire
LANE_ = (5.55, 6.70, 2.45, 4.95)                                             # kept free of standing guests: the way to the lobby doors, marked by a brass line in the floor
SKY = (5.40, 8.40, 10.10, 11.50)                                             # skylight over the checkout

# ---------------------------------------------------------------- walls: level, x0, x1, y0, y1, openings [(a0, a1, z0, z1)] along the long side
WALLS, OPEN = [], []


def wall(lv, x0, x1, y0, y1, *op, h=None, name="wall", mat="partition"): WALLS.append(dict(lv=lv, x0=x0, x1=x1, y0=y0, y1=y1, op=list(op), h=h, name=name, mat=mat))


DR = 2.10                                                                     # door height
# SIDE B
wall("B", -TW, 0, -TR, D + TF, h=-B, name="left retaining wall", mat="concrete")
wall("B", -TW, W, -TR, 0, name="front retaining wall", mat="concrete")
wall("B", 0, W, D, D + TF, (3.25, 4.35, 0, DR), (8.30, 9.45, .90, 2.30), name="wall to the court", mat="concrete")
wall("B", 0, XS + TP, 2.90, 3.00, (.12, .97, 0, DR), name="washroom front")
wall("B", 1.50, 1.60, 0, 2.90, (.08, .68, 0, DR), (.90, 1.65, 0, DR), (2.05, 2.80, 0, DR), name="cubicle fronts")
wall("B", 1.60, XS, .75, .82, name="cupboard partition"); wall("B", 1.60, XS, 1.82, 1.89, name="cubicle partition")
wall("B", XS, XR, 0, 2.90, name="washroom side"); wall("B", XS, XR, 3.00, 4.31, (3.07, 4.20, 0, DR), name="lobby front, stair side")
wall("B", XR, 5.25, 2.35, 2.45, (3.24, 4.24, 0, DR), name="accessible WC front"); wall("B", 5.15, 5.25, 0, 2.35, name="accessible WC side")
wall("B", 5.40, 5.50, 2.35, 4.54, (2.75, 4.15, 0, DR), name="sound lobby front", mat="glazed"); wall("B", 5.25, 5.40, 2.35, 2.45, name="sound lobby return"); wall("B", XR, 5.40, 4.44, 4.54, name="sound lobby side"); wall("B", -TW, XS - TR, D + TF, D + TR, name="rear retaining wall", mat="concrete")
wall("B", XS - .05, XR, 4.40, 8.45, h=-B, name="stair wall", mat="concrete"); wall("B", LB[1], LA[0], 4.40, DN_L, h=2.80, name="stair spine", mat="concrete")
wall("B", 0, SW, 4.40, 4.48, (.30, 1.10, 0, DR), name="chair store front")
wall("B", 0, XS, 8.35, 8.45, name="bar end wall", mat="concrete")
wall("B", 0, W, 12.90, 13.00, (.70, 1.55, 0, DR), (3.25, 4.35, 0, DR), (5.00, 5.95, STAGE[4], STAGE[4] + DR), name="stage and bar wall", mat="concrete")
wall("B", XS, XR, 13.00, 14.35, (13.20, 14.10, 0, DR), name="drinks store side"); wall("B", 0, XR, 14.25, 14.35, name="drinks store back")
wall("B", LIFT[1], LIFT[1] + .10, 14.35, D, (14.85, 15.75, 0, DR), name="lift front", mat="concrete")
wall("B", 4.55, 4.65, 13.00, D, (14.75, 15.75, 0, DR), name="backstage side"); wall("B", 6.25, 6.35, 13.00, D, (14.85, 15.70, 0, DR), name="green room side")
# SIDE A
wall("G", -TW, 0, -TF, 8.90, h=L, name="left party wall", mat="outer"); wall("G", -TW, 0, 8.90, D + TF, h=FLAT, name="left party wall", mat="outer")
wall("G", -TW, W, -TF, 0, (.05, .90, .05, 2.55), (.90, 2.70, 0, 2.55), (3.65, 5.65, .45, 2.45), (6.45, 9.30, .90, 2.55), h=L, name="street front", mat="outer")
wall("G", 0, W, D, D + TF, (3.25, 4.45, 0, DR), (6.40, 8.80, 1.30, 2.30), name="rear wall", mat="outer")
wall("G", 0, W, 13.00, 13.10, (3.25, 4.45, 0, DR), (8.56, 9.47, 0, DR), name="back of house wall")
wall("G", XS, XR, 13.10, 14.35, (13.25, 14.10, 0, DR), name="staff room side"); wall("G", 1.45, 1.55, 13.10, 14.25, (13.35, 14.05, 0, DR), name="staff WC side"); wall("G", 0, XR, 14.25, 14.35, name="staff room back")
wall("G", LIFT[1], LIFT[1] + .10, 14.35, D, (14.85, 15.75, 0, DR), name="lift front", mat="concrete")
wall("G", 4.55, 4.65, 13.10, D, (14.40, 15.40, 0, DR), name="stock room side")
# loft
wall("L", -TW, 0, -TF, 8.90, name="left party wall", mat="outer")
wall("L", -TW, W, -TF, 0, (.55, 2.55, .85, 1.95), (3.65, 5.65, .85, 1.95), (6.90, 8.90, .85, 1.95), name="loft front", mat="outer")
wall("L", 0, W, 8.70, 8.90, (.50, 2.50, .95, 1.90), (3.60, 6.20, .95, 1.90), (6.70, 9.20, .95, 1.90), name="clerestory", mat="outer")
wall("L", XS, XR, 0, 4.31, (.10, 1.15, 0, DR), name="listening wall")
wall("L", XS, XR, 4.43, LOFT_Y - .06, name="listening room glass, stair side", mat="glazed"); wall("L", XS, W, LOFT_Y - .06, LOFT_Y, name="listening room glass, shop side", mat="glazed")
TO_ROOF = ("listening wall", "listening room glass, stair side", "listening room glass, shop side")      # these run up to the slope of the roof

# columns and posts: level, x0, x1, y0, y1
COLUMNS = [("B", XS - .05, XR + .06, 4.31, 4.60), ("B", XS - .05, XR + .06, 8.45, 8.88), ("B", XS - .05, XR + .06, 12.84, 13.138),           # cased steel, under the beams of the frame lines
           ("G", XS, XR, 4.31, 4.43), ("G", XS, XR, LOFT_Y - .15, LOFT_Y), ("G", XS, XR, 8.72, 8.88), ("G", XS, XR, 12.985, 13.115), ("L", XS, XR, 4.31, 4.43)]
for lv_, *q in COLUMNS: wall(lv_, *q, name="column", mat="structure")

# ---------------------------------------------------------------- doors: every leaf with its movement
DOORS = []


def swing(name, lv, hinge, w, closed, open_, use, h=DR): DOORS.append(dict(kind="swing", name=name, lv=lv, hinge=hinge, w=w, closed=closed, open=open_, use=use, h=h))
def slide(name, lv, rect, move, use, h=DR): DOORS.append(dict(kind="slide", name=name, lv=lv, rect=rect, move=move, use=use, h=h))      # rect: closed leaf


# angles: direction of the leaf seen from the hinge, degrees, 0 = +x, 90 = +y
slide("Street entrance, left leaf", "G", (.90, 1.80, .02, .06), (-.85, 0), "public", 2.20); slide("Street entrance, right leaf", "G", (1.80, 2.70, .02, .06), (.85, 0), "public", 2.20)
slide("Washroom", "B", (.07, 1.02, 3.01, 3.05), (.90, 0), "public"); slide("Accessible WC", "B", (3.19, 4.29, 2.46, 2.51), (1.04, 0), "public")
swing("Lobby door to the stair", "B", (XS, 3.09), 1.09, 90, 180, "public")                             # stands open on magnets, falls shut when the band plays or the alarm goes; opens towards the stair
swing("Cubicle 1", "B", (1.50, .90), .75, 90, 190, "public", 2.0); swing("Cubicle 2", "B", (1.50, 2.05), .75, 90, 190, "public", 2.0); swing("Cleaning cupboard", "B", (1.50, .08), .60, 90, 180, "staff", 2.0)
swing("Sound lobby, leaf 1", "B", (5.40, 2.75), .95, 90, 180, "public"); swing("Sound lobby, leaf 2", "B", (5.40, 4.15), .45, -90, -180, "public")
swing("Cloak and chair store", "B", (.30, 4.40), .80, 0, -90, "staff")
swing("SIDE B second exit", "B", (4.35, 13.00), 1.10, 180, 90, "public"); swing("Court door", "B", (3.25, D + TF), 1.10, 0, 90, "public")
swing("Bar gate", "B", (2.475, 12.865), .90, -90, -175, "staff", 1.0); slide("Drinks store, bar side", "B", (.65, 1.60, 13.01, 13.05), (.90, 0), "staff"); swing("Drinks store, corridor side", "B", (XS, 14.10), .90, -90, -180, "staff")
swing("Backstage", "B", (4.65, 15.75), 1.00, -90, 0, "staff"); swing("Green room", "B", (6.35, 15.70), .85, -90, 0, "staff")
for q in "BG": slide(f"Lift, SIDE {'B' if q == 'B' else 'A'}, leaf 1", q, (1.565, 1.59, 14.84, 15.31), (0, -.45), "public"); slide(f"Lift, SIDE {'B' if q == 'B' else 'A'}, leaf 2", q, (1.53, 1.555, 15.29, 15.76), (0, -.90), "public")
swing("To lift and rear exit", "G", (4.45, 13.10), 1.20, 180, 90, "public"); swing("Rear entrance", "G", (4.45, D + TF), 1.20, 180, 90, "public")
slide("Stock room, counter side", "G", (8.51, 9.52, 13.11, 13.15), (-.95, 0), "staff"); swing("Stock room, corridor side", "G", (4.65, 15.40), 1.00, -90, 0, "staff")
swing("Staff room", "G", (XS, 13.25), .80, 90, 180, "staff"); swing("Staff WC", "G", (1.55, 14.05), .70, -90, 0, "staff")
swing("Counter gate, left", "G", (4.62, 12.37), .80, -90, 0, "staff", .95); swing("Counter gate, right", "G", (8.53, 10.55), 1.04, 0, 90, "staff", .95)
swing("Loft stair gate", "G", (2.92, 4.11), 1.42, 180, 270, "public", 2.36); slide("Listening room", "L", (2.955, 2.995, .05, 1.20), (0, 1.12), "public")      # the gate is locked with the roller grille: then the hall serves SIDE B only

# ---------------------------------------------------------------- furniture and fittings: level, name, x0, x1, y0, y1, z0, z1 above the floor
FURN = []


def f(lv, name, x0, x1, y0, y1, z0, z1, kind="fixed", round_=False): FURN.append(dict(lv=lv, name=name, x0=x0, x1=x1, y0=y0, y1=y1, z0=z0, z1=z1, kind=kind, round=round_))
def c(lv, name, x, y, r, z0, z1, kind="fixed"): f(lv, name, x - r, x + r, y - r, y + r, z0, z1, kind, True)


# --- SIDE A
IS = ((4.65, 5.55), (7.00, 7.90)); IY = (3.30, 7.70); BAY = .3667                                       # two browser islands, each 12 bays per side, with a lower tier of crates z .08 .. .45
for k, (a, b) in enumerate(IS): f("G", f"Browser island {k + 1}", a, b, *IY, 0, .92, "stock")
TREAD = lambda y: FLIGHTS[2].riser * (min(int((y - Y0) / GO + 1e-6), 7) + 1)                          # tread height of the loft flight at y
for k, (a, n) in enumerate(((4.96, 1), (5.52, 2), (6.08, 2))): f("G", f"Step chest {k + 1}, {n} high", 2.56, XS, a, a + (.505 if k == 2 else .56), .21 if k == 2 else .06, TREAD(a + .01) - .04, "stock")
f("G", "New arrivals table", 4.75, 6.05, 1.35, 1.95, 0, .80, "stock"); f("G", "Face-out stand towards the door", 4.39, 4.73, 1.45, 1.85, 0, 1.45, "stock"); f("G", "Face-out ledges on the party wall", 9.505, W, 3.30, 7.70, 1.18, 1.95, "stock"); f("G", "Round window ledge", 3.65, 5.65, 0, .42, 0, .42)
f("G", "Listening bar", 6.40, 8.30, 0, .58, .86, .92); f("G", "Listening bar, decks", 6.60, 8.10, .08, .46, .92, 1.10); f("G", "Low listening place", 8.30, 9.20, 0, .58, .70, .74); f("G", "Low listening place, deck", 8.45, 9.05, .08, .46, .74, .92)
for k, x in enumerate((6.90, 7.86)): c("G", f"Listening stool {k + 1}", x, .82, .17, 0, .64, "seat")
f("G", "Checkout counter", 5.80, 8.50, 10.20, 10.90, 0, .95); f("G", "Low counter section", 4.60, 5.80, 10.20, 10.90, .70, .76); f("G", "Shop till", 6.00, 6.45, 10.45, 10.85, .95, 1.30); f("G", "Records bought in, on the counter", 7.40, 8.40, 10.30, 10.80, .95, 1.27, "stock"); f("G", "Counter return", 4.60, 5.05, 10.90, 11.55, 0, .95)
f("G", "Back counter, packing and cleaning", 4.75, 8.40, 12.42, 12.97, 0, .92); f("G", "Reserved records shelf", 4.75, 8.40, 12.62, 12.97, 1.40, 2.30, "stock")
f("G", "Singles wall, 7 and 10 inch", 0, .48, 8.90, 12.60, 0, .92, "stock"); f("G", "Singles wall shelves", 0, .22, 8.90, 12.60, 1.25, 2.10, "stock")
f("G", "Singles table", 1.75, 2.45, 9.72, 11.34, 0, .88, "stock")
f("G", "Bench", .55, 1.75, 12.60, 12.98, 0, .44, "seat"); c("G", "Kick stool", 2.02, 12.78, .18, 0, .22)
f("G", "Roller grille box", XS - .06, XR + .06, .08, 4.29, 2.45, 2.75, "hung"); f("G", "Bin store", .30, 2.10, 16.30, 17.10, 0, 1.30)
f("G", "Packing bench with stock below", 6.00, 9.50, 15.38, 15.98, 0, .92, "stock"); f("G", "Stock shelving, front", 4.75, 8.40, 13.20, 13.62, 0, 2.20, "stock")
f("G", "Staff kitchenette", 4.75, 5.65, 15.52, 15.98, 0, .90); f("G", "Staff WC pan", 0, .68, 13.45, 13.83, 0, .42); f("G", "Staff basin", .05, .45, 13.98, 14.24, .60, .82); f("G", "Staff coats on the wall", 2.30, 2.76, 14.02, 14.25, .85, 1.78)
# --- SIDE B: seats near the stage, standing room behind them
TABLES = ((7.15, 8.55), (8.80, 8.55), (7.15, 6.00), (8.80, 6.00))
f("B", "Pan 1", 2.30, XS, 1.13, 1.51, 0, .42); f("B", "Pan 2", 2.30, XS, 2.18, 2.56, 0, .42); f("B", "Cleaner's sink", 2.55, XS, .10, .60, 0, .60)
f("B", "Washroom basin", .05, .87, 0, .42, .55, .85); f("B", "Hand dryer", 0, .11, .49, .75, .95, 1.30)
f("B", "Accessible pan", 3.46, 3.84, 0, .75, 0, .47); f("B", "Hand rinse basin", XR, 3.38, .92, 1.24, .60, .78); f("B", "Washbasin", 4.72, 5.15, .15, .65, .60, .80)
f("B", "Coat hooks", 3.20, 4.60, 4.22, 4.44, 1.00, 1.80)
f("B", "Selector's records", 5.60, 9.30, .02, .38, 0, 2.05, "stock"); f("B", "Selector riser", 6.20, 8.80, .40, 2.25, 0, .20, "stage"); f("B", "Selector and sound desk", 6.20, 8.60, 1.45, 2.20, .20, 1.15)
f("B", "Banquette", XR, 3.70, 4.65, 8.25, 0, .45, "seat")
for k, y in enumerate((5.25, 6.45, 7.65)): f("B", f"Banquette table {k + 1}", 3.78, 4.33, y - .30, y + .30, 0, .72, "table"); f("B", f"Banquette chair {k + 1}", 4.42, 4.86, y - .22, y + .22, 0, .80, "chair")
for k, (x, y) in enumerate(TABLES):
    c("B", f"Table {k + 1}", x, y, .325, 0, .72, "table")
    for q, (dx, dy) in enumerate(((-.58, -.42), (.34, -.58))): f("B", f"Chair {k + 1}{'ab'[q]}", x + dx - .22, x + dx + .22, y + dy - .22, y + dy + .22, 0, .80, "chair")
c("B", "Standing table", 9.20, 3.10, .30, 0, 1.05, "table")
f("B", "Back bar with refrigerators", 0, .60, 8.45, 12.90, 0, .92); f("B", "Bottle and record shelves", 0, .30, 8.45, 12.90, 1.30, 2.20, "stock")
f("B", "Bar counter", 2.24, 2.72, 8.45, 11.10, 1.00, 1.06); f("B", "Bar counter, service end", 2.24, 2.47, 11.10, 11.95, 1.00, 1.06); f("B", "Low bar ledge", 2.50, 2.95, 11.10, 11.95, .74, .78); f("B", "Till", 2.28, 2.64, 8.93, 9.25, 1.06, 1.36)
for n, a, b in (("Ice well and bottle rail", 8.45, 9.65), ("Hand basin", 9.65, 10.05), ("Glass washer", 10.05, 10.65), ("Two-bowl sink", 10.65, 11.35), ("Bin and beer keg, clear top", 11.35, 11.95)): f("B", n, 1.89, 2.37, a, b, 0, .90)                          # pushed 13 cm under the counter top: 1.29 m to work in
for k in range(3): c("B", f"Bar stool {k + 1}", 2.98, 9.74 + k * .59, .18, 0, .76, "seat")
f("B", "Bottle racks", .05, 1.25, 13.90, 14.24, 0, 2.10, "stock"); f("B", "Crates for empties", 1.30, 2.05, 13.88, 14.24, 0, 1.40, "stock"); f("B", "Ice machine", .03, .60, 13.06, 13.62, 0, .85)
x0, x1, y0, y1, h = STAGE
f("B", "Stage", x0, x1, y0, y1, 0, h, "stage"); f("B", "Backstage platform", 4.65, 6.25, 13.00, 13.80, 0, h, "stage"); f("B", "Backstage step", 4.65, 6.25, 13.80, 14.10, 0, h / 2, "stage")            # leaves room to turn an instrument trolley between the step and the open door
f("B", "Drum kit", 7.70, 9.40, 11.03, 12.66, h, h + 1.25, "gear"); f("B", "Double bass", 6.69, 7.19, 11.58, 12.08, h, h + 1.85, "gear"); f("B", "Bass amplifier", 6.22, 6.62, 12.48, 12.78, h, h + .55, "gear")
f("B", "Edge strip beside the pianist", 4.92, 4.975, 10.30, 11.70, h, h + .06, "gear"); f("B", "Stage piano", 5.72, 6.07, 10.30, 11.62, h, h + .95, "gear"); f("B", "Piano bench", 5.22, 5.56, 10.60, 11.32, h, h + .48, "seat"); c("B", "Vocal microphone", 7.95, 10.55, .13, h, h + 1.55, "gear"); f("B", "Subwoofer", 4.95, 5.50, 9.38, 9.88, 0, .50, "gear")
f("B", "Booth monitor, left", 6.00, 6.30, 1.60, 1.90, 2.15, 2.55, "hung"); f("B", "Booth monitor, right", 8.50, 8.80, 1.60, 1.90, 2.15, 2.55, "hung"); f("B", "Lighting bar", 5.62, 8.72, 9.69, 9.75, 2.90, 2.98, "hung"); f("B", "Back light bar", 6.10, 8.95, 12.52, 12.56, 2.95, 3.00, "hung")
f("B", "Absorbers above the banquette", XR, XR + .10, 4.70, 8.20, 1.10, 2.40, "panel"); f("B", "Round absorber behind the drums", 6.95, 8.85, 12.80, 12.90, .78, 2.68, "panel")
f("B", "Silencer in the extract duct", 3.18, 3.54, 3.20, 4.10, 2.44, 2.80, "hung"); f("B", "Stage box", 6.08, 6.18, 12.82, 12.90, h + .30, h + .70, "panel"); f("B", "Extract duct", 3.20, 3.52, 2.60, 14.00, 2.46, 2.78, "hung"); f("B", "Toilet extract, along the lobby", 3.28, 3.44, 1.24, 2.60, 2.54, 2.70, "hung"); f("B", "Toilet extract, across", .62, 3.28, 1.24, 1.40, 2.54, 2.70, "hung"); f("B", "Toilet extract, WC 2", 1.95, 3.28, 2.12, 2.28, 2.54, 2.70, "hung"); f("B", "Stores extract", 2.10, 3.20, 13.52, 13.68, 2.54, 2.70, "hung"); f("B", "Supply duct", 3.56, 3.88, 4.60, 14.00, 2.46, 2.78, "hung"); f("B", "Heat recovery unit", 3.20, 4.45, 14.00, 15.30, 2.42, 2.87, "hung"); f("B", "Fresh and used air to the court", 3.30, 4.30, 15.30, D + TF + .05, 2.46, 2.78, "hung")
f("B", "Monitor left", 6.84, 7.34, 9.98, 10.28, h, h + .33, "gear"); f("B", "Monitor right", 7.99, 8.49, 9.98, 10.28, h, h + .33, "gear")
f("B", "House loudspeaker, left", 4.95, 5.45, 9.45, 9.85, 2.40, 3.02, "hung"); f("B", "House loudspeaker, right", 8.85, 9.35, 9.45, 9.85, 2.40, 3.02, "hung")
f("B", "Green room sofa", 7.95, 9.45, 13.05, 13.85, 0, .75, "seat"); f("B", "Instrument cases", 7.06, 7.82, 13.04, 13.74, 0, 1.90); f("B", "Mirror counter", 7.30, 9.20, 15.52, 15.98, .72, .76); f("B", "Wardrobe and instrument rack", 6.38, 6.98, 13.05, 14.55, 0, 1.90)
c("B", "Green room stool 1", 7.60, 15.35, .17, 0, .46, "seat"); c("B", "Green room stool 2", 8.50, 15.35, .17, 0, .46, "seat")
f("B", "Planter in the court", 8.55, 9.50, 17.40, 18.50, 0, .55)
# --- loft
f("L", "Lobby bookcase", 0, .32, .60, 3.20, 0, 1.60, "stock"); f("L", "Lobby bench", 2.55, 2.95, 2.40, 3.60, 0, .42, "seat")
f("L", "Loudspeaker left", 3.35, 3.90, 1.42, 1.98, 0, 1.15, "gear"); f("L", "Loudspeaker right", 3.35, 3.90, 4.02, 4.58, 0, 1.15, "gear"); f("L", "Equipment console", 3.25, 3.70, 2.25, 3.75, 0, .62, "gear"); f("L", "Turntable shelf on the wall", XR, 3.58, 2.70, 3.30, .80, .84, "gear")
f("L", "Sofa", 6.00, 6.85, 1.95, 4.05, 0, .72, "seat"); f("L", "Low table", 4.88, 5.33, 2.60, 3.40, 0, .32, "table"); [f("L", f"Curtain, {n} {k + 1}", x, x + .42, y, y + .12, 0, 2.20, "panel") for n, y, q in (("window", .04, 5.72), ("glass", 6.08, 5.14)) for k, x in enumerate((3.18, q))]
f("L", "Tatami platform", 7.82, 9.58, 1.25, 4.77, 0, .30, "stage"); f("L", "Tea table", 8.40, 9.05, 2.60, 3.45, .30, .62, "table")
f("L", "Absorbers on the party wall", W - .05, W, 1.70, 4.30, .95, 1.75, "panel"); f("L", "Headphone desk", 5.60, 7.60, 5.70, 6.10, .68, .74); f("L", "Air unit, loft", 6.20, 6.90, .02, .23, 0, .60)
for k, x in enumerate((6.10, 7.10)): c("L", f"Desk stool {k + 1}", x, 5.44, .17, 0, .46, "seat")

# the step chests stand over the stair to SIDE B: a channel under their back edge, hung at one end from the loft flight, and an angle along the stair wall under their front edge
CHEST_STEEL = [("Step chest bearer", 2.56, 2.61, Y0, 6.08, -.04, .058), ("Step chest bearer", 2.56, 2.61, 6.03, 6.59, .11, .208), ("Step chest bearer", 2.56, 2.61, 6.03, 6.08, -.04, .208), ("Step chest hanger", 2.56, 2.61, 6.592, 6.638, .11, 1.342),
               ("Step chest angle", 2.88, 2.95, 4.96, 6.08, -.008, 0), ("Step chest angle", 2.942, 2.95, 4.96, 6.08, -.07, 0), ("Step chest angle", 2.90, 2.971, 6.08, 6.585, .200, .208), ("Step chest angle", 2.963, 2.971, 6.08, 6.585, .13, .208)]

# guards at every edge: level, name, x0, x1, y0, y1, and heights in the building's own datum
T_ = FLIGHTS[2].riser
GUARDS = [("G", "Stair guard, shop side", LA[1], XS, 6.64, WELL[3], 0, 1.10), ("G", "Landing guard, shop side", LA[1], XS, UP_L, UP_L + SW, 1.10, L / 2 + 1.10), ("G", "Landing guard, rear", 0, LA[1], UP_L + SW, UP_L + SW + .06, L / 2 - .20, L / 2 + 1.10), ("G", "Post under the landing", LA[1], LA[1] + .08, UP_L + SW - .08, UP_L + SW, 0, L / 2 - .20),
          ("G", "Stair guard, rear", 0, XS, WELL[3], WELL[3] + .06, 0, 1.10), ("G", "Slat screen between the flights", 1.45, 1.49, Y0 + .05, UP_L, B + 2.80, L + 1.10), ("L", "Stair guard, loft", SW, XS, 4.34, 4.40, L, L + 1.10)]
# doors on the step-free ways: a wheelchair user pulls them with room beside the handle, or they open at the touch of a pad: door -> (level, x, y, face) of its two pads
WHEEL_DOORS = ("Sound lobby, leaf 1", "SIDE B second exit", "To lift and rear exit", "Rear entrance")
POWERED = {"SIDE B second exit": (("B", 4.54, 12.90, "front"), ("B", XR, 14.235, "right")), "To lift and rear exit": (("G", 3.05, 13.00, "front"), ("G", XR, 14.20, "right"))}
GUARDS += [("G", "Flight guard, shop side", LA[1], XS, Y0 + .56 * k + (.05 if k == 0 else 0), Y0 + .56 * (k + 1), T_ * (2 * k + 1) - .035 if k else 0, T_ * (2 * k + 2) + .95) for k in range(4)] + [("G", "Kick board under step chest 3", 2.94, 2.962, 6.09, 6.578, 0, .20)]
GUARDS += [("L", "Street lattice before the loft windows", .30, 9.50, -TF - .10, -TF - .06, L + .85, L + 1.60), ("B", "Court landing guard, between the flights", 6.99, 7.04, 17.4375, 17.5125, B / 2, B / 2 + 1.10), ("G", "Bridge guard", 4.64, 4.70, D + TF, 17.55, 0, 1.10), ("G", "Lane guard", 4.70, W, 18.62, 18.68, 0, 1.10), ("B", "Court landing guard, end", 8.24, 8.29, 16.375, 18.55, B / 2, B / 2 + 1.10), ("B", "Court landing guard, wall side", 7.04, 8.265, 16.35, 16.40, B / 2, B / 2 + 1.10)]
for q_, y_ in ((FLIGHTS[4], 17.41), (FLIGHTS[4], 16.35), (FLIGHTS[5], 17.49)):
    for k in range(3): t_ = q_.treads()[3 * k:3 * k + 3]; GUARDS.append(("B", "Court stair guard", min(q[0] for q in t_), max(q[1] for q in t_), y_, y_ + .05, t_[0][4], t_[2][4] + .95))
for lv, n, a, b, p, q, z0_, z1_ in GUARDS: f(lv, n, a, b, p, q, z0_ - FLOOR[lv], z1_ - FLOOR[lv], "guard")
RAIL = .85                                                                                             # handrails on both sides of every flight, above the nosing line

# ---------------------------------------------------------------- rooms: level, name, x0, x1, y0, y1
# ducts may pass these walls, in sealed sleeves: duct, wall
SLEEVES = {("Toilet extract, along the lobby", "accessible WC front"), ("Toilet extract, across", "washroom side"), ("Toilet extract, across", "cubicle fronts"), ("Toilet extract, WC 2", "washroom side"), ("Stores extract", "drinks store side"), ("Extract duct", "sound lobby side"), ("Extract duct", "stage and bar wall"), ("Supply duct", "stage and bar wall"), ("Fresh and used air to the court", "wall to the court")}
ROOMS = [("G", "Entrance hall", 0, XR, 0, 4.4), ("G", "Record shop", XR, W, 0, 8.7), ("G", "Checkout", XR, W, 8.7, 13.0), ("G", "Singles", 0, XR, 8.45, 13.0), ("G", "Corridor", XR, 4.55, 13.1, D), ("G", "Stock room", 4.65, W, 13.1, D), ("G", "Staff lobby", 1.55, XS, 13.1, 14.25), ("G", "Staff WC", 0, 1.45, 13.1, 14.25), ("G", "Lift", *LIFT),
         ("B", "Arrival", 0, XR, 3.0, 4.4), ("B", "Sound lobby", XR, 5.40, 2.45, 4.44), ("B", "Washroom", 0, 1.5, 0, 2.9), ("B", "WC 1", 1.6, XS, .82, 1.82), ("B", "WC 2", 1.6, XS, 1.89, 2.9), ("B", "Accessible WC", XR, 5.15, 0, 2.35), ("B", "Selector", 5.25, W, 0, 2.45), ("B", "Standing room", 5.50, W, 2.45, 5.0), ("B", "Listening bar and venue", XR, W, 4.54, 9.9), ("B", "Bar", 0, 2.72, 8.45, 12.9), ("B", "Stage", *STAGE[:4]),
         ("B", "Drinks store", 0, XS, 13.0, 14.25), ("B", "Corridor", XR, 4.55, 13.0, D), ("B", "Lift", *LIFT), ("B", "Backstage", 4.65, 6.25, 13.0, D), ("B", "Green room", 6.35, W, 13.0, D), ("B", "Court", *COURT),
         ("L", "Library", 0, XS, 0, 4.4), ("L", "Listening room", XR, W, 0, LOFT_Y), ("L", "Open to the shop", XR, W, LOFT_Y, 8.7)]

# ---------------------------------------------------------------- routes: name -> [(level, [(x, y), ...]), ...], user, least clear width aimed for
_dn = [("G", [(.70, 3.60), (.70, Y0 - .04)]), ("B", [(2.24, Y0), (2.24, 3.70), (3.70, 3.70)])]
ROUTES = {
    "Street to checkout": ([("G", [(1.80, -1.3), (1.80, 1.20), (3.95, 2.70), (3.95, 8.55), (5.20, 8.75), (5.20, 9.52)])], "public", 1.20),
    "Browsing, middle aisle": ([("G", [(3.85, 2.65), (6.28, 2.65), (6.28, 8.60)])], "public", 1.20),
    "Browsing, right aisle": ([("G", [(6.28, 2.65), (8.75, 2.65), (8.75, 8.42), (5.20, 8.45), (5.20, 9.52)])], "public", 1.20),
    "Singles": ([("G", [(3.95, 9.38), (3.00, 9.34), (2.20, 8.92), (1.115, 8.92), (1.115, 11.82), (2.95, 11.82), (3.45, 10.6)])], "public", 1.00),
    "Listening bar": ([("G", [(3.85, 2.65), (6.40, 2.65), (7.10, 1.75), (8.65, 1.60)])], "public", 1.00),
    "Street to listening loft": ([("G", [(1.80, -1.3), (1.80, 1.20), (2.24, 3.2), (2.24, Y0 - .04)]), ("L", [(.70, Y0 - .06), (.70, 3.50), (1.15, 2.40), (1.60, .62), (3.60, .62), (5.30, .66), (7.38, .70), (7.38, 4.90), (6.60, 5.05)])], "public", .95),
    "Street to SIDE B": ([("G", [(1.80, -1.3), (1.80, 1.20), (.70, 3.2), (.70, Y0 - .04)]), ("B", [(2.24, Y0), (2.24, 3.70), (3.70, 3.45), (5.45, 3.45), (6.10, 3.60), (5.85, 4.80), (5.65, 5.20), (5.65, 8.20), (4.10, 9.60)])], "public", 1.00),
    "SIDE B to bar": ([("B", [(5.60, 8.40), (3.95, 9.20), (3.95, 11.4)])], "public", 1.07),
    "SIDE B to washroom": ([("B", [(6.00, 3.45), (2.24, 3.50), (1.40, 3.62), (.56, 3.45), (.52, 2.80), (.375, 2.10), (.375, 1.35), (.40, .84), (.375, 1.35), (.80, 1.29), (1.95, 1.29)])], "public", .70),
    "SIDE B to accessible WC": ([("B", [(6.00, 3.45), (3.75, 3.40), (3.75, 1.95), (4.18, 1.55)])], "public", .90),
    "Second way out of SIDE B": ([("B", [(4.10, 9.60), (4.10, 12.3), (3.88, 13.0), (3.88, 16.3), (3.95, 16.85), (4.70, 16.90)]), ("G", [(4.70, 18.05), (3.80, 18.1), (3.80, 19.4)])], "public", .90),
    "Shop to lift and rear exit": ([("G", [(3.85, 8.90), (3.85, 14.6), (3.85, 16.4), (3.85, 19.4)])], "public", 1.10),
    "Shop into the lift": ([("G", [(3.85, 13.6), (3.80, 15.27), (2.35, 15.27), (.80, 15.27)])], "public", .85),
    "Rear lane to SIDE B, step-free": ([("G", [(3.85, 19.4), (3.80, 15.27), (2.35, 15.27), (.80, 15.27)]), ("B", [(.80, 15.27), (2.35, 15.27), (3.80, 15.0), (3.80, 12.6), (4.10, 11.5), (4.10, 9.6), (5.65, 8.2)])], "public", .85),
    "Lift to SIDE B seats": ([("B", [(.80, 15.27), (2.35, 15.27), (3.80, 15.0), (3.80, 12.6), (4.10, 11.5), (4.10, 9.6), (5.65, 8.2)])], "public", .85),
    "Bartender into the bar": ([("B", [(3.95, 11.4), (3.40, 12.38), (2.30, 12.38), (1.24, 12.34), (1.24, 11.90), (1.24, 8.80)])], "staff", .75),
    "Drinks: lift to bar": ([("B", [(2.35, 15.2), (3.70, 15.2), (3.70, 13.65), (2.60, 13.50), (1.135, 13.47), (1.135, 12.5), (1.00, 11.0)])], "staff", .80),
    "Bottles and waste: bar to lane": ([("B", [(1.00, 11.0), (1.135, 12.5), (1.135, 13.47), (2.60, 13.50), (3.70, 13.65), (3.70, 15.2), (2.35, 15.2)]), ("G", [(2.35, 15.2), (3.85, 15.3), (3.85, 18.95), (2.70, 18.95), (1.50, 17.90)])], "staff", .80),
    "Musicians: lift to stage": ([("B", [(2.35, 15.2), (5.15, 15.25), (5.15, 14.3), (5.45, 13.4), (5.47, 12.4), (5.32, 11.80)])], "staff", .80),
    "Instruments: lift to the backstage step": ([("B", [(2.35, 15.2), (4.20, 15.25), (5.45, 14.96), (5.45, 14.78)])], "staff", .80),
    "Tables into the store for a concert": ([("B", [(5.86, 6.3), (5.87, 5.1), (6.08, 3.75), (5.60, 3.47), (3.70, 3.47), (2.24, 3.60), (.72, 3.68), (.69, 4.6), (.52, 5.2), (.50, 5.6)])], "staff", .70),
    "Green room to stage": ([("B", [(8.10, 14.7), (6.85, 15.25), (5.40, 15.25), (5.35, 14.3), (5.45, 13.4), (5.47, 12.4)])], "staff", .70),
    "Drummer to the stool": ([("B", [(5.47, 12.4), (5.95, 12.16), (6.39, 11.74), (6.40, 11.32), (7.38, 11.30), (7.52, 11.62), (7.52, 12.44)])], "staff", .50),
    "Selector": ([("B", [(5.85, 3.0), (5.85, 1.02), (6.30, .90), (7.40, .92)])], "staff", .80),
    "Delivery: lane to stock room": ([("G", [(3.85, 19.4), (3.85, 14.9), (5.60, 14.9), (6.60, 14.4)])], "staff", .90),
    "Staff: stock room to counter": ([("G", [(6.60, 14.4), (9.02, 14.3), (9.02, 12.3), (8.75, 12.01), (8.20, 11.95), (5.60, 11.65)])], "staff", .85),
    "Staff: shop floor to counter": ([("G", [(3.85, 9.6), (3.50, 10.6), (3.42, 11.95), (4.35, 11.95), (5.60, 11.95)])], "staff", .75)}

# where the aimed widths come from: figures published for planning, used as targets for this model and not as proof of compliance (docs/v3/DESIGN.md lists the sources)
AIM_FROM = {1.20: "main way of a small shop: two people pass, wheelchair and person pass", 1.10: "wheelchair with room at the hands, door on the way", 1.07: "aisle in front of a bar with stools", 1.00: "one wheelchair with room to steer", .95: "stair and loft: one person and a hand on the rail",
            .90: "one wheelchair, straight on; way out for this number of guests", .85: "wheelchair through a door or beside a post, straight on", .80: "one person with a crate, or a hand truck", .75: "one person working", .70: "one person, door of a cubicle, or one person carrying a cafe table", .50: "one player between instruments"}

# only on the model: the plan draws the drum kit as one block. From beside the kit round the floor tom to the stool.
LAST_METRE = {"Drummer to the stool": [(7.55, 12.44), (8.02, 12.47)]}
BAND_FIRST = ("Drummer to the stool", "Musicians: lift to stage", "Green room to stage")                 # walked before the other players sit down; every other route has them in their places
# places where somebody has to turn round on the spot: level, name, x, y, bodies, free play in m for finding the best spot
TURNS = [("B", "WC 1", 1.95, 1.32, "adult", .10), ("B", "WC 2", 1.95, 2.40, "adult", .10), ("B", "accessible WC", 4.18, 1.58, "wheelchair", .10), ("B", "refuge beside the lift", 2.30, 15.15, "wheelchair", .20), ("B", "in front of the bar, low ledge", 3.95, 11.50, "wheelchair", .20), ("G", "before the checkout", 5.20, 9.35, "wheelchair", .20),
         ("G", "listening bar, low place", 8.70, 1.75, "wheelchair", .20), ("G", "rear entrance, at the bell", 3.10, 17.35, "wheelchair", .20)]
PARKED = [("B", "beside the pan in the accessible WC", 4.36, .70, -90), ("G", "at the bell of the rear entrance", 2.74, 16.70, 0), ("B", "in the refuge", 2.25, 15.15, 90), ("G", "at the low listening place", 8.75, .96, -90)]      # a wheelchair standing still: level, place, x, y, heading
# a concert: the two rear tables go into the store, sixteen stay seated and about twenty-four stand; the lane to the lobby stays free
CONCERT = dict(tables_out=(3, 4), stored_tables=((1.82, 7.94), (2.58, 7.94)), stored_chairs=((1.15, 7.26), (1.65, 7.26), (2.15, 7.26), (2.65, 7.26)), zone=(6.96, 9.58, 2.60, 6.80), standing=24, routes=("Street to SIDE B", "SIDE B to bar", "SIDE B to washroom", "SIDE B to accessible WC", "Second way out of SIDE B", "Lift to SIDE B seats", "Rear lane to SIDE B, step-free"))

# a body that has another way: the washroom has its accessible room next door, the stage and stores are reached by lift and trolley
NO_WHEELS = {"SIDE B to washroom": "the accessible WC is the door beside it", "Drinks: lift to bar": "storage way, tested with a loaded hand truck", "Bottles and waste: bar to lane": "storage way, tested with a loaded hand truck",
             "Tables into the store for a concert": "a store", "Bartender into the bar": "working space behind the counter, 0.90 m wide at the column", "Drummer to the stool": "place of one player between the instruments; the stage has two steps", "Staff: stock room to counter": "comes in by the left gate, from the shop floor"}
STEP_FREE = ("Street to checkout", "Browsing, middle aisle", "Browsing, right aisle", "Singles", "Listening bar", "SIDE B to bar", "SIDE B to accessible WC", "Shop to lift and rear exit", "Shop into the lift", "Rear lane to SIDE B, step-free", "Lift to SIDE B seats", "Delivery: lane to stock room")      # must stay free of steps
CARRY = ("Tables into the store for a concert",)
TROLLEY = ("Instruments: lift to the backstage step", "Drinks: lift to bar", "Bottles and waste: bar to lane", "Delivery: lane to stock room", "Staff: stock room to counter")

# people for scale: level, x, y, heading in degrees (0 = +x), height, pose
PEOPLE = [("G", 1.80, 2.05, 100, 1.72, "stand"), ("G", 4.32, 4.60, 0, 1.58, "stand"), ("G", 3.55, 5.90, 90, 1.80, "stand"), ("G", 6.68, 6.10, 0, 1.68, "stand"), ("G", 7.80, 9.88, 90, 1.65, "stand"), ("G", 6.70, 11.24, -90, 1.75, "stand"), ("G", 7.86, .84, -90, 1.62, "stool"), ("G", 5.00, 9.55, 90, 1.60, "wheelchair"), ("G", 7.60, 14.95, 90, 1.70, "stand"),
          ("L", 6.42, 3.00, 180, 1.70, "sit"), ("L", 6.42, 2.30, 180, 1.60, "sit"), ("L", 6.10, 5.44, 90, 1.75, "sit"), ("L", .86, 2.30, 180, 1.80, "stand"),
          ("B", 1.49, 9.05, 0, 1.75, "stand"), ("B", 1.49, 11.00, 0, 1.62, "stand"), ("B", 2.98, 9.74, 180, 1.70, "stool"), ("B", 3.42, 5.25, 0, 1.65, "sit"), ("B", 3.42, 7.65, 0, 1.78, "sit"), ("B", 6.57, 8.10, 60, 1.66, "sit"), ("B", 3.42, 6.45, 0, 1.74, "sit"), ("B", 6.57, 5.55, 60, 1.69, "sit"), ("B", 7.30, 3.75, 90, 1.80, "stand"), ("B", 8.62, 3.25, 60, 1.63, "stand"),
          ("B", 7.95, 10.86, -90, 1.68, "stand"), ("B", 6.66, 12.17, -78, 1.82, "stand"), ("B", 8.55, 12.28, -90, 1.75, "sit"), ("B", 5.38, 10.96, 0, 1.70, "sit"), ("B", 7.40, 1.17, 90, 1.72, "stand"), ("B", 8.10, 13.55, 90, 1.70, "sit"), ("B", 3.88, 15.64, -90, 1.66, "stand")]


def solids():
    """Every part as (x0, x1, y0, y1, z0, z1, kind, name): the massing that the sections cut, the checks test and the grey model shows."""
    S = []; a = lambda k, n, *q: S.append((*q, k, n)); s_ = "structure"
    for w in WALLS:
        base = FLOOR[w["lv"]]; zt = {"B": -SLAB, "G": L - LOFT_T, "L": EAVE}[w["lv"]] if w["h"] is None else base + w["h"]
        if w["lv"] == "G" and w["y0"] >= 8.7 and w["h"] is None: zt = FLAT
        X = w["x1"] - w["x0"] > w["y1"] - w["y0"]; A, Z = ("x0", "x1") if X else ("y0", "y1"); t = w[A]; k = {"partition": "wall", "glazed": "glazed"}.get(w["mat"], s_)

        def put(p, q, z_a, z_b):
            if q - p > .005 and z_b - z_a > .005: a(k, w["name"], *((p, q, w["y0"], w["y1"]) if X else (w["x0"], w["x1"], p, q)), z_a, z_b)
        for o in sorted(w["op"]): put(t, o[0], base, zt); put(o[0], o[1], base, base + o[2]); put(o[0], o[1], base + o[3], zt); t = o[1]
        put(t, w[Z], base, zt)
        if w["name"] in TO_ROOF:
            if X: a(k, w["name"], w["x0"], w["x1"], w["y0"], w["y1"], EAVE, roof_z(w["y1"]))
            else: n = max(1, round((w["y1"] - w["y0"]) / .7)); [a(k, w["name"], w["x0"], w["x1"], w["y0"] + (w["y1"] - w["y0"]) * i / n, w["y0"] + (w["y1"] - w["y0"]) * (i + 1) / n, EAVE, min(roof_z(w["y0"] + (w["y1"] - w["y0"]) * (i + e) / n) for e in (0, 1))) for i in range(n)]
    for k in range(12): y = -.2 + k * 9.1 / 12; a(s_, "Gable wall", -TW, 0, y, y + 9.1 / 12, EAVE, min(roof_z(y), roof_z(y + 9.1 / 12)))
    a(s_, "SIDE B floor slab", -TW, W, -TR, D + TF, B - .30, B); a(s_, "Court floor", XS - TR, W, D + TF, COURT[3] + TR, B - .30, B)
    for q in ((-TW, W, -TR, WELL[2]), (WELL[1], W, WELL[2], WELL[3]), (-TW, W, WELL[3], LIFT[2] - .10), (LIFT[1], W, LIFT[2] - .10, D), (-TW, W, D, D + TF)): a(s_, "Ground slab", *q, -SLAB, 0)
    for y in YF[1:4]: a(s_, "Concrete beam", XR if y == YF[1] else 0, W, y - .15, y + .15, -SLAB - BEAM, -SLAB)
    a(s_, "Slab edge beam at the stair", 0, XR, Y0 - .30, Y0, -SLAB - BEAM, -SLAB)
    a(s_, "Bridge", *BRIDGE, D + TF, COURT[3] + TR, -.20, 0); a(s_, "Court retaining wall", XS - TR, W, COURT[3], COURT[3] + TR, B, 0); a(s_, "Court side wall", XS - TR, XS, D + TF, COURT[3], B, 0)
    for q in ((0, W, 0, Y0), (XS, W, Y0, LOFT_Y)): a("timber", "Loft floor", *q, L - .05, L)
    for k in range(20): a("timber", "Joist", .20 + k * .49, .30 + k * .49, 0, Y0 - .12 if .3 + k * .49 < XS else LOFT_Y - .15, L - .27, L - .05)
    a("steel", "Loft beam, steel H 300 x 150", XS, W, 4.295, 4.445, L - .35, L - .05); a("timber", "Trimmer at the stair head", 0, XS, Y0 - .12, Y0, L - .35, L - .05); a("timber", "Loft edge beam", XS, W, LOFT_Y - MEMBERS["Loft edge beam, glulam 150 x 450"][2], LOFT_Y, L - MEMBERS["Loft edge beam, glulam 150 x 450"][3], L)
    a(s_, "Clerestory beam, cased steel", 0, W, 8.70, 8.90, FLAT - .15, FLAT - .15 + MEMBERS["Clerestory beam, steel H 400 x 200"][3]); a(s_, "Roof beam", 0, W, 12.95, 13.15, FLAT - .30, FLAT); a("steel", "Landing edge channel", LA[1] - .06, LA[1], UP_L, UP_L + SW, L / 2 - .20, L / 2)
    a("timber", "Ridge beam", 0, W, RIDGE_Y - .075, RIDGE_Y + .075, roof_z(RIDGE_Y) - .45, roof_z(RIDGE_Y)); a("timber", "Post to the ridge", XS, XR, 4.31, 4.43, EAVE, roof_z(RIDGE_Y) - .45)
    for q in ((-TW, SKY[0], 8.90, D + TF), (SKY[1], W, 8.90, D + TF), (SKY[0], SKY[1], 8.90, SKY[2]), (SKY[0], SKY[1], SKY[3], D + TF)): a(s_, "Flat roof", *q, FLAT, FLAT + FLAT_T)
    for q in ((-TW, -.05, 8.90, D + TF), (-.05, W, D, D + TF)): a(s_, "Parapet", *q, FLAT + FLAT_T, FLAT + FLAT_T + .25)
    a("glass", "Skylight", *SKY, FLAT + FLAT_T, FLAT + FLAT_T + .15)
    [a("roof", "Pent roof", -TW, W, PENT[0] + .2 * k, PENT[0] + .2 * (k + 1), PENT[1] + PENT[2] * .2 * k, PENT[1] + PENT[2] * .2 * (k + 1) + PENT[3]) for k in range(4)]; a("timber", "Shop front lintel", 0, W, -TF - .06, -TF, 2.55, 2.75)
    for q in FLIGHTS:
        for t in q.treads():
            if q is FLIGHTS[2]: a("stair", q.name, t[0], 2.56, t[2], t[3], max(t[4] - .20, 0), t[4]); a("stair", q.name, 2.56, t[1], t[2], t[3], t[4] - .04, t[4])      # over the step chests only the tread
            else: a("stair", q.name, *t[:4], max(t[4] - .20, B), t[4])
    for n, *q in CHEST_STEEL: a("steel", n, *q)
    for n, *q, z in LANDINGS: a("stair", n, *q, z - .20, z)
    for q in FURN: a({"guard": "guard", "gear": "gear"}.get(q["kind"], "furniture"), q["name"], q["x0"], q["x1"], q["y0"], q["y1"], FLOOR[q["lv"]] + q["z0"], FLOOR[q["lv"]] + q["z1"])
    return S


if __name__ == "__main__":
    for q in FLIGHTS: print(f"{q.name:24s} {q.n:2d} risers of {q.riser * 1000:.1f} mm, going {q.going * 1000:.0f}, width {q.width:.2f}, 2R+G {2 * q.riser * 100 + q.going * 100:.1f} cm")
    for lv, n, a, b, p, q in ROOMS: print(lv, f"{n:26s} {b - a:5.2f} x {q - p:5.2f} = {(b - a) * (q - p):6.1f} m2, clear {clear(lv, (a + b) / 2, (p + q) / 2):.2f}")
