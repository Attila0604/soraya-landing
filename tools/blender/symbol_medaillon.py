"""Seriöse Symbol-Medaillons (Horoskop- und Partner-Zeilen), transparent:
symbol_medaillon.py <ziel.png> <kante> <samples> <stern|venus|sonne|mond|trigon|quadrat|ringe|merkur|jupiter|saturn|eins|zwei|drei|feuer|erde|luft|wasser|kardinal|fix|beweglich|mars|uranus|neptun|pluto>
Goldene Münze mit erhabenem Rand, Spiegel aus dunkler Nacht-Emaille, darauf ein klassisches Zeichen als polierte Goldlinie."""
import bpy, math, sys
from mathutils import Vector

Z, B, SA, ART = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(farbe, metall=0, rau=.5, coat=0):
    m = bpy.data.materials.new('m'); m.use_nodes = True
    i = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs
    i['Base Color'].default_value = (*farbe, 1); i['Metallic'].default_value = metall; i['Roughness'].default_value = rau
    if coat: i['Coat Weight'].default_value = coat; i['Coat Roughness'].default_value = .06
    return m


gold = mat((1, .76, .36), 1, .17)
gold_satin = mat((.95, .68, .3), 1, .36)
emaille = mat((.016, .014, .045), 0, .62)
teile = []

# Muenze: Scheibe + erhabener Rand (vorne zur Kamera = -y)
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=.94, depth=.16, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0))
o = bpy.context.object; o.data.materials.append(gold_satin); bpy.ops.object.shade_smooth()
b = o.modifiers.new('b', 'BEVEL'); b.width = .035; b.segments = 5; teile.append(o)
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=.8, depth=.02, location=(0, -.08, 0), rotation=(math.pi / 2, 0, 0))
o = bpy.context.object; o.data.materials.append(emaille); bpy.ops.object.shade_smooth(); teile.append(o)
for r, d in ((.86, .05), (.76, .016)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=d, major_segments=128, minor_segments=16, location=(0, -.085, 0), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object; o.data.materials.append(gold); bpy.ops.object.shade_smooth(); teile.append(o)

Y = -.1   # Ebene des Zeichens vor der Emaille
D = .064  # Strichstaerke (am Handy ~30 px gross: kraeftig genug)


def linie(pkt, zu=False, d=D):
    cu = bpy.data.curves.new('l', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = d; cu.bevel_resolution = 8; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pkt) - 1); sp.use_cyclic_u = zu
    for q, (x, z) in zip(sp.points, pkt):
        q.co = (x, Y, z, 1)
    o = bpy.data.objects.new('l', cu); sc.collection.objects.link(o); o.data.materials.append(gold); teile.append(o)


def kreis(cx, cz, r, von=0, bis=360, n=96):
    zu = (bis - von) >= 360
    m = n if zu else n + 1
    return [(cx + r * math.cos(math.radians(von + (bis - von) * k / n)), cz + r * math.sin(math.radians(von + (bis - von) * k / n))) for k in range(m)], zu


def glatt(pkt, n=10):
    """Catmull-Rom: weiche Kurve durch die Punkte (fuer Jupiter/Saturn)."""
    p = [pkt[0]] + list(pkt) + [pkt[-1]]; aus = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            aus.append(tuple(.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    aus.append(pkt[-1]); return aus


def roemisch(n):
    """I, II, III mit Serifen (Themen im Jahreshoroskop)."""
    xs = {1: [0], 2: [-.13, .13], 3: [-.24, 0, .24]}[n]; h = .34
    for x in xs:
        linie([(x, -h), (x, h)])
    linie([(xs[0] - .12, h), (xs[-1] + .12, h)]); linie([(xs[0] - .12, -h), (xs[-1] + .12, -h)])


def punkt(x, z, r):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, Y, z)); o = bpy.context.object
    o.data.materials.append(gold); bpy.ops.object.shade_smooth(); teile.append(o)


if ART == 'stern':      # Fokus: Achtstrahl-Stern (Polarstern)
    p = []
    for k in range(16):
        w = math.pi / 2 - k * math.pi / 8
        r = (.58 if k % 4 == 0 else .4) if k % 2 == 0 else .15
        p.append((r * math.cos(w), r * math.sin(w)))
    linie(p, True, .05); punkt(0, 0, .08)
elif ART == 'venus':    # Liebe: Venus
    linie(*kreis(0, .17, .26)); linie([(0, -.09), (0, -.58)]); linie([(-.19, -.36), (.19, -.36)])
elif ART == 'sonne':    # Beruf / Lebensweg: Sonne
    linie(*kreis(0, 0, .4)); punkt(0, 0, .1)
