"""Procedural mathematical SVG artwork for HUAYUE1024's Lunar Atelier design system.

Every illustration is pure vector mathematics — resolution-independent, dark/light
adaptive, always visible at frame 0 (no opacity:0 entrance traps), and accented
with quiet continuous astronomical or harmonic motion.
"""
from __future__ import annotations

import math


def _f(v: float) -> str:
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def corner_marks(x: float, y: float, w: float, h: float, stroke: str, op: float, size: float = 8) -> str:
    """Delicate architectural registration crosshairs at four interior corners."""
    pts = [(x, y), (x + w, y), (x, y + h), (x + w, y + h)]
    s = size / 2
    segs = []
    for px, py in pts:
        segs.append(f"M{_f(px - s)} {_f(py)}H{_f(px + s)}M{_f(px)} {_f(py - s)}V{_f(py + s)}")
    return f'<path d="{"".join(segs)}" stroke="{stroke}" stroke-opacity="{op:.3f}" stroke-width="1"/>'


def dot_grid(x: float, y: float, w: float, h: float, step: int, fill: str, op: float, pid: str) -> tuple[str, str]:
    """Return (patternDef, rectElement) for a razor-sharp architectural dot grid."""
    pdef = (
        f'<pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<circle cx="1" cy="1" r="0.9" fill="{fill}" fill-opacity="{op:.3f}"/>'
        f'</pattern>'
    )
    rect = f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="url(#{pid})"/>'
    return pdef, rect


