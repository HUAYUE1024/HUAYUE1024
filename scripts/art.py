"""Constructivist Swiss International / Bauhaus procedural SVG artwork for HUAYUE1024.

Pure modernist geometry: zero blurred glows, zero soft drop shadows, razor-sharp
orthogonal grids, Josef Müller-Brockmann concentric quarter-arcs, bold primary
pigments (Signal Orange & Klein Blue), and crisp kinetic mechanical accents.
"""
from __future__ import annotations

import math


def _f(v: float) -> str:
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def reg_cross(x: float, y: float, stroke: str, op: float = 0.4, r: float = 4.5) -> str:
    return (
        f'<path d="M{_f(x - r)} {_f(y)}H{_f(x + r)}M{_f(x)} {_f(y - r)}V{_f(y + r)}" '
        f'stroke="{stroke}" stroke-opacity="{op:.2f}" stroke-width="1"/>'
    )


def swiss_hero_poster_art(t: dict, x: float, y: float, w: float, h: float) -> str:
    """Constructivist Bauhaus / Müller-Brockmann modular geometric sculpture (right column of Hero)."""
    orange = t["orange"]
    blue = t["blue"]
    ink = t["ink"]
    bg = t["bg"]
    line = t["rule"]
    op = t["rule_op"]

    # 3 vertical stacked architectural modules inside (x, y, w, h)
    # Module A (top): y..y+128 — Klein Blue quarter-disc + Signal Orange solid circle + grid cut
    # Module B (mid): y+128..y+276 — Müller-Brockmann concentric quarter-arcs + Swiss clockwork sweep
    # Module C (bot): y+276..y+h — Rhythmic Constructivist binary-1024 stepped bars
    y1 = y + 126
    y2 = y + 272
    cx_b = x + w
    cy_b = y2

    parts = [
        f'<clipPath id="hero-art-clip"><rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}"/></clipPath>',
        '<g clip-path="url(#hero-art-clip)">',
        # Architectural module dividers
        f'<line x1="{_f(x)}" y1="{_f(y)}" x2="{_f(x)}" y2="{_f(y + h)}" stroke="{line}" stroke-opacity="{op * 1.4:.2f}" stroke-width="1.2"/>',
        f'<line x1="{_f(x)}" y1="{_f(y1)}" x2="{_f(x + w)}" y2="{_f(y1)}" stroke="{line}" stroke-opacity="{op * 1.3:.2f}" stroke-width="1"/>',
        f'<line x1="{_f(x)}" y1="{_f(y2)}" x2="{_f(x + w)}" y2="{_f(y2)}" stroke="{line}" stroke-opacity="{op * 1.3:.2f}" stroke-width="1"/>',
        # Vertical center grid line
        f'<line x1="{_f(x + w * 0.5)}" y1="{_f(y)}" x2="{_f(x + w * 0.5)}" y2="{_f(y + h)}" stroke="{line}" stroke-opacity="{op * 0.75:.2f}" stroke-width="1"/>',
    ]

    # MODULE A (Top): Solid Klein Blue architectural quadrant + Signal Orange geometric sun/disc
    r_a = 114
    parts.append(
        f'<path d="M{_f(x)} {_f(y1)} L{_f(x)} {_f(y1 - r_a)} A{r_a} {r_a} 0 0 1 {_f(x + r_a)} {_f(y1)} Z" fill="{blue}"/>'
        f'<circle cx="{_f(x + w - 66)}" cy="{_f(y + 62)}" r="38" fill="{orange}"/>'
        f'<circle cx="{_f(x + w - 66)}" cy="{_f(y + 62)}" r="15" fill="{bg}"/>'
        # Precision crosshair inside orange ring
        f'<line x1="{_f(x + w - 114)}" y1="{_f(y + 62)}" x2="{_f(x + w - 18)}" y2="{_f(y + 62)}" stroke="{ink}" stroke-opacity=".35" stroke-width="1"/>'
        f'<line x1="{_f(x + w - 66)}" y1="{_f(y + 14)}" x2="{_f(x + w - 66)}" y2="{_f(y + 110)}" stroke="{ink}" stroke-opacity=".35" stroke-width="1"/>'
    )

    # MODULE B (Middle): Josef Müller-Brockmann concentric precision arcs anchored at bottom-right corner
    arc_specs = [
        (134, 9.5, ink, 0.90),
        (114, 5.0, orange, 1.0),
        (96, 12.0, ink, 0.22),
        (74, 6.0, blue, 0.95),
        (54, 2.0, ink, 0.65),
        (34, 8.0, orange, 0.95),
    ]
    for rad, sw, col, aop in arc_specs:
        parts.append(
            f'<circle cx="{_f(cx_b)}" cy="{_f(cy_b)}" r="{_f(rad)}" '
            f'stroke="{col}" stroke-opacity="{aop:.2f}" stroke-width="{sw}" fill="none"/>'
        )
    # Slow mechanical Swiss clockwork needle sweeping across the concentric arcs
    parts.append(
        f'<g>'
        f'  <animateTransform attributeName="transform" type="rotate" values="0 {_f(cx_b)} {_f(cy_b)};-90 {_f(cx_b)} {_f(cy_b)};0 {_f(cx_b)} {_f(cy_b)}" '
        f'    dur="24s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
        f'  <line x1="{_f(cx_b)}" y1="{_f(cy_b)}" x2="{_f(cx_b - 138)}" y2="{_f(cy_b)}" stroke="{orange}" stroke-width="1.6"/>'
        f'  <rect x="{_f(cx_b - 142)}" y="{_f(cy_b - 3.5)}" width="7" height="7" fill="{orange}"/>'
        f'</g>'
    )
    # Clip module B cleanly to y1..y2 so arcs don't bleed into A or C!
    parts[-1] = (
        f'<clipPath id="mod-b-clip"><rect x="{_f(x)}" y="{_f(y1)}" width="{_f(w)}" height="{_f(y2 - y1)}"/></clipPath>'
    )
    # Rebuild module B cleanly inside its clipPath!
    mod_b = [f'<g clip-path="url(#mod-b-clip)">']
    for rad, sw, col, aop in arc_specs:
        mod_b.append(
            f'<circle cx="{_f(cx_b)}" cy="{_f(cy_b)}" r="{_f(rad)}" '
            f'stroke="{col}" stroke-opacity="{aop:.2f}" stroke-width="{sw}" fill="none"/>'
        )
    mod_b.append(
        f'<g>'
        f'  <animateTransform attributeName="transform" type="rotate" values="-12 {_f(cx_b)} {_f(cy_b)};-78 {_f(cx_b)} {_f(cy_b)};-12 {_f(cx_b)} {_f(cy_b)}" '
        f'    dur="18s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
        f'  <line x1="{_f(cx_b)}" y1="{_f(cy_b)}" x2="{_f(cx_b - 142)}" y2="{_f(cy_b)}" stroke="{ink}" stroke-width="1.5"/>'
        f'  <rect x="{_f(cx_b - 145)}" y="{_f(cy_b - 3.5)}" width="7" height="7" fill="{orange}"/>'
        f'</g></g>'
    )
    # Replace the unclipped arc items we appended
    parts = parts[: -(len(arc_specs) + 1)] + [
        f'<clipPath id="mod-b-clip"><rect x="{_f(x)}" y="{_f(y1)}" width="{_f(w)}" height="{_f(y2 - y1)}"/></clipPath>',
        "".join(mod_b),
    ]

    # MODULE C (Bottom): Rhythmic Constructivist 1024 architectural bar cadence (2^10 visual pulse)
    bar_heights = [20, 44, 30, 62, 74, 40, 66, 26, 54, 36]
    bw = (w - 36) / len(bar_heights)
    bar_bottom = y + h - 18
    for i, bh in enumerate(bar_heights):
        bx = x + 18 + i * bw
        col = orange if i == 4 else blue if i in (3, 6) else ink
        bop = 1.0 if i in (3, 4, 6) else 0.24
        parts.append(
            f'<rect x="{_f(bx)}" y="{_f(bar_bottom - bh)}" width="{_f(bw - 6)}" height="{bh}" fill="{col}" fill-opacity="{bop:.2f}"/>'
        )

    # Tiny crisp Swiss registration crosshairs at grid intersections
    parts.append(reg_cross(x + w * 0.5, y1, ink, 0.55))
    parts.append(reg_cross(x + w * 0.5, y2, ink, 0.55))
    parts.append("</g>")
    return "\n".join(parts)


