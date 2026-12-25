"""Rend un terrain de pétanque ; exporte la projection de chaque objet.
Blender -b --factory-startup -P scene.py -- scene.json sortie.png echelle echantillons dossier_textures"""
import bpy, json, math, sys, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--")+1:]
cfg = json.load(open(a[0])); sortie = a[1]
ech = float(a[2]) if len(a) > 2 else 1.0
spp = int(a[3]) if len(a) > 3 else 64
TEX = a[4].rstrip("/") + "/"
R, RC = .037, .015
rnd = random.Random(cfg.get("graine", 7))
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
p = bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type = "METAL"; p.get_devices()
for d in p.devices: d.use = d.type == "METAL"
sc.render.engine = "CYCLES"; sc.cycles.device = "GPU"; sc.cycles.samples = spp
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
W, H = cfg["taille"]
sc.render.resolution_x, sc.render.resolution_y = round(W*ech), round(H*ech)
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = cfg.get("look", "AgX - Medium High Contrast")
sc.view_settings.exposure = cfg.get("expo", 0.0)

def mat(nom):
    m = bpy.data.materials.new(nom); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]

# --- sol
m, n, l, b = mat("sol")
tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping")
mp.inputs["Scale"].default_value = (1/2.48, 1/2.48, 1); mp.inputs["Location"].default_value = (*cfg.get("sol", [0, 0]), 0)
l.new(tc.outputs["Object"], mp.inputs["Vector"])
def img(f, nc):
    t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(TEX+f"gravelly_sand_{f}_4k.jpg")
    if nc: t.image.colorspace_settings.name = "Non-Color"
    l.new(mp.outputs[0], t.inputs[0]); return t
hsv = n.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = cfg.get("sat", .72); hsv.inputs["Value"].default_value = cfg.get("val", 1.75)
l.new(img("diff", False).outputs[0], hsv.inputs["Color"]); l.new(hsv.outputs[0], b.inputs["Base Color"])
l.new(img("rough", True).outputs[0], b.inputs["Roughness"])
nm = n.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.4
l.new(img("nor_gl", True).outputs[0], nm.inputs["Color"]); l.new(nm.outputs[0], b.inputs["Normal"])
bpy.ops.mesh.primitive_plane_add(size=80); sol = bpy.context.object; sol.data.materials.append(m)

# --- gravillons en volume, pour de vraies ombres
cols = [(.36,.29,.21), (.46,.40,.32), (.28,.23,.18), (.52,.47,.40)]
gab = []
for i, c in enumerate(cols):
    gm, gn, gl, gb = mat(f"g{i}"); gb.inputs["Base Color"].default_value = (*c, 1); gb.inputs["Roughness"].default_value = .9
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); g = bpy.context.object
    for v in g.data.vertices: v.co *= 1 + rnd.uniform(-.22, .22)
    g.data.materials.append(gm); gab.append(g.data); bpy.data.objects.remove(g)
cx, cy, rayon = cfg.get("gravier", [0, 0, 1.6])
for i in range(cfg.get("nb_gravier", 5200)):
    r = rayon*math.sqrt(rnd.random()); t = rnd.random()*math.tau; s = min(.0095, .0012+rnd.expovariate(1/.0013))
    o = bpy.data.objects.new("g", gab[rnd.randrange(4)]); sc.collection.objects.link(o)
    o.location = (cx+r*math.cos(t), cy+r*math.sin(t), s*.25); o.scale = (s, s*rnd.uniform(.6, 1), s*rnd.uniform(.45, .8)); o.rotation_euler = (0, 0, rnd.random()*6.28)