def smooth_spline(pts: list[tuple[float, float]], y_max: float) -> str:
    """Convert points into a smooth, baseline-clamped SVG cubic Bezier path (Catmull-Rom)."""
    if not pts:
        return ""
    if len(pts) == 1:
        return f"M{_f(pts[0][0])},{_f(pts[0][1])}"
    d = [f"M{_f(pts[0][0])},{_f(pts[0][1])}"]
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[max(i - 1, 0)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(i + 2, n - 1)]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = min(y_max, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = min(y_max, p2[1] - (p3[1] - p1[1]) / 6.0)
        d.append(f"C{_f(c1x)},{_f(c1y)} {_f(c2x)},{_f(c2y)} {_f(p2[0])},{_f(p2[1])}")
    return "".join(d)


def _ellipse_3d_paths(
    cx: float, cy: float, r: float, tilt_x_deg: float, rot_z_deg: float, steps: int = 120
) -> tuple[str, str]:
    """Project a 3D circle onto 2D, split into back (z < 0) and front (z >= 0) SVG paths."""
    tx = math.radians(tilt_x_deg)
    rz = math.radians(rot_z_deg)
    ct, st = math.cos(tx), math.sin(tx)
    cz, sz = math.cos(rz), math.sin(rz)

    front_runs: list[list[tuple[float, float]]] = []
    back_runs: list[list[tuple[float, float]]] = []
    cur_front: list[tuple[float, float]] = []
    cur_back: list[tuple[float, float]] = []

    for i in range(steps + 1):
        u = 2 * math.pi * i / steps
        x0, y0 = r * math.cos(u), r * math.sin(u)
        # Rotate around X axis
        y1 = y0 * ct
        z1 = y0 * st
        # Rotate around Z axis
        px = cx + x0 * cz - y1 * sz
        py = cy + x0 * sz + y1 * cz
        if z1 >= 0:
            cur_front.append((px, py))
            if cur_back:
                back_runs.append(cur_back)
                cur_back = []
        else:
            cur_back.append((px, py))
            if cur_front:
                front_runs.append(cur_front)
                cur_front = []
    if cur_front:
        front_runs.append(cur_front)
    if cur_back:
        back_runs.append(cur_back)

    def to_d(runs):
        segs = []
        for run in runs:
            if len(run) < 2:
                continue
            segs.append("M" + " L".join(f"{_f(x)} {_f(y)}" for x, y in run))
        return "".join(segs)

    return to_d(back_runs), to_d(front_runs)


def _lissajous_path(cx: float, cy: float, rx: float, ry: float, a: int, b: int, phase: float, steps: int = 160) -> str:
    pts = []
    for i in range(steps + 1):
        u = 2 * math.pi * i / steps
        px = cx + rx * math.sin(a * u + phase)
        py = cy + ry * math.sin(b * u)
        pts.append(f"{_f(px)} {_f(py)}")
    return "M" + " L".join(pts) + " Z"


def lunar_astrolabe(t: dict, cx: float = 958, cy: float = 282) -> tuple[str, str]:
    """Bespoke Hero sculpture: Astronomical armillary, graduated bezel, Lissajous resonance & eclipsed crescent moon.

    Returns (extra_defs, svg_markup).
    """
    gold = t["gold"]
    gold_hi = t["gold_bright"]
    gold_lo = t["gold_deep"]
    jade = t["jade"]
    verm = t["vermilion"]
    line = t["line"]
    is_dark = t["is_dark"]

    extra_defs = f"""
<radialGradient id="lunar-glow" cx="50%" cy="50%" r="50%">
  <stop offset="0%" stop-color="{gold_hi}" stop-opacity="{'.25' if is_dark else '.20'}"/>
  <stop offset="48%" stop-color="{gold}" stop-opacity="{'.085' if is_dark else '.075'}"/>
  <stop offset="100%" stop-color="{gold}" stop-opacity="0"/>
</radialGradient>
<radialGradient id="lunar-jade" cx="50%" cy="50%" r="50%">
  <stop offset="0%" stop-color="{jade}" stop-opacity="{'.15' if is_dark else '.10'}"/>
  <stop offset="100%" stop-color="{jade}" stop-opacity="0"/>
</radialGradient>
<linearGradient id="moon-face" x1="0.15" y1="0.1" x2="0.9" y2="0.9">
  <stop offset="0%" stop-color="{gold_hi}"/>
  <stop offset="55%" stop-color="{gold}"/>
  <stop offset="100%" stop-color="{gold_lo}"/>
</linearGradient>
<clipPath id="moon-clip"><circle cx="{_f(cx)}" cy="{_f(cy)}" r="56"/></clipPath>
"""

    parts: list[str] = []

    # 1. Sculpted localized eclipse corona (strictly centered on astrolabe, zero washout on left copy)
    parts.append(
        f'<g>'
        f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="220" fill="url(#lunar-glow)">'
        f'<animate attributeName="opacity" values="0.82;1;0.82" dur="8s" repeatCount="indefinite"/></circle>'
        f'<circle cx="{_f(cx + 72)}" cy="{_f(cy - 68)}" r="130" fill="url(#lunar-jade)"/>'
        f'</g>'
    )

    # 2. Architectural coordinate crosshairs through astrolabe center
    parts.append(
        f'<g stroke="{line}" stroke-opacity="{t["line_op"] * 0.85:.3f}" stroke-width="0.9">'
        f'<line x1="{_f(cx - 204)}" y1="{_f(cy)}" x2="{_f(cx + 204)}" y2="{_f(cy)}"/>'
        f'<line x1="{_f(cx)}" y1="{_f(cy - 188)}" x2="{_f(cx)}" y2="{_f(cy + 188)}"/>'
        f'<line x1="{_f(cx - 142)}" y1="{_f(cy - 142)}" x2="{_f(cx + 142)}" y2="{_f(cy + 142)}" stroke-dasharray="2 6"/>'
        f'<line x1="{_f(cx + 142)}" y1="{_f(cy - 142)}" x2="{_f(cx - 142)}" y2="{_f(cy + 142)}" stroke-dasharray="2 6"/>'
        f'</g>'
    )

    # 3. Outer watchmaker graduated bezel (r=172) with 72 precision ticks
    r_out = 172.0
    ticks_minor, ticks_major = [], []
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        c, s = math.cos(rad), math.sin(rad)
        if deg % 45 == 0:
            r0, r1 = r_out - 10.5, r_out + 2
            ticks_major.append(f"M{_f(cx + r0 * c)} {_f(cy + r0 * s)}L{_f(cx + r1 * c)} {_f(cy + r1 * s)}")
        elif deg % 15 == 0:
            r0, r1 = r_out - 6.5, r_out
            ticks_minor.append(f"M{_f(cx + r0 * c)} {_f(cy + r0 * s)}L{_f(cx + r1 * c)} {_f(cy + r1 * s)}")
        else:
            r0, r1 = r_out - 3.3, r_out
            ticks_minor.append(f"M{_f(cx + r0 * c)} {_f(cy + r0 * s)}L{_f(cx + r1 * c)} {_f(cy + r1 * s)}")

    parts.append(
        f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r_out)}" stroke="{line}" stroke-opacity="{t["line_op"] * 1.45:.3f}" stroke-width="1"/>'
        f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="140" stroke="{gold}" stroke-opacity="{".30" if is_dark else ".36"}" stroke-width="0.9" stroke-dasharray="3 5"/>'
        f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="102" stroke="{line}" stroke-opacity="{t["line_op"] * 1.25:.3f}" stroke-width="0.9"/>'
        f'<path d="{"".join(ticks_minor)}" stroke="{line}" stroke-opacity="{t["line_op"] * 1.6:.3f}" stroke-width="0.9"/>'
        f'<path d="{"".join(ticks_major)}" stroke="{gold}" stroke-opacity="{".70" if is_dark else ".74"}" stroke-width="1.3"/>'
    )

    # Cardinal tiny engraved diamonds on outer bezel
    diamonds = []
    for deg in (0, 90, 180, 270):
        rad = math.radians(deg)
        dx, dy = cx + (r_out + 7) * math.cos(rad), cy + (r_out + 7) * math.sin(rad)
        diamonds.append(
            f'<polygon points="{_f(dx)},{_f(dy - 2.8)} {_f(dx + 2.8)},{_f(dy)} {_f(dx)},{_f(dy + 2.8)} {_f(dx - 2.8)},{_f(dy)}" '
            f'fill="{gold if deg in (0, 180) else verm}" opacity="{".86" if is_dark else ".84"}"/>'
        )
    parts.append("".join(diamonds))

    # 4. Harmonic Lissajous curve (mathematical resonance field)
    liss1 = _lissajous_path(cx, cy, 124, 98, 3, 2, 0.52)
    liss2 = _lissajous_path(cx, cy, 112, 112, 4, 3, 0.78)
    parts.append(
        f'<path d="{liss1}" stroke="{gold}" stroke-opacity="{".20" if is_dark else ".25"}" stroke-width="0.85" fill="none"/>'
        f'<path d="{liss2}" stroke="{jade}" stroke-opacity="{".16" if is_dark else ".19"}" stroke-width="0.7" fill="none" stroke-dasharray="2 4"/>'
    )

    # 5. Back halves of 3D-projected armillary orbital planes (drawn BEHIND moon)
    eq_back, eq_front = _ellipse_3d_paths(cx, cy, 152, tilt_x_deg=68, rot_z_deg=-26)
    mer_back, mer_front = _ellipse_3d_paths(cx, cy, 130, tilt_x_deg=73, rot_z_deg=38)
    parts.append(
        f'<path d="{eq_back}" stroke="{gold}" stroke-opacity="{".22" if is_dark else ".28"}" stroke-width="1" stroke-dasharray="4 4"/>'
        f'<path d="{mer_back}" stroke="{jade}" stroke-opacity="{".20" if is_dark else ".26"}" stroke-width="0.9" stroke-dasharray="2 4"/>'
    )

    # 6. Centerpiece: The Eclipsed Crescent Moon ("花月 · HUAYUE")
    shadow_x, shadow_y = cx - 19, cy - 9.5
    petal_d = []
    for k in range(8):
        ang = math.radians(k * 45)
        r_in, r_tip = 4.8, 19.5
        px1 = shadow_x + r_in * math.cos(ang - 0.25)
        py1 = shadow_y + r_in * math.sin(ang - 0.25)
        tx = shadow_x + r_tip * math.cos(ang)
        ty = shadow_y + r_tip * math.sin(ang)
        px2 = shadow_x + r_in * math.cos(ang + 0.25)
        py2 = shadow_y + r_in * math.sin(ang + 0.25)
        petal_d.append(f"M{_f(shadow_x)} {_f(shadow_y)}Q{_f(px1)} {_f(py1)} {_f(tx)} {_f(ty)}Q{_f(px2)} {_f(py2)} {_f(shadow_x)} {_f(shadow_y)}")

    parts.append(
        f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="66" stroke="{gold}" stroke-opacity="{".26" if is_dark else ".32"}" stroke-width="0.8" stroke-dasharray="1 4"/>'
        f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="56" fill="url(#moon-face)"/>'
        f'<g clip-path="url(#moon-clip)">'
        f'  <circle cx="{_f(shadow_x)}" cy="{_f(shadow_y)}" r="51" fill="{t["canvas"]}"/>'
        f'  <circle cx="{_f(shadow_x)}" cy="{_f(shadow_y)}" r="51" stroke="{gold}" stroke-opacity="{".22" if is_dark else ".28"}" stroke-width="0.9"/>'
        f'  <path d="{"".join(petal_d)}" stroke="{gold}" stroke-opacity="{".25" if is_dark else ".30"}" stroke-width="0.75" fill="none"/>'
        f'  <circle cx="{_f(shadow_x)}" cy="{_f(shadow_y)}" r="2.8" fill="{gold}" opacity="{".48" if is_dark else ".52"}"/>'
        f'</g>'
        f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="56.2" stroke="{gold_hi if is_dark else gold}" stroke-opacity="{".54" if is_dark else ".46"}" stroke-width="1"/>'
    )

    # 7. Front halves of 3D-projected armillary orbital planes (sweeping IN FRONT of moon!)
    parts.append(
        f'<path d="{eq_front}" stroke="{gold}" stroke-opacity="{".70" if is_dark else ".74"}" stroke-width="1.35"/>'
        f'<path d="{mer_front}" stroke="{jade}" stroke-opacity="{".50" if is_dark else ".56"}" stroke-width="1.05"/>'
    )

    # 8. Living celestial orbital satellites (always visible at t=0, smooth slow continuous motion)
    parts.append(
        f'<g>'
        f'  <animateTransform attributeName="transform" type="rotate" from="38 {_f(cx)} {_f(cy)}" to="398 {_f(cx)} {_f(cy)}" dur="62s" repeatCount="indefinite"/>'
        f'  <circle cx="{_f(cx + 140)}" cy="{_f(cy)}" r="7.5" stroke="{gold}" stroke-opacity=".55" stroke-width="1"/>'
        f'  <circle cx="{_f(cx + 140)}" cy="{_f(cy)}" r="3.4" fill="{gold_hi if is_dark else gold}"/>'
        f'</g>'
        f'<g>'
        f'  <animateTransform attributeName="transform" type="rotate" from="215 {_f(cx)} {_f(cy)}" to="-145 {_f(cx)} {_f(cy)}" dur="92s" repeatCount="indefinite"/>'
        f'  <circle cx="{_f(cx + 172)}" cy="{_f(cy)}" r="3.2" fill="{verm}"/>'
        f'  <circle cx="{_f(cx + 172)}" cy="{_f(cy)}" r="6.5" stroke="{verm}" stroke-opacity=".42" stroke-width="0.9"/>'
        f'</g>'
        f'<g>'
        f'  <animateTransform attributeName="transform" type="rotate" from="120 {_f(cx)} {_f(cy)}" to="480 {_f(cx)} {_f(cy)}" dur="44s" repeatCount="indefinite"/>'
        f'  <circle cx="{_f(cx + 102)}" cy="{_f(cy)}" r="2.5" fill="{jade}"/>'
        f'</g>'
    )

    return extra_defs, "\n".join(parts)