def swiss_flagship_biometric(t: dict, x: float, y: float, w: float, h: float) -> str:
    """Constructivist Swiss Biometric + MCP Matrix art for flagship card (mi-fitness-mcp-cn)."""
    orange = t["orange"]
    blue = t["blue"]
    ink = t["ink"]
    line = t["rule"]
    op = t["rule_op"]

    mid_y = y + h * 0.49
    parts = [f'<g>']

    # Crisp orthogonal Swiss drafting grid inside art box
    for gx in range(int(x) + 28, int(x + w), 28):
        parts.append(f'<line x1="{gx}" y1="{_f(y)}" x2="{gx}" y2="{_f(y + h)}" stroke="{line}" stroke-opacity="{op * 0.6:.3f}"/>')
    for gy in range(int(y) + 28, int(y + h), 28):
        parts.append(f'<line x1="{_f(x)}" y1="{gy}" x2="{_f(x + w)}" y2="{gy}" stroke="{line}" stroke-opacity="{op * 0.6:.3f}"/>')

    # Background HRV vertical architectural bar cadence
    bars = [18, 28, 42, 22, 64, 92, 46, 26, 36, 54, 30, 20]
    for i, bh in enumerate(bars):
        bx = x + 18 + i * 16
        col = orange if i == 5 else ink
        bop = 0.24 if i == 5 else 0.09
        parts.append(f'<rect x="{_f(bx)}" y="{_f(mid_y - bh / 2)}" width="9" height="{bh}" fill="{col}" fill-opacity="{bop:.2f}"/>')

    # Razor-sharp geometric ECG pulse polyline (angular Swiss technical drafting)
    ecg_d = (
        f"M{_f(x + 12)} {_f(mid_y)} "
        f"L{_f(x + 56)} {_f(mid_y)} "
        f"L{_f(x + 66)} {_f(mid_y - 12)} "
        f"L{_f(x + 76)} {_f(mid_y)} "
        f"L{_f(x + 88)} {_f(mid_y + 18)} "
        f"L{_f(x + 102)} {_f(mid_y - 68)} "
        f"L{_f(x + 116)} {_f(mid_y + 42)} "
        f"L{_f(x + 128)} {_f(mid_y)} "
        f"L{_f(x + 152)} {_f(mid_y)} "
        f"L{_f(x + 166)} {_f(mid_y - 22)} "
        f"L{_f(x + 182)} {_f(mid_y)} "
        f"L{_f(x + 218)} {_f(mid_y)}"
    )
    parts.append(
        f'<path d="{ecg_d}" stroke="{ink}" stroke-width="2.4" stroke-linejoin="miter" fill="none"/>'
        f'<rect x="-4.5" y="-4.5" width="9" height="9" fill="{orange}">'
        f'  <animateMotion dur="3.6s" repeatCount="indefinite" path="{ecg_d}"/>'
        f'</rect>'
    )

    # Orthogonal 3x3 Modular MCP Hub Matrix on right
    mx = x + w - 76
    my = mid_y - 34
    parts.append(
        f'<line x1="{_f(x + 218)}" y1="{_f(mid_y)}" x2="{_f(mx)}" y2="{_f(mid_y)}" stroke="{orange}" stroke-width="1.8" stroke-dasharray="4 3"/>'
    )
    for r in range(3):
        for c in range(3):
            sx = mx + c * 22
            sy = my + r * 22
            if r == 1 and c == 1:
                parts.append(
                    f'<rect x="{_f(sx)}" y="{_f(sy)}" width="16" height="16" fill="{orange}">'
                    f'<animate attributeName="opacity" values="1;0.55;1" dur="2s" repeatCount="indefinite"/></rect>'
                )
            elif (r + c) % 2 == 0:
                parts.append(f'<rect x="{_f(sx)}" y="{_f(sy)}" width="16" height="16" fill="{blue}"/>')
            else:
                parts.append(f'<rect x="{_f(sx)}" y="{_f(sy)}" width="16" height="16" stroke="{ink}" stroke-opacity=".55" stroke-width="1.3"/>')

    parts.append("</g>")
    return "\n".join(parts)


