#!/usr/bin/env python3
"""
Assemble armless BanG Dream! Girls Band Party! area SD sprites (7 expressions + Live2D eye-gaze layers)
from Bestdori's Spine 4.0 `sdchara` assets for KuroCat_Bandori's AnimeChibi2DRenderer.

Usage:
  python3 scripts/build-bandori-sd.py
  python3 scripts/build-bandori-sd.py --chars 00017:hina 00022:sayo
"""

import argparse
import math
import struct
import time
import urllib.request
from io import BytesIO
from pathlib import Path
from PIL import Image

BESTDORI_BASE = "https://bestdori.com/assets/jp/sdchara"
USER_AGENT = "KuroCat_Bandori Asset Builder/1.0"

DEFAULT_CHARS = [
    ("00017", "hina"),
    ("00022", "sayo"),
]

SKIP_SLOTS = {
    "shadow",
    "shoulderL",
    "arm_L",
    "handL",
    "hand_L",
    "shoulderR",
    "arm_R",
    "handR",
    "hand_R",
    "F_itemL",
    "F_itemR",
    "F_itemR2",
    "F_itemB",
    "F_glasses",
    "F_Kasumistar",
    "skeletonsizeimage",
}

EYE_SLOTS = {"F_eyeL", "F_eyeR"}

EXPRESSIONS = {
    "idle": {
        "F_eyeL": "F_eyeL01_normal",
        "F_eyeR": "F_eyeR01_normal",
        "F_eyebrow": "F_eyebrow01_normal",
        "F_mouth": "F_mouth01_normal",
    },
    "blink": {
        "F_eyeL": "F_eyeL06_close",
        "F_eyeR": "F_eyeR06_close",
        "F_eyebrow": "F_eyebrow01_normal",
        "F_mouth": "F_mouth01_normal",
    },
    "happy": {
        "F_eyeL": "F_eyeL02_smile",
        "F_eyeR": "F_eyeR02_smile",
        "F_eyebrow": "F_eyebrow02_smile",
        "F_mouth": "F_mouth02_smile",
    },
    "angry": {
        "F_eyeL": "F_eyeL05_angry",
        "F_eyeR": "F_eyeR05_angry",
        "F_eyebrow": "F_eyebrow05_angry",
        "F_mouth": "F_mouth05_angry",
    },
    "boop": {
        "F_eyeL": "F_eyeL03_surprise",
        "F_eyeR": "F_eyeR03_surprise",
        "F_eyebrow": "F_eyebrow03_surprise",
        "F_mouth": "F_mouth03_surprise",
    },
    "dizzy": {
        "F_eyeL": "F_eyeL08_dogleg",
        "F_eyeR": "F_eyeR08_dogleg",
        "F_eyebrow": "F_eyebrow03_surprise",
        "F_mouth": "F_mouth03_surprise",
    },
    "sleep": {
        "F_eyeL": "F_eyeL07_half",
        "F_eyeR": "F_eyeR07_half",
        "F_eyebrow": "F_eyebrow04_sad",
        "F_mouth": "F_mouth01_normal",
    },
}


def fetch_bytes(url: str, retries: int = 3) -> bytes:
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=25) as resp:
                return resp.read()
        except Exception as exc:
            last_err = exc
            if attempt < retries:
                time.sleep(1.5 * attempt)
    raise last_err