def vermilion_seal(t: dict, glyph_path_hua: str, glyph_path_yue: str, x: float, y: float, w: float = 26, h: float = 26) -> str:
    """Modernist cinnabar artist chop ('花月') framed in an engraved vermilion seal."""
    verm = t["vermilion"]
    ink = "#FAF6EE"
    return (
        f'<g>'
        f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="4.5" fill="{verm}"/>'
        f'<rect x="{_f(x + 2.2)}" y="{_f(y + 2.2)}" width="{_f(w - 4.4)}" height="{_f(h - 4.4)}" rx="2.8" '
        f'stroke="{ink}" stroke-opacity=".55" stroke-width="0.8"/>'
        f'{glyph_path_hua}{glyph_path_yue}'
        f'</g>'
    )


# ───────────────────────────────────────────────────────────── Project Card Specimens
def specimen_mi_fitness(t: dict, accent: str, x: float, y: float, w: float, h: float) -> str:
    """Biometric sleep waves + live animated ECG pulse trace feeding an isometric MCP hub."""
    mid_y = y + h * 0.56
    is_dark = t["is_dark"]
    line = t["line"]

    # Smooth sleep-stage background harmonic waves
    w1_pts, w2_pts = [], []
    for i in range(42):
        px = x + 18 + (w - 170) * i / 41
        u = i / 41 * 2 * math.pi
        w1_pts.append((px, mid_y + 20 * math.sin(u * 1.5) - 6))
        w2_pts.append((px, mid_y + 13 * math.cos(u * 2.2 + 0.8) + 8))
    wave1 = smooth_spline(w1_pts, y + h - 8)
    wave2 = smooth_spline(w2_pts, y + h - 8)

    # Crisp precision ECG trace (P -> QRS -> T -> second beat)
    ecg_d = (
        f"M{_f(x + 24)} {_f(mid_y)} "
        f"L{_f(x + 68)} {_f(mid_y)} "
        f"Q{_f(x + 76)} {_f(mid_y - 10)} {_f(x + 84)} {_f(mid_y)} "
        f"L{_f(x + 98)} {_f(mid_y)} "
        f"L{_f(x + 106)} {_f(mid_y + 11)} "
        f"L{_f(x + 118)} {_f(mid_y - 38)} "
        f"L{_f(x + 130)} {_f(mid_y + 24)} "
        f"L{_f(x + 140)} {_f(mid_y)} "
        f"L{_f(x + 154)} {_f(mid_y)} "
        f"Q{_f(x + 168)} {_f(mid_y - 15)} {_f(x + 184)} {_f(mid_y)} "
        f"L{_f(x + 236)} {_f(mid_y)} "
        f"Q{_f(x + 244)} {_f(mid_y - 9)} {_f(x + 252)} {_f(mid_y)} "
        f"L{_f(x + 266)} {_f(mid_y)} "
        f"L{_f(x + 273)} {_f(mid_y + 9)} "
        f"L{_f(x + 284)} {_f(mid_y - 32)} "
        f"L{_f(x + 295)} {_f(mid_y + 20)} "
        f"L{_f(x + 305)} {_f(mid_y)} "
        f"L{_f(x + 322)} {_f(mid_y)} "
        f"Q{_f(x + 334)} {_f(mid_y - 12)} {_f(x + 348)} {_f(mid_y)} "
        f"L{_f(x + 388)} {_f(mid_y)}"
    )

    # Isometric hexagonal MCP hub on right
    hx, hy = x + w - 98, y + h * 0.52
    def hex_pts(rad: float) -> str:
        return " ".join(
            f"{_f(hx + rad * math.cos(math.radians(60 * k - 30)))},{_f(hy + rad * math.sin(math.radians(60 * k - 30)))}"
            for k in range(6)
        )

    # Branching circuit traces connecting ECG output to MCP node + 3 endpoint ports
    traces = (
        f'<path d="M{_f(x + 388)} {_f(mid_y)} H{_f(hx - 32)}" stroke="{accent}" stroke-opacity=".55" stroke-width="1.2" stroke-dasharray="3 3"/>'
        f'<path d="M{_f(hx)} {_f(hy - 30)} V{_f(y + 22)} H{_f(hx + 44)}" stroke="{line}" stroke-opacity="{t["line_op"] * 2.2:.2f}" stroke-width="1"/>'
        f'<path d="M{_f(hx)} {_f(hy + 30)} V{_f(y + h - 22)} H{_f(hx + 44)}" stroke="{line}" stroke-opacity="{t["line_op"] * 2.2:.2f}" stroke-width="1"/>'
        f'<circle cx="{_f(hx + 44)}" cy="{_f(y + 22)}" r="2.8" fill="{t["gold"]}"/>'
        f'<circle cx="{_f(hx + 44)}" cy="{_f(y + h - 22)}" r="2.8" fill="{t["jade"]}"/>'
    )

    return (
        f'<g>'
        f'<line x1="{_f(x + 18)}" y1="{_f(mid_y)}" x2="{_f(x + w - 18)}" y2="{_f(mid_y)}" stroke="{line}" stroke-opacity="{t["line_op"] * 0.9:.3f}" stroke-dasharray="2 5"/>'
        f'<path d="{wave1}" stroke="{accent}" stroke-opacity="{".22" if is_dark else ".25"}" stroke-width="1.1"/>'
        f'<path d="{wave2}" stroke="{t["gold"]}" stroke-opacity="{".18" if is_dark else ".22"}" stroke-width="0.95"/>'
        f'<path id="ecg-path" d="{ecg_d}" stroke="{accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" opacity=".92"/>'
        f'<circle r="3.8" fill="{t["gold_bright"] if is_dark else accent}">'
        f'  <animateMotion dur="4.2s" repeatCount="indefinite" path="{ecg_d}"/>'
        f'</circle>'
        f'<circle r="8" fill="{accent}" opacity=".28">'
        f'  <animateMotion dur="4.2s" repeatCount="indefinite" path="{ecg_d}"/>'
        f'</circle>'
        f'{traces}'
        f'<polygon points="{hex_pts(32)}" stroke="{accent}" stroke-opacity=".35" stroke-width="1" fill="{accent}" fill-opacity="{".06" if is_dark else ".08"}"/>'
        f'<polygon points="{hex_pts(20)}" stroke="{accent}" stroke-opacity=".82" stroke-width="1.4" fill="{t["inset"]}"/>'
        f'<circle cx="{_f(hx)}" cy="{_f(hy)}" r="5" fill="{accent}">'
        f'  <animate attributeName="r" values="4.2;6.2;4.2" dur="2.2s" repeatCount="indefinite"/>'
        f'  <animate attributeName="opacity" values="1;0.65;1" dur="2.2s" repeatCount="indefinite"/>'
        f'</circle>'
        f'</g>'
    )


