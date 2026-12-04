"""Reproduce the axial thermal-conductivity analysis from the logged temperatures.

Plain Python 3, standard library only (no numpy or matplotlib needed):

    python analysis/analyse.py

Reads data/temperatures_logged.csv, applies the one documented correction,
prints the gradient and conductivity tables, writes data/results.csv and
redraws figures/temperature_profiles.svg and figures/conductivity_by_method.svg.
"""
import csv
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Electrical supply, read on the bench's ammeter and voltmeter at 100 % heating
U_VOLT = 200.0
I_AMP = 0.195
P_FULL = U_VOLT * I_AMP             # 39.0 W (the heater is rated 50 W)
AREA = {25: math.pi * 0.025 ** 2 / 4, 15: math.pi * 0.015 ** 2 / 4}
A_BLOCK = AREA[25]                  # hot and cold bodies, assumed 25 mm like the large samples

# One copying slip, found by checking every logged value against our photos of the screen
CORRECTIONS = {
    ("stainless_d25_70", "T5"): (62.7, 52.7, "screen photo shows 52,7 for T5"),
}

# Handbook values: Incropera et al., Fundamentals of Heat and Mass Transfer, Table A.1
LAMBDA_BRASS_REF = 110.0            # cartridge brass (70 % Cu, 30 % Zn) at 300 K
STAINLESS_REF = (14.9, 16.6)        # AISI 304 at 300 K and at 400 K

NAMES = {("brass", 25): "Brass, Ø 25 mm", ("stainless steel", 25): "Stainless steel, Ø 25 mm",
         ("brass", 15): "Brass, Ø 15 mm"}


def load_runs():
    runs = {}
    with open(ROOT / "data" / "temperatures_logged.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            run = runs.setdefault(row["run"], {
                "run": row["run"], "sample": row["sample"], "d": int(row["diameter_mm"]),
                "level": int(row["power_setting_pct"]), "probes": [], "logged": {}})
            t = float(row["temperature_C"])
            fix = CORRECTIONS.get((row["run"], row["probe"]))
            if fix:
                assert abs(t - fix[0]) < 1e-9, "correction no longer matches the logged value"
                run["logged"][row["probe"]] = t
                t = fix[1]
            run["probes"].append((row["probe"], row["section"], 1000 * float(row["position_m"]), t))
    return list(runs.values())


def slope_k_per_m(points):
    """Least-squares slope of T against x (x in mm) over the given probes, in K/m.
    With three equally spaced probes this is simply (T_last - T_first) / 20 mm."""
    xs = [p[2] / 1000 for p in points]
    ts = [p[3] for p in points]
    mx, mt = sum(xs) / len(xs), sum(ts) / len(ts)
    return sum((x - mx) * (t - mt) for x, t in zip(xs, ts)) / sum((x - mx) ** 2 for x in xs)


def analyse(run, level=None):
    level = run["level"] if level is None else level
    by_section = defaultdict(list)
    for p in run["probes"]:
        by_section[p[1]].append(p)
    g_hot = slope_k_per_m(by_section["hot"])
    g_s = slope_k_per_m(by_section["sample"])
    g_cold = slope_k_per_m(by_section["cold"])
    s = [p[3] for p in by_section["sample"]]
    power = level / 100 * P_FULL
    area = AREA[run["d"]]
    g_blocks = (abs(g_hot) + abs(g_cold)) / 2
    return {
        "run": run["run"], "sample": run["sample"], "diameter_mm": run["d"], "power_setting_pct": level,
        "power_W": power,
        "grad_hot_K_per_m": g_hot, "grad_sample_K_per_m": g_s, "grad_cold_K_per_m": g_cold,
        # how much weaker the heat flow is in the cold body than in the hot body
        "hot_cold_drop_pct": 100 * (abs(g_hot) - abs(g_cold)) / abs(g_hot),
        # middle sample probe against the straight line through the two outer ones
        "mid_probe_offset_K": s[1] - (s[0] + s[2]) / 2,
        "mean_sample_T_C": sum(s) / 3,
        # Method A: all the electrical power is assumed to flow through the sample
        "lambda_A_W_mK": power / (area * abs(g_s)),
        # Method B: the hot and cold bodies act as heat-flux meters (lambda_sample / lambda_bodies)
        "ratio_to_bodies": (A_BLOCK / area) * g_blocks / abs(g_s),
        "body_gradient_per_watt": g_blocks / power,
    }