elif ART == 'mond':     # Ritual: Mondsichel
    R, cx2, r2 = .44, .2, .36
    aussen = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in range(40, 321, 4)]
    aussen = [p for p in aussen if (p[0] - cx2) ** 2 + p[1] ** 2 >= r2 * r2 - 1e-6]
    innen = [(cx2 + r2 * math.cos(math.radians(a)), r2 * math.sin(math.radians(a))) for a in range(330, 29, -4)]
    innen = [p for p in innen if p[0] ** 2 + p[1] ** 2 <= R * R + 1e-6]
    linie(aussen + innen, True, .058)
elif ART == 'trigon':   # Harmonie: Trigon
    linie([(.5 * math.cos(math.radians(90 + 120 * k)), .5 * math.sin(math.radians(90 + 120 * k)) - .06) for k in range(3)], True)
elif ART == 'quadrat':  # Spannung: Quadrat
    a = .36; linie([(-a, -a), (a, -a), (a, a), (-a, a)], True)
elif ART == 'ringe':    # Magnetismus: zwei verbundene Ringe
    linie(*kreis(-.17, 0, .3)); linie(*kreis(.17, 0, .3))
elif ART == 'merkur':   # Dialog: Merkur
    linie(*kreis(0, .06, .21)); linie(*kreis(0, .43, .17, 200, 340, 40)); linie([(0, -.15), (0, -.6)]); linie([(-.16, -.4), (.16, -.4)])
elif ART == 'jupiter':  # Sternstunden: Jupiter (Glueck, Wachstum)
    linie(glatt([(-.36, .3), (-.25, .42), (-.1, .41), (-.03, .28), (-.09, .13), (-.22, 0), (-.36, -.12)]) + [(.38, -.12)]); linie([(.18, .44), (.18, -.48)])
elif ART == 'saturn':   # Hier langsamer: Saturn (Geduld, Struktur)
    linie([(-.14, .5), (-.14, -.04)]); linie([(-.32, .32), (.04, .32)])
    linie(glatt([(-.14, .06), (-.02, .18), (.13, .17), (.23, .04), (.21, -.14), (.12, -.3), (.1, -.42), (.18, -.5), (.29, -.48)]))
elif ART in ('feuer', 'luft', 'wasser', 'erde'):  # Elemente: klassische Dreiecke
    hoch = ART in ('feuer', 'luft'); h = .5; bx = .5
    sp, ba = (.5, -.36) if hoch else (-.5, .36)
    linie([(0, sp), (bx, ba), (-bx, ba)], True)
    if ART in ('luft', 'erde'):
        q = (sp + ba) / 2 + (.02 if hoch else -.02); x = bx * .5 + .1
        linie([(-x, q), (x, q)])
elif ART == 'kardinal': # Qualitaet: Aufbruch (Pfeil nach oben)
    linie([(0, -.5), (0, .46)]); linie([(-.3, .18), (0, .5), (.3, .18)])
elif ART == 'fix':      # Qualitaet: Bestaendigkeit (Quadrat mit Mitte)
    a = .36; linie([(-a, -a), (a, -a), (a, a), (-a, a)], True); punkt(0, 0, .11)
elif ART == 'beweglich':  # Qualitaet: Wandel (Kreispfeil)
    r = .36; linie(*kreis(0, 0, r, 70, 370, 80))
    e = math.radians(370); ex, ez = r * math.cos(e), r * math.sin(e)
    tx, tz = -math.sin(e), math.cos(e)  # Laufrichtung am Ende
    def zur(w):
        c, s_ = math.cos(math.radians(w)), math.sin(math.radians(w)); return (ex - .2 * (tx * c - tz * s_), ez - .2 * (tx * s_ + tz * c))
    linie([zur(32), (ex, ez), zur(-32)])
elif ART == 'mars':
    linie(*kreis(-.1, -.12, .27)); linie([(.09, .07), (.42, .4)]); linie([(.16, .42), (.43, .42), (.43, .15)])
elif ART == 'uranus':
    linie(*kreis(0, -.4, .11)); linie([(0, -.29), (0, .38)]); linie([(-.3, .06), (.3, .06)])
    linie([(-.3, .4), (-.3, -.22)]); linie([(.3, .4), (.3, -.22)])
elif ART == 'neptun':
    linie(glatt([(-.36, .46), (-.32, .14), (-.18, -.04), (0, -.08), (.18, -.04), (.32, .14), (.36, .46)])); linie([(0, .48), (0, -.56)]); linie([(-.2, -.34), (.2, -.34)])
elif ART == 'pluto':
    linie(*kreis(0, .3, .14)); linie(*kreis(0, .26, .3, 200, 340, 48)); linie([(0, -.04), (0, -.58)]); linie([(-.18, -.34), (.18, -.34)])