def specimen_dynamic_island(t: dict, accent: str, x: float, y: float, w: float, h: float) -> str:
    """Concentric optical Fresnel Liquid Glass refraction framing a live morphing Dynamic Island."""
    cx, cy = x + w * 0.5, y + h * 0.54
    is_dark = t["is_dark"]
    gold = t["gold"]

    # Optical Fresnel lens refraction arcs behind the island
    rings = []
    for r, op, dash in [(46, 0.28, ""), (68, 0.22, "3 5"), (94, 0.16, ""), (126, 0.11, "2 6")]:
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        rings.append(
            f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(r * 1.9)}" ry="{_f(r * 0.58)}" '
            f'stroke="{accent}" stroke-opacity="{op:.2f}" stroke-width="1"{d_attr}/>'
        )

    # Dynamic Island morphs smoothly starting EXPANDED at t=0 (so static capture looks glorious!),
    # collapses gently to resting camera-lens pill mid-cycle, and re-expands.
    ew, eh = 312, 48
    cw, ch = 122, 34
    kt = "0;.46;.56;.82;.92;1"
    ks = ";".join([".45 0 .15 1"] * 5)
    vals = lambda a, b: f"{a};{a};{b};{b};{a};{a}"
    anim = lambda attr, a, b: (
        f'<animate attributeName="{attr}" values="{vals(a, b)}" keyTimes="{kt}" dur="9s" '
        f'repeatCount="indefinite" calcMode="spline" keySplines="{ks}"/>'
    )

    pill_bg = "#07070A"
    pill_rim = "#FFFFFF" if is_dark else "#171512"
    pill = (
        f'<rect x="{_f(cx - ew / 2)}" y="{_f(cy - eh / 2)}" width="{ew}" height="{eh}" rx="{eh / 2}" '
        f'fill="{pill_bg}" stroke="{pill_rim}" stroke-opacity="{".22" if is_dark else ".18"}" stroke-width="1.2">'
        + anim("x", cx - ew / 2, cx - cw / 2)
        + anim("y", cy - eh / 2, cy - ch / 2)
        + anim("width", ew, cw)
        + anim("height", eh, ch)
        + anim("rx", eh / 2, ch / 2)
        + "</rect>"
    )

    # Top liquid-glass specular rim arc
    rim_glint = (
        f'<line x1="{_f(cx - 56)}" y1="{_f(cy - eh / 2 + 1.5)}" x2="{_f(cx + 56)}" y2="{_f(cy - eh / 2 + 1.5)}" '
        f'stroke="{accent}" stroke-opacity=".55" stroke-width="1.2" stroke-linecap="round">'
        f'<animate attributeName="opacity" values="0.7;0.7;0.15;0.15;0.7;0.7" keyTimes="{kt}" dur="9s" repeatCount="indefinite"/>'
        f'</line>'
    )

    # Expanded content (visible at t=0!)
    show_exp = f'<animate attributeName="opacity" values="1;1;0;0;1;1" keyTimes="0;.44;.50;.88;.94;1" dur="9s" repeatCount="indefinite"/>'
    show_col = f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.50;.56;.82;.88;1" dur="9s" repeatCount="indefinite"/>'

    x0 = cx - ew / 2 + 18
    # Glass album/module tile + progress indicators + live 5-bar harmonic equalizer
    eq_bars = []
    for i, (lo, hi, d) in enumerate([(7, 19, 0.85), (12, 24, 0.68), (5, 16, 1.05), (10, 22, 0.76), (6, 15, 0.94)]):
        bx = cx + ew / 2 - 22 - (4 - i) * 7
        col = accent if i % 2 == 0 else gold
        eq_bars.append(
            f'<rect x="{_f(bx)}" y="{_f(cy - hi / 2)}" width="3.2" height="{hi}" rx="1.6" fill="{col}">'
            f'<animate attributeName="height" values="{hi};{lo};{hi}" dur="{d}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{_f(cy - hi / 2)};{_f(cy - lo / 2)};{_f(cy - hi / 2)}" dur="{d}s" repeatCount="indefinite"/>'
            f'</rect>'
        )

    exp_group = (
        f'<g opacity="1">{show_exp}'
        f'  <rect x="{_f(x0)}" y="{_f(cy - 13)}" width="26" height="26" rx="8" fill="{accent}" fill-opacity=".22" stroke="{accent}" stroke-opacity=".7" stroke-width="1"/>'
        f'  <circle cx="{_f(x0 + 13)}" cy="{_f(cy)}" r="4.5" fill="{accent}"/>'
        f'  <rect x="{_f(x0 + 38)}" y="{_f(cy - 7)}" width="94" height="5" rx="2.5" fill="#F3EFE6" fill-opacity=".86"/>'
        f'  <rect x="{_f(x0 + 38)}" y="{_f(cy + 3)}" width="62" height="4" rx="2" fill="#969084" fill-opacity=".68"/>'
        f'  <rect x="{_f(x0 + 144)}" y="{_f(cy - 2)}" width="54" height="4" rx="2" fill="#FFFFFF" fill-opacity=".14"/>'
        f'  <rect x="{_f(x0 + 144)}" y="{_f(cy - 2)}" width="34" height="4" rx="2" fill="{accent}"/>'
        f'  {"".join(eq_bars)}'
        f'</g>'
    )

    col_group = (
        f'<g opacity="0">{show_col}'
        f'  <circle cx="{_f(cx + 34)}" cy="{_f(cy)}" r="7.5" fill="#16161F" stroke="#2D2D3F" stroke-width="1"/>'
        f'  <circle cx="{_f(cx + 34)}" cy="{_f(cy)}" r="3.4" fill="#2A2B5E"/>'
        f'  <circle cx="{_f(cx + 35.6)}" cy="{_f(cy - 1.4)}" r="1.2" fill="#A78BFA"/>'
        f'  <circle cx="{_f(cx - 34)}" cy="{_f(cy)}" r="3" fill="{t["jade"]}"/>'
        f'</g>'
    )

    return f'<g>{"".join(rings)}{pill}{rim_glint}{exp_group}{col_group}</g>'