def parse_spine40_skel(data: bytes):
    pos = 0

    def read_byte():
        nonlocal pos
        v = data[pos]
        pos += 1
        return v

    def read_sbyte():
        nonlocal pos
        v = struct.unpack_from(">b", data, pos)[0]
        pos += 1
        return v

    def read_short():
        nonlocal pos
        v = struct.unpack_from(">h", data, pos)[0]
        pos += 2
        return v

    def read_bool():
        return read_byte() != 0

    def read_int():
        nonlocal pos
        v = struct.unpack_from(">i", data, pos)[0]
        pos += 4
        return v

    def read_varint(optimize_positive=True):
        nonlocal pos
        b = data[pos]
        pos += 1
        result = b & 0x7F
        if b & 0x80:
            b = data[pos]
            pos += 1
            result |= (b & 0x7F) << 7
            if b & 0x80:
                b = data[pos]
                pos += 1
                result |= (b & 0x7F) << 14
                if b & 0x80:
                    b = data[pos]
                    pos += 1
                    result |= (b & 0x7F) << 21
                    if b & 0x80:
                        b = data[pos]
                        pos += 1
                        result |= (b & 0x7F) << 28
        if not optimize_positive:
            result = (result >> 1) ^ -(result & 1)
        return result

    def read_float():
        nonlocal pos
        v = struct.unpack_from(">f", data, pos)[0]
        pos += 4
        return v

    def read_string():
        nonlocal pos
        n = read_varint(True)
        if n == 0:
            return None
        n -= 1
        s = data[pos : pos + n].decode("utf-8")
        pos += n
        return s

    read_int()
    read_int()
    _version = read_string()
    for _ in range(4):
        read_float()
    nonessential = read_bool()
    if nonessential:
        read_float()
        read_string()
        read_string()

    str_count = read_varint(True)
    strings = [read_string() for _ in range(str_count)]

    def read_string_ref():
        idx = read_varint(True)
        return None if idx == 0 else strings[idx - 1]

    bone_count = read_varint(True)
    bones = []
    for i in range(bone_count):
        name = read_string()
        parent = read_varint(True) if i > 0 else -1
        rot = read_float()
        bx, by = read_float(), read_float()
        sx, sy = read_float(), read_float()
        shear_x, shear_y = read_float(), read_float()
        read_float()
        read_varint(True)
        read_bool()
        if nonessential:
            read_int()
        bones.append(
            {
                "i": i,
                "name": name,
                "parent": parent,
                "rot": rot,
                "x": bx,
                "y": by,
                "sx": sx,
                "sy": sy,
                "shearX": shear_x,
                "shearY": shear_y,
            }
        )

    slot_count = read_varint(True)
    slots = []
    for i in range(slot_count):
        name = read_string()
        bone_idx = read_varint(True)
        read_int()
        read_int()
        att = read_string_ref()
        read_varint(True)
        slots.append({"i": i, "name": name, "bone": bone_idx, "attachment": att})

    for _ in range(read_varint(True)):
        read_string()
        read_varint(True)
        read_bool()
        for _ in range(read_varint(True)):
            read_varint(True)
        read_varint(True)
        read_float()
        read_float()
        read_sbyte()
        read_bool()
        read_bool()
        read_bool()

    for _ in range(read_varint(True)):
        read_string()
        read_varint(True)
        read_bool()
        for _ in range(read_varint(True)):
            read_varint(True)
        read_varint(True)
        read_bool()
        read_bool()
        for _ in range(11):
            read_float()

    for _ in range(read_varint(True)):
        read_string()
        read_varint(True)
        read_bool()
        for _ in range(read_varint(True)):
            read_varint(True)
        for _ in range(4):
            read_varint(True)
        for _ in range(6):
            read_float()

    def read_vertices(vcount: int):
        if not read_bool():
            return {"weighted": False, "coords": [read_float() for _ in range(vcount * 2)]}
        weights = []
        for _ in range(vcount):
            w = []
            for _ in range(read_varint(True)):
                w.append((read_varint(True), read_float(), read_float(), read_float()))
            weights.append(w)
        return {"weighted": True, "weights": weights}

    atts = {}
    for _ in range(read_varint(True)):
        slot_idx = read_varint(True)
        for _ in range(read_varint(True)):
            name = read_string_ref()
            att_name = read_string_ref() or name
            att_type = read_byte()
            if att_type == 0:
                path = read_string_ref() or att_name
                rot = read_float()
                ax, ay = read_float(), read_float()
                sx, sy = read_float(), read_float()
                aw, ah = read_float(), read_float()
                read_int()
                atts[(slot_idx, name)] = {
                    "type": "region",
                    "path": path,
                    "rot": rot,
                    "x": ax,
                    "y": ay,
                    "sx": sx,
                    "sy": sy,
                    "w": aw,
                    "h": ah,
                }
            elif att_type == 1:
                read_vertices(read_varint(True))
                if nonessential:
                    read_int()
            elif att_type == 2:
                path = read_string_ref() or att_name
                read_int()
                vc = read_varint(True)
                for _ in range(vc * 2):
                    read_float()
                for _ in range(read_varint(True)):
                    read_short()
                verts = read_vertices(vc)
                read_varint(True)
                if nonessential:
                    for _ in range(read_varint(True)):
                        read_short()
                    read_float()
                    read_float()
                atts[(slot_idx, name)] = {"type": "mesh", "path": path, "verts": verts}
            elif att_type == 3:
                read_string_ref()
                read_int()
                read_string_ref()
                read_string_ref()
                read_bool()
                if nonessential:
                    read_float()
                    read_float()
            elif att_type == 4:
                read_bool()
                read_bool()
                vc = read_varint(True)
                read_vertices(vc)
                for _ in range(vc // 3):
                    read_float()
                if nonessential:
                    read_int()
            elif att_type == 5:
                read_float()
                read_float()
                read_float()
                if nonessential:
                    read_int()
            elif att_type == 6:
                read_varint(True)
                read_vertices(read_varint(True))
                if nonessential:
                    read_int()

    return bones, slots, atts


def compute_bone_world(bones):
    world = {}
    for b in bones:
        p = b["parent"]
        rot = math.radians(b["rot"])
        sx, sy = b["sx"], b["sy"]
        shx, shy = math.radians(b["shearX"]), math.radians(b["shearY"])
        la = math.cos(rot + shx) * sx
        lb = -math.sin(rot + shy) * sy
        lc = math.sin(rot + shx) * sx
        ld = math.cos(rot + shy) * sy
        if p == -1:
            world[b["i"]] = (la, lb, lc, ld, b["x"], b["y"])
        else:
            pa, pb, pc, pd, px, py = world[p]
            world[b["i"]] = (
                pa * la + pb * lc,
                pa * lb + pb * ld,
                pc * la + pd * lc,
                pc * lb + pd * ld,
                pa * b["x"] + pb * b["y"] + px,
                pc * b["x"] + pd * b["y"] + py,
            )
    return world


def parse_atlas(text: str):
    regions = {}
    cur = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if ":" not in line and not line.endswith(".png"):
            cur = line
            regions[cur] = {"rotate": 0}
        elif cur and line.startswith("bounds:"):
            x, y, w, h = map(int, line.split(":")[1].split(","))
            regions[cur]["bounds"] = (x, y, w, h)
        elif cur and line.startswith("rotate:"):
            val = line.split(":")[1].strip()
            regions[cur]["rotate"] = 90 if val in ("90", "true") else int(val)
    return regions


def render_layers(world, slots, atts, regions, sheet: Image.Image, expr: str, slot_filter=None) -> Image.Image:
    expr_map = EXPRESSIONS[expr]
    cw, ch = 800, 900
    ox, oy = 400.0, 750.0
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    for s in slots:
        sname = s["name"]
        if sname in SKIP_SLOTS or sname.startswith("B_"):
            continue
        if slot_filter is not None and not slot_filter(s):
            continue
        att_name = expr_map.get(sname, s["attachment"])
        if not att_name or att_name.startswith("B_"):
            continue
        att = atts.get((s["i"], att_name))
        if not att:
            continue
        reg = regions.get(att["path"])
        if not reg or "bounds" not in reg:
            continue
        rx, ry, rw, rh = reg["bounds"]
        if rw <= 2 and rh <= 2:
            continue

        if reg["rotate"] == 90:
            crop = sheet.crop((rx, ry, rx + rh, ry + rw)).rotate(-90, expand=True)
        else:
            crop = sheet.crop((rx, ry, rx + rw, ry + rh))

        if att["type"] == "mesh":
            pts = []
            for wlist in att["verts"]["weights"]:
                wx = wy = 0.0
                for bidx, vx, vy, weight in wlist:
                    ba, bb, bc, bd, bwx, bwy = world[bidx]
                    wx += (ba * vx + bb * vy + bwx) * weight
                    wy += (bc * vx + bd * vy + bwy) * weight
                pts.append((ox + wx, oy - wy))
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            resized = crop.resize((max(1, round(x1 - x0)), max(1, round(y1 - y0))), Image.Resampling.LANCZOS)
            layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
            layer.paste(resized, (round(x0), round(y0)))
            canvas = Image.alpha_composite(canvas, layer)
            continue

        if att["type"] != "region":
            continue

        aw, ah = att["w"] * att["sx"], att["h"] * att["sy"]
        ba, bb, bc, bd, bwx, bwy = world[s["bone"]]
        arot = math.radians(att["rot"])
        cw_px, ch_px = crop.size
        ca, sa = math.cos(arot), math.sin(arot)
        dbx_du, dbx_dv = ca * aw / cw_px, sa * ah / ch_px
        dby_du, dby_dv = sa * aw / cw_px, -ca * ah / ch_px
        bx0 = -0.5 * aw * ca - 0.5 * ah * sa + att["x"]
        by0 = -0.5 * aw * sa + 0.5 * ah * ca + att["y"]
        m00, m01 = ba * dbx_du + bb * dby_du, ba * dbx_dv + bb * dby_dv
        tx = ox + ba * bx0 + bb * by0 + bwx
        m10, m11 = -(bc * dbx_du + bd * dby_du), -(bc * dbx_dv + bd * dby_dv)
        ty = oy - (bc * bx0 + bd * by0 + bwy)
        det = m00 * m11 - m01 * m10
        if abs(det) < 1e-9:
            continue
        i00, i01, i10, i11 = m11 / det, -m01 / det, -m10 / det, m00 / det
        itx, ity = -(i00 * tx + i01 * ty), -(i10 * tx + i11 * ty)
        layer = crop.transform((cw, ch), Image.AFFINE, (i00, i01, itx, i10, i11, ity), resample=Image.BICUBIC)
        canvas = Image.alpha_composite(canvas, layer)

    fw_h = 495.0
    fw_w = fw_h * (224.0 / 278.0)
    cx = 400.0
    y_top = 14.0
    crop_box = (round(cx - fw_w / 2), round(y_top), round(cx + fw_w / 2), round(y_top + fw_h))
    return canvas.crop(crop_box).resize((448, 556), Image.Resampling.LANCZOS)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--chars",
        nargs="+",
        default=[f"{cid}:{slug}" for cid, slug in DEFAULT_CHARS],
        help="Character pairs formatted as <bestdori_id>:<slug>, e.g. 00017:hina 00022:sayo",
    )
    parser.add_argument("--out-dir", default="src/assets/bandori", help="Output asset directory")
    parser.add_argument("--variant", default="1024", help="Bestdori sdchara suffix (default: 1024)")
    args = parser.parse_args()

    skel_bytes = fetch_bytes(f"{BESTDORI_BASE}/model/s000_templete_rip/s000_templete.skel")
    bones, slots, atts = parse_spine40_skel(skel_bytes)
    world = compute_bone_world(bones)

    eye_indices = [s["i"] for s in slots if s["name"] in EYE_SLOTS]
    min_eye_idx = min(eye_indices)
    max_eye_idx = max(eye_indices)

    out_root = Path(args.out_dir)
    for item in args.chars:
        cid, slug = item.split(":", 1)
        prefix = f"assets-star-forassetbundle-startapp-sdchara-builddata-{cid}_{args.variant}"
        atlas_txt = fetch_bytes(f"{BESTDORI_BASE}/builddata_rip/{prefix}-u000_templete.atlas.txt").decode("utf-8")
        atlas_png = fetch_bytes(f"{BESTDORI_BASE}/builddata_rip/{prefix}-u000_templete.png")
        regions = parse_atlas(atlas_txt)
        sheet = Image.open(BytesIO(atlas_png)).convert("RGBA")

        char_dir = out_root / slug
        char_dir.mkdir(parents=True, exist_ok=True)

        # Determine exact head/torso split indices from Spine template
        body_start_idx = min(s["i"] for s in slots if s["name"] in ("footL", "legL", "body"))
        neck_end_idx = max(s["i"] for s in slots if s["name"] in ("body", "F_neck"))
        is_head_back = lambda s: s["i"] < body_start_idx
        is_torso = lambda s: body_start_idx <= s["i"] <= neck_end_idx
        is_head_front = lambda s: s["i"] > neck_end_idx

        # Base full composites (used by KuroCat fishing mode / fallback)
        for expr in ("idle", "blink", "happy"):
            img = render_layers(world, slots, atts, regions, sheet, expr)
            out_file = char_dir / f"{expr}.webp"
            img.save(out_file, "WEBP", quality=92, method=6)
            print(f"Generated {out_file} ({out_file.stat().st_size} bytes)")

        # Independent torso + back-hair layers for true head-body separation
        for layer_name, pred in (("torso", is_torso), ("head_back", is_head_back)):
            img = render_layers(world, slots, atts, regions, sheet, "idle", slot_filter=pred)
            out_file = char_dir / f"{layer_name}.webp"
            img.save(out_file, "WEBP", quality=92, method=6)
            print(f"Generated {out_file} ({out_file.stat().st_size} bytes)")

        # Head-front expression layers (face + front/shoulder hair, zero torso)
        for expr in EXPRESSIONS:
            img = render_layers(world, slots, atts, regions, sheet, expr, slot_filter=is_head_front)
            out_file = char_dir / f"head_{expr}.webp"
            img.save(out_file, "WEBP", quality=92, method=6)
            print(f"Generated {out_file} ({out_file.stat().st_size} bytes)")

        # Head-front Live2D eye-gaze split layers (idle)
        gaze_splits = [
            ("head_idle_base", lambda s: is_head_front(s) and s["i"] < min_eye_idx),
            ("head_idle_eyes", lambda s: s["name"] in EYE_SLOTS),
            ("head_idle_top", lambda s: is_head_front(s) and s["i"] > max_eye_idx),
        ]
        for layer_name, pred in gaze_splits:
            img = render_layers(world, slots, atts, regions, sheet, "idle", slot_filter=pred)
            out_file = char_dir / f"{layer_name}.webp"
            img.save(out_file, "WEBP", quality=92, method=6)
            print(f"Generated {out_file} ({out_file.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
