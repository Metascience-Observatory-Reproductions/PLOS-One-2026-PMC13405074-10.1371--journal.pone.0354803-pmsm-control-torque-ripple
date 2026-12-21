"""Consistency checks on S1 File data.xlsx (transcribed in s1_data.csv) that need no generator
beyond the stream replay.py uses. Prints numbered observations."""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
COLS = ["Settling time (s)", "Overshoot (%)", "i_alpha_RMS", "i_beta_RMS", "Torque ripple (Nm)",
        "Switching counts (kHz)", "THD (%)"]
SHEETS = ["FCS", "ARX-ARLS-MFPC", "NARX-RLS-MFPC", "NARX-ARLS-MFPC", "ESO"]

data = {s: [] for s in SHEETS}
for r in csv.DictReader(open(HERE / "s1_data.csv", encoding="utf-8")):
    data[r["sheet"]].append(r)


def col(sheet, c, lo=1, hi=30):
    return np.array([float(r[c]) for r in data[sheet] if lo <= int(r["No."]) <= hi and r[c] != ""])


# Table 7 as printed in the article (mean ± SD); "–" = not reported
TABLE7 = {
    "FCS": ["0.1997 ± 0.0002", "4.09 ± 0.82", "–", "–", "1.543 ± 0.309", "37.728 ± 1.380", "11.49 ± 1.95"],
    "ARX-ARLS-MFPC": ["0.1797 ± 0.0176", "1.83 ± 0.15", "0.0998 ± 0.0006", "0.0278 ± 0.0118", "1.049 ± 0.073",
                      "16.637 ± 1.075", "8.23 ± 0.72"],
    "NARX-RLS-MFPC": ["0.1695 ± 0.0134", "1.80 ± 0.13", "0.0323 ± 0.0003", "0.0155 ± 0.0040", "1.065 ± 0.073",
                      "15.685 ± 0.384", "8.03 ± 0.54"],
    "NARX-ARLS-MFPC": ["0.1536 ± 0.0047", "1.56 ± 0.09", "0.0325 ± 0.0005", "0.0106 ± 0.0002", "0.905 ± 0.060",
                       "15.254 ± 0.151", "6.90 ± 0.44"],
    "ESO": ["0.1962 ± 0.0049", "3.43 ± 0.44", "–", "–", "1.267 ± 0.156", "36.697 ± 1.212", "9.96 ± 1.09"],
}
TABLE7_ROW = {"FCS": "FCS-MPC", "ESO": "ESO-based ultra-local model"}

n_obs = 0


def obs(title):
    global n_obs
    n_obs += 1
    print(f"\n{n_obs}. {title}")


# 1. Table 7 from the workbook ------------------------------------------------------------
obs("Table 7 (mean ± SD of 30 runs) recomputed from each sheet of data.xlsx (sample SD, n-1)")
n_agree = n_total = 0
for s in SHEETS:
    print(f"   {TABLE7_ROW.get(s, s)} (sheet {s}, n = {len(data[s])})")
    for c, printed in zip(COLS, TABLE7[s]):
        if printed == "–":
            continue
        m, sd = printed.split(" ± ")
        dec = len(m.split(".")[1])
        x = col(s, c)
        cm, csd = round(float(x.mean()), dec), round(float(x.std(ddof=1)), dec)
        agree = cm == float(m) and csd == float(sd)
        n_total += 1
        n_agree += agree
        flag = "" if agree else f"   <- differs (unrounded mean {x.mean():.6f})"
        print(f"     {c:<22} printed {printed:<17} recomputed {cm:.{dec}f} ± {csd:.{dec}f}{flag}")
print(f"   {n_agree} of {n_total} printed mean ± SD pairs equal the recomputed ones.")

# 2. ESO with and without runs 1-10 ------------------------------------------------------
obs("ESO sheet: runs 1-10 (the generated rows) against runs 11-30")
for c in ["Settling time (s)", "Overshoot (%)", "Torque ripple (Nm)", "Switching counts (kHz)", "THD (%)"]:
    a, b = col("ESO", c, 1, 10), col("ESO", c, 11, 30)
    print(f"   {c:<22} runs 1-10: mean {a.mean():.4f}, range {a.min():g}-{a.max():g};"
          f"  runs 11-30: mean {b.mean():.4f}, range {b.min():g}-{b.max():g}")
s1 = col("ESO", "Settling time (s)", 1, 10)
s2 = col("ESO", "Settling time (s)", 11, 30)
print(f"   Settling time: every run 1-10 is at most {s1.max():g} s; every run 11-30 is at least {s2.min():g} s.")

# 3. Correlation between columns ---------------------------------------------------------
obs("Correlation of torque ripple with overshoot, switching counts and THD (Pearson r)")
pairs = [("Overshoot (%)", "Torque ripple (Nm)"), ("Torque ripple (Nm)", "Switching counts (kHz)"),
         ("Torque ripple (Nm)", "THD (%)")]