def specimen_codex_controller(t: dict, accent: str, x: float, y: float, w: float, h: float) -> str:
    """Orthographic Gamepad Chassis Blueprint + Spatial Voice Acoustic Waveforms."""
    cy = y + h * 0.53
    lx = x + 132
    mx = x + w * 0.50
    rx = x + w - 132
    line = t["line"]
    gold = t["gold"]
    is_dark = t["is_dark"]

    # Architectural orthographic controller silhouette drafting outline
    chassis = (
        f'<path d="M{_f(lx - 46)} {_f(cy - 22)} '
        f'C{_f(lx - 22)} {_f(cy - 44)} {_f(lx + 46)} {_f(cy - 44)} {_f(mx - 42)} {_f(cy - 34)} '
        f'L{_f(mx + 42)} {_f(cy - 34)} '
        f'C{_f(rx - 46)} {_f(cy - 44)} {_f(rx + 22)} {_f(cy - 44)} {_f(rx + 46)} {_f(cy - 22)} '
        f'C{_f(rx + 60)} {_f(cy + 4)} {_f(rx + 56)} {_f(cy + 44)} {_f(rx + 24)} {_f(cy + 48)} '
        f'C{_f(rx - 6)} {_f(cy + 50)} {_f(rx - 22)} {_f(cy + 26)} {_f(mx + 44)} {_f(cy + 26)} '
        f'L{_f(mx - 44)} {_f(cy + 26)} '
        f'C{_f(lx + 22)} {_f(cy + 26)} {_f(lx + 6)} {_f(cy + 50)} {_f(lx - 24)} {_f(cy + 48)} '
        f'C{_f(lx - 56)} {_f(cy + 44)} {_f(lx - 60)} {_f(cy + 4)} {_f(lx - 46)} {_f(cy - 22)} Z" '
        f'fill="{accent}" fill-opacity="{".035" if is_dark else ".045"}" '
        f'stroke="{line}" stroke-opacity="{t["line_op"] * 1.75:.2f}" stroke-width="1"/>'
        f'<path d="M{_f(lx - 28)} {_f(cy - 44)} Q{_f(lx)} {_f(cy - 52)} {_f(lx + 28)} {_f(cy - 44)}" '
        f'stroke="{accent}" stroke-opacity=".42" stroke-width="1.3" stroke-linecap="round"/>'
        f'<path d="M{_f(rx - 28)} {_f(cy - 44)} Q{_f(rx)} {_f(cy - 52)} {_f(rx + 28)} {_f(cy - 44)}" '
        f'stroke="{accent}" stroke-opacity=".42" stroke-width="1.3" stroke-linecap="round"/>'
    )

    # Subtle voice-spectrum wave threading cleanly through the center axis
    wv_pts = []
    for i in range(33):
        u = i / 32.0
        px = (lx + 42) + ((rx - 42) - (lx + 42)) * u
        env = math.sin(u * math.pi) ** 1.4
        py = cy + 16 * env * math.sin(u * 6 * math.pi)
        wv_pts.append((px, py))
    voice_wave = (
        f'<path d="{smooth_spline(wv_pts, y + h - 8)}" stroke="{accent}" '
        f'stroke-opacity="{".34" if is_dark else ".38"}" stroke-width="1.15" fill="none"/>'
    )

    # Left: Calibrated polar joystick reticle + machined D-pad cross
    lticks = []
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        lticks.append(
            f"M{_f(lx + 29 * math.cos(rad))} {_f(cy + 29 * math.sin(rad))}"
            f"L{_f(lx + 34 * math.cos(rad))} {_f(cy + 34 * math.sin(rad))}"
        )
    dpad = (
        f'<circle cx="{_f(lx)}" cy="{_f(cy)}" r="34" stroke="{line}" stroke-opacity="{t["line_op"] * 1.9:.2f}" stroke-width="0.95" stroke-dasharray="3 4"/>'
        f'<path d="{"".join(lticks)}" stroke="{accent}" stroke-opacity=".48" stroke-width="1"/>'
        f'<path d="M{_f(lx - 5.5)} {_f(cy - 18)} H{_f(lx + 5.5)} V{_f(cy - 5.5)} H{_f(lx + 18)} V{_f(cy + 5.5)} '
        f'H{_f(lx + 5.5)} V{_f(cy + 18)} H{_f(lx - 5.5)} V{_f(cy + 5.5)} H{_f(lx - 18)} V{_f(cy - 5.5)} H{_f(lx - 5.5)} Z" '
        f'fill="{accent}" fill-opacity=".16" stroke="{accent}" stroke-width="1.35" stroke-linejoin="round"/>'
        f'<circle cx="{_f(lx)}" cy="{_f(cy)}" r="2.8" fill="{accent}"/>'
    )

    # Center: Spatial voice acoustic sonar core (continuous breathing ripples)
    sonar = (
        f'<line x1="{_f(lx + 38)}" y1="{_f(cy)}" x2="{_f(rx - 38)}" y2="{_f(cy)}" stroke="{line}" stroke-opacity="{t["line_op"] * 1.4:.2f}" stroke-dasharray="2 4"/>'
        f'<circle cx="{_f(mx)}" cy="{_f(cy)}" r="34" stroke="{accent}" stroke-opacity=".22" stroke-width="1">'
        f'  <animate attributeName="r" values="20;36;20" dur="3.8s" repeatCount="indefinite"/>'
        f'  <animate attributeName="stroke-opacity" values="0.40;0.10;0.40" dur="3.8s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="{_f(mx)}" cy="{_f(cy)}" r="21" stroke="{gold}" stroke-opacity=".42" stroke-width="1">'
        f'  <animate attributeName="r" values="14;25;14" dur="3.8s" begin="-1.3s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="{_f(mx)}" cy="{_f(cy)}" r="9.5" fill="{accent}" fill-opacity=".22" stroke="{accent}" stroke-width="1.4"/>'
        f'<circle cx="{_f(mx)}" cy="{_f(cy)}" r="3.5" fill="{accent}"/>'
    )

    # Right: Diamond action cluster + spatial vector reticle
    btns = [(rx, cy - 16, gold), (rx + 16, cy, accent), (rx, cy + 16, accent), (rx - 16, cy, line)]
    btn_svg = [
        f'<circle cx="{_f(rx)}" cy="{_f(cy)}" r="34" stroke="{line}" stroke-opacity="{t["line_op"] * 1.9:.2f}" stroke-width="0.95"/>',
        f'<polygon points="{_f(rx)},{_f(cy - 16)} {_f(rx + 16)},{_f(cy)} {_f(rx)},{_f(cy + 16)} {_f(rx - 16)},{_f(cy)}" '
        f'stroke="{accent}" stroke-opacity=".40" stroke-width="1" fill="none"/>',
    ]
    for bx, by, col in btns:
        btn_svg.append(
            f'<circle cx="{_f(bx)}" cy="{_f(by)}" r="5.2" fill="{t["inset"]}" stroke="{col}" stroke-width="1.35"/>'
            f'<circle cx="{_f(bx)}" cy="{_f(by)}" r="1.9" fill="{col}"/>'
        )

    return f'<g>{chassis}{voice_wave}{dpad}{sonar}{"".join(btn_svg)}</g>'


