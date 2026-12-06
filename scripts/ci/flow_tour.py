#!/usr/bin/env python3
"""Scripted UIAutomator tour of Masareef for CI smoke tests.

Walks the first-run setup (Arabic), then tries to open the budget screen and
the add-transaction sheet, saving a screenshot and a text dump at every step
so the run leaves evidence even when the app changes.
"""

import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

ADVANCE = (
    r"^(التالي|متابعة|تم|إبدأ|ابدأ|ابدأ الآن|ابدأ الان|بدء جديد|تخطي|حسناً|حسنا|موافق|"
    r"حفظ|إنشاء|اختيار الكل|الكل|إضافة حساب جديد|أضف حساب|"
    r"Start fresh|Get started|Let's start|Next|Continue|Done|Skip|OK|Got it|"
    r"Save|Create|Start|Select all|Allow|Add account)"
)
BUDGET = r"(الميزانية|الميزانيات|Budget)"
ADD = r"^(إضافة|أضف|إضافة معاملة|معاملة جديدة|Add|New transaction|Add transaction)$"
EGP = r"(EGP|جنيه مصري|جنيه|Egyptian pound)"
SKIP = r"^(تخطي|Skip|لاحقًا|Later)$"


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


ANR = r"(لا يستجيب|isn't responding|is not responding)"
ANR_WAIT = r"^(انتظار|Wait)$"


def dismiss_anr(items):
    """Tap Wait on a system ANR dialog so it does not cover the app."""
    if not matches(items, ANR):
        return False
    wait = matches(items, ANR_WAIT)
    if wait and tap(wait[0]):
        print("dismissed a system ANR dialog")
        time.sleep(2.0)
        return True
    return False


def step(name, fill="Masareef"):
    root = dump()
    items = nodes(root)
    if dismiss_anr(items):
        root = dump()
    shot(name)
    texts(name, root)
    items = nodes(root)

    currency = matches(items, EGP)
    if currency:
        print(f"{name}: selecting currency {label_of(currency[0])!r}")
        tap(currency[0])
        time.sleep(2.0)
        items = nodes(dump())

    if fill:
        if fill_text_fields(items, fill):
            time.sleep(1.0)
            items = nodes(dump())

    candidates = matches(items, ADVANCE)
    if not candidates:
        print(f"{name}: no advance control; labels follow")
        for item in items:
            if label_of(item):
                print(f"  {label_of(item)!r}")
        return False

    target = candidates[-1]
    print(f"{name}: tapping {label_of(target)!r}")
    tap(target)
    time.sleep(2.5)
    return True


SETUP_HINT = r"(لنبدأ|بدء جديد|إعداد|Welcome|Get started|Start fresh|Next|التالي)"


def wait_for_setup(seconds=90):
    for _ in range(max(1, seconds // 3)):
        if on_setup(nodes(dump())):
            return True
        time.sleep(3)
    return False


def launch(args):
    sh("adb", "shell", *args)


def open_setup():
    """Get to the first-run setup flow, trying the ways that actually land."""
    if wait_for_setup(30):
        return True

    print("clearing app data and launching fresh")
    launch(("pm", "clear", "com.moshokr.masareef"))
    time.sleep(2.0)
    launch(("am", "start", "-n", "com.moshokr.masareef/.MainActivity"))
    if wait_for_setup(60):
        return True

    print("opening the setup flow through the app link")
    launch((
        "am", "start", "-a", "android.intent.action.VIEW",
        "-d", "flow-mn://setup",
        "-n", "com.moshokr.masareef/.MainActivity",
    ))
    return wait_for_setup(45)


def on_setup(items):
    return bool(matches(items, SETUP_HINT))


def main(argv):
    mode = argv[1] if len(argv) > 1 else "tour"
    if mode != "tour":
        print(f"unknown mode {mode}", file=sys.stderr)
        return 2

    items = nodes(dump())
    if not on_setup(items):
        print("not on the setup flow; opening it via the flow-mn://setup link")
        ok = open_setup()
        print(f"setup flow reached: {ok}")
        items = nodes(dump())
        if not on_setup(items):
            print("still not on the setup flow; labels follow")
            for item in items:
                if label_of(item):
                    print(f"  {label_of(item)!r}")

    for index in range(1, 26):
        if not step(f"tour-{index:02d}"):
            break

    root = dump()
    budget = matches(nodes(root), BUDGET)
    if budget:
        print(f"budget: {label_of(budget[0])!r}")
        tap(budget[0])
        time.sleep(2.5)
        root = dump()
        shot("budget-01")
        texts("budget-01", root)

    root = dump()
    add = matches(nodes(root), ADD)
    if add:
        print(f"add: {label_of(add[0])!r}")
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