def swiss_dynamic_island_poster(t: dict, x: float, y: float, w: float, h: float) -> str:
    """Bold Full-Bleed Klein Blue Constructivist Dynamic Island Poster."""
    blue = t["blue"]
    orange = t["orange"]
    cx = x + w * 0.5
    cy = y + h * 0.54

    # Concentric crisp white Josef Müller-Brockmann Fresnel optical rings on solid Klein Blue!
    rings = [
        f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{r}" stroke="#FFFFFF" stroke-opacity="{op:.2f}" stroke-width="{sw}" fill="none"/>'
        for r, sw, op in [(152, 1.0, 0.16), (122, 1.0, 0.24), (92, 1.4, 0.34), (62, 1.0, 0.28)]
    ]
    # Horizontal precision optical refraction grid lines
    lines = (
        f'<line x1="{_f(x)}" y1="{_f(cy)}" x2="{_f(x + w)}" y2="{_f(cy)}" stroke="#FFFFFF" stroke-opacity=".22" stroke-width="1"/>'
        f'<line x1="{_f(cx)}" y1="{_f(y)}" x2="{_f(cx)}" y2="{_f(y + h)}" stroke="#FFFFFF" stroke-opacity=".18" stroke-width="1"/>'
    )

    # Morphing Pitch-Black Dynamic Island Capsule (starts EXPANDED at t=0!)
    ew, eh = 286, 52
    cw, ch = 114, 36
    kt = "0;.48;.58;.82;.92;1"
    ks = ";".join([".45 0 .15 1"] * 5)
    vals = lambda a, b: f"{a};{a};{b};{b};{a};{a}"
    anim = lambda attr, a, b: (
        f'<animate attributeName="{attr}" values="{vals(a, b)}" keyTimes="{kt}" dur="8.5s" '
        f'repeatCount="indefinite" calcMode="spline" keySplines="{ks}"/>'
    )
    pill = (
        f'<rect x="{_f(cx - ew / 2)}" y="{_f(cy - eh / 2)}" width="{ew}" height="{eh}" rx="{eh / 2}" '
        f'fill="#070709" stroke="#FFFFFF" stroke-opacity=".35" stroke-width="1.2">'
        + anim("x", cx - ew / 2, cx - cw / 2)
        + anim("y", cy - eh / 2, cy - ch / 2)
        + anim("width", ew, cw)
        + anim("height", eh, ch)
        + anim("rx", eh / 2, ch / 2)
        + "</rect>"
    )

    show_exp = '<animate attributeName="opacity" values="1;1;0;0;1;1" keyTimes="0;.45;.52;.88;.94;1" dur="8.5s" repeatCount="indefinite"/>'
    show_col = '<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.52;.58;.82;.88;1" dur="8.5s" repeatCount="indefinite"/>'

    x0 = cx - ew / 2 + 16
    eq = []
    for i, (lo, hi, d) in enumerate([(8, 22, 0.8), (14, 26, 0.65), (6, 18, 1.0), (11, 24, 0.72), (7, 16, 0.9)]):
        bx = cx + ew / 2 - 22 - (4 - i) * 6.5
        col = orange if i == 1 else "#FFFFFF"
        eq.append(
            f'<rect x="{_f(bx)}" y="{_f(cy - hi / 2)}" width="3.5" height="{hi}" fill="{col}">'
            f'<animate attributeName="height" values="{hi};{lo};{hi}" dur="{d}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{_f(cy - hi / 2)};{_f(cy - lo / 2)};{_f(cy - hi / 2)}" dur="{d}s" repeatCount="indefinite"/></rect>'
        )

    exp_g = (
        f'<g opacity="1">{show_exp}'
        f'  <rect x="{_f(x0)}" y="{_f(cy - 12)}" width="24" height="24" rx="12" fill="{orange}"/>'
        f'  <rect x="{_f(x0 + 36)}" y="{_f(cy - 6)}" width="92" height="5" fill="#FFFFFF"/>'
        f'  <rect x="{_f(x0 + 36)}" y="{_f(cy + 4)}" width="58" height="4" fill="#FFFFFF" fill-opacity=".48"/>'
        f'  <rect x="{_f(x0 + 138)}" y="{_f(cy - 2)}" width="44" height="4" fill="#FFFFFF" fill-opacity=".22"/>'
        f'  <rect x="{_f(x0 + 138)}" y="{_f(cy - 2)}" width="28" height="4" fill="{orange}"/>'
        f'  {"".join(eq)}'
        f'</g>'
    )
    col_g = (
        f'<g opacity="0">{show_col}'
        f'  <circle cx="{_f(cx + 30)}" cy="{_f(cy)}" r="7" fill="#181822" stroke="#FFFFFF" stroke-opacity=".28"/>'
        f'  <circle cx="{_f(cx + 30)}" cy="{_f(cy)}" r="2.8" fill="{blue}"/>'
        f'  <rect x="{_f(cx - 34)}" y="{_f(cy - 3.5)}" width="7" height="7" fill="{orange}"/>'
        f'</g>'
    )

    return (
        f'<clipPath id="di-clip"><rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}"/></clipPath>'
        f'<g clip-path="url(#di-clip)">'
        f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="{blue}"/>'
        f'{"".join(rings)}{lines}{pill}{exp_g}{col_g}'
        f'</g>'
    )


