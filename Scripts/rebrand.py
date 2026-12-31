#!/usr/bin/env python3
# Đổi nhãn app + thay icon trong thư mục đã giải mã (APKEditor hoặc apktool).
import sys, os, glob
import xml.etree.ElementTree as ET
from PIL import Image

dec, appname, icons = sys.argv[1], sys.argv[2], sys.argv[3]
NS = "http://schemas.android.com/apk/res/android"
ET.register_namespace("android", NS)
A = "{%s}" % NS

# tìm AndroidManifest.xml chính (nông nhất)
manis = sorted(glob.glob(os.path.join(dec, "**", "AndroidManifest.xml"), recursive=True),
               key=lambda p: p.count(os.sep))
if not manis:
    print("KHÔNG thấy AndroidManifest.xml"); sys.exit(1)
mani = manis[0]
print("Manifest:", mani)
tree = ET.parse(mani); root = tree.getroot()
app = root.find("application")

app.set(A + "label", appname)
for act in root.iter():
    if act.tag not in ("activity", "activity-alias"):
        continue
    for f in act.findall("intent-filter"):
        has_main = any(a.get(A+"name") == "android.intent.action.MAIN" for a in f.findall("action"))
        has_launch = any(c.get(A+"name") == "android.intent.category.LAUNCHER" for c in f.findall("category"))
        if has_main and has_launch:
            act.set(A + "label", appname)

def res_name(v):
    return v.split("/")[-1] if v and "/" in v else None
icon_names = set()
for key in ("icon", "roundIcon"):
    n = res_name(app.get(A + key))
    if n:
        icon_names.add((n, key == "roundIcon"))
tree.write(mani, encoding="utf-8", xml_declaration=True)
print("Nhãn ->", appname, "| icon resources:", icon_names)

master = Image.open(os.path.join(icons, "master.png")).convert("RGB")
master_round = Image.open(os.path.join(icons, "master_round.png")).convert("RGBA")

replaced = 0
for name, is_round in icon_names:
    # xoá adaptive xml để buộc dùng png
    for xmlf in glob.glob(os.path.join(dec, "**", "*anydpi*", name + ".xml"), recursive=True):
        os.remove(xmlf); print("removed", xmlf)
    # thay mọi png/webp của resource icon (đệ quy, hợp mọi layout)
    for f in glob.glob(os.path.join(dec, "**", "mipmap-*", name + ".*"), recursive=True) + \
             glob.glob(os.path.join(dec, "**", "drawable-*", name + ".*"), recursive=True):
        if f.endswith(".xml"):
            continue
        try:
            sz = Image.open(f).size
        except Exception:
            sz = (192, 192)
        src = master_round if is_round else master
        out = src.resize(sz, Image.LANCZOS)
        if f.lower().endswith(".webp"):
            out.save(f, "WEBP", quality=95)
        else:
            (out.convert("RGBA") if is_round else out.convert("RGB")).save(f, "PNG")
        replaced += 1
print("Đã thay", replaced, "file icon")
if replaced == 0:
    print("CẢNH BÁO: không thay được icon nào")
