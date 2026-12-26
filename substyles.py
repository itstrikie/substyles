"""Restyle .ass and .srt subtitles with a style from the styles/ folder."""
import argparse
import collections
import json
import pathlib
import re
import sys

STYLES_DIR = pathlib.Path(__file__).with_name("styles")
COLOR = r"#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?"
# Every key of a style file, with its check. Values also end up in .ass files: keep checks strict.
FIELDS = {
    "description": lambda v: isinstance(v, str) and 0 < len(v) <= 120,
    "author": lambda v: isinstance(v, str) and re.fullmatch(r"[A-Za-z0-9-]{1,39}", v),
    "font": lambda v: isinstance(v, str) and re.fullmatch(r"[A-Za-z0-9 ]{1,50}", v),
    "size": lambda v: is_number(v, 20, 150),
    "bold": lambda v: isinstance(v, bool),
    "color": lambda v: isinstance(v, str) and re.fullmatch(COLOR, v),
    "outline_color": lambda v: isinstance(v, str) and re.fullmatch(COLOR, v),
    "outline": lambda v: is_number(v, 0, 30),
    "shadow_color": lambda v: isinstance(v, str) and re.fullmatch(COLOR, v),
    "shadow": lambda v: is_number(v, 0, 20),
    "box": lambda v: isinstance(v, bool),
    "margin": lambda v: is_number(v, 0, 300),
}
TIMING = re.compile(r"\s*(\d+):(\d\d):(\d\d)[,.](\d{1,3})\s*-->\s*(\d+):(\d\d):(\d\d)[,.](\d{1,3})")
SRT_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,3,0,2,100,100,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def is_number(value, low, high):
    return type(value) in (int, float) and low <= value <= high


def load_style(path):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", path.stem):
        raise ValueError(f"{path.name}: use lowercase letters, digits and dashes in the file name")
    style = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(style, dict) or style.keys() != FIELDS.keys():
        raise ValueError(f"{path.name}: expected exactly these keys: {', '.join(FIELDS)}")
    bad = [key for key, valid in FIELDS.items() if not valid(style[key])]
    if bad:
        raise ValueError(f"{path.name}: invalid value for {', '.join(bad)}")
    return style


def ass_color(color):
    """#RRGGBB[AA] to &HAABBGGRR, where ASS alpha is inverted (00 = opaque)."""
    r, g, b, a = color[1:3], color[3:5], color[5:7], color[7:9] or "FF"
    return f"&H{255 - int(a, 16):02X}{b}{g}{r}".upper()


def srt_to_ass(text):
    cues = []
    for line in text.split("\n"):
        match = TIMING.match(line)
        if match:
            if cues and cues[-1][1] and cues[-1][1][-1].strip().isdigit():
                cues[-1][1].pop()  # the number of the cue that starts here
            cues.append((match.groups(), []))
        elif cues:
            cues[-1][1].append(line)
    if not cues:
        raise ValueError("no subtitle found")
    events = []
    for (h1, m1, s1, f1, h2, m2, s2, f2), lines in cues:
        body = "\n".join(lines).strip()
        body = re.sub(r"<(/?)([ibu])>", lambda m: f"{{\\{m[2].lower()}{0 if m[1] else 1}}}", body, flags=re.I)
        body = re.sub(r"</?font[^>]*>", "", body, flags=re.I).replace("\n", "\\N")
        start = f"{int(h1)}:{m1}:{s1}.{f1.ljust(3, '0')[:2]}"
        end = f"{int(h2)}:{m2}:{s2}.{f2.ljust(3, '0')[:2]}"
        events.append(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{body}\n")
    return SRT_HEADER + "".join(events)


def restyle(text, style):
    lines = text.split("\n")
    section = None
    formats, styles, usage = {}, {}, collections.Counter()
    height, scaled_line, info_line = 288, None, None  # 288 is the ASS default
    for i, line in enumerate(lines):
        key, _, value = line.partition(":")
        key = key.strip()
        if line.startswith("["):
            section = line.strip().lower()
            if section == "[script info]":
                info_line = i
        elif section == "[script info]" and key == "PlayResY":
            height = int(value)
        elif section == "[script info]" and key == "ScaledBorderAndShadow":
            scaled_line = i
        elif key == "Format":
            formats[section] = [name.strip() for name in value.split(",")]
        elif section == "[v4+ styles]" and key == "Style":
            fields = dict(zip(formats[section], (v.strip() for v in value.split(","))))
            styles[fields["Name"]] = (i, fields)
        elif section == "[events]" and key == "Dialogue":
            names = formats[section]
            event = dict(zip(names, value.split(",", len(names) - 1)))
            # Positioned or drawn lines are signs, not dialogue.
            if not re.search(r"\\(pos|move|p[1-9])", event["Text"]):
                usage[event["Style"].strip().lstrip("*")] += 1
    known = [name for name, _ in usage.most_common() if name in styles]
    if info_line is None or not known:
        raise ValueError("no ASS dialogue found (old .ssa files are not supported)")

    main = styles[known[0]][1]
    scale = height / 1080
    size = lambda value: f"{value * scale:.2f}".rstrip("0").rstrip(".")
    for i, fields in styles.values():
        # Same font and size as the main style: its italic, top... variants. The rest is signs.
        if (fields["Fontname"], fields["Fontsize"]) != (main["Fontname"], main["Fontsize"]):
            continue
        new = {
            **fields,
            "Fontname": style["font"], "Fontsize": size(style["size"]),
            "PrimaryColour": ass_color(style["color"]),
            "OutlineColour": ass_color(style["outline_color"]),
            "BackColour": ass_color(style["shadow_color"]),
            "Bold": "-1" if style["bold"] else "0",
            "ScaleX": "100", "ScaleY": "100", "Spacing": "0",
            "BorderStyle": "3" if style["box"] else "1",
            "Outline": size(style["outline"]), "Shadow": size(style["shadow"]),
            "MarginV": str(round(style["margin"] * scale)),
        }
        lines[i] = "Style: " + ",".join(new[name] for name in formats["[v4+ styles]"])
    # Without this, players draw outlines in screen pixels and ignore the scaling above.
    if scaled_line is None:
        lines.insert(info_line + 1, "ScaledBorderAndShadow: yes")
    else:
        lines[scaled_line] = "ScaledBorderAndShadow: yes"
    return "\n".join(lines)


def read_subtitles(path):
    data = path.read_bytes()
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        text = data.decode("utf-16")
    else:
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = data.decode("cp1252", errors="replace")
    text = text.replace("\r\n", "\n")
    return srt_to_ass(text) if path.suffix.lower() == ".srt" else text


def main():
    names = sorted(path.stem for path in STYLES_DIR.glob("*.json"))
    parser = argparse.ArgumentParser(description=__doc__, epilog="styles: " + ", ".join(names))
    parser.add_argument("style", choices=names, metavar="style")
    parser.add_argument("files", nargs="+", type=pathlib.Path, metavar="file")
    args = parser.parse_args()
    style = load_style(STYLES_DIR / f"{args.style}.json")
    failed = False
    for path in args.files:
        try:
            result = restyle(read_subtitles(path), style)
            output = path.with_name(f"{path.stem}.{args.style}.ass")
            output.write_text(result, encoding="utf-8-sig", newline="\n")
            print(output)
        except (OSError, ValueError, KeyError) as error:
            print(f"{path}: {error}", file=sys.stderr)
            failed = True
    print(f"Font: https://fonts.google.com/specimen/{style['font'].replace(' ', '+')}")
    return failed


if __name__ == "__main__":
    sys.exit(main())