def specimen_codechat(t: dict, accent: str, x: float, y: float, w: float, h: float) -> str:
    """Minimalist Terminal Frame streaming retrieval rays into a Semantic Vector Constellation."""
    is_dark = t["is_dark"]
    line = t["line"]
    gold = t["gold"]

    # Left: Refined terminal frame
    tx, ty, tw, th = x + 36, y + 28, 188, 72
    term = (
        f'<rect x="{_f(tx)}" y="{_f(ty)}" width="{tw}" height="{th}" rx="9" '
        f'fill="{t["surface"]}" stroke="{line}" stroke-opacity="{t["border_op"] * 1.2:.2f}" stroke-width="1.1"/>'
        f'<line x1="{_f(tx)}" y1="{_f(ty + 18)}" x2="{_f(tx + tw)}" y2="{_f(ty + 18)}" stroke="{line}" stroke-opacity="{t["line_op"] * 1.3:.2f}"/>'
        f'<circle cx="{_f(tx + 12)}" cy="{_f(ty + 9)}" r="2.4" fill="{t["vermilion"]}" opacity=".75"/>'
        f'<circle cx="{_f(tx + 21)}" cy="{_f(ty + 9)}" r="2.4" fill="{gold}" opacity=".75"/>'
        f'<circle cx="{_f(tx + 30)}" cy="{_f(ty + 9)}" r="2.4" fill="{t["jade"]}" opacity=".75"/>'
        # Prompt chevron + blinking cursor + minimal code rhythm bars
        f'<path d="M{_f(tx + 14)} {_f(ty + 31)} L{_f(tx + 21)} {_f(ty + 36)} L{_f(tx + 14)} {_f(ty + 41)}" '
        f'stroke="{accent}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<rect x="{_f(tx + 28)}" y="{_f(ty + 33.5)}" width="58" height="4.5" rx="2.2" fill="{t["ink"]}" fill-opacity=".75"/>'
        f'<rect x="{_f(tx + 92)}" y="{_f(ty + 30.5)}" width="5.5" height="10.5" rx="1.2" fill="{accent}">'
        f'  <animate attributeName="opacity" values="1;0.2;1" dur="1.3s" repeatCount="indefinite"/>'
        f'</rect>'
        f'<rect x="{_f(tx + 14)}" y="{_f(ty + 52)}" width="96" height="3.8" rx="1.9" fill="{line}" fill-opacity=".22"/>'
        f'<rect x="{_f(tx + 118)}" y="{_f(ty + 52)}" width="44" height="3.8" rx="1.9" fill="{accent}" fill-opacity=".45"/>'
    )

    # Right: Semantic Embedding Constellation (10 curated nodes + triangulation + retrieval rays)
    ox, oy = x + w - 164, y + h * 0.52
    nodes = [
        (ox - 54, oy - 24, False),
        (ox - 12, oy - 34, True),   # top match
        (ox + 38, oy - 26, False),
        (ox + 72, oy - 4, False),
        (ox + 44, oy + 26, True),   # match
        (ox - 4, oy + 32, False),
        (ox - 46, oy + 22, False),
        (ox + 8, oy - 2, True),     # center golden focus
    ]
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 0), (0, 7), (1, 7), (2, 7), (4, 7), (5, 7), (6, 7)]

    # Retrieval vectors streaming from terminal to matched constellation nodes
    rays = []
    for idx in (1, 7, 4):
        nx, ny, _ = nodes[idx]
        rays.append(
            f'<path d="M{_f(tx + tw)} {_f(ty + 36)} C{_f(tx + tw + 48)} {_f(ty + 36)} {_f(nx - 52)} {_f(ny)} {_f(nx)} {_f(ny)}" '
            f'stroke="{accent}" stroke-opacity="{".36" if is_dark else ".42"}" stroke-width="1.1" stroke-dasharray="3 4"/>'
        )

    mesh = [
        f'<line x1="{_f(nodes[a][0])}" y1="{_f(nodes[a][1])}" x2="{_f(nodes[b][0])}" y2="{_f(nodes[b][1])}" '
        f'stroke="{accent if (nodes[a][2] and nodes[b][2]) else line}" '
        f'stroke-opacity="{".48" if (nodes[a][2] and nodes[b][2]) else f"{t["line_op"] * 2.1:.2f}"}" stroke-width="1"/>'
        for a, b in edges
    ]

    pts_svg = []
    for idx, (nx, ny, hi) in enumerate(nodes):
        if hi:
            col = gold if idx == 7 else accent
            pts_svg.append(
                f'<circle cx="{_f(nx)}" cy="{_f(ny)}" r="8.5" stroke="{col}" stroke-opacity=".35" stroke-width="1">'
                f'  <animate attributeName="r" values="7;10.5;7" dur="{3.2 + idx * 0.3:.1f}s" repeatCount="indefinite"/>'
                f'</circle>'
                f'<circle cx="{_f(nx)}" cy="{_f(ny)}" r="3.6" fill="{col}"/>'
            )
        else:
            pts_svg.append(f'<circle cx="{_f(nx)}" cy="{_f(ny)}" r="2.4" fill="{line}" fill-opacity=".42"/>')

    return f'<g>{term}{"".join(rays)}{"".join(mesh)}{"".join(pts_svg)}</g>'