# --- boules
def boule(nom, x, y, fini):
    m, n, l, b = mat(nom)
    b.inputs["Metallic"].default_value = 1
    base = fini.get("teinte") or {"satin": (.50,.49,.47), "carbone": (.30,.29,.28), "bronze": (.46,.38,.28)}[fini["type"]]
    tc = n.new("ShaderNodeTexCoord")
    br = n.new("ShaderNodeTexNoise"); br.inputs["Scale"].default_value = 60; br.inputs["Detail"].default_value = 8
    l.new(tc.outputs["Object"], br.inputs["Vector"])
    mr = n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .35; mr.inputs["From Max"].default_value = .7
    mr.inputs["To Min"].default_value = fini.get("rug", .26); mr.inputs["To Max"].default_value = fini.get("rug", .26)+.24
    l.new(br.outputs["Fac"], mr.inputs["Value"])
    # stries : rainures nettes, régulières, autour de l'axe local
    sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], sep.inputs[0])
    tot = None
    for z in fini.get("stries", []):
        s = n.new("ShaderNodeMath"); s.operation = "SUBTRACT"; s.inputs[1].default_value = z; l.new(sep.outputs["Z"], s.inputs[0])
        ab = n.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; l.new(s.outputs[0], ab.inputs[0])
        k = n.new("ShaderNodeMapRange"); k.interpolation_type = "SMOOTHSTEP"
        k.inputs["From Min"].default_value = .010; k.inputs["From Max"].default_value = .026; k.inputs["To Min"].default_value = 1; k.inputs["To Max"].default_value = 0
        l.new(ab.outputs[0], k.inputs["Value"])
        if tot is None: tot = k.outputs[0]
        else:
            q = n.new("ShaderNodeMath"); q.operation = "MAXIMUM"; l.new(tot, q.inputs[0]); l.new(k.outputs[0], q.inputs[1]); tot = q.outputs[0]
    # poussière de terrain : plaques de bruit, plus denses en bas
    pb = n.new("ShaderNodeTexNoise"); pb.inputs["Scale"].default_value = 3.2; pb.inputs["Detail"].default_value = 10; pb.inputs["Roughness"].default_value = .7
    geo = n.new("ShaderNodeNewGeometry"); sg = n.new("ShaderNodeSeparateXYZ"); l.new(geo.outputs["Normal"], sg.inputs[0])
    l.new(geo.outputs["Position"], pb.inputs["Vector"]); pb.inputs["Scale"].default_value = 90
    bas = n.new("ShaderNodeMapRange"); bas.inputs["From Min"].default_value = .3; bas.inputs["From Max"].default_value = -.8; bas.inputs["To Min"].default_value = -.14; bas.inputs["To Max"].default_value = .32
    l.new(sg.outputs["Z"], bas.inputs["Value"])
    ad = n.new("ShaderNodeMath"); ad.operation = "ADD"; l.new(pb.outputs["Fac"], ad.inputs[0]); l.new(bas.outputs[0], ad.inputs[1])
    pm = n.new("ShaderNodeMapRange"); pm.inputs["From Min"].default_value = .47; pm.inputs["From Max"].default_value = .72; pm.inputs["To Max"].default_value = .8
    l.new(ad.outputs[0], pm.inputs["Value"])
    mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs["A"].default_value = (*base, 1); mix.inputs["B"].default_value = (.42,.34,.25,1)
    l.new(pm.outputs[0], mix.inputs["Factor"]); l.new(mix.outputs["Result"], b.inputs["Base Color"])
    inv = n.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; l.new(pm.outputs[0], inv.inputs[1]); l.new(inv.outputs[0], b.inputs["Metallic"])
    ru = n.new("ShaderNodeMath"); ru.operation = "ADD"; ru.use_clamp = True; l.new(mr.outputs[0], ru.inputs[0])
    pr = n.new("ShaderNodeMath"); pr.operation = "MULTIPLY"; pr.inputs[1].default_value = .55; l.new(pm.outputs[0], pr.inputs[0]); l.new(pr.outputs[0], ru.inputs[1]); l.new(ru.outputs[0], b.inputs["Roughness"])
    bu = n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .12; bu.inputs["Distance"].default_value = .001; l.new(br.outputs["Fac"], bu.inputs["Height"])
    if tot is not None:
        bs = n.new("ShaderNodeBump"); bs.invert = True; bs.inputs["Strength"].default_value = .9; bs.inputs["Distance"].default_value = .0016
        l.new(tot, bs.inputs["Height"]); l.new(bs.outputs[0], bu.inputs["Normal"])
    l.new(bu.outputs[0], b.inputs["Normal"])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=80, radius=1, location=(x, y, R-.0015)); o = bpy.context.object
    o.scale = (R,)*3; o.rotation_euler = [math.radians(v) for v in fini.get("rot", (30, 20, 0))]
    bpy.ops.object.shade_smooth(); o.data.materials.append(m)

jx, jy = cfg["cochonnet"]
m, n, l, b = mat("cochonnet"); b.inputs["Base Color"].default_value = (*cfg.get("couleur_cochonnet", (.80,.13,.035)), 1); b.inputs["Roughness"].default_value = .42; b.inputs["Coat Weight"].default_value = .25
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=RC, location=(jx, jy, RC-.0008)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(m)

pts = {"cochonnet": (jx, jy, RC, RC)}
for i, bo in enumerate(cfg["boules"], 1):
    # bord à bord (mm) -> écart au sol : formule de Classement.kt (distanceBordABordMm)
    c = bo["cm"]*10 + 52; g = math.sqrt(c*c - 22*22)/1000; t = math.radians(bo["angle"])
    x, y = jx+g*math.cos(t), jy+g*math.sin(t); boule(f"boule{i}", x, y, bo); pts[f"boule{i}"] = (x, y, R, R)