elif ART == 'portal':   # Soraya: Art-deco-Bogen mit Mondsichel und Stern (Logo)
    bw, uz, oz = .34, -.5, .14
    linie([(-bw, uz)] + kreis(0, oz, bw, 180, 0, 48)[0] + [(bw, uz)], d=.05)
    linie([(-bw - .1, uz), (bw + .1, uz)], d=.05)
    R, cx2, r2, mz = .17, .08, .14, .2
    aussen = [(R * math.cos(math.radians(a)), mz + R * math.sin(math.radians(a))) for a in range(40, 321, 5)]
    aussen = [q for q in aussen if (q[0] - cx2) ** 2 + (q[1] - mz) ** 2 >= r2 * r2 - 1e-6]
    innen = [(cx2 + r2 * math.cos(math.radians(a)), mz + r2 * math.sin(math.radians(a))) for a in range(330, 29, -5)]
    innen = [q for q in innen if q[0] ** 2 + (q[1] - mz) ** 2 <= R * R + 1e-6]
    linie(aussen + innen, True, .036)
    st = []
    for k in range(8):
        w = math.pi / 2 - k * math.pi / 4; r = .15 if k % 2 == 0 else .045
        st.append((r * math.cos(w), -.24 + r * math.sin(w)))
    linie(st, True, .03)
elif ART == 'tag':      # Horoskop Tag: Sonne ueber dem Horizont
    linie([(-.46, -.16), (.46, -.16)])
    linie(*kreis(0, -.16, .24, 0, 180, 48))
    for w in (20, 55, 90, 125, 160):
        c, s_ = math.cos(math.radians(w)), math.sin(math.radians(w))
        linie([(.34 * c, -.16 + .34 * s_), (.46 * c, -.16 + .46 * s_)], False, .05)
elif ART == 'woche':    # Horoskop Woche: sieben Tage als Perlen im Bogen, der mittlere groesser
    for k in range(7):
        w = math.radians(198 - k * 36)
        punkt(.38 * math.cos(w), .38 * math.sin(w) - .06, .08 if k == 3 else .056)
    punkt(0, -.06, .05)
elif ART == 'monat':    # Horoskop Monat: Dreifach-Mond (zunehmend - voll - abnehmend)
    def sichel(ox, R, richtung):
        cx2, r2 = .455 * R * richtung, .82 * R
        aus = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in range(0, 361, 4)]
        aus = [p for p in aus if (p[0] - cx2) ** 2 + p[1] ** 2 >= r2 * r2 - 1e-6]
        aus.sort(key=lambda p: math.atan2(p[1], -richtung * p[0]) if True else 0)
        inn = [(cx2 + r2 * math.cos(math.radians(a)), r2 * math.sin(math.radians(a))) for a in range(0, 361, 4)]
        inn = [p for p in inn if p[0] ** 2 + p[1] ** 2 <= R * R + 1e-6]
        inn.sort(key=lambda p: -math.atan2(p[1], -richtung * p[0]))
        return [(ox + x, z) for x, z in aus + inn]
    linie(*kreis(0, 0, .16))
    linie(sichel(-.34, .16, 1), True, .05)
    linie(sichel(.34, .16, -1), True, .05)
elif ART == 'berg':     # Landing: Entwickelt in Tirol (Berge mit Stern)
    linie([(-.46, -.26), (-.16, .2), (.02, -.06), (.18, .14), (.46, -.26)])
    linie([(-.46, -.26), (.46, -.26)], False, .05)
    punkt(.26, .36, .065)
elif ART == 'schild':   # Landing: ohne Werbung und Tracker (Schild mit Haken)
    rand = [(0, .44), (.34, .3), (.34, .02)] + glatt([(.34, .02), (.2, -.26), (0, -.42)], 6)[1:] + glatt([(0, -.42), (-.2, -.26), (-.34, .02)], 6)[1:] + [(-.34, .3)]
    linie(rand, True)
    linie([(-.14, -.01), (-.03, -.12), (.16, .1)], False, .056)
elif ART == 'geraete':  # Landing: auf jedem Geraet (Bildschirm + Handy)
    linie([(-.44, .3), (.16, .3), (.16, -.12), (-.44, -.12)], True, .05)
    linie([(-.2, -.12), (-.2, -.26), (-.08, -.26)], False, .05)
    linie([(-.3, -.26), (.02, -.26)], False, .05)
    linie([(.22, .14), (.44, .14), (.44, -.3), (.22, -.3)], True, .05)
    punkt(.33, -.22, .03)
elif ART == 'schluessel':  # Profil: Login (Schluessel mit Stern im Griff)
    linie(*kreis(-.22, .12, .17))
    linie([(-.1, .0), (.4, -.36)], False, .056)
    linie([(.26, -.26), (.34, -.16)], False, .05); linie([(.36, -.33), (.44, -.23)], False, .05)
    punkt(-.22, .12, .05)
