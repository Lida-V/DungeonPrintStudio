"""設計図（blueprint.json）を、3D で並べる部品の一覧（layout）へ直す。標準ライブラリだけ。
Turns a blueprint JSON into a list of parts to place in 3D (standard library only).
Coordinates in metres: X = east, Y = north, Z = up. Origin = north-west corner of the top-left cell.

python -I layout.py <blueprint.json> <layout.json>

座標（m）：X = 東、Y = 北、Z = 上。平面図の左上のマスの北西の角が原点。
1マス cell_m（2 m）、階の高さ floor_height_m（4 m）。
ダンジョンは階が増えるほど下（Z が負）、建物は上。
部品の種類（module）：
  floor_room / floor_corridor … 床 1 マス（中心に置く）
  wall … 床と岩の境の壁 1 マス分（辺の中点に置く。rot_z は壁の法線＝床の側を向く角度）
  door … 通路と部屋の境の扉
  stairs … 上下の階の同じマスをつなぐ階段（下の階の床に置く。高さ floor_height_m）
  entry / chest / enemy / trap / pillar / boss / link … 置物（マスの中心）
"""
import json
import sys
from collections import Counter

OPEN = ".,H"
# 北・東・南・西：(dx, dy(行), 辺の中点のずれ x, y(北が正), 壁の法線の向き＝床の側)
SIDES = [(0, -1, 0.0, 0.5, 270.0), (1, 0, 0.5, 0.0, 180.0), (0, 1, 0.0, -0.5, 90.0), (-1, 0, -0.5, 0.0, 0.0)]


def build_layout(bp):
    cm = float(bp.get("cell_m", 2))
    fh = float(bp.get("floor_height_m", 4))
    up = bp.get("kind") == "build"
    w, h = bp["width"], bp["height"]
    plans = [s for s in bp["sheets"] if s.get("view") != "side"]
    level = {s["index"]: n for n, s in enumerate(plans)}
    lv = {s["index"]: s["level"] for s in plans if "level" in s}  # 1F=0, 2F=1, B1=-1（無ければ前の版の決まり）
    zof = lambda idx: (lv[idx] if idx in lv else (level[idx] if up else -level[idx])) * fh
    items, holes = [], set()

    # 階段：高い方の階の床に穴を開け、低い方の階に階段を置く
    for s in plans:
        for o in s["objects"]:
            if o["type"] == "down" and o.get("to_sheet", -1) in level:
                a, b = s["index"], o["to_sheet"]
                hi, lo = (a, b) if zof(a) > zof(b) else (b, a)
                holes.add((hi, o["x"], o["y"]))
                items.append({"module": "stairs", "sheet": lo, "x": (o["x"] + .5) * cm, "y": -(o["y"] + .5) * cm,
                              "z": zof(lo), "rot_z": 0.0, "height": fh, "cell": [o["x"], o["y"]]})

    for s in plans:
        rows, idx, z = s["rows"], s["index"], zof(s["index"])
        at = lambda x, y: rows[y][x] if 0 <= x < w and 0 <= y < h else "#"
        for y in range(h):
            for x in range(w):
                c = at(x, y)
                if c not in OPEN:
                    continue
                cx, cy = (x + .5) * cm, -(y + .5) * cm
                if (idx, x, y) not in holes:
                    items.append({"module": "floor_room" if c == "." else "floor_corridor", "sheet": idx,
                                  "x": cx, "y": cy, "z": z, "rot_z": 0.0, "cell": [x, y]})
                doors = []
                for dx, dy, ox, oy, rot in SIDES:
                    n = at(x + dx, y + dy)
                    if n not in OPEN:
                        items.append({"module": "wall", "sheet": idx, "x": cx + ox * cm, "y": cy + oy * cm, "z": z,
                                      "rot_z": rot, "height": fh, "cell": [x, y]})
                    elif c == "," and n == ".":
                        # 設計図の扉と同じ決まり：通路のマスが部屋に接し、その横並びが部屋でない
                        px, py = (dy, dx)
                        if at(x + px, y + py) != "." and at(x - px, y - py) != ".":
                            doors.append({"module": "door", "sheet": idx, "x": cx + ox * cm, "y": cy + oy * cm, "z": z,
                                          "rot_z": rot, "cell": [x, y]})
                if len(doors) == 2 and abs(doors[0]["rot_z"] - doors[1]["rot_z"]) == 180:
                    # 部屋と部屋の間の壁 1 マスに開いた扉：両面に 1 つずつではなく、マスの中心に 1 つ
                    doors = [dict(doors[0], x=cx, y=cy)]
                items.extend(doors)
        for o in s["objects"]:
            if o["type"] in ("down", "up"):
                continue
            it = {"module": o["type"], "sheet": idx, "x": (o["x"] + .5) * cm, "y": -(o["y"] + .5) * cm, "z": z,
                  "rot_z": 0.0, "cell": [o["x"], o["y"]]}
            if o.get("link"):
                it["link"] = o["link"]
            items.append(it)

    sides = [{"index": s["index"], "label": s["label"], "name": s.get("name", ""),
              "links": [o["link"] for o in s["objects"] if o.get("link")]}
             for s in bp["sheets"] if s.get("view") == "side"]
    return {
        "format": "blueprint-layout/1", "name": bp.get("name", ""), "kind": bp.get("kind", "dungeon"),
        "cell_m": cm, "floor_height_m": fh, "size_m": [w * cm, h * cm],
        "levels": [{"sheet": s["index"], "label": s["label"], "name": s.get("name", ""), "z": zof(s["index"]),
                    "rooms": [{"no": r["no"], "name": r["name"], "x": r["x"] * cm, "y": -r["y"] * cm,
                               "w": r["w"] * cm, "d": r["h"] * cm} for r in s["rooms"]]} for s in plans],
        "counts": dict(Counter(i["module"] for i in items)),
        "items": items,
        "side_sheets_not_placed": sides,
        "note": "縦の図（横から見た図）は平面のどこに建つかが設計図から決まらないので、ここでは並べていない。"
                "連絡口（link）の記号を手がかりに、エージェントが置き場所を決めて作る。"
                " / Side views are not placed automatically; the agent decides their position using the portal letters.",
    }


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    bp = json.load(open(sys.argv[1], encoding="utf-8"))
    lay = build_layout(bp)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(lay, f, ensure_ascii=False)
    print("levels", len(lay["levels"]), "items", len(lay["items"]), lay["counts"])
