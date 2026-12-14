"""HUAYUE1024 — KUNSTHALLE 1024: Swiss International × Asymmetric Magazine SVG Engine.

    python scripts/generate.py static assets   # ticker, hero poster, stack schedule, archive colophon
    python scripts/generate.py live   dist     # live telemetry tower, 5 clickable project posters, 53w Bauhaus matrix

Dual art-directed editions (via <picture> + prefers-color-scheme):
  - dark  ("Kunsthalle Noir · 建筑黑盒")
  - light ("Kunsthalle White · 瑞士白展厅")

Built with razor-sharp 0px Swiss architectural grids, monumental Neo-Grotesque
typography, International Signal Orange (#FF3B00), Electric Klein Blue, and
inverted-polarity Bento spreads. Zero blurred blobs; 100% visible at frame 0.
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
    bauhaus_binary_1024,
    bauhaus_principle_icon,
    reg_cross,
    swiss_card_codechat,
    swiss_card_controller,
    swiss_card_tavoi,
    swiss_dynamic_island_poster,
    swiss_flagship_biometric,
    swiss_hero_poster_art,
)
from typeset import font, mixed_text, text

LOGIN = os.environ.get("PROFILE_LOGIN", "HUAYUE1024")

# ───────────────────────────────────────────────────────────── typography
# Pure Swiss International Neo-Grotesque + Tabular Mono + Geometric HeiTi
BLACK = font("Inter.ttf", wght=840, opsz=32)
BOLD = font("Inter.ttf", wght=700, opsz=24)
SEMI = font("Inter.ttf", wght=600, opsz=18)
BODY = font("Inter.ttf", wght=450, opsz=16)
MONO_B = font("GeistMono.ttf", wght=700)
MONO = font("GeistMono.ttf", wght=480)
CJK_B = font("CJKSansBold.ttf")
CJK = font("CJKSansSub.ttf")

# ───────────────────────────────────────────────────────────── palettes
THEMES = {
    "dark": dict(
        is_dark=True,
        bg="#0B0B0C",
        card_bg="#111113",
        ink="#F4F3EE",
        muted="#9E9C95",
        faint="#63625D",
        rule="#F4F3EE",
        rule_op=0.16,
        border_op=0.22,
        orange="#FF3B00",
        blue="#1E5EFF",
        # Inverted polarity block (stark Swiss paper-white monolith inside Dark edition!)
        inv_bg="#F3F2EC",
        inv_ink="#0B0B0C",
        inv_muted="#4F4E49",
        inv_faint="#7A7972",
        inv_rule="#0B0B0C",
        inv_rule_op=0.18,
        # 53-Week Bauhaus thermal scale: Carbon -> Deep Cobalt -> Klein Blue -> Vermilion -> Signal Orange
        heat=["#1B1B1F", "#1D346E", "#1E5EFF", "#FF6E38", "#FF3B00"],
    ),
    "light": dict(
        is_dark=False,
        bg="#F4F3EE",
        card_bg="#FAFAF6",
        ink="#0B0B0C",
        muted="#52514C",
        faint="#82817B",
        rule="#0B0B0C",
        rule_op=0.16,
        border_op=0.24,
        orange="#FF3B00",
        blue="#0038FF",
        # Inverted polarity block (stark pitch-black Swiss monolith inside Light edition!)
        inv_bg="#0C0C0D",
        inv_ink="#F4F3EE",
        inv_muted="#A3A19A",
        inv_faint="#6E6D68",
        inv_rule="#F4F3EE",
        inv_rule_op=0.18,
        # 53-Week Bauhaus thermal scale: Warm Paper -> Soft Ultramarine -> Klein Blue -> Vermilion -> Signal Orange
        heat=["#E5E3DB", "#AEBEFF", "#0038FF", "#FF6E38", "#FF3B00"],
    ),
}

# ───────────────────────────────────────────────────────────── content
ABOUT_SPECS = [
    ("WHO", "Student Developer", "学生开发者"),
    ("BELIEF", "Your data, your machine, your model.", ""),
    ("FOCUS", "Local AI · Real Optics · Spatial HCI", ""),
    ("OPEN TO", "Collabs · Issues · PRs · Wild ideas", ""),
]

PRINCIPLES = [
    (
        "01",
        "local",
        "LOCAL-FIRST",
        "Zero cloud tax.",
        "数据留在自己电脑上，",
        "本地 MCP、SQLite 与离线 RAG。",
    ),
    (
        "02",
        "optics",
        "REAL OPTICS",
        "Glass, not a blur.",
        "把桌面与交互做到极致：",
        "真背景折射灵动岛与手柄声控。",
    ),
    (
        "03",
        "verify",
        "BUILD & PROVE",
        "Code & verify.",
        "从原生 C# 探针到规划仿真，",
        "用可复现工程验证每个想法。",
    ),
]

STACK_DOMAINS = [
    ("01 / LANGUAGES", "orange", ["Python", "JavaScript", "C#", "HTML/CSS", "Shell", "SQL"]),
    ("02 / DESKTOP & WEB", "blue", ["Electron", ".NET/Win32", "FastAPI", "Flask", "Node.js", "SQLite"]),
    ("03 / AI & SYSTEMS", "ink", ["MCP", "Local RAG", "Agents", "Voice HCI", "VoI Planning"]),
    ("04 / TOOLING", "orange", ["Docker", "Linux", "Git", "GH Actions", "VS Code"]),
]

ARCHIVE_ROWS = [
    ("06", "huaycode", "VISUALIZER", "orange", "Python execution & memory tracer", "逐行执行追踪 · 算法可视化"),
    ("07", "Snowcode", "AGENT", "blue", "Autonomous local coding agent", "本地工具链协同智能体"),
    ("08", "MoCobe", "PLATFORM", "ink", "Multi-model self-evolving AI platform", "多模型自进化智能体平台"),
    ("09", "cloud-deploy", "DEVOPS", "orange", "Enterprise multi-cloud deployment platform", "企业级多云自动化部署平台"),
]

STRIP_CARDS = [
    (
        "03",
        "ta-voi-dynamic-planning",
        "RESEARCH",
        "Transit-Aware VoI in dynamic gated mazes.",
        "动态门控环境规划 · 学术仿真与验证",
        ["research", "planning", "python"],
        swiss_card_tavoi,
    ),
    (
        "04",
        "codex-controller",
        "SPATIAL HCI",
        "Drive Codex with gamepad & local voice.",
        "手柄操控 · 本地语音 · 空间导航",
        ["gamepad", "voice", "codex"],
        swiss_card_controller,
    ),
    (
        "05",
        "codechat",
        "LOCAL RAG",
        "Chat with your codebase in the terminal.",
        "终端里直接对话你的代码 · 本地索引",
        ["rag", "cli", "local-first"],
        swiss_card_codechat,
    ),
]

# ───────────────────────────────────────────────────────────── primitives
BASE_CSS = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(w: int, h: int, body: list[str]) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">\n'
        f"<style>{BASE_CSS}</style>\n"
        + "\n".join(body)
        + "\n</svg>\n"
    )


def frame(w: int, h: int, fill: str, stroke: str, stroke_op: float, sw: float = 1.5) -> str:
    off = sw / 2
    return (
        f'<rect width="{w}" height="{h}" fill="{fill}"/>'
        f'<rect x="{off:.2f}" y="{off:.2f}" width="{w - sw:.2f}" height="{h - sw:.2f}" '
        f'stroke="{stroke}" stroke-opacity="{stroke_op:.2f}" stroke-width="{sw}"/>'
    )


def hrule(x1: float, x2: float, y: float, stroke: str, op: float, sw: float = 1.0) -> str:
    return f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{stroke}" stroke-opacity="{op:.2f}" stroke-width="{sw}"/>'


def vrule(x: float, y1: float, y2: float, stroke: str, op: float, sw: float = 1.0) -> str:
    return f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-opacity="{op:.2f}" stroke-width="{sw}"/>'


def tag_box(label_s: str, x: float, y: float, fill: str, stroke: str, stroke_op: float, txt_col: str, size: float = 10.5) -> tuple[str, float]:
    p, tw = text(MONO_B, label_s.upper(), size, x + 9, y + 16, tracking=0.08, fill=txt_col)
    bw = tw + 18
    box = f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="23" fill="{fill}" stroke="{stroke}" stroke-opacity="{stroke_op:.2f}" stroke-width="1"/>'
    return box + p, bw


# ───────────────────────────────────────────────────────────── BAND 01: IDENTITY MASTHEAD BAR
def ticker(t: dict) -> str:
    W, H = 1200, 50
    b = [frame(W, H, t["bg"], t["rule"], t["border_op"], 1.5)]

    # Left solid International Signal Orange identity block
    b.append(f'<rect x="0" y="0" width="210" height="{H}" fill="{t["orange"]}"/>')
    id_txt, _ = text(MONO_B, "HUAYUE1024", 14.5, 105, 30.5, anchor="middle", tracking=0.14, fill="#FFFFFF")
    b.append(id_txt)

    # Ruled authentic personal metadata columns
    cols = [
        (210, 524, "$ LOCAL-FIRST > CLOUD-FIRST", t["ink"]),
        (524, 822, "MCP · RAG · DESKTOP · RESEARCH", t["muted"]),
        (822, 976, "UTC+8 · CN", t["blue"]),
    ]
    for x0, x1, txt_s, col in cols:
        b.append(vrule(x1, 0, H, t["rule"], t["rule_op"], 1.2))
        cx = (x0 + x1) / 2
        p, _ = text(MONO_B, txt_s, 11.8, cx, 30, anchor="middle", tracking=0.11, fill=col)
        b.append(p)

    # Far right live collaboration beacon
    dot = (
        f'<rect x="1002" y="20.5" width="9" height="9" fill="{t["orange"]}">'
        f'<animate attributeName="opacity" values="1;0.25;1" dur="2.2s" repeatCount="indefinite"/></rect>'
    )
    st, _ = text(MONO_B, "OPEN TO WILD IDEAS", 11.5, 1178, 30, anchor="end", tracking=0.10, fill=t["ink"])
    b += [dot, st]
    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── BAND 02A: SPREAD I LEFT HERO POSTER
def hero_poster(t: dict) -> str:
    W, H = 740, 528
    split_x = 464
    split_y = 374
    b = [frame(W, H, t["bg"], t["rule"], t["border_op"], 1.5)]

    # Right constructivist art column (x=464..740, y=0..374)
    b.append(swiss_hero_poster_art(t, split_x, 0, W - split_x, split_y))

    # Top Swiss index strip on left typographic field
    idx_l, _ = text(MONO_B, "01 / MANIFESTO", 11.5, 32, 36, tracking=0.14, fill=t["muted"])
    idx_r, _ = text(MONO_B, "2¹⁰ = 1024", 11.5, split_x - 24, 36, anchor="end", tracking=0.12, fill=t["blue"])
    b += [idx_l, idx_r, hrule(0, split_x, 54, t["rule"], t["rule_op"], 1.0)]

    # Monumental Swiss Neo-Grotesque stacked edge-tension display type
    w1, _ = text(BLACK, "BUILD", 104, 28, 152, tracking=-0.055, fill=t["ink"])
    w2, _ = text(BLACK, "LOCAL", 104, 28, 246, tracking=-0.055, fill=t["orange"])
    w3, w3_w = text(BLACK, "MINDS", 104, 28, 340, tracking=-0.055, fill=t["ink"])
    # Iconic Bauhaus Klein-Blue square period!
    sq_dot = f'<rect x="{28 + w3_w + 10:.1f}" y="317" width="23" height="23" fill="{t["blue"]}"/>'
    b += [w1, w2, w3, sq_dot]

    # Heavy 2px horizontal Swiss rule separating bottom manifesto strip
    b.append(hrule(0, W, split_y, t["rule"], 0.85, 2.0))
    b.append(vrule(split_x, split_y, H, t["rule"], t["rule_op"] * 1.4, 1.2))
    b.append(reg_cross(split_x, split_y, t["orange"], 1.0, 5.5))

    # Bottom-left bilingual manifesto
    m_en, _ = text(BOLD, "AI that runs on your own machine.", 19.5, 32, 416, tracking=-0.025, fill=t["ink"])
    m_zh, _ = mixed_text(
        SEMI,
        CJK,
        "学生开发者 · 把 AI 做在本地：你的数据，你的算力，你的主权。",
        14.2,
        32,
        449,
        max_w=split_x - 56,
        tracking=0.02,
        fill=t["muted"],
    )
    m_sub, _ = text(MONO_B, "MCP  ·  RAG  ·  AGENTS  ·  LIQUID GLASS  ·  RESEARCH", 10.6, 32, 496, tracking=0.08, fill=t["faint"])
    b += [m_en, m_zh, m_sub]

    # Bottom-right crisp 4-row discipline index
    disciplines = [
        ("01", "LOCAL AI & MCP", t["orange"]),
        ("02", "DESKTOP UX & C#", t["blue"]),
        ("03", "RAG & AGENTS", t["ink"]),
        ("04", "PLANNING RESEARCH", t["orange"]),
    ]
    for i, (num, title_s, col) in enumerate(disciplines):
        ry = split_y + 34 + i * 32
        if i:
            b.append(hrule(split_x + 20, W - 20, ry - 20, t["rule"], t["rule_op"] * 0.7, 0.8))
        sq = f'<rect x="{split_x + 22}" y="{ry - 8.5}" width="7" height="7" fill="{col}"/>'
        nt, _ = text(MONO_B, num, 10.5, split_x + 38, ry - 1, tracking=0.08, fill=t["faint"])
        dt, _ = text(MONO_B, title_s, 11.5, split_x + 68, ry - 1, tracking=0.10, fill=t["ink"])
        b.append(sq + nt + dt)

    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── BAND 03A: ABOUT ME SPEC CARD (36.9%)
def about_spec(t: dict) -> str:
    """Swiss Hardware Spec Dossier for HUAYUE1024 + Binary 2^10 = 1024 Register (444 x 316)."""
    W, H = 444, 316
    b = [frame(W, H, t["card_bg"], t["rule"], t["border_op"], 1.5)]

    # Top solid Klein Blue header bar (h=44)
    b.append(f'<rect x="0" y="0" width="{W}" height="44" fill="{t["blue"]}"/>')
    hl, _ = text(MONO_B, "ABOUT / HUAYUE1024", 12, 22, 27, tracking=0.14, fill="#FFFFFF")
    hr, _ = text(CJK_B, "关于我", 13, W - 22, 27.5, anchor="end", tracking=0.10, fill="#FFFFFF")
    b += [hl, hr]

    # 4 crisp Dieter-Rams key-value specification rows (y=44..228, h=46px each)
    row_h = 46
    key_x = 106
    for i, (k, en, zh) in enumerate(ABOUT_SPECS):
        ry = 44 + i * row_h
        if i:
            b.append(hrule(0, W, ry, t["rule"], t["rule_op"], 1.0))
        b.append(vrule(key_x, ry, ry + row_h, t["rule"], t["rule_op"] * 0.85, 1.0))

        mid_y = ry + 28
        kl, _ = text(MONO_B, k, 10.8, 22, mid_y, tracking=0.12, fill=t["faint"])
        if zh:
            val, _ = mixed_text(SEMI, CJK, f"{en}  ·  {zh}", 14, key_x + 16, mid_y, max_w=W - key_x - 32, fill=t["ink"])
        else:
            val, _ = text(SEMI if i == 1 else BODY, en, 14, key_x + 16, mid_y, max_w=W - key_x - 32, fill=t["ink"] if i == 1 else t["muted"])
        b.append(kl + val)

    # Bottom Signature Strip: Bauhaus Binary 1024 Register (10000000000_2 = 2^10)
    by = 228
    b.append(hrule(0, W, by, t["rule"], 0.85, 2.0))
    bl, _ = text(MONO_B, "BINARY ID · 10000000000₂", 10.5, 22, by + 25, tracking=0.10, fill=t["muted"])
    br, _ = text(MONO_B, "2¹⁰ = 1024", 10.5, W - 22, by + 25, anchor="end", tracking=0.10, fill=t["orange"])
    bits = bauhaus_binary_1024(t, 22, by + 39, W - 44)
    # Bit position micro-indices under MSB (10) and LSB (0)
    b10, _ = text(MONO, "BIT 10", 9, 22, by + 76, tracking=0.06, fill=t["orange"])
    b0, _ = text(MONO, "BIT 0", 9, W - 22, by + 76, anchor="end", tracking=0.06, fill=t["faint"])
    b += [bl, br, bits, b10, b0]
    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── BAND 03B: HOW I BUILD — 3 PRINCIPLES (61.5%)
def about_mindset(t: dict) -> str:
    """3-Column Swiss Bauhaus Engineering Principles Plate (740 x 316)."""
    W, H = 740, 316
    b = [frame(W, H, t["bg"], t["rule"], t["border_op"], 1.5)]

    # Header strip (h=44)
    hl, _ = text(MONO_B, "HOW I BUILD", 12, 26, 27, tracking=0.14, fill=t["ink"])
    hzh, _ = text(CJK_B, "关于我的三个执念", 13, 152, 27.5, tracking=0.08, fill=t["muted"])
    hr, _ = text(MONO_B, "LOCAL-FIRST ENGINEERING", 11, W - 26, 27, anchor="end", tracking=0.12, fill=t["faint"])
    b += [hl, hzh, hr, hrule(0, W, 44, t["rule"], 0.85, 2.0)]

    col_w = W / 3.0
    for i, (num, kind, tag_s, headline, zh1, zh2) in enumerate(PRINCIPLES):
        x0 = i * col_w
        if i:
            b.append(vrule(x0, 44, H, t["rule"], t["rule_op"] * 1.15, 1.0))

        px = x0 + 24
        cw = col_w - 44
        # Top row inside column: Bauhaus geometric emblem + crisp index number
        ico = bauhaus_principle_icon(kind, t, px, 68)
        nt, _ = text(MONO_B, num, 22, x0 + col_w - 22, 92, anchor="end", tracking=-0.02, fill=t["faint"])

        # Domain pill tag + bold headline + 2-line Chinese craft philosophy
        col_accent = t["orange"] if i == 0 else t["blue"] if i == 1 else t["ink"]
        sq = f'<rect x="{px:.1f}" y="132" width="7" height="7" fill="{col_accent}"/>'
        tg, _ = text(MONO_B, tag_s, 11, px + 14, 139.5, tracking=0.12, fill=col_accent)
        hd, _ = text(BLACK, headline, 21, px, 178, tracking=-0.035, max_w=cw, fill=t["ink"])

        b.append(hrule(px, x0 + col_w - 24, 198, t["rule"], t["rule_op"] * 0.85, 1.0))
        z1, _ = mixed_text(SEMI, CJK, zh1, 13.5, px, 228, max_w=cw, tracking=0.02, fill=t["muted"])
        z2, _ = mixed_text(SEMI, CJK, zh2, 13.5, px, 254, max_w=cw, tracking=0.02, fill=t["muted"])

        # Subtle bottom progress/weight bar motif
        bar_w = 54 if i == 0 else 42 if i == 1 else 36
        bar = f'<rect x="{px:.1f}" y="286" width="{bar_w}" height="4" fill="{col_accent}"/>'
        b.append(ico + nt + sq + tg + hd + z1 + z2 + bar)

    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── BAND 06A: FULL TACTILE TECH STACK PLATE (36.9%)
def stack_schedule(t: dict) -> str:
    """Comprehensive 22-Item Bauhaus Keycap Tech Stack + Klein Blue Motto Block (444 x 446)."""
    W, H = 444, 446
    b = [frame(W, H, t["card_bg"], t["rule"], t["border_op"], 1.5)]

    # Top header strip (h=48)
    h_en, _ = text(MONO_B, "TECH STACK", 12.5, 22, 29.5, tracking=0.14, fill=t["ink"])
    h_zh, _ = text(CJK_B, "我的技术栈", 13.5, W - 22, 30, anchor="end", tracking=0.10, fill=t["muted"])
    b += [h_en, h_zh, hrule(0, W, 48, t["rule"], 0.85, 2.0)]

    # 4 dense, crisp architectural keycap rows (y=48..360, h=78px each)
    row_h = 78
    for i, (hdr_s, col_k, items) in enumerate(STACK_DOMAINS):
        y0 = 48 + i * row_h
        if i:
            b.append(hrule(0, W, y0, t["rule"], t["rule_op"], 1.0))

        accent = t[col_k]
        sq = f'<rect x="20" y="{y0 + 14}" width="7" height="7" fill="{accent}"/>'
        hdr, _ = text(MONO_B, hdr_s, 10.5, 34, y0 + 21.5, tracking=0.12, fill=t["faint"])
        b.append(sq + hdr)

        # Tactile chunky 0px Swiss square keycaps cleanly centered in each shelf
        px, py = 20.0, y0 + 34.0
        kh = 28.0
        for item in items:
            _, tw = text(MONO_B, item, 10.8, 0, 0, tracking=0.02)
            kw = tw + 15.0
            if px + kw > W - 18:
                px = 20.0
                py += kh + 5.0
            kbox = (
                f'<rect x="{px:.1f}" y="{py:.1f}" width="{kw:.1f}" height="{kh:.1f}" '
                f'fill="{t["bg"]}" stroke="{t["rule"]}" stroke-opacity="{t["rule_op"] * 1.55:.2f}" stroke-width="1"/>'
            )
            kt, _ = text(MONO_B, item, 10.8, px + 7.5, py + 18.0, tracking=0.02, fill=t["ink"])
            b.append(kbox + kt)
            px += kw + 5.5

    # Bottom Full-Bleed Solid Klein Blue Signature Block (y=360..446)
    by = 360
    b.append(f'<rect x="0" y="{by}" width="{W}" height="{H - by}" fill="{t["blue"]}"/>')
    b.append(f'<rect x="{W - 32}" y="{by + 16}" width="14" height="3.5" fill="{t["orange"]}"/>')
    b.append(f'<rect x="{W - 26.8}" y="{by + 10.8}" width="3.5" height="14" fill="{t["orange"]}"/>')

    cmd, _ = text(MONO_B, "$ local-first > cloud-first", 17.5, 22, by + 40, tracking=-0.01, fill="#FFFFFF")
    sub, _ = text(MONO, "YOUR DATA · YOUR MACHINE · YOUR MODEL", 10.5, 22, by + 66, tracking=0.10, fill="#FFFFFF", opacity="0.82")
    b += [cmd, sub]
    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── BAND 06: ARCHIVE TIMETABLE & COLOPHON
def archive_footer(t: dict) -> str:
    """4-Row Swiss Railway Timetable Index + Monumental Edge-Aligned Colophon with Signal Orange CTA."""
    W, H = 1200, 294
    b = [frame(W, H, t["bg"], t["rule"], t["border_op"], 1.5)]

    # Header band (h=44)
    h1, _ = text(MONO_B, "05 / EXTENDED ARCHIVE INDEX", 12, 28, 28, tracking=0.14, fill=t["ink"])
    h2, _ = text(CJK_B, "扩展项目档案", 13, 354, 28.5, tracking=0.10, fill=t["muted"])
    h3, _ = text(MONO_B, "ENTRIES 06 — 09", 11.5, W - 28, 28, anchor="end", tracking=0.14, fill=t["faint"])
    b += [h1, h2, h3, hrule(0, W, 44, t["rule"], 0.85, 2.0)]

    # 4 crisp railway-timetable rows (y=44..212, h=42px each)
    row_h = 42
    for i, (num, repo_name, disc, col_k, en, zh) in enumerate(ARCHIVE_ROWS):
        ry = 44 + i * row_h
        if i:
            b.append(hrule(0, W, ry, t["rule"], t["rule_op"], 1.0))

        mid_y = ry + 26.5
        nt, _ = text(MONO_B, num, 12, 28, mid_y, tracking=0.08, fill=t["faint"])
        sq = f'<rect x="66" y="{ry + 17}" width="8" height="8" fill="{t[col_k]}"/>'
        rn, _ = text(BOLD, repo_name, 16.5, 88, mid_y, tracking=-0.02, fill=t["ink"])

        dt, _ = text(MONO_B, disc, 10.5, 354, mid_y - 0.5, tracking=0.12, fill=t[col_k])
        b.append(vrule(334, ry, ry + row_h, t["rule"], t["rule_op"] * 0.75, 1.0))
        b.append(vrule(486, ry, ry + row_h, t["rule"], t["rule_op"] * 0.75, 1.0))

        desc, _ = mixed_text(
            BODY,
            CJK,
            f"{en}  ·  {zh}",
            13.8,
            506,
            mid_y,
            max_w=636,
            tracking=0.015,
            fill=t["muted"],
        )
        arr, _ = text(MONO_B, "↗", 13, W - 28, mid_y, anchor="end", fill=t["faint"])
        b.append(nt + sq + rn + dt + desc + arr)

    # Bottom Monumental Colophon Bar (y=212..294, heavy 2px top rule)
    fy = 212
    fh = H - fy
    b.append(hrule(0, W, fy, t["rule"], 0.85, 2.0))

    # Left: Giant bold HUAYUE1024
    brand, bw = text(BLACK, "HUAYUE1024", 44, 28, fy + 56, tracking=-0.045, fill=t["ink"])
    # Middle: Authentic developer sign-off (zero cheesy studio names!)
    b.append(vrule(374, fy, H, t["rule"], t["rule_op"] * 1.3, 1.2))
    st1, _ = text(MONO_B, "$ exit 0  ·  local-first, always.", 16, 404, fy + 38, tracking=0.02, fill=t["ink"])
    st2, _ = text(MONO, "GITHUB.COM/HUAYUE1024  ·  OPEN TO COLLABS, PRS & WILD IDEAS", 11, 404, fy + 62, tracking=0.08, fill=t["muted"])

    # Far Right: Full-bleed solid Signal Orange CTA block
    cta_x = 936
    b.append(f'<rect x="{cta_x}" y="{fy}" width="{W - cta_x}" height="{fh}" fill="{t["orange"]}"/>')
    cta_t, _ = text(MONO_B, "ALL REPOSITORIES  ↗", 13.5, cta_x + (W - cta_x) / 2, fy + 46, anchor="middle", tracking=0.12, fill="#FFFFFF")

    b += [brand, st1, st2, cta_t]
    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── LIVE GITHUB GRAPHQL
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
    return "TODAY" if d < 1 else f"{d}D AGO" if d < 30 else f"{d // 30}MO AGO" if d < 365 else f"{d // 365}Y AGO"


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


# ───────────────────────────────────────────────────────────── BAND 02B: SPREAD I RIGHT LIVE TELEMETRY TOWER
def live_tower(t: dict, u: dict) -> str:
    """Stark Inverted-Polarity Swiss Live Telemetry Monolith (444 x 528)."""
    W, H = 444, 528
    bg = t["inv_bg"]
    ink = t["inv_ink"]
    muted = t["inv_muted"]
    faint = t["inv_faint"]
    rule = t["inv_rule"]
    rop = t["inv_rule_op"]

    repos = u["repositories"]["nodes"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-53:]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    cur, longest = streaks(days)

    b = [frame(W, H, bg, rule, rop * 1.4, 1.5)]

    # Top solid Signal Orange telemetry bar (h=46)
    b.append(f'<rect x="0" y="0" width="{W}" height="46" fill="{t["orange"]}"/>')
    t1, _ = text(MONO_B, "02 / LIVE TELEMETRY", 12, 22, 28, tracking=0.14, fill="#FFFFFF")
    t2, _ = text(MONO_B, "365D", 11.5, W - 22, 28, anchor="end", tracking=0.14, fill="#FFFFFF")
    b += [t1, t2]

    # 2x2 Monumental Swiss Metrics Grid (y=46..314, each cell 222 x 134)
    gy0, cell_h, mid_x = 46, 134, W // 2
    b.append(hrule(0, W, gy0 + cell_h, rule, rop * 1.4, 1.2))
    b.append(vrule(mid_x, gy0, gy0 + 2 * cell_h, rule, rop * 1.4, 1.2))
    b.append(hrule(0, W, gy0 + 2 * cell_h, rule, 0.8, 2.0))
    b.append(reg_cross(mid_x, gy0 + cell_h, t["orange"], 1.0, 5.0))

    metrics = [
        ("STARS", sum(r["stargazerCount"] for r in repos), t["orange"]),
        ("FORKS", sum(r["forkCount"] for r in repos), t["blue"]),
        ("COMMITS", cal["totalContributions"], ink),
        ("REPOS", u["repositories"]["totalCount"], ink),
    ]
    for i, (lbl, val, col) in enumerate(metrics):
        cx0 = 22 if i % 2 == 0 else mid_x + 22
        cy0 = gy0 if i < 2 else gy0 + cell_h
        lp, _ = text(MONO_B, lbl, 11, cx0, cy0 + 28, tracking=0.14, fill=muted)
        vp, _ = text(BLACK, fmt(val), 68, cx0 - 2, cy0 + 108, tracking=-0.05, max_w=mid_x - 42, fill=col)
        b.append(lp + vp)

    # Bottom 26-Week Swiss Rhythmic Vertical Bar Histogram (y=314..528)
    hy0 = gy0 + 2 * cell_h
    weekly = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks[-26:]]
    mx = max(weekly) or 1
    peak_i = max(range(len(weekly)), key=lambda idx: weekly[idx])

    ch1, _ = text(MONO_B, "26W ACTIVITY CADENCE", 11, 22, hy0 + 30, tracking=0.13, fill=muted)
    ch2, _ = text(MONO_B, f"PEAK {max(weekly)}/WK", 11, W - 22, hy0 + 30, anchor="end", tracking=0.12, fill=t["orange"])
    b += [ch1, ch2]

    # Sharp vertical bars
    bx0, bw_tot, base_y, max_h = 22.0, W - 44.0, hy0 + 148.0, 96.0
    pitch = bw_tot / len(weekly)
    bar_w = max(6.0, pitch - 4.0)
    b.append(hrule(bx0, W - 22, base_y, rule, rop * 1.5, 1.2))
    b.append(hrule(bx0, W - 22, base_y - max_h * 0.5, rule, rop * 0.65, 0.8))

    for i, c in enumerate(weekly):
        bx = bx0 + i * pitch
        if c == 0:
            b.append(f'<rect x="{bx:.1f}" y="{base_y - 3:.1f}" width="{bar_w:.1f}" height="3" fill="{rule}" fill-opacity="{rop * 1.1:.2f}"/>')
        else:
            bh = max(7.0, max_h * (c / mx))
            col = t["orange"] if i == peak_i else t["blue"] if c >= mx * 0.45 else ink
            b.append(f'<rect x="{bx:.1f}" y="{base_y - bh:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" fill="{col}"/>')

    # Bottom Streak & Sync Strip
    b.append(hrule(0, W, H - 44, rule, rop * 1.2, 1.0))
    s1, _ = text(MONO_B, f"STREAK {cur}D  /  BEST {longest}D", 11, 22, H - 17, tracking=0.10, fill=ink)
    s2, _ = text(MONO_B, "GITHUB API", 10.5, W - 22, H - 17, anchor="end", tracking=0.12, fill=faint)
    b += [s1, s2]

    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── BAND 03A: SPREAD II FLAGSHIP CARD
def flagship_card(t: dict, repo: dict) -> str:
    """Oversized Horizontal Swiss Exhibition Flagship Card (740 x 388) for mi-fitness-mcp-cn."""
    W, H = 740, 388
    split_x = 442
    hdr_h = 52
    b = [frame(W, H, t["card_bg"], t["rule"], t["border_op"], 1.5)]

    # Top full-bleed Signal Orange Flagship Banner
    b.append(f'<rect x="0" y="0" width="{W}" height="{hdr_h}" fill="{t["orange"]}"/>')
    hl, _ = text(MONO_B, "NO. 01  /  FLAGSHIP WORK", 12.5, 28, 31.5, tracking=0.14, fill="#FFFFFF")
    hr, _ = text(
        MONO_B,
        f"STARS {fmt(repo['stargazerCount'])}   ·   FORKS {fmt(repo['forkCount'])}   ·   OPEN ↗",
        12,
        W - 28,
        31.5,
        anchor="end",
        tracking=0.10,
        fill="#FFFFFF",
    )
    b += [hl, hr]

    # Right Constructivist Biometric Art Column (x=442..740, y=52..388)
    b.append(vrule(split_x, hdr_h, H, t["rule"], t["rule_op"] * 1.4, 1.5))
    b.append(swiss_flagship_biometric(t, split_x, hdr_h, W - split_x, H - hdr_h))

    # Left Editorial Spec Column (x=0..442)
    title, _ = text(BLACK, repo["name"], 37, 28, 124, tracking=-0.045, max_w=split_x - 52, fill=t["ink"])
    en1, _ = text(SEMI, "Your Mi Fitness data, as a local MCP server,", 15.5, 28, 166, max_w=split_x - 52, fill=t["ink"])
    en2, _ = text(BODY, "REST API & self-hosted web dashboard.", 15.5, 28, 190, max_w=split_x - 52, fill=t["muted"])
    zh, _ = mixed_text(
        MONO,
        CJK_B,
        "小米运动健康本地数据中枢 · 扫码登录 · 零云端",
        13.5,
        28,
        228,
        max_w=split_x - 52,
        tracking=0.03,
        fill=t["muted"],
    )
    b += [title, en1, en2, zh]

    # Sharp 0px Swiss square topic tags (curated short set so 4 fit crisply)
    topics = ["mcp", "fastapi", "sqlite", "rest-api", "local-first"]
    tx = 28.0
    for tp in topics:
        tag_svg, bw = tag_box(tp, tx, 260, t["bg"], t["rule"], t["rule_op"] * 1.8, t["ink"], size=10.2)
        if tx + bw > split_x - 22:
            break
        b.append(tag_svg)
        tx += bw + 7

    # Bottom metadata strip inside left column
    b.append(hrule(0, split_x, H - 56, t["rule"], t["rule_op"] * 1.3, 1.2))
    lang = repo.get("primaryLanguage") or {"name": "Python", "color": "#3572A5"}
    b.append(f'<rect x="28" y="{H - 34}" width="10" height="10" fill="{lang["color"]}"/>')
    ln, _ = text(MONO_B, lang["name"].upper(), 12, 46, H - 24, tracking=0.10, fill=t["ink"])
    up, _ = text(MONO, f"UPDATED {ago(repo['pushedAt'])}", 11, split_x - 24, H - 24, anchor="end", tracking=0.10, fill=t["faint"])
    b += [ln, up]

    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── BAND 03B: SPREAD II VERTICAL KLEIN BLUE FEATURE
def feature_vertical_card(t: dict, repo: dict) -> str:
    """Vertical Klein-Blue Exhibition Poster Card (444 x 388) for windows-dynamic-island."""
    W, H = 444, 388
    art_h = 208
    b = [frame(W, H, t["card_bg"], t["rule"], t["border_op"], 1.5)]

    # Upper full-bleed Klein Blue Constructivist Dynamic Island artwork
    b.append(swiss_dynamic_island_poster(t, 0, 0, W, art_h))
    hl, _ = text(MONO_B, "NO. 02  /  DESKTOP UX", 11, 22, 28, tracking=0.14, fill="#FFFFFF")
    hr, _ = text(MONO_B, "↗", 14, W - 22, 29, anchor="end", fill="#FFFFFF")
    b += [hl, hr, hrule(0, W, art_h, t["rule"], 0.85, 2.0)]

    # Lower Editorial Spec Body (y=208..388)
    title, _ = text(BLACK, repo["name"], 26.5, 24, 252, tracking=-0.04, max_w=W - 48, fill=t["ink"])
    en, _ = text(BODY, "Real Liquid Glass refraction · 9 native C# modules.", 14, 24, 282, max_w=W - 48, fill=t["muted"])
    zh, _ = mixed_text(MONO, CJK_B, "Windows 灵动岛 · 真实背景折射引擎", 13, 24, 309, max_w=W - 48, tracking=0.03, fill=t["muted"])
    b += [title, en, zh]

    # Bottom live metadata bar
    b.append(hrule(0, W, H - 52, t["rule"], t["rule_op"] * 1.3, 1.2))
    lang = repo.get("primaryLanguage") or {"name": "JavaScript", "color": "#f1e05a"}
    b.append(f'<rect x="24" y="{H - 31}" width="9" height="9" fill="{lang["color"]}"/>')
    ln, lw = text(MONO_B, lang["name"].upper(), 11.5, 40, H - 22, tracking=0.08, fill=t["ink"])
    st_x = 40 + lw + 18
    st_sq = f'<rect x="{st_x:.1f}" y="{H - 30.5}" width="7" height="7" fill="{t["orange"]}"/>'
    st_t, _ = text(MONO_B, f"STARS {fmt(repo['stargazerCount'])}", 11, st_x + 13, H - 22, tracking=0.08, fill=t["muted"])
    up, _ = text(MONO, ago(repo["pushedAt"]), 11, W - 24, H - 22, anchor="end", tracking=0.10, fill=t["faint"])
    b += [ln, st_sq, st_t, up]

    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── BAND 04: SPREAD III 3-COLUMN EXHIBITION CARDS
def strip_card(t: dict, num: str, badge: str, repo: dict, en: str, zh: str, art_fn) -> str:
    """Vertical 3-Column Swiss Poster Card (388 x 356)."""
    W, H = 388, 356
    hdr_h = 38
    art_h = 152
    b = [frame(W, H, t["card_bg"], t["rule"], t["border_op"], 1.5)]

    # Top Swiss index header
    hl, _ = text(MONO_B, f"NO. {num}  /  {badge}", 11, 20, 24, tracking=0.13, fill=t["ink"])
    hr, _ = text(MONO_B, "↗", 13.5, W - 20, 25, anchor="end", fill=t["orange"])
    b += [hl, hr, hrule(0, W, hdr_h, t["rule"], t["rule_op"] * 1.4, 1.2)]

    # Upper Constructivist Art Showcase (y=38..190)
    b.append(f'<rect x="1.5" y="{hdr_h}" width="{W - 3}" height="{art_h}" fill="{t["bg"]}"/>')
    b.append(art_fn(t, 0, hdr_h, W, art_h))
    b.append(hrule(0, W, hdr_h + art_h, t["rule"], 0.8, 1.8))

    # Lower Editorial Spec Body (y=190..356)
    title, _ = text(BLACK, repo["name"], 24, 20, 232, tracking=-0.035, max_w=W - 40, fill=t["ink"])
    sub_en, _ = text(BODY, en, 13.8, 20, 260, max_w=W - 40, fill=t["muted"])
    sub_zh, _ = mixed_text(MONO, CJK, zh, 12.8, 20, 286, max_w=W - 40, tracking=0.02, fill=t["faint"])
    b += [title, sub_en, sub_zh]

    # Bottom Live Telemetry Bar
    b.append(hrule(0, W, H - 46, t["rule"], t["rule_op"] * 1.3, 1.2))
    lang = repo.get("primaryLanguage") or {"name": "Code", "color": t["orange"]}
    b.append(f'<rect x="20" y="{H - 28}" width="9" height="9" fill="{lang["color"]}"/>')
    meta_l, mlw = text(MONO_B, lang["name"].upper(), 11, 36, H - 19, tracking=0.08, fill=t["ink"])
    sx_c = 36 + mlw + 14
    s_pip = f'<rect x="{sx_c:.1f}" y="{H - 26.5}" width="6.5" height="6.5" fill="{t["orange"]}"/>'
    s_cnt, _ = text(MONO_B, f"STARS {fmt(repo['stargazerCount'])}", 10.5, sx_c + 12, H - 19, tracking=0.08, fill=t["muted"])
    meta_r, _ = text(MONO, ago(repo["pushedAt"]), 10.5, W - 20, H - 19, anchor="end", tracking=0.08, fill=t["faint"])
    b += [meta_l, s_pip, s_cnt, meta_r]

    return svg(W, H, b)


# ───────────────────────────────────────────────────────────── BAND 05B: SPREAD IV RIGHT LIVE BAUHAUS MATRIX
def matrix_plate(t: dict, u: dict) -> str:
    """53-Week Sharp-Square Bauhaus Activity Matrix + Swiss Language Spectrum (740 x 446)."""
    W, H = 740, 446
    repos = u["repositories"]["nodes"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-53:]
    levels = t["heat"]

    b = [frame(W, H, t["bg"], t["rule"], t["border_op"], 1.5)]

    # Header band (h=52)
    h1, _ = text(MONO_B, "04 / 53-WEEK BAUHAUS MATRIX", 12, 26, 32, tracking=0.14, fill=t["ink"])
    b += [h1, hrule(0, W, 52, t["rule"], 0.85, 2.0)]

    # Sharp square legend on right of header
    lq, _ = text(MONO_B, "0", 10.5, W - 156, 31.5, anchor="end", fill=t["faint"])
    lp, _ = text(MONO_B, "PEAK", 10.5, W - 26, 31.5, anchor="end", tracking=0.10, fill=t["orange"])
    b += [lq, lp]
    for li, col in enumerate(levels):
        lx = W - 146 + li * 16
        b.append(f'<rect x="{lx}" y="21.5" width="11" height="11" fill="{col}"/>')

    # 53-Week Sharp Square Matrix (rx=0! x=50..714, width=664)
    mat_x0 = 52.0
    mat_w = (W - 26) - mat_x0
    pitch = mat_w / 53.0
    cell = 10.2
    top_y = 96.0

    nz = sorted(d["contributionCount"] for w in weeks for d in w["contributionDays"] if d["contributionCount"])
    q = [nz[int(len(nz) * p)] for p in (0.25, 0.5, 0.75)] if nz else [1, 2, 3]

    # Weekday labels
    for wd_idx, wd_ch in [(1, "M"), (3, "W"), (5, "F")]:
        wy = top_y + wd_idx * pitch + 8.5
        wt, _ = text(MONO_B, wd_ch, 9.5, 26, wy, fill=t["faint"])
        b.append(wt)

    months, cells, last_m = [], [], -9
    for wi, w in enumerate(weeks):
        x = mat_x0 + wi * pitch
        first = date.fromisoformat(w["contributionDays"][0]["date"])
        if first.day <= 7 and wi - last_m >= 3:
            m, _ = text(MONO_B, first.strftime("%b").upper(), 9.8, x, top_y - 12, tracking=0.08, fill=t["faint"])
            months.append(m)
            last_m = wi
        for d in w["contributionDays"]:
            c = d["contributionCount"]
            lv = 0 if not c else 1 + sum(c > v for v in q)
            col = levels[lv]
            wd = date.fromisoformat(d["date"]).weekday()
            y = top_y + ((wd + 1) % 7) * pitch
            cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" fill="{col}"/>')

    b += ["".join(months), "".join(cells)]

    # Heavy 2px structural divider at y=224 -> wait: 94 + 7*12.49 = 181.4! Let's give spacious room & put divider at y=218!
    div_y = 220
    b.append(hrule(0, W, div_y, t["rule"], 0.85, 2.0))

    # Bottom Section: Sharp Architectural Language Spectrum (y=220..446)
    langs: dict[str, list] = {}
    for r in repos:
        if r["name"] == LOGIN:
            continue
        for e in r["languages"]["edges"]:
            langs.setdefault(e["node"]["name"], [0, e["node"]["color"] or t["faint"]])[0] += e["size"]
    total = sum(v[0] for v in langs.values()) or 1
    top_l = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]

    lh1, _ = text(MONO_B, "LANGUAGE SPECTRUM", 11.5, 26, div_y + 34, tracking=0.14, fill=t["ink"])
    lh2, _ = text(MONO_B, f"TOP {len(top_l)} BY VOLUME", 10.5, W - 26, div_y + 34, anchor="end", tracking=0.12, fill=t["faint"])
    b += [lh1, lh2]

    # Sharp 0px segmented Bauhaus bar (h=18, crisp 3px gaps!)
    bw = W - 52.0
    gap = 3.0
    bar_y = div_y + 50
    usable = bw - gap * max(len(top_l) - 1, 0)
    acc = 0.0
    for name, (sz, col) in top_l:
        seg = max(4.0, usable * sz / total)
        b.append(f'<rect x="{26 + acc:.1f}" y="{bar_y}" width="{seg:.1f}" height="18" fill="{col}"/>')
        acc += seg + gap

    # Clean 3-column x 2-row Swiss tabular readout (y=314..424)
    col_w = (W - 52.0) / 3.0
    for idx_l, (name, (sz, col)) in enumerate(top_l):
        lc = idx_l % 3
        lr = idx_l // 3
        lx0 = 26.0 + lc * col_w
        lx1 = lx0 + col_w - (18.0 if lc < 2 else 0.0)
        ly = bar_y + 52 + lr * 50

        if lr == 1:
            b.append(hrule(lx0, lx1, ly - 32, t["rule"], t["rule_op"] * 0.75, 0.8))
        sq = f'<rect x="{lx0:.1f}" y="{ly - 10:.1f}" width="10" height="10" fill="{col}"/>'
        nm, _ = text(BOLD, name, 14.5, lx0 + 18, ly, fill=t["ink"])
        pct, _ = text(MONO_B, f"{100 * sz / total:.1f}%", 13.5, lx1, ly, anchor="end", fill=t["muted"])
        b.append(sq + nm + pct)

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
        write(out, "ticker", ticker)
        write(out, "hero-poster", hero_poster)
        write(out, "about-spec", about_spec)
        write(out, "about-mindset", about_mindset)
        write(out, "stack-schedule", stack_schedule)
        write(out, "archive-footer", archive_footer)
    elif mode == "live":
        u = fetch()
        by = {r["name"]: r for r in u["repositories"]["nodes"]}
        write(out, "live-tower", lambda t: live_tower(t, u))
        write(out, "matrix-plate", lambda t: matrix_plate(t, u))
        if "mi-fitness-mcp-cn" in by:
            write(out, "card-mi-fitness-mcp-cn", lambda t: flagship_card(t, by["mi-fitness-mcp-cn"]))
        if "windows-dynamic-island" in by:
            write(out, "card-windows-dynamic-island", lambda t: feature_vertical_card(t, by["windows-dynamic-island"]))
        for num, name, badge, en, zh, _fb, art_fn in STRIP_CARDS:
            if name in by:
                write(
                    out,
                    f"card-{name}",
                    lambda t, num=num, badge=badge, name=name, en=en, zh=zh, art_fn=art_fn: strip_card(
                        t, num, badge, by[name], en, zh, art_fn
                    ),
                )
    else:
        raise SystemExit(__doc__)
    print(f"{mode}: {len(list(out.glob('*.svg')))} svg files in {out}/")


if __name__ == "__main__":
    main()
