#!/usr/bin/env python3
# Đổi nhãn app + thay icon trong thư mục đã giải mã (apktool).
import sys, os, glob, re
import xml.etree.ElementTree as ET
from PIL import Image

dec, appname, icons = sys.argv[1], sys.argv[2], sys.argv[3]
NS = "http://schemas.android.com/apk/res/android"
ET.register_namespace("android", NS)
A = "{%s}" % NS

mani = os.path.join(dec, "AndroidManifest.xml")
tree = ET.parse(mani); root = tree.getroot()
app = root.find("application")

# 1) đổi nhãn application + activity khởi chạy
app.set(A + "label", appname)
for act in root.iter():
    if act.tag not in ("activity", "activity-alias"):
        continue
    launcher = False
    for f in act.findall("intent-filter"):
        has_main = any(a.get(A+"name") == "android.intent.action.MAIN" for a in f.findall("action"))
        has_launch = any(c.get(A+"name") == "android.intent.category.LAUNCHER" for c in f.findall("category"))
        if has_main and has_launch:
            launcher = True
    if launcher:
        act.set(A + "label", appname)

# 2) lấy tên resource icon
def res_name(v):
    return v.split("/")[-1] if v and "/" in v else None
icon_names = set()
for key in ("icon", "roundIcon"):
    v = app.get(A + key)
    n = res_name(v)
    if n:
        icon_names.add((n, key == "roundIcon"))
tree.write(mani, encoding="utf-8", xml_declaration=True)
print("Nhãn ->", appname, "| icon resources:", icon_names)

master = Image.open(os.path.join(icons, "master.png")).convert("RGB")
master_round = Image.open(os.path.join(icons, "master_round.png")).convert("RGBA")

# 3) thay mọi file png/webp của các resource icon, xoá adaptive xml để dùng png
replaced = 0
for name, is_round in icon_names:
    # xoá adaptive icon xml (anydpi) -> buộc dùng png
    for xmlf in glob.glob(os.path.join(dec, "res", "mipmap-anydpi*", name + ".xml")) + \
                glob.glob(os.path.join(dec, "res", "drawable-anydpi*", name + ".xml")):
        os.remove(xmlf); print("removed", xmlf)
    for f in glob.glob(os.path.join(dec, "res", "mipmap-*", name + ".*")) + \
             glob.glob(os.path.join(dec, "res", "drawable-*", name + ".*")):
        if f.endswith(".xml"):
            continue
        try:
            sz = Image.open(f).size
        except Exception:
            sz = (192, 192)
        src = master_round if is_round else master
        out = src.resize(sz, Image.LANCZOS)
        ext = os.path.splitext(f)[1].lower()
        if ext == ".webp":
            out.save(f, "WEBP", quality=95)
        else:
            out.convert("RGBA" if is_round else "RGB").save(f, "PNG")
        replaced += 1
print("Đã thay", replaced, "file icon")
if replaced == 0:
    print("CẢNH BÁO: không thay được icon nào — kiểm tra tên resource")