def swiss_card_tavoi(t: dict, x: float, y: float, w: float, h: float) -> str:
    """Bauhaus 2D Dynamic Gated Maze & Optimal Transit Path for ta-voi-dynamic-planning."""
    orange = t["orange"]
    blue = t["blue"]
    ink = t["ink"]
    line = t["rule"]
    op = t["rule_op"]

    # 8x4 crisp architectural maze grid centered inside (x, y, w, h)
    cell = 28
    gx0 = x + (w - 8 * cell) / 2
    gy0 = y + (h - 4 * cell) / 2

    parts = ["<g>"]
    # Subtle background grid
    for c in range(9):
        parts.append(f'<line x1="{_f(gx0 + c * cell)}" y1="{_f(gy0)}" x2="{_f(gx0 + c * cell)}" y2="{_f(gy0 + 4 * cell)}" stroke="{line}" stroke-opacity="{op * 0.65:.2f}"/>')
    for r in range(5):
        parts.append(f'<line x1="{_f(gx0)}" y1="{_f(gy0 + r * cell)}" x2="{_f(gx0 + 8 * cell)}" y2="{_f(gy0 + r * cell)}" stroke="{line}" stroke-opacity="{op * 0.65:.2f}"/>')

    # Solid Bauhaus obstacle wall blocks inside the 8x4 maze
    walls = [(1, 0), (1, 1), (3, 2), (3, 3), (5, 0), (5, 1), (6, 2)]
    for wc, wr in walls:
        parts.append(
            f'<rect x="{_f(gx0 + wc * cell + 2)}" y="{_f(gy0 + wr * cell + 2)}" '
            f'width="{cell - 4}" height="{cell - 4}" fill="{ink}" fill-opacity=".86"/>'
        )

    # Dynamic Gated Passage Bars (animated pulsing Signal Orange gates!)
    gates = [(2, 1, True), (4, 1, False), (6, 1, True)]
    for gc, gr, alt in gates:
        bx = gx0 + gc * cell + 4
        by = gy0 + gr * cell + cell / 2 - 2.5
        parts.append(
            f'<rect x="{_f(bx)}" y="{_f(by)}" width="{cell - 8}" height="5" fill="{orange}">'
            f'<animate attributeName="opacity" values="{"1;0.18;1" if alt else "0.18;1;0.18"}" dur="2.8s" repeatCount="indefinite"/></rect>'
        )

    # Optimal Transit-Aware Path (Klein Blue orthogonal trajectory through maze!)
    pts = [(0, 3), (0, 2), (2, 2), (2, 0), (4, 0), (4, 2), (4, 3), (7, 3), (7, 0)]
    path_d = "M" + " L".join(f"{_f(gx0 + c * cell + cell / 2)} {_f(gy0 + r * cell + cell / 2)}" for c, r in pts)
    parts.append(
        f'<path d="{path_d}" stroke="{blue}" stroke-width="3.2" stroke-linejoin="miter" fill="none"/>'
        # Start marker (bottom-left) & Target bullseye (top-right)
        f'<rect x="{_f(gx0 + cell / 2 - 6)}" y="{_f(gy0 + 3 * cell + cell / 2 - 6)}" width="12" height="12" fill="{blue}"/>'
        f'<circle cx="{_f(gx0 + 7 * cell + cell / 2)}" cy="{_f(gy0 + cell / 2)}" r="8.5" stroke="{orange}" stroke-width="2.4" fill="none"/>'
        f'<circle cx="{_f(gx0 + 7 * cell + cell / 2)}" cy="{_f(gy0 + cell / 2)}" r="3.5" fill="{orange}"/>'
        # Animated planning agent square gliding along optimal path
        f'<rect x="-5" y="-5" width="10" height="10" fill="{orange}">'
        f'  <animateMotion dur="5.2s" repeatCount="indefinite" path="{path_d}"/>'
        f'</rect>'
    )
    parts.append("</g>")
    return "\n".join(parts)