elif ART == 'globus':   # Profil: Sprache (Weltkugel mit Laengen- und Breitengraden)
    linie(*kreis(0, 0, .4))
    linie([(-.4, 0), (.4, 0)], False, .04)
    linie([(-.35, .2), (.35, .2)], False, .036); linie([(-.35, -.2), (.35, -.2)], False, .036)
    linie([(.17 * math.cos(math.radians(a)), .4 * math.sin(math.radians(a))) for a in range(90, 271, 6)], False, .04)
    linie([(-.17 * math.cos(math.radians(a)), .4 * math.sin(math.radians(a))) for a in range(90, 271, 6)], False, .04)
elif ART == 'sanduhr':  # Profil: Geburtsdaten (Sanduhr mit Stern)
    linie([(-.26, .4), (.26, .4)]); linie([(-.26, -.4), (.26, -.4)])
    linie([(-.2, .36), (-.2, .26), (0, .02), (.2, .26), (.2, .36)], False, .046)
    linie([(-.2, -.36), (-.2, -.26), (0, -.02), (.2, -.26), (.2, -.36)], False, .046)
    punkt(0, -.27, .07); punkt(0, .2, .035)
elif ART == 'brief':    # Partner: einladen (Brief mit Stern-Siegel)
    linie([(-.42, .26), (.42, .26), (.42, -.26), (-.42, -.26)], True, .05)
    linie([(-.42, .26), (0, .04), (.42, .26)], False, .046)
    stern = []
    for k in range(10):
        r = .1 if k % 2 == 0 else .042; w = math.radians(90 + k * 36)
        stern.append((r * math.cos(w), -.12 + r * math.sin(w)))
    linie(stern, True, .03)
elif ART == 'person':   # Partner: zweite Person anlegen (Buste mit Plus)
    linie(*kreis(-.08, .14, .15))
    linie([(-.08 + .3 * math.cos(math.radians(a)), -.36 + .3 * math.sin(math.radians(a))) for a in range(10, 171, 5)], False, .056)
    linie([(.3, .24), (.3, .0)], False, .05); linie([(.18, .12), (.42, .12)], False, .05)
elif ART == 'rad':      # Analyse: Dein Himmelsbild (Tierkreis-Rad mit 12 Speichen)
    linie(*kreis(0, 0, .42)); linie(*kreis(0, 0, .26), d=.04)
    for k in range(12):
        w = math.radians(k * 30 + 15)
        linie([(.26 * math.cos(w), .26 * math.sin(w)), (.42 * math.cos(w), .42 * math.sin(w))], False, .03)
    linie([(-.26, 0), (.26, 0)], False, .03); linie([(0, -.26), (0, .26)], False, .022)
    punkt(0, 0, .06)
elif ART == 'bahnen':   # Analyse: Planeten & Haeuser (Sonne mit zwei Bahnen und Planeten)
    punkt(0, 0, .1)
    linie(*kreis(0, 0, .24), d=.034); linie(*kreis(0, 0, .42), d=.034)
    punkt(.24 * math.cos(math.radians(40)), .24 * math.sin(math.radians(40)), .055)
    punkt(.42 * math.cos(math.radians(205)), .42 * math.sin(math.radians(205)), .07)
elif ART == 'waage':    # Analyse: Harmonie & Balance (Waage)
    linie([(0, -.36), (0, .34)], False, .05)
    linie([(-.38, .22), (.38, .22)], False, .05)
    punkt(0, .38, .05)
    linie([(-.2, -.38), (.2, -.38)], False, .05)
    for sx in (-1, 1):
        x = .3 * sx
        linie([(x, .22), (x - .13, -.04)], False, .026); linie([(x, .22), (x + .13, -.04)], False, .026)
        linie([(x - .16 + .32 * k / 16, -.04 - .1 * math.sin(math.pi * k / 16)) for k in range(17)], False, .04)
elif ART == 'geschenk':  # Landing-FAQ: kostenlos (Geschenk mit Schleife)
    linie([(-.34, .06), (.34, .06), (.34, -.36), (-.34, -.36)], True, .046)
    linie([(-.4, .06), (-.4, .2), (.4, .2), (.4, .06)], False, .046)
    linie([(0, .2), (0, -.36)], False, .04)
    for sx in (-1, 1):
        linie([(0, .2), (.12 * sx, .36), (.24 * sx, .34), (.2 * sx, .24), (0, .2)], False, .036)