def craft_compass(t: dict, cx: float, cy: float) -> str:
    """4-Axis Architectural Craft Compass for the Instruments / Toolkit plate."""
    gold = t["gold"]
    jade = t["jade"]
    verm = t["vermilion"]
    line = t["line"]
    is_dark = t["is_dark"]

    # Outer graduated bezel ticks
    r_outer = 96.0
    ticks = []
    for deg in range(0, 360, 10):
        rad = math.radians(deg)
        c, s = math.cos(rad), math.sin(rad)
        r0 = r_outer - (8 if deg % 90 == 0 else 4.5 if deg % 30 == 0 else 2.5)
        ticks.append(f"M{_f(cx + r0 * c)} {_f(cy + r0 * s)}L{_f(cx + r_outer * c)} {_f(cy + r_outer * s)}")

    # 4-axis capability polygon (North: Local AI 0.92, East: Systems 0.84, South: Research 0.76, West: Desktop UX 0.88)
    poly_pts = [
        (cx, cy - r_outer * 0.86),
        (cx + r_outer * 0.78, cy),
        (cx, cy + r_outer * 0.72),
        (cx - r_outer * 0.82, cy),
    ]
    poly_str = " ".join(f"{_f(px)},{_f(py)}" for px, py in poly_pts)

    return (
        f'<g>'
        f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r_outer)}" stroke="{line}" stroke-opacity="{t["line_op"] * 1.55:.3f}" stroke-width="1"/>'
        f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="66" stroke="{line}" stroke-opacity="{t["line_op"] * 1.05:.3f}" stroke-dasharray="2 5"/>'
        f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="36" stroke="{line}" stroke-opacity="{t["line_op"] * 1.05:.3f}"/>'
        f'<path d="{"".join(ticks)}" stroke="{line}" stroke-opacity="{t["line_op"] * 1.7:.3f}" stroke-width="0.9"/>'
        f'<line x1="{_f(cx - r_outer - 8)}" y1="{_f(cy)}" x2="{_f(cx + r_outer + 8)}" y2="{_f(cy)}" stroke="{line}" stroke-opacity="{t["line_op"] * 1.1:.3f}"/>'
        f'<line x1="{_f(cx)}" y1="{_f(cy - r_outer - 8)}" x2="{_f(cx)}" y2="{_f(cy + r_outer + 8)}" stroke="{line}" stroke-opacity="{t["line_op"] * 1.1:.3f}"/>'
        f'<polygon points="{poly_str}" fill="{gold}" fill-opacity="{".13" if is_dark else ".15"}" stroke="{gold}" stroke-width="1.45" stroke-linejoin="round"/>'
        # Axis vertices
        f'<circle cx="{_f(poly_pts[0][0])}" cy="{_f(poly_pts[0][1])}" r="4" fill="{gold}"/>'
        f'<circle cx="{_f(poly_pts[1][0])}" cy="{_f(poly_pts[1][1])}" r="3.6" fill="{jade}"/>'
        f'<circle cx="{_f(poly_pts[2][0])}" cy="{_f(poly_pts[2][1])}" r="3.6" fill="{verm}"/>'
        f'<circle cx="{_f(poly_pts[3][0])}" cy="{_f(poly_pts[3][1])}" r="3.6" fill="{gold}"/>'
        # Gentle sweeping radar meridian
        f'<g>'
        f'  <animateTransform attributeName="transform" type="rotate" from="0 {_f(cx)} {_f(cy)}" to="360 {_f(cx)} {_f(cy)}" dur="48s" repeatCount="indefinite"/>'
        f'  <line x1="{_f(cx)}" y1="{_f(cy)}" x2="{_f(cx)}" y2="{_f(cy - r_outer)}" stroke="{gold}" stroke-opacity=".42" stroke-width="1"/>'
        f'  <circle cx="{_f(cx)}" cy="{_f(cy - r_outer)}" r="2.6" fill="{gold}"/>'
        f'</g>'
        f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="3.2" fill="{t["surface"]}" stroke="{gold}" stroke-width="1.3"/>'
        f'</g>'
    )


