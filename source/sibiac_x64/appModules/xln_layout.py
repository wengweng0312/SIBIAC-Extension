# Modified by Wengweng Chen, 2026-12-30.
"""Reference coordinates measured in the 1002 x 706 installer window."""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Item:
    label: str
    point: tuple | None = None
    confirm: bool = False


CLOSE = {
    "about": (860, 172), "settings": (340, 52), "register": (835, 187),
    "formats": (500, 545), "paths": (500, 537), "trials": (500, 603),
    "menu": (977, 55), "account": (928, 55),
}


def normalize(text):
    return re.sub(r"[^a-z0-9 ]", "", text.casefold())


def inside(row, rect):
    left, top, right, bottom = rect
    x, y, _ = row
    return left <= x <= right and top <= y <= bottom


def read(rows, rect):
    return " ".join(row[2] for row in rows if inside(row, rect))


def fixed_page(color):
    """Recognize the painted menu and Customize Installation without OCR."""
    def gray(x, y, low, high):
        channels = color(x, y)
        return min(channels) >= low and max(channels) <= high and max(channels) - min(channels) <= 8

    def gold(x, y):
        r, g, b = color(x, y)
        return r >= 145 and g >= 95 and r - b >= 70

    if sum(gray(x, 219, 190, 255) for x in (180, 500, 790)) >= 2:
        # Both tabs share the divider, but their Done buttons are eight
        # pixels apart. Sample the middle of the gold fill, away from text.
        formats = gold(465, 549)
        paths = gold(465, 529)
        if formats != paths:
            return "formats" if formats else "paths"
    if all(gray(x, y, 55, 75) for x, y in ((808, 88), (810, 250), (994, 249))):
        return "menu"
    if all(gray(x, y, 55, 75) for x, y in ((784, 88), (808, 88), (990, 174))):
        return "account"
    return None


def identify(rows, main_border_visible=False):
    checks = (
        ("about", "about the online installer", (130, 157, 325, 185)),
        ("register", "register product key", (415, 173, 585, 201)),
        ("trials", "free for 10 days", (133, 100, 470, 136)),
        ("settings", "settings", (8, 36, 100, 65)),
        ("customize", "customize installation", (415, 131, 590, 161)),
        ("menu", "installation formats", (800, 133, 1001, 158)),
        ("account", "edit user profile", (777, 108, 990, 136)),
    )
    for page, anchor, area in checks:
        if anchor in normalize(read(rows, area)):
            if page == "customize":
                if "select the formats" in normalize(read(rows, (125, 240, 299, 270))):
                    return "formats"
                if "vst 3 plugins" in normalize(read(rows, (135, 283, 296, 313))):
                    return "paths"
                return None
            return page
    main = read(rows, (12, 94, 135, 131))
    if main_border_visible and "my products" in normalize(main):
        return "main"
    return None


def product_items(rows):
    # Group product text and status by vertical position, even when OCR splits columns.
    bands = []
    for x, y, value in sorted(rows, key=lambda row: (row[1], row[0])):
        if not (58 <= x <= 660 and 151 <= y <= 650):
            continue
        if not bands or abs(y - bands[-1][0][1]) > 10:
            bands.append([])
        bands[-1].append((x, y, value))
    return [
        Item(", ".join(value for _, _, value in sorted(band)))
        for band in bands if any(x < 460 for x, _, _ in band)
    ]


def items_for(page, rows, is_checked):
    close = Item("Close", CLOSE[page]) if page in CLOSE else None
    if page == "main":
        status = read(rows, (742, 480, 965, 590))
        return [
            Item("Main menu", (977, 55)),
            Item("Refresh product list", (114, 115)),
            Item("Register Product Key", (448, 115)),
            Item("Try more products", (608, 115)),
            Item("Account menu", (928, 55)),
            Item(status or "Overall status unavailable"),
            Item("Click here to learn more", (852, 302)),
            *product_items(rows),
        ]
    if page == "menu":
        return [
            Item("Open the Online Guide", (880, 99)), Item("Get support at xlnaudio.com", (882, 123)),
            Item("Change Installation Formats", (891, 147)), Item("Change Installation Paths", (880, 171)),
            Item("Settings", (860, 204)), Item("About the Online Installer", (878, 237)), close,
        ]
    if page == "account":
        return [
            Item("Register Product Key", (864, 99)), Item("Edit User Profile", (856, 123)),
            Item("Log Out from the Online Installer", (870, 156), True), close,
        ]
    if page == "about":
        version = read(rows, (450, 393, 820, 418))
        graphics = read(rows, (420, 372, 815, 399))
        return [
            Item(version or "Version unavailable"), Item(graphics or "Graphics mode unavailable"),
            Item("Third-party software at XLN Audio", (584, 480)), close,
        ]
    if page == "register":
        return [
            Item("Register Product Key online", (326, 479)),
            Item("Close & Refresh", (674, 479)), close,
        ]
    if page == "settings":
        return [
            Item("UI scaling. The overlay supports 100 percent."),
            *(Item(str(percent) + "%", (x, 117), True) for x, percent in zip(
                (37, 67, 96, 126, 156, 185, 219, 252, 285, 319),
                (50, 60, 70, 80, 90, 100, 120, 140, 170, 200),
            )),
            Item("Use GPU acceleration", (30, 171), True),
            Item("Allow gathering of usage information", (30, 243), True),
            Item("Learn more about usage information", (296, 243)), close,
        ]
    if page in ("formats", "paths"):
        tabs = [Item("Formats", (190, 203)), Item("Installation Paths", (332, 203))]
        if page == "formats":
            formats = []
            for y, label in ((270, "AAX"), (310, "VST 2"), (350, "VST 3"), (400, "Standalone")):
                checked = is_checked(329, y - 4)
                state = {True: "checked", False: "not checked", None: "state unknown"}[checked]
                formats.append(Item(f"{label}, {state}", (329, y)))
            return formats + tabs + [Item("Done", CLOSE[page])]
        details = read(rows, (315, 248, 870, 319))
        browse = read(rows, (315, 314, 418, 343))
        return tabs + [
            Item("Addictive Drums 2 Sound Data", (194, 266)),
            Item("VST 3 Plugins", (193, 298)), Item("VST 2 Plugins (64 bit)", (196, 330)),
            Item(details or "Current installation path unavailable"),
            *([Item("Browse", (365, 330))] if "browse" in normalize(browse) else []),
            Item("Done", CLOSE[page]),
        ]
    if page == "trials":
        available = [row for row in rows if inside(row, (337, 179, 860, 561))]
        buttons = [row for row in available if "add trial" in normalize(row[2]) and row[0] > 750]
        if buttons:
            # Give each action its visible card text as context. Skip a clipped
            # card whose text was not recognized.
            top = 178
            results = []
            for x, y, _ in buttons:
                description = read(available, (337, max(top, y - 112), 749, y + 10))
                if description:
                    results.extend((Item(description), Item(f"Add Trial, {description[:60]}", (x, y), True)))
                top = y + 11
            return [*results, close]
        return [*(Item(value) for _, _, value in available), close]
    return []