elif ART == 'schnuppe':  # App Home: Was heute auf dich wirkt (Sternschnuppe)
    cx, cy = .15, .15
    p = []
    for k in range(10):
        w = math.pi / 2 - k * math.pi / 5
        r = .25 if k % 2 == 0 else .105
        p.append((cx + r * math.cos(w), cy + r * math.sin(w)))
    linie(p, True, .046)
    dx, dy = -math.cos(math.radians(45)), -math.sin(math.radians(45)); nx, ny = -dy, dx
    for off, von, bis in ((-.085, .2, .5), (0, .22, .66), (.085, .2, .46)):
        linie([(cx + von * dx + off * nx, cy + von * dy + off * ny), (cx + bis * dx + off * nx, cy + bis * dy + off * ny)], False, .036 if off else .042)
elif ART == 'menschen':  # App Home: Deine Menschen (zwei Buesten)
    for x, y, r, b in ((-.18, .16, .12, .23), (.18, .12, .11, .21)):
        linie(*kreis(x, y, r))
        mz = y - r - .05 - b
        linie([(x + b * math.cos(math.radians(a)), mz + b * math.sin(math.radians(a))) for a in range(14, 167, 5)], False, .05)
elif ART == 'fernrohr':  # App Home: Der Himmel heute (Fernrohr auf Dreibein mit Stern)
    w = math.radians(32); ux, uy = math.cos(w), math.sin(w); nx, ny = -uy, ux
    def rohr(a0, a1, r0, r1):
        linie([(a0 * ux + r0 * nx, a0 * uy + r0 * ny - .02), (a1 * ux + r1 * nx, a1 * uy + r1 * ny - .02),
               (a1 * ux - r1 * nx, a1 * uy - r1 * ny - .02), (a0 * ux - r0 * nx, a0 * uy - r0 * ny - .02)], True, .036)
    rohr(-.4, .1, .055, .075); rohr(.1, .36, .095, .095)
    for fx in (-.24, 0, .2):
        linie([(-.06 * ux, -.06 * uy - .08), (fx, -.5)], False, .034)
    p = []
    for k in range(8):
        r = .1 if k % 2 == 0 else .035; ww = math.pi / 2 - k * math.pi / 4
        p.append((.3 + r * math.cos(ww), .46 + r * math.sin(ww)))
    linie(p, True, .028)
elif ART == 'monate':    # App Jahr: Monat fuer Monat (Kranz aus 12 Perlen)
    for k in range(12):
        ww = math.pi / 2 - k * math.pi / 6
        punkt(.4 * math.cos(ww), .4 * math.sin(ww), .075 if k == 0 else .045)
    R, cx2, r2 = .22, .1, .18
    aussen = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in range(40, 321, 4)]
    aussen = [p for p in aussen if (p[0] - cx2) ** 2 + p[1] ** 2 >= r2 * r2 - 1e-6]
    innen = [(cx2 + r2 * math.cos(math.radians(a)), r2 * math.sin(math.radians(a))) for a in range(330, 29, -4)]
    innen = [p for p in innen if p[0] ** 2 + p[1] ** 2 <= R * R + 1e-6]
    linie(aussen + innen, True, .04)
elif ART == 'feder':     # App Analyse: Deutung (Schreibfeder)
    a0, a1 = (-.3, -.42), (.3, .48)
    def bogen(seite):
        pts = []
        for i in range(21):
            t = i / 20; x = a0[0] + (a1[0] - a0[0]) * t; y = a0[1] + (a1[1] - a0[1]) * t
            bauch = math.sin(math.pi * t ** .8) * .2 * seite
            pts.append((x - .85 * bauch, y + .53 * bauch))
        return pts
    linie(bogen(1), False, .036); linie(bogen(-1), False, .036)
    linie([(-.36, -.52), (.22, .36)], False, .03)
    for t in (.3, .44, .58, .72):
        x, y = -.36 + .58 * t, -.52 + .88 * t
        linie([(x, y), (x - .1, y + .03)], False, .022); linie([(x + .02, y - .03), (x + .12, y - .06)], False, .022)
    linie([(-.5, -.56), (-.14, -.56)], False, .03)
elif ART == 'pfad':     # App: Erste Schritte (Perlenweg hinauf zu einem Stern)
    for x, y, r in ((-.4, -.42, .065), (-.22, -.29, .07), (-.06, -.13, .075), (.07, .05, .08)):
        punkt(x, y, r)
    p = []
    for k in range(10):
        ww = math.pi / 2 - k * math.pi / 5; r = .2 if k % 2 == 0 else .085
        p.append((.22 + r * math.cos(ww), .3 + r * math.sin(ww)))
    linie(p, True, .042)