def swiss_card_controller(t: dict, x: float, y: float, w: float, h: float) -> str:
    """Swiss Cross D-Pad + Concentric Acoustic Target Rings for codex-controller."""
    orange = t["orange"]
    blue = t["blue"]
    ink = t["ink"]
    cy = y + h * 0.54
    lx = x + 94
    mx = x + w * 0.52
    rx = x + w - 82

    return (
        f'<g>'
        f'<line x1="{_f(x + 24)}" y1="{_f(cy)}" x2="{_f(x + w - 24)}" y2="{_f(cy)}" stroke="{ink}" stroke-opacity=".14"/>'
        # Left: Iconic Solid Signal Orange Swiss Cross (D-pad homage to Swiss Design!)
        f'<rect x="{_f(lx - 38)}" y="{_f(cy - 38)}" width="76" height="76" stroke="{ink}" stroke-opacity=".28" stroke-width="1.2"/>'
        f'<rect x="{_f(lx - 9)}" y="{_f(cy - 26)}" width="18" height="52" fill="{orange}"/>'
        f'<rect x="{_f(lx - 26)}" y="{_f(cy - 9)}" width="52" height="18" fill="{orange}"/>'
        # Center: Müller-Brockmann concentric voice sonar rings
        f'<circle cx="{_f(mx)}" cy="{_f(cy)}" r="42" stroke="{blue}" stroke-width="1.6" stroke-opacity=".35">'
        f'  <animate attributeName="r" values="28;44;28" dur="3.4s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="{_f(mx)}" cy="{_f(cy)}" r="26" stroke="{blue}" stroke-width="2.4"/>'
        f'<circle cx="{_f(mx)}" cy="{_f(cy)}" r="11" fill="{ink}"/>'
        # Right: Stark Bauhaus 4-node geometric button matrix
        f'<rect x="{_f(rx - 22)}" y="{_f(cy - 22)}" width="18" height="18" fill="{ink}"/>'
        f'<circle cx="{_f(rx + 13)}" cy="{_f(cy - 13)}" r="9" fill="{blue}"/>'
        f'<circle cx="{_f(rx - 13)}" cy="{_f(cy + 13)}" r="9" stroke="{ink}" stroke-width="2"/>'
        f'<rect x="{_f(rx + 4)}" y="{_f(cy + 4)}" width="18" height="18" fill="{orange}"/>'
        f'</g>'
    )


