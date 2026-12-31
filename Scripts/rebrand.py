#!/usr/bin/env python3
# Đổi nhãn app + thay icon. Chỉnh manifest bằng text (giữ nguyên mọi thuộc tính, kể cả compileSdkVersion).
import sys, os, glob, re
from PIL import Image

dec, appname, icons = sys.argv[1], sys.argv[2], sys.argv[3]

manis = sorted(glob.glob(os.path.join(dec, "**", "AndroidManifest.xml"), recursive=True),
               key=lambda p: p.count(os.sep))
if not manis:
    print("KHÔNG thấy AndroidManifest.xml"); sys.exit(1)
mani = manis[0]; print("Manifest:", mani)
txt = open(mani, encoding="utf-8").read()

# 1) đổi android:label trong thẻ <application ...>
m = re.search(r"<application\b[^>]*>", txt, re.S)
if m:
    tag = m.group(0)
    if re.search(r'android:label="[^"]*"', tag):
        newtag = re.sub(r'android:label="[^"]*"', 'android:label="%s"' % appname, tag, count=1)
    else:
        newtag = tag[:-1] + ' android:label="%s">' % appname
    txt = txt[:m.start()] + newtag + txt[m.end():]
    print("Đã đặt application label =", appname)
else:
    print("CẢNH BÁO: không thấy thẻ <application>")

# 2) lấy tên resource icon (không sửa, chỉ đọc)
icon_names = set()
for attr, is_round in (("icon", False), ("roundIcon", True)):
    mm = re.search(r'android:%s="@[^/]+/([^"]+)"' % attr, m.group(0) if m else txt)
    if mm:
        icon_names.add((mm.group(1), is_round))
open(mani, "w", encoding="utf-8").write(txt)
print("icon resources:", icon_names)

master = Image.open(os.path.join(icons, "master.png")).convert("RGB")
master_round = Image.open(os.path.join(icons, "master_round.png")).convert("RGBA")

replaced = 0
for name, is_round in icon_names:
    for xmlf in glob.glob(os.path.join(dec, "**", "*anydpi*", name + ".xml"), recursive=True):
        os.remove(xmlf); print("removed", xmlf)
    for f in glob.glob(os.path.join(dec, "**", "mipmap-*", name + ".*"), recursive=True) + \
             glob.glob(os.path.join(dec, "**", "drawable-*", name + ".*"), recursive=True):
        if f.endswith(".xml"):
            continue
        try:
            sz = Image.open(f).size
        except Exception:
            sz = (192, 192)
        out = (master_round if is_round else master).resize(sz, Image.LANCZOS)
        if f.lower().endswith(".webp"):
            out.save(f, "WEBP", quality=95)
        else:
            (out.convert("RGBA") if is_round else out.convert("RGB")).save(f, "PNG")
        replaced += 1
print("Đã thay", replaced, "file icon")
