#!/usr/bin/env python3
"""Tiny adb/UIAutomator helper for smoke-testing the app on an emulator."""

import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET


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


def labels(root):
    if root is None:
        return []
    out = []
    for node in root.iter("node"):
        text = (node.get("text") or "").strip()
        desc = (node.get("content-desc") or "").strip()
        if text or desc:
            out.append((node, text, desc))
    return out


def center(node):
    bounds = [int(v) for v in re.findall(r"\d+", node.get("bounds", ""))]
    if len(bounds) != 4:
        return None
    x1, y1, x2, y2 = bounds
    return (x1 + x2) // 2, (y1 + y2) // 2


def tap(node):
    point = center(node)
    if point is None:
        return False
    sh("adb", "shell", "input", "tap", str(point[0]), str(point[1]))
    return True


def shot(name):
    with open(f"{name}.png", "wb") as handle:
        handle.write(sh("adb", "exec-out", "screencap", "-p", binary=True))


def find(root, pattern):
    regex = re.compile(pattern, re.I)
    for node, text, desc in labels(root):
        if regex.search(text) or regex.search(desc):
            return node
    return None


def main(argv):
    mode = argv[1] if len(argv) > 1 else "texts"
    if mode == "texts":
        for _, text, desc in labels(dump()):
            print(f"{text!r} {desc!r}")
        return 0
    if mode == "shot":
        shot(argv[2])
        return 0
    if mode == "tap":
        node = find(dump(), argv[2])
        if node is None:
            print(f"not found: {argv[2]}")
            return 1
        tap(node)
        return 0
    if mode == "type":
        sh("adb", "shell", "input", "text", argv[2].replace(" ", "%s"))
        return 0
    if mode == "walk":
        # Tap through onboarding: any "next"-ish control, screenshot each step.
        pattern = argv[2] if len(argv) > 2 else (
            r"^(التالي|متابعة|إلغاء|تخطي|ابدأ|تم|حفظ|إنشاء|أضف|إضافة|موافق|حسناً|حسنا|"
            r"Next|Continue|Skip|Start|Done|Save|Create|Add|OK|Got it)$"
        )
        for step in range(1, 21):
            root = dump()
            shot(f"walk-{step:02d}")
            node = find(root, pattern)
            if node is None:
                print(f"walk stopped at step {step}: no next control")
                for _, text, desc in labels(root):
                    print(f"  {text!r} {desc!r}")
                return 0
            tap(node)
            time.sleep(2.0)
        return 0
    print(f"unknown mode {mode}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