# ----------------------------------------------------------------------------- SVG helpers
SURFACE, INK, INK2, GRID, AXIS = "#ffffff", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
LEVEL_COLOR = {30: "#84b9f3", 70: "#2370cd", 100: "#0e3d7e"}   # one-hue ordinal ramp
METHOD_COLOR = {"A": "#f47230", "B": "#257de0"}
FONT = "system-ui, -apple-system, 'Segoe UI', sans-serif"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg_open(w, h, title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="{FONT}" font-size="12">',
            f'<title>{esc(title)}</title>',
            f'<rect width="{w}" height="{h}" fill="{SURFACE}"/>']


def text(x, y, s, size=12, color=INK2, anchor="start", weight=None, extra=""):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{w}{extra}>{esc(s)}</text>'


def dot(x, y, color, tip, r=4.5, fill=None):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill or color}" stroke="{SURFACE}" stroke-width="2">'
            f'<title>{esc(tip)}</title></circle>'
            + (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r - 1}" fill="none" stroke="{color}" stroke-width="2"/>' if fill else ""))


def profiles_svg(path, runs):
    w, h = 960, 486
    ml, mr, mt, mb, gap = 64, 16, 122, 66, 30
    pw = (w - ml - mr - 2 * gap) / 3
    ph = h - mt - mb
    y0, y1, x0, x1 = 20, 150, 0, 100
    out = svg_open(w, h, "Temperature along the axial conduction stack for each sample and heater setting")
    out.append(text(ml, 30, "Temperature along the stack, hot body to cold body", 16, INK, weight="600"))
    out.append(text(ml, 52, "Each line is one reading of the nine probes, taken after the 5-10 minute wait. The shaded band is the 30 mm sample.", 13))
    lx = ml
    out.append(text(lx, 80, "Heater setting", 12, INK2))
    lx += 96
    for lvl, col in LEVEL_COLOR.items():
        out.append(f'<line x1="{lx}" y1="76" x2="{lx + 22}" y2="76" stroke="{col}" stroke-width="2" stroke-linecap="round"/>')
        out.append(dot(lx + 11, 76, col, f"{lvl} %"))
        out.append(text(lx + 30, 80, f"{lvl} %", 12, INK))
        lx += 84
    out.append(f'<line x1="{lx + 4}" y1="72" x2="{lx + 12}" y2="80" stroke="#9a9a9a" stroke-width="2"/>'
               f'<line x1="{lx + 12}" y1="72" x2="{lx + 4}" y2="80" stroke="#9a9a9a" stroke-width="2"/>')
    out.append(text(lx + 20, 80, "value as typed in our log (corrected, see text)", 12, INK2))

    for i, key in enumerate([("brass", 25), ("stainless steel", 25), ("brass", 15)]):
        px = ml + i * (pw + gap)

        def X(v, px=px):
            return px + pw * (v - x0) / (x1 - x0)

        def Y(v):
            return mt + ph * (1 - (v - y0) / (y1 - y0))

        out.append(f'<rect x="{X(35):.1f}" y="{mt}" width="{X(65) - X(35):.1f}" height="{ph}" fill="#f1f1f1"/>')
        for v in range(20, 151, 20):
            out.append(f'<line x1="{px:.1f}" y1="{Y(v):.1f}" x2="{px + pw:.1f}" y2="{Y(v):.1f}" stroke="{GRID}" stroke-width="1"/>')
            if i == 0:
                out.append(text(px - 8, Y(v) + 4, v, 12, INK2, "end"))
        for v in range(0, 101, 20):
            out.append(f'<line x1="{X(v):.1f}" y1="{mt + ph}" x2="{X(v):.1f}" y2="{mt + ph + 5}" stroke="{AXIS}" stroke-width="1"/>')
            out.append(text(X(v), mt + ph + 19, v, 12, INK2, "middle"))
        out.append(f'<line x1="{px:.1f}" y1="{mt + ph}" x2="{px + pw:.1f}" y2="{mt + ph}" stroke="{AXIS}" stroke-width="1"/>')
        out.append(text(px, mt - 12, NAMES[key], 13, INK, weight="600"))
        for label, xm in (("hot body", 17.5), ("sample", 50), ("cold body", 82.5)):
            out.append(text(X(xm), mt + 16, label, 11, INK2, "middle"))
        for run in sorted((r for r in runs if (r["sample"], r["d"]) == key), key=lambda r: r["level"]):
            col = LEVEL_COLOR[run["level"]]
            pts = " ".join(f"{X(p[2]):.1f},{Y(p[3]):.1f}" for p in run["probes"])
            out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
            for probe, logged in run["logged"].items():
                p = next(q for q in run["probes"] if q[0] == probe)
                cx, cy = X(p[2]), Y(logged)
                out.append(f'<g stroke="#9a9a9a" stroke-width="2"><line x1="{cx - 4:.1f}" y1="{cy - 4:.1f}" x2="{cx + 4:.1f}" y2="{cy + 4:.1f}"/>'
                           f'<line x1="{cx + 4:.1f}" y1="{cy - 4:.1f}" x2="{cx - 4:.1f}" y2="{cy + 4:.1f}"/>'
                           f'<title>{probe}, {run["level"]} %: typed as {logged} °C, the screen showed {p[3]} °C</title></g>')
            for probe, sec, xm, t in run["probes"]:
                out.append(dot(X(xm), Y(t), col, f"{NAMES[key]}, {run['level']} %: {probe} at x = {xm:.0f} mm, {t:.1f} °C"))
    out.append(text(ml + (w - ml - mr) / 2, h - 16, "Position along the stack, x (mm)", 13, INK2, "middle"))
    out.append(text(20, mt + ph / 2, "Temperature (°C)", 13, INK2, "middle", extra=f' transform="rotate(-90 20 {mt + ph / 2:.1f})"'))
    out.append("</svg>")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def lambda_svg(path, results):
    w, h = 900, 400
    ml, mr, mt, mb = 176, 36, 96, 62
    pw, ph = w - ml - mr, h - mt - mb
    lo, hi = math.log10(10), math.log10(250)

    def X(v):
        return ml + pw * (math.log10(v) - lo) / (hi - lo)

    rows = [("brass", 25), ("stainless steel", 25), ("brass", 15)]
    row_h = ph / len(rows)
    out = svg_open(w, h, "Thermal conductivity of each run by two methods, compared with handbook values")
    out.append(text(24, 30, "Thermal conductivity, run by run, by two methods", 16, INK, weight="600"))
    out.append(text(24, 52, "Numbers beside the orange dots are the heater setting (%). Log scale.", 13))
    lx = 24
    for m, label in (("A", "A: all heater power assumed to cross the sample"),
                     ("B", "B: heat flow read from the hot and cold bodies, scaled so that brass Ø 25 = 110")):
        out.append(dot(lx + 6, 74, METHOD_COLOR[m], label, r=5))
        out.append(text(lx + 18, 78, label, 12, INK))
        lx += 330 if m == "A" else 0
    for v in (10, 20, 50, 100, 200):
        out.append(f'<line x1="{X(v):.1f}" y1="{mt}" x2="{X(v):.1f}" y2="{mt + ph}" stroke="{GRID}" stroke-width="1"/>')
        out.append(text(X(v), mt + ph + 20, v, 12, INK2, "middle"))
    out.append(f'<line x1="{ml}" y1="{mt + ph}" x2="{ml + pw}" y2="{mt + ph}" stroke="{AXIS}" stroke-width="1"/>')
    out.append(text(ml + pw / 2, h - 14, "Thermal conductivity λ (W/m·K)", 13, INK2, "middle"))
    for i, key in enumerate(rows):
        yc = mt + row_h * (i + 0.5)
        if i:
            out.append(f'<line x1="24" y1="{mt + row_h * i:.1f}" x2="{ml + pw}" y2="{mt + row_h * i:.1f}" stroke="{GRID}" stroke-width="1"/>')
        out.append(text(24, yc + 4, NAMES[key], 13, INK, weight="600"))
        if key[0] == "stainless steel":
            a, b = STAINLESS_REF
            out.append(f'<rect x="{X(a):.1f}" y="{yc - 26:.1f}" width="{X(b) - X(a):.1f}" height="52" fill="#dcdcdc"><title>Handbook, AISI 304: 14.9 W/m·K at 300 K, 16.6 at 400 K</title></rect>')
            out.append(text(X(a) - 6, yc + 30, "handbook 15-17", 11, INK2, "end"))
        else:
            out.append(f'<rect x="{X(LAMBDA_BRASS_REF) - 1:.1f}" y="{yc - 16:.1f}" width="2" height="42" fill="#9a9a9a"><title>Handbook, cartridge brass at 300 K: 110 W/m·K</title></rect>')
            out.append(text(X(LAMBDA_BRASS_REF) - 6, yc + 30, "handbook 110", 11, INK2, "end"))
        for r in (r for r in results if (r["sample"], r["diameter_mm"]) == key):
            xa, xb = X(r["lambda_A_W_mK"]), X(r["lambda_B_W_mK"])
            out.append(dot(xa, yc - 10, METHOD_COLOR["A"], f"{NAMES[key]}, {r['power_setting_pct']} %, method A: {r['lambda_A_W_mK']:.1f} W/m·K", r=5))
            out.append(text(xa, yc - 21, r["power_setting_pct"], 11, INK2, "middle"))
            out.append(dot(xb, yc + 10, METHOD_COLOR["B"], f"{NAMES[key]}, {r['power_setting_pct']} %, method B: {r['lambda_B_W_mK']:.1f} W/m·K", r=5))
    out.append("</svg>")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


