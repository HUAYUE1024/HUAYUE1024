"""HUAYUE1024 — Lunar Atelier (花月工坊) editorial design system & SVG generator.

    python scripts/generate.py static assets   # hero, plate headers, archive, toolkit, footer
    python scripts/generate.py live   dist     # live project cards + observatory stats

Every plate is rendered in two bespoke art-directed editions:
  - dark  ("Obsidian Nocturne · 墨夜鎏金")
  - light ("Washi Exhibition Paper · 宣纸金箔")

All Latin + CJK typography is shaped via HarfBuzz into pure SVG <path> outlines,
and every element is 100% visible at frame 0 (no lazy-load opacity:0 traps).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

from art import (
    corner_marks,
    craft_compass,
    dot_grid,
    lunar_astrolabe,
    lunar_phases_emblem,
    smooth_spline,
    specimen_codechat,
    specimen_codex_controller,
    specimen_dynamic_island,
    specimen_mi_fitness,
)
from typeset import font, mixed_text, text

LOGIN = os.environ.get("PROFILE_LOGIN", "HUAYUE1024")

# ───────────────────────────────────────────────────────────── typography
DISPLAY = font("Inter.ttf", wght=620, opsz=32)
MEDIUM = font("Inter.ttf", wght=520, opsz=18)
BODY = font("Inter.ttf", wght=420, opsz=18)
SERIF = font("InstrumentSerif-Regular.ttf")
SERIF_I = font("InstrumentSerif-Italic.ttf")
MONO = font("GeistMono.ttf", wght=500)
CJK_SERIF = font("CJKSerifSub.ttf")
CJK_SANS = font("CJKSansSub.ttf")

# ───────────────────────────────────────────────────────────── palettes
THEMES = {
    "dark": dict(
        is_dark=True,
        canvas="#0B0B0E",
        surface="#101014",
        inset="#09090C",
        ink="#F3EFE6",
        ink_soft="#CEC7B8",
        muted="#969084",
        faint="#69635B",
        gold="#DEC088",
        gold_bright="#F7E6C2",
        gold_deep="#A78042",
        jade="#5CC9B7",
        vermilion="#E25B45",
        line="#F3EFE6",
        line_op=0.095,
        border_op=0.145,
        rim_op=0.38,
        grid_op=0.075,
        heat=[
            ("#17171D", 1.0),
            ("#463822", 1.0),
            ("#7E6133", 1.0),
            ("#C79C53", 1.0),
            ("#F5E0B0", 1.0),
        ],
        heat_stroke="#F3EFE6",
        heat_stroke_op=0.05,
        accents={
            "mi-fitness-mcp-cn": "#E87A48",
            "windows-dynamic-island": "#A78BFA",
            "codex-controller": "#45CFA2",
            "codechat": "#6BA5F7",
        },
    ),
    "light": dict(
        is_dark=False,
        canvas="#F6F2E9",
        surface="#FCFBF7",
        inset="#F1ECE2",
        ink="#171512",
        ink_soft="#3E3A33",
        muted="#655E54",
        faint="#90897D",
        gold="#9C7029",
        gold_bright="#C79A4A",
        gold_deep="#6E4C14",
        jade="#1B7A6C",
        vermilion="#C53F2B",
        line="#171512",
        line_op=0.09,
        border_op=0.14,
        rim_op=0.34,
        grid_op=0.085,
        heat=[
            ("#EAE4D8", 1.0),
            ("#DECFA8", 1.0),
            ("#C49D5A", 1.0),
            ("#966B26", 1.0),
            ("#C53F2B", 1.0),
        ],
        heat_stroke="#171512",
        heat_stroke_op=0.055,
        accents={
            "mi-fitness-mcp-cn": "#C45222",
            "windows-dynamic-island": "#6D4AE0",
            "codex-controller": "#148763",
            "codechat": "#2763C9",
        },
    ),
}

# ───────────────────────────────────────────────────────────── editorial content
FEATURED = [
    (
        "mi-fitness-mcp-cn",
        "Your Mi Fitness data, as a local MCP server.",
        "小米运动健康 · 本地 MCP + REST API + Web 仪表盘",
        ["mcp", "health-data", "fastapi", "sqlite"],
    ),
    (
        "windows-dynamic-island",
        "The Dynamic Island, reimagined for Windows.",
        "真 · Liquid Glass 背景折射 · 九大原生模块",
        ["liquid-glass", "electron", "dotnet", "windows-11"],
    ),
    (
        "codex-controller",
        "Drive Codex with a gamepad and your voice.",
        "手柄操控 · 本地语音输入 · 空间化交互导航",
        ["codex", "gamepad", "voice-input", "local-ai"],
    ),
    (
        "codechat",
        "Chat with your codebase — fully local RAG.",
        "终端里直接对话你的代码 · 零云端依赖",
        ["rag", "cli", "local-first", "developer-tools"],
    ),
]

CATALOGUE = [
    (
        "05",
        "native-display-bridge",
        "RUST 2024",
        "Android tablet as native Win11 display",
        "安卓平板变身 Win11 原生低延迟扩展屏",
        "jade",
    ),
    (
        "06",
        "ta-voi-dynamic-planning",
        "RESEARCH · PY",
        "Transit-Aware Value of Information",
        "动态门控环境规划 · 学术仿真与验证",
        "gold",
    ),
    (
        "07",
        "huaycode",
        "PYTHON · VIZ",
        "Line-by-line execution & memory tracer",
        "逐行追踪 · 内存分析 · 算法可视化",
        "gold",
    ),
    (
        "08",
        "Snowcode",
        "PYTHON · AGENT",
        "Autonomous local coding agent",
        "更好的智能体 · 本地工具链协同",
        "jade",
    ),
    (
        "09",
        "MoCobe",
        "PYTHON · WEB",
        "Self-evolving multi-model agent platform",
        "多模型自进化智能体平台 · Web UI",
        "vermilion",
    ),
    (
        "10",
        "old-dream-box",
        "JAVA · FABRIC",
        "Nostalgic magical toy dimension mod",
        "旧梦匣 · 温暖而孤寂的魔法玩具维度",
        "gold",
    ),
]

INSTRUMENTS = [
    ("01", "LANGUAGES", "gold", ["Python", "Rust", "JavaScript", "C#", "Shell", "HTML · CSS"]),
    ("02", "SYSTEMS & UI", "jade", ["Electron", ".NET / Win32", "FastAPI", "Flask", "Node.js", "Liquid Glass"]),
    ("03", "AI ARCHITECTURE", "vermilion", ["MCP", "Local RAG", "AI Agents", "Voice HCI", "SQLite", "Local-First"]),
    ("04", "INFRASTRUCTURE", "gold", ["Git", "Docker", "GitHub Actions", "Linux", "REST APIs"]),
]

# ───────────────────────────────────────────────────────────── primitives
BASE_CSS = """
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def svg(w: int, h: int, body: list[str], css: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">\n'
        f"<style>{BASE_CSS}{css}</style>\n"
        + "\n".join(body)
        + "\n</svg>\n"
    )


