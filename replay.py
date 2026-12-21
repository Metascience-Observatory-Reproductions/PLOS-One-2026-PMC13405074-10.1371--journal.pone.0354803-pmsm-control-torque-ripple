"""Regenerate runs 1-10 of sheet ESO of S1 File data.xlsx with NumPy and compare them with the
published cells (transcribed in s1_data.csv).

One stream: np.random.seed(42), normal draws in order.
  draws  0- 9  Settling time (s)    0.18902 + 0.0011  * z, printed to 4 decimals
  draws 10-19  Overshoot (%)        3.721   + 0.5958  * z, printed to 3 decimals
  draws 20-39  not matched by any column of the sheet
  draws 40-49  Torque ripple (Nm)   1.21802 + 0.15437 * z, printed to 4 decimals

Writes compare.csv (published, generated, diff for each of the 30 cells). Two cells do not
reproduce (run 6 settling time, run 10 overshoot); they are listed, not claimed. Exits non-zero
unless all 28 claimed cells equal the generated value rounded as printed.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# (column, first draw, a, b, decimals, runs not claimed)
BLOCKS = [
    ("Settling time (s)", 0, 0.18902, 0.0011, 4, {6}),
    ("Overshoot (%)", 10, 3.721, 0.5958, 3, {10}),
    ("Torque ripple (Nm)", 40, 1.21802, 0.15437, 4, set()),
]

# --- the stream ------------------------------------------------------------------------
rs = np.random.RandomState(42)
z = rs.standard_normal(50)

# the same values with np.random.normal(loc, scale, n), drawn in order from one seed
np.random.seed(42)
settling = np.random.normal(0.18902, 0.0011, 10)
overshoot = np.random.normal(3.721, 0.5958, 10)
np.random.normal(size=20)                      # draws 20-39
torque = np.random.normal(1.21802, 0.15437, 10)
assert np.array_equal(settling, 0.18902 + 0.0011 * z[0:10])
assert np.array_equal(overshoot, 3.721 + 0.5958 * z[10:20])
assert np.array_equal(torque, 1.21802 + 0.15437 * z[40:50])

# --- published values --------------------------------------------------------------------
rows = [r for r in csv.DictReader(open(HERE / "s1_data.csv", encoding="utf-8")) if r["sheet"] == "ESO"]
rows = [r for r in rows if 1 <= int(r["No."]) <= 10]
assert len(rows) == 10

out = []
claimed_ok = claimed_n = 0
unclaimed = []
for r in rows:
    run = int(r["No."])
    rec = {"sheet": "ESO", "spreadsheet_row": run + 1, "run": run}
    for col, start, a, b, dec, skip in BLOCKS:
        pub = float(r[col])
        gen = float(a + b * z[start + run - 1])
        d = pub - gen
        rec[f"{col}_published"] = r[col]
        rec[f"{col}_generated"] = repr(gen)
        rec[f"{col}_diff"] = "0" if d == 0 else f"{d:.2e}"
        same = round(gen, dec) == pub
        if run in skip:
            unclaimed.append((col, run, pub, round(gen, dec)))
        else:
            claimed_n += 1
            claimed_ok += same
            if not same:
                print(f"MISMATCH {col} run {run}: published {pub}, generated {gen!r}")
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print("NumPy legacy RandomState, np.random.seed(42), normal draws 0-19 and 40-49")
print("S1 File data.xlsx, sheet ESO, runs 1-10:")
for col, start, a, b, dec, skip in BLOCKS:
    n_ok = sum(round(float(a + b * z[start + i]), dec) == float(rows[i][col])
               for i in range(10) if i + 1 not in skip)
    print(f"  {col:<20} draws {start}-{start + 9}  {a} + {b} * z  {n_ok} of {10 - len(skip)} claimed cells reproduced")
for col, run, pub, g in unclaimed:
    print(f"  not reproduced (listed in README): {col}, run {run}: published {pub}, generated {g}")
print(f"{claimed_ok} of {claimed_n} claimed cells reproduced.")
sys.exit(0 if claimed_ok == claimed_n else 1)
