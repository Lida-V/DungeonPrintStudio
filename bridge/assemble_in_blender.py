"""layout.json の部品の一覧を、Blender の中に並べる（プロシージャルな組み立て）。
Places the parts of layout.json in Blender. Collections named KIT_<module> are used as real parts
(origin = bottom centre, +X = front, Z up; floor 2×2 m, wall 2 m wide × 4 m high, 0.3 m thick along X);
missing kinds become placeholder boxes.

  blender --background [kit.blend] --python assemble_in_blender.py -- <layout.json> <out.blend> [preview.png]
  （InfHeartOS を開いている Blender の中からは、run(layout_path) を呼ぶ）

部品（キット）の決まり：
  コレクション「KIT_<module>」（例 KIT_wall, KIT_floor_room, KIT_door, KIT_stairs, KIT_chest …）があれば、
  その中の物体を、その種類の部品として使う（複数あれば場所ごとに決まった順で選ぶ＝毎回同じ結果）。
  無い種類は、寸法どおりの仮の箱で置く。あとから KIT_ を足して回し直すと、仮の箱が本物に替わる。
部品の作り（Tripo の部品をここに合わせて形状補正する）：
  原点は底面の中心。+X が正面（壁・扉は、床のある側へ向く面）。Z が上。
  床 2×2 m、壁 幅 2 m × 高さ 4 m × 厚み 0.3 m（厚みは X の向き）、扉は壁と同じ外寸、階段は 2×2×4 m。
並べた物は、コレクション「ASSEMBLY」の下に階ごとにまとめる。回し直すと ASSEMBLY は作り直す。
"""
import json
import math
import sys

import bpy

COLORS = {"floor_room": (.30, .42, .58, 1), "floor_corridor": (.22, .32, .46, 1), "wall": (.62, .64, .68, 1),
          "door": (.85, .62, .25, 1), "stairs": (.9, .75, .35, 1), "entry": (.35, .85, .6, 1), "chest": (1, .8, .2, 1),
          "enemy": (.95, .35, .35, 1), "trap": (1, .6, .25, 1), "pillar": (.8, .86, .95, 1), "boss": (.75, .5, 1, 1),
          "link": (.45, .8, 1, 1)}


def _box(name, sx, sy, sz, z0=0.0):
    """底面の中心が原点の箱"""
    hx, hy = sx / 2, sy / 2
    v = [(-hx, -hy, z0), (hx, -hy, z0), (hx, hy, z0), (-hx, hy, z0),
         (-hx, -hy, z0 + sz), (hx, -hy, z0 + sz), (hx, hy, z0 + sz), (-hx, hy, z0 + sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    return me


def _placeholder(module, cm, fh):
    t = 0.3
    if module.startswith("floor"):
        me = _box("PH_" + module, cm, cm, 0.2, -0.2)
    elif module == "wall":
        me = _box("PH_wall", t, cm, fh)
    elif module == "door":
        me = _box("PH_door", t * 1.4, cm * .7, fh * .6)
    elif module == "stairs":
        me = _box("PH_stairs", cm * .8, cm * .8, fh)
    elif module == "pillar":
        me = _box("PH_pillar", .6, .6, fh)
    elif module == "boss":
        me = _box("PH_boss", 1.4, 1.4, 2.6)
    else:
        me = _box("PH_" + module, .9, .9, 1.0)
    mat = bpy.data.materials.new("PH_" + module)
    mat.diffuse_color = COLORS.get(module, (.7, .7, .7, 1))
    me.materials.append(mat)
    return me


def _kit(module):
    col = bpy.data.collections.get("KIT_" + module)
    return [o for o in col.objects if o.type == "MESH"] if col else []


def run(layout_path):
    lay = json.load(open(layout_path, encoding="utf-8"))
    cm, fh = lay["cell_m"], lay["floor_height_m"]
    old = bpy.data.collections.get("ASSEMBLY")
    if old:
        for c in list(old.children_recursive) + [old]:
            for o in list(c.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(c)
    root = bpy.data.collections.new("ASSEMBLY")
    bpy.context.scene.collection.children.link(root)
    levels = {}
    for lv in lay["levels"]:
        c = bpy.data.collections.new("ASM_%s" % lv["label"])
        root.children.link(c)
        levels[lv["sheet"]] = c
    cache, used = {}, {}
    for n, it in enumerate(lay["items"]):
        m = it["module"]
        if m not in cache:
            kit = _kit(m)
            cache[m] = ("kit", kit) if kit else ("ph", [_placeholder(m, cm, fh)])
            used[m] = cache[m][0]
        src, pool = cache[m]
        pick = pool[(it["cell"][0] * 7 + it["cell"][1] * 13) % len(pool)]
        if src == "kit":
            ob = pick.copy()  # メッシュは共有（リンク複製）
            ob.name = "%s_%04d" % (m, n)
        else:
            ob = bpy.data.objects.new("%s_%04d" % (m, n), pick)
        ob.location = (it["x"], it["y"], it["z"])
        ob.rotation_euler = (0, 0, math.radians(it.get("rot_z", 0)))
        ob["module"], ob["sheet"] = m, it["sheet"]
        levels[it["sheet"]].objects.link(ob)
    print("[assemble] items", len(lay["items"]), "sources", used)
    return {"items": len(lay["items"]), "sources": used}


def _preview(lay_path, png):
    lay = json.load(open(lay_path, encoding="utf-8"))
    sx, sy = lay["size_m"]
    zs = [lv["z"] for lv in lay["levels"]] or [0]
    cx, cy, cz = sx / 2, -sy / 2, (min(zs) + max(zs)) / 2
    span = max(sx, sy, (max(zs) - min(zs)) + 8)
    sc = bpy.context.scene
    cam = bpy.data.objects.new("PreviewCam", bpy.data.cameras.new("PreviewCam"))
    sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = span * 1.25
    cam.data.clip_end = 2000
    d = span * 2
    cam.location = (cx + d * .55, cy - d * .7, cz + d * .75)
    look = bpy.data.objects.new("PreviewAim", None)
    sc.collection.objects.link(look)
    look.location = (cx, cy, cz)
    con = cam.constraints.new("TRACK_TO")
    con.target = look
    sc.camera = cam
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.show_cavity = True
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1100
    sc.render.filepath = png
    # 上の階の床に隠れないよう、壁は下の 1/3 だけ見えるように描く（確認の図だけ）
    for o in bpy.data.collections["ASSEMBLY"].all_objects:
        if o.get("module") == "wall":
            o.scale = (1, 1, .3)
    bpy.ops.render.render(write_still=True)
    for o in bpy.data.collections["ASSEMBLY"].all_objects:
        if o.get("module") == "wall":
            o.scale = (1, 1, 1)
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.objects.remove(look, do_unlink=True)


if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    for o in list(bpy.data.objects):  # 新規ファイルの立方体・ライト・カメラ（KIT_ の中は残す）
        if not any(c.name.startswith("KIT_") for c in o.users_collection):
            bpy.data.objects.remove(o, do_unlink=True)
    run(a[0])
    if len(a) > 2:
        _preview(a[0], a[2])
    bpy.ops.wm.save_as_mainfile(filepath=a[1])
    print("[assemble] saved", a[1])