def swiss_card_codechat(t: dict, x: float, y: float, w: float, h: float) -> str:
    """Brutalist Terminal Prompt + Orthogonal Semantic Retrieval Matrix for codechat."""
    orange = t["orange"]
    blue = t["blue"]
    ink = t["ink"]
    cy = y + h * 0.54

    # Left: Bold geometric terminal prompt >_
    tx = x + 46
    prompt = (
        f'<path d="M{_f(tx)} {_f(cy - 24)} L{_f(tx + 32)} {_f(cy)} L{_f(tx)} {_f(cy + 24)}" '
        f'stroke="{ink}" stroke-width="7" stroke-linecap="square" stroke-linejoin="miter" fill="none"/>'
        f'<rect x="{_f(tx + 44)}" y="{_f(cy + 14)}" width="34" height="10" fill="{orange}">'
        f'  <animate attributeName="opacity" values="1;0.15;1" dur="1.2s" repeatCount="indefinite"/>'
        f'</rect>'
    )

    # Right: 4x4 Bauhaus Semantic Vector Matrix with highlighted retrieval matches
    gx0 = x + w - 154
    gy0 = cy - 42
    cells = []
    # Retrieval orthogonal connector lines from prompt to matched nodes
    cells.append(
        f'<path d="M{_f(tx + 90)} {_f(cy)} H{_f(gx0 - 12)} V{_f(gy0 + 8)} H{_f(gx0 + 28)}" '
        f'stroke="{blue}" stroke-width="1.6" fill="none"/>'
        f'<path d="M{_f(gx0 - 12)} {_f(cy)} V{_f(gy0 + 56)} H{_f(gx0 + 52)}" '
        f'stroke="{orange}" stroke-width="1.6" fill="none"/>'
    )
    active_blue = {(0, 1), (1, 3), (3, 1)}
    active_orange = {(2, 2), (1, 1)}
    for r in range(4):
        for c in range(4):
            cx_i = gx0 + c * 24
            cy_i = gy0 + r * 24
            if (r, c) in active_orange:
                cells.append(f'<rect x="{_f(cx_i)}" y="{_f(cy_i)}" width="16" height="16" fill="{orange}"/>')
            elif (r, c) in active_blue:
                cells.append(f'<rect x="{_f(cx_i)}" y="{_f(cy_i)}" width="16" height="16" fill="{blue}"/>')
            else:
                cells.append(f'<rect x="{_f(cx_i)}" y="{_f(cy_i)}" width="16" height="16" fill="{ink}" fill-opacity=".14"/>')

    return f'<g>{prompt}{"".join(cells)}</g>'