def base_defs(t: dict, extra: str = "") -> str:
    return f"""<defs>
<linearGradient id="gold-grad" x1="0" y1="0" x2="1" y2="0.3">
  <stop offset="0%" stop-color="{t['gold_bright']}"/>
  <stop offset="52%" stop-color="{t['gold']}"/>
  <stop offset="100%" stop-color="{t['gold_deep']}"/>
</linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0%" stop-color="{t['gold']}" stop-opacity="0"/>
  <stop offset="28%" stop-color="{t['gold']}" stop-opacity="{t['rim_op']}"/>
  <stop offset="50%" stop-color="{t['gold_bright']}" stop-opacity="{min(1.0, t['rim_op'] * 1.35):.2f}"/>
  <stop offset="72%" stop-color="{t['gold']}" stop-opacity="{t['rim_op']}"/>
  <stop offset="100%" stop-color="{t['gold']}" stop-opacity="0"/>
</linearGradient>
{extra}</defs>"""


def hline(t: dict, x1: float, x2: float, y: float, op_mul: float = 1.0) -> str:
    return f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{t["line"]}" stroke-opacity="{t["line_op"] * op_mul:.3f}"/>'


def double_rule(t: dict, x1: float, x2: float, y: float) -> str:
    return hline(t, x1, x2, y, 1.35) + hline(t, x1, x2, y + 3.5, 0.55)


def vline(t: dict, x: float, y1: float, y2: float, op_mul: float = 1.0) -> str:
    return f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="{t["line"]}" stroke-opacity="{t["line_op"] * op_mul:.3f}"/>'


def label(s: str, x: float, y: float, t: dict, anchor: str = "start", size: float = 11.5, fill: str | None = None, tracking: float = 0.14):
    return text(MONO, s.upper(), size, x, y, anchor=anchor, tracking=tracking, fill=fill or t["faint"])


def frame_card(t: dict, w: int, h: int, rx: int = 20, fill_key: str = "surface") -> tuple[str, str]:
    bg = f'<rect width="{w}" height="{h}" rx="{rx}" fill="{t[fill_key]}"/>'
    border = (
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx - .5}" '
        f'stroke="{t["line"]}" stroke-opacity="{t["border_op"]:.3f}"/>'
        f'<line x1="{rx + 8}" y1=".75" x2="{w - rx - 8}" y2=".75" stroke="url(#rim)" stroke-width="1.2"/>'
    )
    return bg, border


def seal_stamp(t: dict, x: float, y: float, w: float = 42, h: float = 22) -> str:
    """Modernist cinnabar artist chop ('花月') framed in engraved vermilion."""
    ink = "#FAF6EE"
    txt, _ = text(CJK_SERIF, "花月", 12.2, x + w / 2, y + h * 0.74, anchor="middle", tracking=0.08, fill=ink)
    return (
        f'<g>'
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" fill="{t["vermilion"]}"/>'
        f'<rect x="{x + 2:.1f}" y="{y + 2:.1f}" width="{w - 4:.1f}" height="{h - 4:.1f}" rx="2.5" '
        f'stroke="{ink}" stroke-opacity=".52" stroke-width="0.75"/>'
        f'{txt}</g>'
    )


def diamond(x: float, y: float, r: float, fill: str, op: float = 0.8) -> str:
    return f'<polygon points="{x:.1f},{y - r:.1f} {x + r:.1f},{y:.1f} {x:.1f},{y + r:.1f} {x - r:.1f},{y:.1f}" fill="{fill}" opacity="{op:.2f}"/>'


