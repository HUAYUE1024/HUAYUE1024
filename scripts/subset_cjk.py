"""Build compact static CJK subset fonts from Noto Serif SC & Noto Sans SC.

Scans scripts/generate.py for every CJK / fullwidth character so the repository
ships lightweight (~40-70 KB) fonts with zero missing glyphs in GitHub Actions.
"""
from __future__ import annotations

import re
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent
FONTS = ROOT / "fonts"

SOURCES = [
    (Path(r"C:\Windows\Fonts\NotoSerifSC-VF.ttf"), 460, FONTS / "CJKSerifSub.ttf"),
    (Path(r"C:\Windows\Fonts\NotoSansSC-VF.ttf"), 450, FONTS / "CJKSansSub.ttf"),
]

EXTRA_CHARS = "花月工坊本地优先止于至善·—─，。：；！？「」『』（）《》【】、一二三四五六七八九十〇零"


def collect_chars() -> str:
    src = (ROOT / "generate.py").read_text(encoding="utf-8")
    chars = set(re.findall(r"[\u2e80-\u9fff\u3000-\u303f\uff00-\uffef·—─]", src))
    chars.update(EXTRA_CHARS)
    return "".join(sorted(chars))


def build_subset(src_font: Path, wght: int, dst_font: Path, chars: str) -> None:
    tt = TTFont(src_font)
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
    for src, wght, dst in SOURCES:
        build_subset(src, wght, dst, chars)


if __name__ == "__main__":
    main()