elif ART == 'handy':    # App: Soraya als App (Handy mit Stern auf dem Bildschirm)
    w, h, rr = .24, .44, .07
    pts = []
    for cx, cy, a0 in ((w - rr, h - rr, 0), (-w + rr, h - rr, 90), (-w + rr, -h + rr, 180), (w - rr, -h + rr, 270)):
        pts += [(cx + rr * math.cos(math.radians(a0 + t)), cy + rr * math.sin(math.radians(a0 + t))) for t in range(0, 91, 15)]
    linie(pts, True, .042)
    linie([(-.06, h - .07), (.06, h - .07)], False, .026)
    punkt(0, -h + .08, .03)
    p = []
    for k in range(8):
        ww = math.pi / 2 - k * math.pi / 4; r = .14 if k % 2 == 0 else .05
        p.append((r * math.cos(ww), .02 + r * math.sin(ww)))
    linie(p, True, .032)
elif ART.startswith('s_'):   # Story-Symbole des Agenten (symbole.MOTIVE), gleicher Muenz-Stil
    M = ART[2:]
    def blatt(bx, by, tx, ty, breite, n=24, d=.04):
        """Spitzes Blatt / Bluetenblatt von (bx, by) zur Spitze (tx, ty)."""
        lx, ly = tx - bx, ty - by; ln = math.hypot(lx, ly); nx, ny = -ly / ln, lx / ln
        seite = lambda sg: [(bx + lx * t + nx * sg * breite * math.sin(math.pi * t) ** .9,
                             by + ly * t + ny * sg * breite * math.sin(math.pi * t) ** .9) for t in (i / n for i in range(n + 1))]
        linie(seite(1) + seite(-1)[::-1][1:-1], True, d)
    def stern(cx, cy, r, d=.03, z=5):
        linie([(cx + (r if k % 2 == 0 else r * .42) * math.cos(math.pi / 2 - k * math.pi / z),
                cy + (r if k % 2 == 0 else r * .42) * math.sin(math.pi / 2 - k * math.pi / z)) for k in range(2 * z)], True, d)
    def rechteck(cx, cy, w, h, wink, r=.05, d=.04):
        pts = []
        for ex, ey, a0 in ((w - r, h - r, 0), (-w + r, h - r, 90), (-w + r, -h + r, 180), (w - r, -h + r, 270)):
            pts += [(ex + r * math.cos(math.radians(a0 + t)), ey + r * math.sin(math.radians(a0 + t))) for t in range(0, 91, 15)]
        c, s_ = math.cos(math.radians(wink)), math.sin(math.radians(wink))
        linie([(cx + x * c - y * s_, cy + x * s_ + y * c) for x, y in pts], True, d)
    if M == 'herz':
        linie([(.026 * 16 * math.sin(t) ** 3, .026 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) + .04)
               for t in (2 * math.pi * k / 120 for k in range(120))], True, .05)
    elif M == 'kerze':
        linie([(-.13, -.4), (-.13, .08), (.13, .08), (.13, -.4)], False, .042)
        linie([(-.3, -.42), (.3, -.42)], False, .042)
        linie([(math.sin(t) * .085 * (1 - math.cos(t)) ** .9 / 1.2, .38 - .22 * (1 - math.cos(t)) / 2 + .0) for t in (2 * math.pi * k / 60 for k in range(60))], True, .034)
        linie([(0, .08), (0, .14)], False, .022)
    elif M == 'kristall':
        o = [(0, .52), (.24, .26), (.24, -.22), (0, -.52), (-.24, -.22), (-.24, .26)]
        linie(o, True, .042); linie([(-.24, .26), (0, .14), (.24, .26)], False, .03)
        linie([(0, .14), (0, -.52)], False, .03); linie([(0, .52), (0, .14)], False, .022)
    elif M == 'lotus':
        blatt(0, -.24, 0, .42, .15); blatt(-.04, -.26, -.4, .18, .13); blatt(.04, -.26, .4, .18, .13)
        linie(kreis(0, -.12, .44, 205, 335)[0], False, .036)
    elif M == 'sonne':
        linie(*kreis(0, 0, .2)); punkt(0, 0, .05)
        for k in range(12):
            w = math.radians(k * 30); r1, r2 = .29, (.46 if k % 2 == 0 else .4)
            linie([(r1 * math.cos(w), r1 * math.sin(w)), (r2 * math.cos(w), r2 * math.sin(w))], False, .034)
    elif M == 'sternbild':
        P = [(-.42, -.2), (-.2, -.05), (0, -.12), (.14, .08), (.38, .02), (.42, .3), (.16, .36)]
        linie(P[:5], False, .02); linie([P[3], P[6], P[5], P[4]], False, .02)
        for i, (x, y) in enumerate(P):
            stern(x, y, .075 if i in (1, 5) else .055, .022)
    elif M == 'schluessel':
        linie(*kreis(0, .26, .15)); linie(*kreis(0, .26, .06), d=.026)
        linie([(0, .11), (0, -.46)], False, .046); linie([(0, -.3), (.14, -.3)], False, .04); linie([(0, -.42), (.18, -.42)], False, .04)
    elif M == 'sanduhr':
        linie([(-.24, .42), (.24, .42)], False, .042); linie([(-.24, -.42), (.24, -.42)], False, .042)
        linie([(-.18, .42), (-.18, .3), (-.03, 0), (-.18, -.3), (-.18, -.42)], False, .036)
        linie([(.18, .42), (.18, .3), (.03, 0), (.18, -.3), (.18, -.42)], False, .036)
        linie([(-.12, -.3), (0, -.2), (.12, -.3)], False, .026)
    elif M == 'auge':
        linie(kreis(0, -.36, .6, 38, 142)[0], False, .04); linie(kreis(0, .36, .6, 218, 322)[0], False, .04)
        linie(*kreis(0, 0, .15), d=.036); punkt(0, 0, .06)
        for w in (60, 90, 120):
            linie([(.36 * math.cos(math.radians(w)), .36 * math.sin(math.radians(w))), (.46 * math.cos(math.radians(w)), .46 * math.sin(math.radians(w)))], False, .026)
    elif M == 'venus':
        linie(*kreis(0, .17, .24)); linie([(0, -.07), (0, -.52)]); linie([(-.18, -.32), (.18, -.32)])
    elif M == 'karten':
        rechteck(-.1, -.02, .18, .3, 12); rechteck(.1, .02, .18, .3, -10); stern(.1, .02, .1, .026)
    elif M == 'mond':
        R, cx2, r2 = .42, .19, .34
        aussen = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in range(40, 321, 4)]
        aussen = [q for q in aussen if (q[0] - cx2) ** 2 + q[1] ** 2 >= r2 * r2 - 1e-6]
        innen = [(cx2 + r2 * math.cos(math.radians(a)), r2 * math.sin(math.radians(a))) for a in range(330, 29, -4)]
        innen = [q for q in innen if q[0] ** 2 + q[1] ** 2 <= R * R + 1e-6]
        linie(aussen + innen, True, .052); stern(.3, .3, .08, .022)
    elif M == 'rose':
        linie([(.0 + (.03 + .17 * t) * math.cos(t * 5 * math.pi), .2 + (.03 + .17 * t) * math.sin(t * 5 * math.pi)) for t in (k / 90 for k in range(91))], False, .03)
        linie(kreis(0, .26, .26, 190, 350)[0], False, .036)
        linie([(0, -.04), (0, -.5)], False, .036); blatt(0, -.28, .26, -.14, .07, d=.03)
    elif M == 'schmetterling':
        blatt(.02, .02, .4, .34, .17); blatt(-.02, .02, -.4, .34, .17)
        blatt(.02, -.04, .28, -.36, .11); blatt(-.02, -.04, -.28, -.36, .11)
        linie([(0, -.3), (0, .2)], False, .04); linie([(0, .2), (-.1, .36)], False, .022); linie([(0, .2), (.1, .36)], False, .022)
    elif M == 'feder':
        a0, a1 = (-.3, -.42), (.3, .48)
        def bogen(sg):
            out = []
            for i in range(21):
                t = i / 20; x = a0[0] + (a1[0] - a0[0]) * t; y = a0[1] + (a1[1] - a0[1]) * t
                b_ = math.sin(math.pi * t ** .8) * .2 * sg; out.append((x - .85 * b_, y + .53 * b_))
            return out
        linie(bogen(1), False, .036); linie(bogen(-1), False, .036); linie([(-.36, -.52), (.22, .36)], False, .03)
        for t in (.3, .44, .58, .72):
            x, y = -.36 + .58 * t, -.52 + .88 * t
            linie([(x, y), (x - .1, y + .03)], False, .022); linie([(x + .02, y - .03), (x + .12, y - .06)], False, .022)
    elif M == 'lebensbaum':
        linie(*kreis(0, 0, .46), d=.032)
        linie([(0, -.32), (0, .06)], False, .042)
        for sg in (1, -1):
            linie([(0, .06), (sg * .2, .26), (sg * .22, .36)], False, .032); linie([(0, -.04), (sg * .28, .1)], False, .03)
            linie([(0, -.32), (sg * .18, -.42)], False, .03)
        linie([(0, .06), (0, .36)], False, .032)
        for x, y in ((-.22, .36), (.22, .36), (0, .36), (-.28, .1), (.28, .1)):
            punkt(x, y, .045)
    elif M == 'galaxie':
        for arm in (0, 1):
            linie([((.04 + .42 * t) * math.cos(t * 2.6 * math.pi + arm * math.pi), (.04 + .42 * t) * math.sin(t * 2.6 * math.pi + arm * math.pi) * .78)
                   for t in (k / 80 for k in range(81))], False, .032)
        punkt(0, 0, .07)
        for x, y in ((.36, .3), (-.38, -.3), (.42, -.18)):
            punkt(x, y, .025)
    elif M == 'saturn':
        linie(*kreis(0, 0, .22), d=.042)
        c, s_ = math.cos(math.radians(-18)), math.sin(math.radians(-18))
        ring = [(.48 * math.cos(t), .13 * math.sin(t)) for t in (2 * math.pi * k / 120 for k in range(121))]
        ring = [(x * c - y * s_, x * s_ + y * c) for x, y in ring]
        vorne = [q for q, t in zip(ring, range(121)) if not (q[0] ** 2 + q[1] ** 2 < .24 ** 2 and t > 60)]
        linie(vorne, False, .034)
    elif M == 'krone':
        linie([(-.38, -.24), (-.38, .16), (-.19, -.02), (0, .3), (.19, -.02), (.38, .16), (.38, -.24)], True, .042)
        linie([(-.38, -.12), (.38, -.12)], False, .026)
        for x, y in ((-.38, .16), (0, .3), (.38, .16)):
            punkt(x, y + .07, .05)
    elif M == 'unendlich':
        linie([(.44 * math.cos(t) / (1 + math.sin(t) ** 2), .44 * math.sin(t) * math.cos(t) / (1 + math.sin(t) ** 2) * 1.2)
               for t in (2 * math.pi * k / 120 for k in range(120))], True, .05)
    elif M == 'kompass':
        linie(*kreis(0, 0, .44), d=.032)
        for w, r in ((90, .4), (0, .3), (270, .4), (180, .3)):
            a1 = math.radians(w)
            linie([(r * math.cos(a1), r * math.sin(a1)), (.07 * math.cos(a1 + math.pi / 2), .07 * math.sin(a1 + math.pi / 2)),
                   (0, 0), (.07 * math.cos(a1 - math.pi / 2), .07 * math.sin(a1 - math.pi / 2))], True, .028)
        punkt(0, 0, .04)
    elif M == 'ringe':
        linie(*kreis(-.13, 0, .25), d=.044); linie(*kreis(.13, 0, .25), d=.044)