# ───────────────────────────────────────────────────────────── HERO MONOLITH
def hero(t: dict) -> str:
    W, H = 1200, 626
    astro_defs, astro_svg = lunar_astrolabe(t, cx=958, cy=282)
    grid_def, grid_rect = dot_grid(0, 0, W, H, 28, t["line"], t["grid_op"] * 0.75, "hero-grid")
    bg, border = frame_card(t, W, H, rx=22, fill_key="canvas")

    b = [
        base_defs(t, astro_defs + grid_def),
        f'<clipPath id="hero-clip"><rect width="{W}" height="{H}" rx="22"/></clipPath>',
        bg,
        '<g clip-path="url(#hero-clip)">',
        grid_rect,
        astro_svg,
        "</g>",
        corner_marks(26, 26, W - 52, H - 52, t["line"], t["line_op"] * 1.9, size=9),
        border,
    ]

    # Top Editorial Masthead (y=46..84)
    seal = seal_stamp(t, 64, 41, w=40, h=22)
    brand, bw = text(MONO, "HUAYUE1024", 13.5, 118, 56.5, tracking=0.16, fill=t["ink"])
    slash = vline(t, 118 + bw + 14, 45, 59, 1.8)
    studio_zh, _ = text(CJK_SERIF, "花月工坊", 14, 118 + bw + 28, 57, tracking=0.14, fill=t["gold"])
    edition, _ = label("EDITION MMXXVI  ·  LOCAL-FIRST ATELIER", W - 64, 56.5, t, anchor="end", size=11.5, fill=t["muted"])
    b += [seal, brand, slash, studio_zh, edition, hline(t, 64, W - 64, 82, 1.2)]

    # Left-Hand Monumental Typography (x=64..736 — generous 50px negative space before astrolabe at x=786!)
    eyebrow_dot = diamond(70, 141, 3.4, t["vermilion"], 0.92)
    eyebrow, _ = label("FOLIO NO. 1024  —  AI · SYSTEMS · CRAFT", 84, 145, t, size=11.5, fill=t["gold"])
    b += [eyebrow_dot, eyebrow]

    # Monumental Instrument Serif headline (tuned for effortless sculptural breathing room)
    l1, _ = text(SERIF, "I build AI that", 89, 62, 248, tracking=-0.02, fill=t["ink"])
    w_runs_p, w_runs = text(SERIF, "runs on ", 89, 62, 333, tracking=-0.02, fill=t["ink"])
    w_your_p, w_your = text(SERIF_I, "your", 97, 62 + w_runs + 2, 333, tracking=-0.005, fill="url(#gold-grad)")
    w_mach_p, _ = text(SERIF, " machine.", 89, 62 + w_runs + w_your + 6, 333, tracking=-0.02, fill=t["ink"])
    b += [l1, w_runs_p, w_your_p, w_mach_p]

    # Poetic bilingual subtitle
    sub_en, _ = text(
        BODY,
        "Student developer crafting local MCP servers, native systems & tactile desktop UX.",
        17.5,
        66,
        396,
        max_w=646,
        fill=t["ink_soft"],
    )
    sub_zh, _ = mixed_text(
        BODY,
        CJK_SERIF,
        "学生开发者 · 造物于本地 — 你的数据，你的机器，你的模型。",
        16.5,
        66,
        434,
        tracking=0.04,
        fill=t["muted"],
    )
    b += [sub_en, sub_zh]

    # Subtle astronomical coordinate caption cleanly spaced beneath astrolabe (r_out=172 -> bottom diamond at y=461)
    astro_cap, _ = label("2¹⁰ = 1024  ·  LOCAL ORBIT", 958, 488, t, anchor="middle", size=10.5, fill=t["faint"], tracking=0.16)
    b.append(astro_cap)

    # Bottom 4-Column Architectural Colophon (double bookbinding rule)
    b.append(double_rule(t, 64, W - 64, 510))
    specs = [
        ("I / FOCUS", "MCP · RAG · Agents", False),
        ("II / CRAFT", "Native · Liquid Glass", False),
        ("III / STACK", "Python · Rust · JS · C#", False),
        ("IV / STATUS", "Open to collabs", True),
    ]
    col_w = (W - 128) / 4
    for i, (k, v, is_live) in enumerate(specs):
        x = 64 + i * col_w
        if i:
            b.append(vline(t, x - 18, 530, 594, 1.1))
        kl, _ = label(k, x, 548, t, size=11, fill=t["faint"])
        vx = x + (16 if is_live else 0)
        vl, _ = text(MEDIUM, v, 17, vx, 581, fill=t["ink"])
        dot = ""
        if is_live:
            dot = (
                f'<circle cx="{x + 5:.1f}" cy="575" r="7" fill="{t["jade"]}" opacity=".20">'
                f'<animate attributeName="r" values="5.5;8.5;5.5" dur="2.6s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0.28;0.08;0.28" dur="2.6s" repeatCount="indefinite"/></circle>'
                f'<circle cx="{x + 5:.1f}" cy="575" r="3.6" fill="{t["jade"]}"/>'
            )
        b.append(kl + dot + vl)

    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── PLATE HEADERS
def plate_header(t: dict, roman: str, a: str, em: str, zh_tag: str, right: str) -> str:
    W, H = 1200, 92
    # Framed editorial plate badge ("PLATE I")
    badge_txt, bw = text(MONO, f"PLATE {roman}", 11, 14, 54.5, tracking=0.14, fill=t["gold"])
    badge_w = bw + 28
    badge = (
        f'<rect x="0.5" y="38.5" width="{badge_w:.1f}" height="24" rx="4" '
        f'stroke="{t["gold"]}" stroke-opacity="{".48" if t["is_dark"] else ".55"}" stroke-width="1"/>'
        f'{badge_txt}'
    )

    tx = badge_w + 20
    ta, wa = text(SERIF, a, 48, tx, 64, tracking=-0.015, fill=t["ink"])
    tb, wb = text(SERIF_I, em, 52, tx + wa + 9, 64, fill="url(#gold-grad)")
    zx = tx + wa + 9 + wb + 18
    pip = diamond(zx, 53, 3.2, t["vermilion"], 0.85)
    zt, zw = text(CJK_SERIF, zh_tag, 15.5, zx + 13, 58, tracking=0.10, fill=t["muted"])

    rt, rw = label(right, W, 56, t, anchor="end", size=11.5, fill=t["faint"])
    rx1 = zx + 13 + zw + 22
    rx2 = W - rw - 22
    rule = ""
    if rx2 > rx1 + 30:
        rule = double_rule(t, rx1, rx2, 51) + diamond(rx2 + 2, 51, 2.5, t["gold"], 0.65)

    return svg(W, H, [base_defs(t), badge, ta, tb, pip, zt, rule, rt])