def bauhaus_binary_1024(t: dict, x: float, y: float, w: float) -> str:
    """Visual encoding of 2^10 = 1024 (10000000000_2) as an 11-bit Swiss architectural register."""
    orange = t["orange"]
    blue = t["blue"]
    ink = t["ink"]
    rule = t["rule"]
    op = t["rule_op"]

    n_bits = 11  # bit 10 (MSB = 1) down to bit 0 (0)
    gap = 6.0
    bw = (w - gap * (n_bits - 1)) / n_bits
    bh = 22.0
    parts = ["<g>"]
    for i in range(n_bits):
        bx = x + i * (bw + gap)
        if i == 0:
            # Bit 10 = 1 (2^10 = 1024!) — vibrant Signal Orange active register block
            parts.append(
                f'<rect x="{_f(bx)}" y="{_f(y)}" width="{_f(bw)}" height="{_f(bh)}" fill="{orange}"/>'
                f'<rect x="{_f(bx + bw / 2 - 2)}" y="{_f(y + 5)}" width="4" height="{_f(bh - 10)}" fill="#FFFFFF"/>'
            )
        else:
            # Bits 9..0 = 0 — crisp hollow Bauhaus register cells with subtle diagonal/dot center
            parts.append(
                f'<rect x="{_f(bx)}" y="{_f(y)}" width="{_f(bw)}" height="{_f(bh)}" '
                f'stroke="{rule}" stroke-opacity="{op * 1.9:.2f}" stroke-width="1.2" fill="none"/>'
                f'<circle cx="{_f(bx + bw / 2)}" cy="{_f(y + bh / 2)}" r="2" fill="{blue if i == 10 else ink}" fill-opacity="{".85" if i == 10 else ".24"}"/>'
            )
    parts.append("</g>")
    return "".join(parts)