elif ART in ('buchstabe_a', 'buchstabe_b', 'buchstabe_c'):   # Umfrage A/B/C (Agent "Mitmachen"), Serifen wie I/II/III
    h = .34
    if ART == 'buchstabe_a':
        linie([(-.24, -h), (0, h), (.24, -h)]); linie([(-.12, -.06), (.12, -.06)])
        linie([(-.34, -h), (-.14, -h)]); linie([(.14, -h), (.34, -h)])
    elif ART == 'buchstabe_b':
        linie([(-.16, -h), (-.16, h)]); linie([(-.26, h), (-.16, h)]); linie([(-.26, -h), (-.16, -h)])
        oben = [(-.16, h), (.04, h)] + [(.04 + .16 * math.cos(w), .17 + .17 * math.sin(w)) for w in (math.radians(90 - k * 9) for k in range(21))] + [(-.16, 0)]
        unten = [(-.16, 0), (.06, 0)] + [(.06 + .17 * math.cos(w), -.17 + .17 * math.sin(w)) for w in (math.radians(90 - k * 9) for k in range(21))] + [(-.16, -h)]
        linie(oben); linie(unten)
    else:
        linie(kreis(0, 0, .34, 45, 315)[0]); linie([(.24, .19), (.24, .3)]); linie([(.24, -.19), (.24, -.3)])