# ───────────────────────────────────────────────────────────── EXTENDED CATALOGUE (ARCHIVE)
def archive(t: dict) -> str:
    """2x3 architectural monograph ledger showcasing extended engineering & research works."""
    W, H = 1200, 356
    bg, border = frame_card(t, W, H, rx=20)
    b = [base_defs(t), bg, border, corner_marks(20, 20, W - 40, H - 40, t["line"], t["line_op"] * 1.4, size=7)]

    # Header band
    hdr_l, hw = label("EXTENDED CATALOGUE", 44, 48, t, size=11.5, fill=t["gold"])
    hdr_pip = diamond(44 + hw + 14, 44, 2.8, t["vermilion"], 0.85)
    hdr_zh, _ = text(CJK_SERIF, "更多造物与研究", 14, 44 + hw + 28, 49, tracking=0.08, fill=t["muted"])
    hdr_r, _ = label("EXPLORE ALL REPOSITORIES  ↗", W - 44, 48, t, anchor="end", size=11.5, fill=t["ink_soft"])
    b += [hdr_l, hdr_pip, hdr_zh, hdr_r, double_rule(t, 44, W - 44, 68)]

    # 2 columns x 3 rows grid
    top_y = 72
    row_h = 92
    mid_x = W // 2
    b.append(vline(t, mid_x, top_y + 14, H - 22, 1.15))
    for r in (1, 2):
        ry = top_y + r * row_h
        b.append(hline(t, 44, W - 44, ry, 0.9))
        # Subtle '+' crosshair at center intersection
        b.append(
            f'<path d="M{mid_x - 4} {ry}H{mid_x + 4}M{mid_x} {ry - 4}V{ry + 4}" '
            f'stroke="{t["gold"]}" stroke-opacity=".45" stroke-width="1"/>'
        )

    for i, (num, name, tag, en, zh, col_key) in enumerate(CATALOGUE):
        col = i % 2
        row = i // 2
        x0 = 44 if col == 0 else mid_x + 38
        x_end = mid_x - 36 if col == 0 else W - 44
        y0 = top_y + row * row_h

        accent = t[col_key]
        idx_t, _ = text(MONO, num, 11.5, x0, y0 + 38, tracking=0.06, fill=t["faint"])
        pip = f'<circle cx="{x0 + 28:.1f}" cy="{y0 + 33.5:.1f}" r="3.2" fill="{accent}"/>'
        nm, _ = text(DISPLAY, name, 20.5, x0 + 42, y0 + 40, tracking=-0.02, fill=t["ink"])
        tg, tw = text(MONO, tag, 10.5, x_end - 8, y0 + 38, anchor="end", tracking=0.1, fill=t["muted"])
        tag_box = (
            f'<rect x="{x_end - tw - 16:.1f}" y="{y0 + 24:.1f}" width="{tw + 16:.1f}" height="20" rx="4" '
            f'fill="{t["line"]}" fill-opacity="{t["line_op"] * 0.45:.3f}" '
            f'stroke="{t["line"]}" stroke-opacity="{t["line_op"] * 1.4:.3f}"/>'
        )

        # Second line: English + CJK summary
        desc_w = x_end - (x0 + 42)
        desc, _ = mixed_text(
            BODY,
            CJK_SANS,
            f"{en}  ·  {zh}",
            13.8,
            x0 + 42,
            y0 + 69,
            max_w=desc_w,
            tracking=0.015,
            fill=t["muted"],
        )
        b.append(idx_t + pip + nm + tag_box + tg + desc)

    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── INSTRUMENTS (TOOLKIT)
def toolkit(t: dict) -> str:
    """Architectural Instrument Blueprint: Left 4-axis Craft Compass + Right 2x2 Keycap Matrix."""
    W, H = 1200, 398
    bg, border = frame_card(t, W, H, rx=20)
    grid_def, grid_rect = dot_grid(0, 0, 412, H, 22, t["line"], t["grid_op"] * 0.85, "tk-grid")

    b = [
        base_defs(t, grid_def),
        f'<clipPath id="tk-clip"><rect width="{W}" height="{H}" rx="20"/></clipPath>',
        bg,
        f'<g clip-path="url(#tk-clip)">{grid_rect}</g>',
        border,
        corner_marks(20, 20, W - 40, H - 40, t["line"], t["line_op"] * 1.4, size=7),
        vline(t, 412, 24, H - 24, 1.3),
    ]

    # Left Pillar: Craft Compass + Manifesto
    c_lbl_en, cw = label("CRAFT GEOMETRY", 40, 46, t, size=11, fill=t["gold"])
    c_lbl_zh, _ = text(CJK_SERIF, "四象志", 12.5, 40 + cw + 26, 46.5, tracking=0.1, fill=t["muted"])
    b += [c_lbl_en, diamond(40 + cw + 14, 42.5, 2.3, t["vermilion"], 0.85), c_lbl_zh]

    cx, cy = 206, 186
    b.append(craft_compass(t, cx, cy))
    # 4 cardinal craft labels cleanly outside compass r=96
    ax_n, _ = label("LOCAL AI", cx, cy - 107, t, anchor="middle", size=10, fill=t["ink_soft"])
    ax_s, _ = label("RESEARCH", cx, cy + 116, t, anchor="middle", size=10, fill=t["ink_soft"])
    ax_w, _ = label("DESKTOP", cx - 108, cy + 3.5, t, anchor="end", size=10, fill=t["ink_soft"])
    ax_e, _ = label("SYSTEMS", cx + 108, cy + 3.5, t, anchor="start", size=10, fill=t["ink_soft"])
    b += [ax_n, ax_s, ax_w, ax_e]

    # Poetic manifesto at bottom of left pillar
    b.append(hline(t, 44, 368, 320, 0.9))
    q_en, _ = text(SERIF_I, "Fast, quiet, and wholly yours.", 23, cx, 351, anchor="middle", fill=t["ink"])
    q_zh, _ = text(CJK_SERIF, "好软件应如精工器物：轻快、克制、归属于你。", 12.5, cx, 376, anchor="middle", tracking=0.05, fill=t["muted"])
    b += [q_en, q_zh]

    # Right 2x2 Architectural Grid (x=412..1200, y=0..398)
    gx, gy = 806, 199
    b += [
        hline(t, 436, W - 36, gy, 1.0),
        vline(t, gx, 30, H - 30, 1.0),
        f'<path d="M{gx - 5} {gy}H{gx + 5}M{gx} {gy - 5}V{gy + 5}" stroke="{t["gold"]}" stroke-opacity=".55" stroke-width="1.1"/>',
    ]

    quad_tags = ["CORE", "RUNTIME", "LOCAL", "OPS"]
    for i, (num, cat, col_key, items) in enumerate(INSTRUMENTS):
        col = i % 2
        row = i // 2
        x0 = 446 if col == 0 else gx + 34
        max_x = (gx - 28) if col == 0 else (W - 38)
        y0 = 48 if row == 0 else gy + 42
        accent = t[col_key]

        dot = f'<circle cx="{x0 + 4:.1f}" cy="{y0 - 3.5:.1f}" r="3.5" fill="{accent}"/>'
        hdr, _ = label(f"{num}  /  {cat}", x0 + 16, y0, t, size=11.5, fill=t["ink_soft"])
        qtag, _ = label(quad_tags[i], max_x, y0, t, anchor="end", size=10, fill=t["faint"])
        b.append(dot + hdr + qtag)

        # Auto-wrapping precision keycap pills
        px, py = x0, y0 + 28
        pill_h = 34
        for item in items:
            _, tw = text(MEDIUM, item, 14.5, 0, 0)
            pw = tw + 28
            if px + pw > max_x:
                px = x0
                py += pill_h + 11
            pill_bg = (
                f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{pill_h}" rx="7" '
                f'fill="{t["inset"]}" stroke="{t["line"]}" stroke-opacity="{t["border_op"] * 1.05:.3f}"/>'
                f'<rect x="{px + 1:.1f}" y="{py + 1:.1f}" width="{pw - 2:.1f}" height="1" rx="0.5" '
                f'fill="{t["line"]}" fill-opacity="{t["line_op"] * 0.8:.3f}"/>'
            )
            pt, _ = text(MEDIUM, item, 14.5, px + 14, py + 22, fill=t["ink"])
            b.append(pill_bg + pt)
            px += pw + 9

    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── COLOPHON FOOTER