# --- lumière
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(cfg.get("ciel_rot", 0)))
l.new(tc.outputs["Generated"], mp.inputs[0]); env = n.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(TEX+"borghese_gardens_4k.hdr"); l.new(mp.outputs[0], env.inputs[0])
mi = n.new("ShaderNodeVectorMath"); mi.operation = "MINIMUM"; mi.inputs[1].default_value = (6, 6, 6); l.new(env.outputs[0], mi.inputs[0]); l.new(mi.outputs[0], n["Background"].inputs[0])
n["Background"].inputs[1].default_value = cfg.get("ciel", .55)
su = bpy.data.lights.new("s", "SUN"); su.energy = cfg.get("soleil", 5.0); su.angle = math.radians(.55); su.color = (1, .90, .76)
so = bpy.data.objects.new("s", su); sc.collection.objects.link(so)
el, az = math.radians(cfg.get("elev", 40)), math.radians(cfg.get("azim", 130))
dirs = Vector((math.cos(el)*math.cos(az), math.cos(el)*math.sin(az), math.sin(el))); so.rotation_euler = dirs.to_track_quat("Z", "Y").to_euler()

# --- feuillage hors champ : ombres tachetées de platane
if cfg.get("ombre"):
    om = cfg["ombre"]; m, n, l, b = mat("feuilles")
    tc = n.new("ShaderNodeTexCoord")
    gros = n.new("ShaderNodeTexNoise"); gros.inputs["Scale"].default_value = om.get("gros", 1.1); gros.inputs["Detail"].default_value = 2
    fin = n.new("ShaderNodeTexVoronoi"); fin.inputs["Scale"].default_value = om.get("fin", 9)
    mo = n.new("ShaderNodeMapping"); mo.inputs["Location"].default_value = (*om.get("dec", [0, 0]), 0); l.new(tc.outputs["Object"], mo.inputs[0])
    l.new(mo.outputs[0], gros.inputs["Vector"]); l.new(mo.outputs[0], fin.inputs["Vector"])
    s1 = n.new("ShaderNodeMath"); s1.operation = "MULTIPLY_ADD"; s1.inputs[1].default_value = -.35; l.new(fin.outputs["Distance"], s1.inputs[0]); l.new(gros.outputs["Fac"], s1.inputs[2])
    sx = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], sx.inputs[0])
    gr = n.new("ShaderNodeMapRange"); gr.inputs["From Min"].default_value = om["x0"]; gr.inputs["From Max"].default_value = om["x1"]; gr.inputs["To Min"].default_value = om.get("g0", .35); gr.inputs["To Max"].default_value = om.get("g1", -.35); l.new(sx.outputs["X"], gr.inputs["Value"])
    s2 = n.new("ShaderNodeMath"); s2.operation = "ADD"; l.new(s1.outputs[0], s2.inputs[0]); l.new(gr.outputs[0], s2.inputs[1])
    se = n.new("ShaderNodeMath"); se.operation = "GREATER_THAN"; se.inputs[1].default_value = om.get("seuil", .32); l.new(s2.outputs[0], se.inputs[0]); l.new(se.outputs[0], b.inputs["Alpha"])
    b.inputs["Base Color"].default_value = (.05,.09,.02,1)
    h = om.get("h", 3.2); pos = Vector((om.get("cx", 0), om.get("cy", 0), 0)) + dirs*(h/dirs.z)
    bpy.ops.mesh.primitive_plane_add(size=9, location=pos); f = bpy.context.object; f.data.materials.append(m)
    f.visible_camera = False; f.visible_glossy = False; f.visible_diffuse = False

# --- caméra
c = cfg["camera"]; cd = bpy.data.cameras.new("c"); cd.lens = c["focale"]; cd.sensor_width = 36; cd.sensor_fit = c.get("cadre", "AUTO")
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = c["pos"]; vise = Vector(c["vise"]); cam.rotation_euler = (vise-cam.location).to_track_quat("-Z", "Y").to_euler()
cd.dof.use_dof = "f" in c
if "f" in c: cd.dof.aperture_fstop = c["f"]; cd.dof.focus_distance = (Vector((*c["net"], R))-cam.location).length if "net" in c else (vise-cam.location).length
bpy.context.view_layer.update()
proj = {}
for k, (x, y, z, r) in pts.items():
    v = world_to_camera_view(sc, cam, Vector((x, y, z))); d = Vector((x, y, z))-cam.location
    lat = cam.matrix_world.to_quaternion() @ Vector((r, 0, 0)); v2 = world_to_camera_view(sc, cam, Vector((x, y, z))+lat)
    proj[k] = {"x": round(v.x, 5), "y": round(1-v.y, 5), "r": round(abs(v2.x-v.x), 5), "m": round(d.length, 3)}
json.dump(proj, open(sortie.replace(".png", ".json"), "w"), indent=1)
sc.render.filepath = sortie; bpy.ops.render.render(write_still=True); print("PROJ", json.dumps(proj))