elif ART in ('eins', 'zwei', 'drei'):
    roemisch({'eins': 1, 'zwei': 2, 'drei': 3}[ART])
elif ART == 'vier':     # IV mit Serifen (vierte Folie im Karussell des Agenten)
    h = .34
    linie([(-.25, -h), (-.25, h)])
    linie([(-.07, h), (.11, -h), (.29, h)], False)
    linie([(-.37, h), (.41, h)]); linie([(-.37, -h), (-.13, -h)])
else:
    raise SystemExit('unbekannt: ' + ART)

bpy.context.view_layer.update()
from mathutils import Matrix
dreh = Matrix.Rotation(math.radians(-16), 4, 'Z') @ Matrix.Rotation(math.radians(-12), 4, 'X')
for o in teile:
    o.matrix_world = dreh @ o.matrix_world

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.06, .04, .1, 1); bg.inputs[1].default_value = 1
for ort, st, gr, fa in (((-3.5, -6, 3.5), 800, 3, (1, .9, .76)), ((4.5, -3, -1), 120, 2, (.66, .5, 1)), ((3, -3, 4), 320, 1.5, (1, .85, .7))):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = st; l.shape = 'DISK'; l.size = gr; l.color = fa
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = ort
    o.rotation_euler = (-Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 2.08
o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (0, -10, 0)
o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = SA; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = B
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.filepath = Z
bpy.ops.render.render(write_still=True)