def footer(t: dict) -> str:
    W, H = 1200, 260
    b = [base_defs(t)]

    # 5-phase lunar cycle emblem across top
    b.append(lunar_phases_emblem(t, W / 2, 40))

    # Monumental poetic sign-off
    a_tmp, wa = text(SERIF, "Built with patience, ", 62, 0, 0)
    c_tmp, wc = text(SERIF_I, "local-first.", 62, 0, 0)
    x0 = (W - wa - wc) / 2
    a_svg, _ = text(SERIF, "Built with patience, ", 62, x0, 128, fill=t["ink"])
    c_svg, _ = text(SERIF_I, "local-first.", 62, x0 + wa, 128, fill="url(#gold-grad)")

    # Use mixed_text so the middle dot renders crisply at halfwidth instead of wide fullwidth
    zh_line, _ = mixed_text(
        BODY,
        CJK_SERIF,
        "花月工坊 · 造物于本地，行止皆自在",
        15.5,
        W / 2,
        170,
        anchor="middle",
        tracking=0.12,
        fill=t["muted"],
    )

    # Bottom colophon bar with centered vermilion seal
    seal = seal_stamp(t, W / 2 - 21, 202, w=42, h=22)
    left_meta, _ = label("GITHUB.COM/HUAYUE1024", W / 2 - 38, 217, t, anchor="end", size=11, fill=t["faint"])
    right_meta, _ = label("EDITION MMXXVI · 2¹⁰", W / 2 + 38, 217, t, anchor="start", size=11, fill=t["faint"])

    b += [a_svg, c_svg, zh_line, left_meta, seal, right_meta]
    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── LIVE GITHUB DATA
QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name stargazerCount forkCount pushedAt
        primaryLanguage { name color }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
        repositoryTopics(first: 6) { nodes { topic { name } } }
      }
    }
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
  }
}
"""


def fetch() -> dict:
    tok = os.environ.get("GITHUB_TOKEN") or subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {tok}", "User-Agent": LOGIN},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


def fmt(n: int) -> str:
    return f"{n / 1000:.1f}k" if n >= 1000 else str(n)


def ago(iso: str) -> str:
    d = (datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    return "today" if d < 1 else f"{d}d ago" if d < 30 else f"{d // 30}mo ago" if d < 365 else f"{d // 365}y ago"


STAR = "M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.75.75 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"
FORK = "M5 5.372v.878c0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75v-.878a2.25 2.25 0 1 1 1.5 0v.878a2.25 2.25 0 0 1-2.25 2.25h-1.5v2.128a2.251 2.251 0 1 1-1.5 0V8.5h-1.5A2.25 2.25 0 0 1 3.5 6.25v-.878a2.25 2.25 0 1 1 1.5 0ZM5 3.25a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Zm6.75.75a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Zm-3 8.75a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Z"


# ───────────────────────────────────────────────────────────── LIVE PROJECT CARD
def card(t: dict, idx: int, repo: dict, en: str, zh: str, fallback: list[str]) -> str:
    W, H = 600, 396
    name = repo["name"]
    accent = t["accents"].get(name, t["gold"])
    sx, sy, sw, sh = 18, 18, W - 36, 138

    grid_def, grid_rect = dot_grid(sx, sy, sw, sh, 18, t["line"], t["grid_op"] * 1.1, f"cg-{idx}")
    spec_glow = (
        f'<radialGradient id="sg-{idx}" cx="50%" cy="50%" r="58%">'
        f'<stop offset="0%" stop-color="{accent}" stop-opacity="{".16" if t["is_dark"] else ".12"}"/>'
        f'<stop offset="100%" stop-color="{accent}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<clipPath id="sc-{idx}"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="12"/></clipPath>'
    )

    bg, border = frame_card(t, W, H, rx=20)
    b = [base_defs(t, grid_def + spec_glow), bg, border]

    # Top recessed Specimen Blueprint Window
    specimen_fn = {
        "mi-fitness-mcp-cn": specimen_mi_fitness,
        "windows-dynamic-island": specimen_dynamic_island,
        "codex-controller": specimen_codex_controller,
        "codechat": specimen_codechat,
    }.get(name, specimen_codechat)

    fig_lbl, _ = label(f"FIG. 0{idx}", sx + 14, sy + 22, t, size=10.5, fill=t["faint"])
    arrow_btn = (
        f'<circle cx="{sx + sw - 22}" cy="{sy + 22}" r="14" fill="{t["surface"]}" '
        f'stroke="{t["line"]}" stroke-opacity="{t["border_op"] * 1.15:.2f}"/>'
        f'<path d="M{sx + sw - 26} {sy + 26}L{sx + sw - 18} {sy + 18}M{sx + sw - 24} {sy + 18}h6v6" '
        f'stroke="{t["ink"]}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    b += [
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="12" fill="{t["inset"]}"/>',
        f'<g clip-path="url(#sc-{idx})">',
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#sg-{idx})"/>',
        grid_rect,
        specimen_fn(t, accent, sx, sy, sw, sh),
        "</g>",
        corner_marks(sx + 10, sy + 10, sw - 20, sh - 20, t["line"], t["line_op"] * 1.5, size=6),
        f'<rect x="{sx + .5}" y="{sy + .5}" width="{sw - 1}" height="{sh - 1}" rx="11.5" '
        f'stroke="{t["line"]}" stroke-opacity="{t["line_op"] * 1.35:.3f}"/>',
        fig_lbl,
        arrow_btn,
    ]

    # Editorial Spec Body
    accent_bar = f'<rect x="34" y="182" width="18" height="2.5" rx="1.25" fill="{accent}"/>'
    title, _ = text(DISPLAY, name, 32, 34, 218, tracking=-0.03, max_w=W - 68, fill=t["ink"])
    sub_en, _ = text(BODY, en, 16.5, 34, 249, max_w=W - 68, fill=t["ink_soft"])
    sub_zh, _ = mixed_text(BODY, CJK_SERIF, zh, 14.5, 34, 277, max_w=W - 68, tracking=0.03, fill=t["muted"])
    b += [accent_bar, title, sub_en, sub_zh]

    # Curated minimal topic tags
    raw_topics = [x["topic"]["name"] for x in repo["repositoryTopics"]["nodes"]] or fallback
    topics = raw_topics[:5]
    chips, x = [], 34.0
    for tp in topics:
        _, tw = text(MONO, tp, 11.5, 0, 0, tracking=0.04)
        cw = tw + 20
        if x + cw > W - 34:
            break
        p, _ = text(MONO, tp, 11.5, x + 10, 315.5, tracking=0.04, fill=t["muted"])
        chips.append(
            f'<rect x="{x:.1f}" y="298" width="{cw:.1f}" height="25" rx="5" '
            f'fill="{t["inset"]}" stroke="{t["line"]}" stroke-opacity="{t["line_op"] * 1.45:.3f}"/>{p}'
        )
        x += cw + 7
    b.append("".join(chips))

    # Live Telemetry Footer
    b.append(hline(t, 34, W - 34, 342, 1.0))
    lang = repo.get("primaryLanguage") or {"name": "—", "color": t["faint"]}
    ln, lw = text(MEDIUM, lang["name"], 14, 50, 372, fill=t["ink"])
    sx_i = 50 + lw + 26
    st, sw_t = text(MEDIUM, fmt(repo["stargazerCount"]), 14, sx_i + 20, 372, fill=t["ink"])
    fx_i = sx_i + 20 + sw_t + 22
    fk, _ = text(MEDIUM, fmt(repo["forkCount"]), 14, fx_i + 20, 372, fill=t["ink"])
    up, _ = text(MONO, f"UPDATED {ago(repo['pushedAt']).upper()}", 11, W - 34, 371, anchor="end", tracking=0.08, fill=t["faint"])
    b.append(
        f'<circle cx="39" cy="367" r="4.5" fill="{lang["color"]}"/>{ln}'
        f'<path d="{STAR}" fill="{t["gold"]}" transform="translate({sx_i:.1f} 359) scale(0.92)"/>{st}'
        f'<path d="{FORK}" fill="{t["muted"]}" transform="translate({fx_i:.1f} 359) scale(0.92)"/>{fk}{up}'
    )

    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── LIVE OBSERVATORY STATS
def streaks(days: list[dict]) -> tuple[int, int]:
    counts = [d["contributionCount"] for d in days if date.fromisoformat(d["date"]) <= date.today()]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    tail = counts[:-1] if counts and counts[-1] == 0 else counts
    cur = 0
    for c in reversed(tail):
        if not c:
            break
        cur += 1
    return cur, longest


def stats(t: dict, u: dict) -> str:
    """Observatory Telemetry Plate: Monumental Serif Figures + Gold-Leaf 53w Matrix + Smooth Bezier Cadence."""
    W, H = 1200, 678
    repos = u["repositories"]["nodes"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-53:]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    cur, longest = streaks(days)

    extra_defs = f"""
<linearGradient id="spark-fill" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0%" stop-color="{t['gold']}" stop-opacity="{'.34' if t['is_dark'] else '.28'}"/>
  <stop offset="100%" stop-color="{t['gold']}" stop-opacity="0"/>