def lunar_phases_emblem(t: dict, cx: float, cy: float) -> str:
    """Five-phase architectural lunar cycle emblem for the colophon footer."""
    gold = t["gold"]
    gold_hi = t["gold_bright"]
    line = t["line"]
    r = 10.5
    sp = 42.0
    is_dark = t["is_dark"]

    # 5 phases: waning crescent, last quarter, radiant full moon, first quarter, waxing crescent
    out = [
        f'<line x1="{_f(cx - 180)}" y1="{_f(cy)}" x2="{_f(cx - 108)}" y2="{_f(cy)}" stroke="{line}" stroke-opacity="{t["line_op"] * 1.4:.3f}"/>',
        f'<line x1="{_f(cx + 108)}" y1="{_f(cy)}" x2="{_f(cx + 180)}" y2="{_f(cy)}" stroke="{line}" stroke-opacity="{t["line_op"] * 1.4:.3f}"/>',
    ]

    # Leftmost waning crescent
    x1 = cx - 2 * sp
    out.append(
        f'<circle cx="{_f(x1)}" cy="{_f(cy)}" r="{r}" stroke="{gold}" stroke-opacity=".55" stroke-width="1"/>'
        f'<path d="M{_f(x1)} {_f(cy - r)} A{r} {r} 0 1 0 {_f(x1)} {_f(cy + r)} A{r * 0.62:.1f} {r} 0 1 1 {_f(x1)} {_f(cy - r)} Z" fill="{gold}" fill-opacity=".68"/>'
    )

    # Left-inner half moon
    x2 = cx - sp
    out.append(
        f'<circle cx="{_f(x2)}" cy="{_f(cy)}" r="{r}" stroke="{gold}" stroke-opacity=".65" stroke-width="1"/>'
        f'<path d="M{_f(x2)} {_f(cy - r)} A{r} {r} 0 1 0 {_f(x2)} {_f(cy + r)} Z" fill="{gold}" fill-opacity=".82"/>'
    )

    # Center radiant full moon with orbital halo
    out.append(
        f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{r + 6.5}" stroke="{gold}" stroke-opacity=".35" stroke-width="0.9" stroke-dasharray="2 3"/>'
        f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{r}" fill="{gold_hi if is_dark else gold}"/>'
    )

    # Right-inner half moon
    x4 = cx + sp
    out.append(
        f'<circle cx="{_f(x4)}" cy="{_f(cy)}" r="{r}" stroke="{gold}" stroke-opacity=".65" stroke-width="1"/>'
        f'<path d="M{_f(x4)} {_f(cy - r)} A{r} {r} 0 1 1 {_f(x4)} {_f(cy + r)} Z" fill="{gold}" fill-opacity=".82"/>'
    )

    # Rightmost waxing crescent
    x5 = cx + 2 * sp
    out.append(
        f'<circle cx="{_f(x5)}" cy="{_f(cy)}" r="{r}" stroke="{gold}" stroke-opacity=".55" stroke-width="1"/>'
        f'<path d="M{_f(x5)} {_f(cy - r)} A{r} {r} 0 1 1 {_f(x5)} {_f(cy + r)} A{r * 0.62:.1f} {r} 0 1 0 {_f(x5)} {_f(cy - r)} Z" fill="{gold}" fill-opacity=".68"/>'
    )

    return f'<g>{"".join(out)}</g>'