def bauhaus_principle_icon(kind: str, t: dict, x: float, y: float) -> str:
    """Miniature crisp 40x40 Constructivist emblem for each 'How I Build' principle."""
    orange = t["orange"]
    blue = t["blue"]
    ink = t["ink"]
    bg = t["bg"]

    if kind == "local":
        # Concentric local-first vault: Signal Orange data core protected inside nested squares
        return (
            f'<g>'
            f'<rect x="{_f(x)}" y="{_f(y)}" width="38" height="38" stroke="{ink}" stroke-width="2"/>'
            f'<rect x="{_f(x + 7)}" y="{_f(y + 7)}" width="24" height="24" stroke="{ink}" stroke-opacity=".42" stroke-width="1.4"/>'
            f'<rect x="{_f(x + 13)}" y="{_f(y + 13)}" width="12" height="12" fill="{orange}"/>'
            f'</g>'
        )
    if kind == "optics":
        # Real glass refraction prism: offset overlapping Klein Blue + Ink planes with Orange caustic cut
        return (
            f'<g>'
            f'<rect x="{_f(x)}" y="{_f(y + 8)}" width="24" height="30" fill="{blue}"/>'
            f'<rect x="{_f(x + 13)}" y="{_f(y)}" width="25" height="30" fill="{bg}" stroke="{ink}" stroke-width="2"/>'
            f'<rect x="{_f(x + 13)}" y="{_f(y + 8)}" width="11" height="22" fill="{orange}"/>'
            f'</g>'
        )
    # verify: Bauhaus 3x3 experimental grid with optimal diagonal verification vector
    return (
        f'<g>'
        f'<rect x="{_f(x)}" y="{_f(y)}" width="38" height="38" stroke="{ink}" stroke-opacity=".35" stroke-width="1.2"/>'
        f'<line x1="{_f(x + 19)}" y1="{_f(y)}" x2="{_f(x + 19)}" y2="{_f(y + 38)}" stroke="{ink}" stroke-opacity=".28"/>'
        f'<line x1="{_f(x)}" y1="{_f(y + 19)}" x2="{_f(x + 38)}" y2="{_f(y + 19)}" stroke="{ink}" stroke-opacity=".28"/>'
        f'<path d="M{_f(x + 6)} {_f(y + 32)} L{_f(x + 19)} {_f(y + 19)} L{_f(x + 32)} {_f(y + 6)}" stroke="{blue}" stroke-width="2.6" fill="none"/>'
        f'<rect x="{_f(x + 2)}" y="{_f(y + 28)}" width="8" height="8" fill="{ink}"/>'
        f'<rect x="{_f(x + 28)}" y="{_f(y + 2)}" width="8" height="8" fill="{orange}"/>'
        f'</g>'
    )

