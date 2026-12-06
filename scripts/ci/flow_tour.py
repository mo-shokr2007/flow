#!/usr/bin/env python3
"""Scripted UIAutomator tour of Masareef for CI smoke tests.

Walks the first-run setup, then tries to reach the budget screen and the
add-transaction category list, saving a screenshot and a text dump at every
step so the run leaves evidence even when the app changes.
"""

import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

ADVANCE = (
    r"^(التالي|متابعة|تم|إبدأ|ابدأ|تخطي|حسناً|حسنا|موافق|حفظ|إنشاء|اختيار الكل|"
    r"الكل|تم!|Get started|Next|Continue|Done|Skip|OK|Got it|Save|Create|Start|"
    r"Select all|Allow)$"
)
BUDGET = r"(الميزانية|الميزانيات|Budget)"
ADD = r"^(إضافة|أضف|إضافة معاملة|معاملة جديدة|Add|New transaction|Add transaction)$"
TEXTLESS_SKIP = r"^(تخطي|Skip|لاحقًا|Later)$"


def sh(*args, binary=False):
    out = subprocess.run(args, capture_output=True)
    return out.stdout if binary else out.stdout.decode("utf-8", "replace")


def dump():
    sh("adb", "shell", "uiautomator", "dump", "/sdcard/ui.xml")
    sh("adb", "pull", "/sdcard/ui.xml", "/tmp/ui.xml")
    try:
        return ET.parse("/tmp/ui.xml").getroot()
    except Exception:
        return None


def nodes(root):
    if root is None:
        return []
    out = []
    for node in root.iter("node"):
        text = (node.get("text") or "").strip()
        desc = (node.get("content-desc") or "").strip()
        cls = (node.get("class") or "").strip()
        out.append((node, text, desc, cls))
    return out


def label_of(item):
    _, text, desc, _ = item
    return text or desc


def center(node):
    bounds = [int(v) for v in re.findall(r"\d+", node.get("bounds", ""))]
    if len(bounds) != 4:
        return None
    x1, y1, x2, y2 = bounds
    return (x1 + x2) // 2, (y1 + y2) // 2


def tap(item):
    point = center(item[0])
    if point is None:
        return False
    sh("adb", "shell", "input", "tap", str(point[0]), str(point[1]))
    return True


def shot(name):
    with open(f"{name}.png", "wb") as handle:
        handle.write(sh("adb", "exec-out", "screencap", "-p", binary=True))


def texts(name, root):
    with open(f"texts-{name}.txt", "w", encoding="utf-8") as handle:
        for item in nodes(root):
            value = label_of(item)
            if value:
                handle.write(f"{value}\n")
        handle.write("---\n")
        for item in nodes(root):
            value = label_of(item)
            if value:
                handle.write(f"{value!r} {item[3]}\n")


def matches(items, pattern):
    regex = re.compile(pattern, re.I)
    return [i for i in items if regex.search(label_of(i))]


def fill_text_fields(items, value):
    filled = False
    for item in items:
        if "EditText" in item[3] and not item[1]:
            if tap(item):
                time.sleep(0.7)
                sh("adb", "shell", "input", "text", value)
                time.sleep(0.7)
                filled = True
    return filled


def step(name, advance=ADVANCE, prefer_last=True, fill=None):
    """Screenshot + dump the current screen, then tap one advance control."""
    root = dump()
    shot(name)
    texts(name, root)
    items = nodes(root)
    if fill:
        fill_text_fields(items, fill)
        root = dump()
        items = nodes(root)
    candidates = matches(items, advance)
    if not candidates:
        print(f"{name}: no advance control; labels follow")
        for item in items:
            if label_of(item):
                print(f"  {label_of(item)!r}")
        return False, items
    target = candidates[-1] if prefer_last else candidates[0]
    print(f"{name}: tapping {label_of(target)!r}")
    tap(target)
    time.sleep(2.5)
    return True, items


def main(argv):
    mode = argv[1] if len(argv) > 1 else "tour"
    if mode != "tour":
        print(f"unknown mode {mode}", file=sys.stderr)
        return 2

    for index in range(1, 19):
        ok, items = step(f"tour-{index:02d}", fill="Masareef")
        if not ok:
            break

    # Try to open the budget screen, then the add-transaction sheet.
    root = dump()
    budget = matches(nodes(root), BUDGET)
    if budget:
        print(f"budget tab: {label_of(budget[0])!r}")
        tap(budget[0])
        time.sleep(2.5)
        root = dump()
        shot("budget-01")
        texts("budget-01", root)

    root = dump()
    add = matches(nodes(root), ADD)
    if add:
        print(f"add button: {label_of(add[0])!r}")
        tap(add[0])
        time.sleep(2.5)
        root = dump()
        shot("add-01")
        texts("add-01", root)

    root = dump()
    shot("tour-99-final")
    texts("tour-99-final", root)
    print("tour finished")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