</linearGradient>
"""
    bg, border = frame_card(t, W, H, rx=20)
    b = [
        base_defs(t, extra_defs),
        bg,
        border,
        corner_marks(20, 20, W - 40, H - 40, t["line"], t["line_op"] * 1.4, size=7),
    ]

    # Row 1: Monumental Instrument Serif Metrics (y=0..186)
    nums = [
        ("I / STARS EARNED", sum(r["stargazerCount"] for r in repos), t["gold"]),
        ("II / FORKS", sum(r["forkCount"] for r in repos), t["jade"]),
        ("III / CONTRIBUTIONS", cal["totalContributions"], t["ink"]),
        ("IV / PUBLIC REPOS", u["repositories"]["totalCount"], t["ink"]),
    ]
    col_w = (W - 96) / 4
    for i, (k, v, num_col) in enumerate(nums):
        x = 48 + i * col_w
        if i:
            b.append(vline(t, x - 24, 44, 158, 1.15))
        lab, _ = label(k, x, 64, t, size=11, fill=t["faint"])
        val_fill = "url(#gold-grad)" if i == 0 else num_col
        n, _ = text(SERIF, fmt(v), 78, x - 2, 144, tracking=-0.02, fill=val_fill)
        b.append(lab + n)

    b.append(double_rule(t, 48, W - 48, 182))

    # Row 2: 53-Week Gold-Leaf Inlay Contribution Matrix (y=186..452)
    m_lbl, _ = label("CONTRIBUTION MATRIX  ·  53 WEEKS", 48, 222, t, size=11.5, fill=t["ink_soft"])
    nz = sorted(d["contributionCount"] for w in weeks for d in w["contributionDays"] if d["contributionCount"])
    q = [nz[int(len(nz) * p)] for p in (0.25, 0.5, 0.75)] if nz else [1, 2, 3]
    levels = t["heat"]

    # Calibrated legend ("QUIET [][][][][] PEAK")
    leg = []
    q_lbl, _ = label("QUIET", W - 196, 222, t, anchor="end", size=10.5, fill=t["faint"])
    p_lbl, _ = label("PEAK", W - 48, 222, t, anchor="end", size=10.5, fill=t["gold"])
    leg += [q_lbl, p_lbl]
    for li, (col, op) in enumerate(levels):
        lx = W - 184 + li * 17
        leg.append(
            f'<rect x="{lx}" y="211" width="12" height="12" rx="3" fill="{col}" fill-opacity="{op:.2f}" '
            f'stroke="{t["heat_stroke"]}" stroke-opacity="{t["heat_stroke_op"]}"/>'
        )
    b.append(m_lbl + "".join(leg))

    # Weekday left margin markers + 53-week grid
    mat_x0 = 76.0
    mat_w = (W - 48) - mat_x0
    pitch = mat_w / 53.0
    cell = 15.2
    top_y = 266.0

    for wd_idx, wd_ch in [(1, "M"), (3, "W"), (5, "F")]:
        wy = top_y + wd_idx * pitch + 11.5
        wt, _ = text(MONO, wd_ch, 10, 48, wy, fill=t["faint"])
        b.append(wt)

    cells, months, last_m = [], [], -9
    for wi, w in enumerate(weeks):
        x = mat_x0 + wi * pitch
        first = date.fromisoformat(w["contributionDays"][0]["date"])
        if first.day <= 7 and wi - last_m >= 3:
            m, _ = text(MONO, first.strftime("%b").upper(), 10.5, x, top_y - 12, tracking=0.08, fill=t["faint"])
            months.append(m)
            last_m = wi
        for d in w["contributionDays"]:
            c = d["contributionCount"]
            lv = 0 if not c else 1 + sum(c > v for v in q)
            col, op = levels[lv]
            wd = date.fromisoformat(d["date"]).weekday()
            y = top_y + ((wd + 1) % 7) * pitch
            if lv == 4:
                # Subtle golden shimmer on peak cells — always visible (>=0.82)
                cells.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="3.5" fill="{col}">'
                    f'<animate attributeName="opacity" values="1;0.78;1" dur="{3.2 + (wi % 5) * 0.4:.1f}s" repeatCount="indefinite"/></rect>'
                )
            else:
                cells.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="3.5" fill="{col}" '
                    f'fill-opacity="{op:.2f}" stroke="{t["heat_stroke"]}" stroke-opacity="{t["heat_stroke_op"]}"/>'
                )

    div_y = top_y + 7 * pitch + 24
    b += ["".join(months), "".join(cells), hline(t, 48, W - 48, div_y, 1.15), vline(t, 646, div_y + 22, H - 30, 1.15)]

    # Row 3 Left: Precision Language Spectrum (x=48..612)
    langs: dict[str, list] = {}
    for r in repos:
        if r["name"] == LOGIN:
            continue
        for e in r["languages"]["edges"]:
            langs.setdefault(e["node"]["name"], [0, e["node"]["color"] or t["faint"]])[0] += e["size"]
    total = sum(v[0] for v in langs.values()) or 1
    top_l = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]

    y0 = div_y + 42
    l_hdr, _ = label("LANGUAGE SPECTRUM", 48, y0, t, size=11.5, fill=t["ink_soft"])
    l_sub, _ = label(f"TOP {len(top_l)} BY VOLUME", 612, y0, t, anchor="end", size=10.5, fill=t["faint"])
    b += [l_hdr, l_sub]

    # Segmented inlaid spectrum bar with 2.5px crisp gaps
    bw = 564.0
    gap = 2.5
    bar_y = y0 + 18
    bar = [f'<clipPath id="lb"><rect x="48" y="{bar_y:.1f}" width="{bw:.1f}" height="10" rx="5"/></clipPath><g clip-path="url(#lb)">']
    bar.append(f'<rect x="48" y="{bar_y:.1f}" width="{bw:.1f}" height="10" fill="{t["inset"]}"/>')
    usable = bw - gap * max(len(top_l) - 1, 0)
    acc = 0.0
    for idx_l, (name, (sz, col)) in enumerate(top_l):
        seg = max(3.0, usable * sz / total)
        bar.append(f'<rect x="{48 + acc:.1f}" y="{bar_y:.1f}" width="{seg:.1f}" height="10" fill="{col}"/>')
        acc += seg + gap
    bar.append("</g>")
    b.append("".join(bar))

    # Clean 2-column x 3-row Swiss tabular legend with subtle dotted leaders (ZERO overflow!)
    for idx_l, (name, (sz, col)) in enumerate(top_l):
        lc = idx_l % 2
        lr = idx_l // 2
        lx0 = 48.0 if lc == 0 else 342.0
        lx1 = 316.0 if lc == 0 else 612.0
        ly = bar_y + 38 + lr * 30
        nm, nw = text(MEDIUM, name, 14, lx0 + 14, ly, fill=t["ink"])
        pct_str = f"{100 * sz / total:.1f}%"
        pc, pw = text(MONO, pct_str, 12.5, lx1, ly, anchor="end", fill=t["muted"])
        lead_x1 = lx0 + 14 + nw + 8
        lead_x2 = lx1 - pw - 8
        leader = ""
        if lead_x2 > lead_x1 + 10:
            leader = (
                f'<line x1="{lead_x1:.1f}" y1="{ly - 4:.1f}" x2="{lead_x2:.1f}" y2="{ly - 4:.1f}" '
                f'stroke="{t["line"]}" stroke-opacity="{t["line_op"] * 1.4:.3f}" stroke-dasharray="1.5 4"/>'
            )
        b.append(f'<circle cx="{lx0 + 4:.1f}" cy="{ly - 4.5:.1f}" r="3.8" fill="{col}"/>{nm}{leader}{pc}')

    # Row 3 Right: 26-Week Smooth Cubic Bezier Activity Cadence (x=682..1152)
    weekly = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks[-26:]]
    mx = max(weekly) or 1
    peak_i = max(range(len(weekly)), key=lambda idx: weekly[idx])
    sx0, sx1 = 682.0, W - 48.0
    sy_base, sh = y0 + 104.0, 68.0
    step = (sx1 - sx0) / max(len(weekly) - 1, 1)
    pts = [(sx0 + i * step, sy_base - sh * (c / mx)) for i, c in enumerate(weekly)]

    spline_d = smooth_spline(pts, sy_base)
    area_d = f"{spline_d} L{sx1:.1f},{sy_base:.1f} L{sx0:.1f},{sy_base:.1f} Z"
    pk_x, pk_y = pts[peak_i]
    end_x, end_y = pts[-1]

    sp_hdr, _ = label("ACTIVITY CADENCE  ·  26 WEEKS", sx0, y0, t, size=11.5, fill=t["ink_soft"])
    sp_pk, _ = label(f"PEAK {max(weekly)}/WK", sx1, y0, t, anchor="end", size=10.5, fill=t["gold"])

    # Calibration hairlines + baseline week ticks + smooth spline + peak marker + live pulse node
    tick_segs = "".join(
        f"M{sx0 + i * step:.1f} {sy_base:.1f}V{sy_base + 4:.1f}"
        for i in range(0, len(weekly), 5)
    )
    guides = (
        hline(t, sx0, sx1, sy_base, 1.0)
        + f'<path d="{tick_segs}" stroke="{t["line"]}" stroke-opacity="{t["line_op"] * 1.6:.3f}" stroke-width="1"/>'
        + f'<line x1="{sx0:.1f}" y1="{sy_base - sh * 0.5:.1f}" x2="{sx1:.1f}" y2="{sy_base - sh * 0.5:.1f}" stroke="{t["line"]}" stroke-opacity="{t["line_op"] * 0.65:.3f}" stroke-dasharray="2 5"/>'
        + f'<line x1="{sx0:.1f}" y1="{sy_base - sh:.1f}" x2="{sx1:.1f}" y2="{sy_base - sh:.1f}" stroke="{t["line"]}" stroke-opacity="{t["line_op"] * 0.5:.3f}" stroke-dasharray="2 5"/>'
    )
    peak_pin = (
        f'<line x1="{pk_x:.1f}" y1="{pk_y:.1f}" x2="{pk_x:.1f}" y2="{sy_base:.1f}" stroke="{t["gold"]}" stroke-opacity=".38" stroke-dasharray="2 3"/>'
        f'<circle cx="{pk_x:.1f}" cy="{pk_y:.1f}" r="3.2" fill="{t["surface"]}" stroke="{t["gold"]}" stroke-width="1.5"/>'
    )
    live_node = (
        f'<circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="7.5" fill="{t["jade"]}" opacity=".22">'
        f'<animate attributeName="r" values="5.5;9;5.5" dur="2.2s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.30;0.08;0.30" dur="2.2s" repeatCount="indefinite"/></circle>'
        f'<circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="3.6" fill="{t["jade"]}"/>'
    )

    # Bottom Streak Callouts
    st_y = sy_base + 34
    c_lbl, clw = label("CURRENT STREAK", sx0, st_y, t, size=10.5, fill=t["faint"])
    c_val, cvw = text(SERIF, f"{cur}d", 24, sx0 + clw + 10, st_y + 2, fill=t["ink"])
    sep_x = sx0 + clw + 10 + cvw + 26
    sep_d = diamond(sep_x, st_y - 4, 2.6, t["gold"], 0.7)
    b_lbl, blw = label("LONGEST STREAK", sep_x + 22, st_y, t, size=10.5, fill=t["faint"])
    b_val, _ = text(SERIF, f"{longest}d", 24, sep_x + 22 + blw + 10, st_y + 2, fill=t["gold"])

    b.append(
        f'{sp_hdr}{sp_pk}{guides}'
        f'<path d="{area_d}" fill="url(#spark-fill)"/>'
        f'<path d="{spline_d}" stroke="url(#gold-grad)" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'
        f'{peak_pin}{live_node}{c_lbl}{c_val}{sep_d}{b_lbl}{b_val}'
    )

    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── CLI
def write(out: Path, name: str, fn) -> None:
    for theme, t in THEMES.items():
        (out / f"{name}-{theme}.svg").write_text(fn(t), encoding="utf-8")


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    mode, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    if mode == "static":
        write(out, "hero", hero)
        write(out, "h-work", lambda t: plate_header(t, "I", "Selected", "works", "精选造物", "Live · synced every 6h"))
        write(out, "h-toolkit", lambda t: plate_header(t, "II", "The", "instruments", "器物图谱", "Stack & architecture"))
        write(out, "h-numbers", lambda t: plate_header(t, "III", "By the", "numbers", "年轮数记", "Last 365 days · live"))
        write(out, "archive", archive)
        write(out, "toolkit", toolkit)
        write(out, "footer", footer)
    elif mode == "live":
        u = fetch()
        by = {r["name"]: r for r in u["repositories"]["nodes"]}
        for i, (name, en, zh, fb) in enumerate(FEATURED, 1):
            if name in by:
                write(out, f"card-{name}", lambda t, i=i, name=name, en=en, zh=zh, fb=fb: card(t, i, by[name], en, zh, fb))
        write(out, "stats", lambda t: stats(t, u))
    else:
        raise SystemExit(__doc__)
    print(f"{mode}: {len(list(out.glob('*.svg')))} svg files in {out}/")


if __name__ == "__main__":
    main()