print("   " + "sheet / runs".ljust(26) + "".join(f"{p[0][:9]}~{p[1][:9]}".ljust(24) for p in pairs))
for s, lo, hi in [("FCS", 1, 30), ("ARX-ARLS-MFPC", 1, 30), ("NARX-RLS-MFPC", 1, 30), ("NARX-ARLS-MFPC", 1, 30),
                  ("ESO", 11, 30), ("ESO", 1, 10)]:
    rs = [np.corrcoef(col(s, p, lo, hi), col(s, q, lo, hi))[0, 1] for p, q in pairs]
    print("   " + f"{s} {lo}-{hi}".ljust(26) + "".join(f"{r:+.3f}".ljust(24) for r in rs))
print("   In every other block of 20 or 30 runs, torque ripple correlates positively with all three metrics;")
print("   in ESO runs 1-10 (overshoot and torque ripple from separate stretches of the stream) it correlates")
print("   negatively with switching counts and THD.")

# 4. The stream around the matched blocks ------------------------------------------------
obs("ESO runs 1-10, switching counts and THD, against every 10-draw window of the seed-42 stream")
z = np.random.RandomState(42).standard_normal(1010)
for c in ["Switching counts (kHz)", "THD (%)"]:
    y = col("ESO", c, 1, 10)
    best = max(range(1001), key=lambda k: abs(np.corrcoef(y, z[k:k + 10])[0, 1]))
    r = np.corrcoef(y, z[best:best + 10])[0, 1]
    near = [f"{k}-{k + 9}: {np.corrcoef(y, z[k:k + 10])[0, 1]:+.2f}" for k in (20, 30, 50, 60)]
    print(f"   {c:<22} best window, draws 0-1009: draws {best}-{best + 9}, r = {r:+.3f};  {', '.join(near)}")
print("   A best |r| of about 0.86 over 1,001 windows is what 10 unrelated values give; no window fits.")
print("   For comparison, the three matched columns correlate with their windows at r = "
      + ", ".join(f"{np.corrcoef(col('ESO', c, 1, 10)[m], z[k:k + 10][m])[0, 1]:.4f}"
                  for c, k, m in [("Settling time (s)", 0, np.arange(10) != 5),
                                  ("Overshoot (%)", 10, np.arange(10) != 9),
                                  ("Torque ripple (Nm)", 40, np.ones(10, bool))])
      + " (settling and overshoot without their one unreproduced cell).")
print("   ESO runs 11-30 against every 20-draw window of the same stream (draws 0-1009):")
for c in ["Settling time (s)", "Overshoot (%)", "Torque ripple (Nm)", "Switching counts (kHz)", "THD (%)"]:
    y = col("ESO", c, 11, 30)
    best = max(range(991), key=lambda k: abs(np.corrcoef(y, z[k:k + 20])[0, 1]))
    print(f"     {c:<22} best window draws {best}-{best + 19}, r = {np.corrcoef(y, z[best:best + 20])[0, 1]:+.3f}")
print("   These columns rise and fall together, so they share a best window; |r| of 0.7-0.8 over about")
print("   1,000 windows is what 20 unrelated values give, against 0.9994+ for the matched blocks.")
print("   The ESO and FCS sheets leave i_alpha_RMS and i_beta_RMS empty (Table 7: '–'). Draws 20-39")
print("   sit between overshoot and torque ripple, where those two columns stand in the sheet.")

# 5. The two cells that do not reproduce ---------------------------------------------------
obs("The two cells in the matched columns that the stream does not reproduce")
for c, k, run, a, b, dec in [("Settling time (s)", 0, 6, 0.18902, 0.0011, 4), ("Overshoot (%)", 10, 10, 3.721, 0.5958, 3)]:
    pub = col("ESO", c, run, run)[0]
    g = a + b * z[k + run - 1]
    print(f"   {c}, run {run}: published {pub:g}, generated {g:.{dec}f} (difference {pub - round(g, dec):+.{dec}f})")
print(f"   Run 5 and run 6 use draws {z[4]:.5f} and {z[5]:.5f}; run 5 is published as "
      f"{col('ESO', 'Settling time (s)', 5, 5)[0]:g}.")

# 6. Duplicated run ------------------------------------------------------------------------
obs("Repeated rows (all metrics except switching counts and THD identical)")
for s in SHEETS:
    rows = data[s]
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            if all(rows[i][c] == rows[j][c] for c in COLS[:5]) and rows[i]["Settling time (s)"] != "":
                print(f"   {s}: runs {rows[i]['No.']} and {rows[j]['No.']} share settling time, overshoot, "
                      f"i_alpha, i_beta and torque ripple ({rows[i]['Torque ripple (Nm)']}); switching "
                      f"{rows[i]['Switching counts (kHz)']} vs {rows[j]['Switching counts (kHz)']}")
