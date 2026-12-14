"""Build compact static geometric HeiTi CJK subset fonts from Noto Sans SC.

Instantiates Bold (wght=700) and Medium (wght=460) for Swiss International typography
and subsets strictly to characters referenced in scripts/generate.py.
"""
from __future__ import annotations

import re
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent
FONTS = ROOT / "fonts"
SRC = Path(r"C:\Windows\Fonts\NotoSansSC-VF.ttf")

TARGETS = [
    (700, FONTS / "CJKSansBold.ttf"),
    (460, FONTS / "CJKSansSub.ttf"),
]

EXTRA_CHARS = "本地优先关于我技术栈·—─，。：；！？「」『』（）《》【】、一二三四五六七八九十〇零"


def collect_chars() -> str:
    src = (ROOT / "generate.py").read_text(encoding="utf-8")
    chars = set(re.findall(r"[\u2e80-\u9fff\u3000-\u303f\uff00-\uffef·—─]", src))
    chars.update(EXTRA_CHARS)
    return "".join(sorted(chars))


def build_subset(wght: int, dst_font: Path, chars: str) -> None:
    tt = TTFont(SRC)
    static = instantiateVariableFont(tt, {"wght": wght}, inplace=False)
    opts = Options()
    opts.layout_features = ["kern", "liga", "calt"]
    opts.hinting = False
    opts.desubroutinize = True
    subsetter = Subsetter(options=opts)
    subsetter.populate(text=chars)
    subsetter.subset(static)
    static.save(dst_font)
    print(f"Wrote {dst_font.name}: {dst_font.stat().st_size:,} bytes ({len(chars)} chars)")


def main() -> None:
    chars = collect_chars()
    for wght, dst in TARGETS:
        build_subset(wght, dst, chars)


if __name__ == "__main__":
    main()