# ----------------------------------------------------------------------------- main
def main():
    runs = load_runs()
    for (run, probe), (old, new, why) in CORRECTIONS.items():
        print(f"correction: {run} {probe} {old} -> {new} °C ({why})")
    results = [analyse(r) for r in runs]
    ref = [r["ratio_to_bodies"] for r in results if r["sample"] == "brass" and r["diameter_mm"] == 25]
    ref_mean = sum(ref) / len(ref)
    for r in results:
        r["ratio_to_brass_d25"] = r["ratio_to_bodies"] / ref_mean
        r["lambda_B_W_mK"] = r["ratio_to_brass_d25"] * LAMBDA_BRASS_REF

    print()
    print("run                 P[W]  dT/dx hot  sample   cold   cold<hot  mid-probe  T_mean   lambda_A  bodies  vs brass  lambda_B")
    print("                          [K/m]                     [%]      [K]        [°C]     [W/mK]    ratio   D25       [W/mK]")
    for r in results:
        print(f'{r["run"]:<18} {r["power_W"]:5.1f} {r["grad_hot_K_per_m"]:8.0f} {r["grad_sample_K_per_m"]:8.0f} '
              f'{r["grad_cold_K_per_m"]:7.0f} {r["hot_cold_drop_pct"]:7.1f} {r["mid_probe_offset_K"]:8.2f} '
              f'{r["mean_sample_T_C"]:8.1f} {r["lambda_A_W_mK"]:9.1f} {r["ratio_to_bodies"]:8.3f} '
              f'{r["ratio_to_brass_d25"]:8.3f} {r["lambda_B_W_mK"]:9.1f}')

    first = next(r for r in runs if r["run"] == "brass_d25_30")
    alt = analyse(first, level=40)
    print(f'\nbrass D25 first level if the heater was at 40 % instead of 30 %: lambda_A = {alt["lambda_A_W_mK"]:.1f} W/m·K')
    d25 = [r for r in results if r["run"].startswith("brass_d25")]
    for lvl in (30, 40):
        base = (d25[0]["body_gradient_per_watt"] * d25[0]["power_W"]) / (lvl / 100 * P_FULL)
        rel = [base] + [r["body_gradient_per_watt"] for r in d25[1:]]
        print(f"  share of heater power reaching the stack, relative to the first level, if it was {lvl} %: "
              + ", ".join(f"{x / rel[0]:.2f}" for x in rel))

    for key in (("brass", 25), ("stainless steel", 25), ("brass", 15)):
        sel = [r for r in results if (r["sample"], r["diameter_mm"]) == key]
        for m, col in (("A", "lambda_A_W_mK"), ("B", "ratio_to_brass_d25")):
            vals = [r[col] for r in sel]
            mean = sum(vals) / len(vals)
            spread = max(abs(v - mean) / mean for v in vals)
            print(f"{NAMES[key]:<26} method {m}: mean {mean:8.3f}  max deviation from mean {100 * spread:4.1f} %")

    cols = ["run", "sample", "diameter_mm", "power_setting_pct", "power_W", "grad_hot_K_per_m",
            "grad_sample_K_per_m", "grad_cold_K_per_m", "hot_cold_drop_pct", "mid_probe_offset_K",
            "mean_sample_T_C", "lambda_A_W_mK", "ratio_to_bodies", "ratio_to_brass_d25", "lambda_B_W_mK"]
    with open(ROOT / "data" / "results.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        wr.writeheader()
        for r in results:
            wr.writerow({c: (f"{0.0 if abs(r[c]) < 1e-9 else r[c]:.4g}" if isinstance(r[c], float) else r[c])
                         for c in cols})

    profiles_svg(ROOT / "figures" / "temperature_profiles.svg", runs)
    lambda_svg(ROOT / "figures" / "conductivity_by_method.svg", results)
    print("\nwrote data/results.csv, figures/temperature_profiles.svg, figures/conductivity_by_method.svg")


if __name__ == "__main__":
    main()
