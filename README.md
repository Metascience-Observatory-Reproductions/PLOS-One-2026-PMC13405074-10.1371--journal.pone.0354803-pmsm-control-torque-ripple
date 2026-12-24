# Reproducing data in "Model-free predictive control for PMSM based on a nonlinear autoregressive exogenous model and an adaptive recursive least squares algorithm" with a random number generator

**Summary**

- In the S1 File workbook `data.xlsx`, sheet `ESO`, runs 1–10 of three columns are reproduced
  by one NumPy stream: 28 of 30 cells. These are settling time (9 of 10), overshoot (9 of 10) and
  torque ripple (10 of 10).
- The recipe is `np.random.seed(42)`, then `normal(mean, sd, 10)` blocks in column order: draws
  0–9 give settling time, 10–19 overshoot and 40–49 torque ripple. Draws 20–39 fall where the
  sheet's two empty columns stand.
- The paper presents the sheet as "simulation raw data" from "30 independent runs" of a
  MATLAB/Simulink model, with metrics "recorded for each run". It does not say that any metric
  was drawn from a random-number generator.
- The ESO sheet's 30 runs give the ESO row of Table 7 (mean ± SD), so the generated cells are
  part of the published comparison. Runs 1–10 also differ from runs 11–30: their settling times
  are all at most 0.1908 s against at least 0.1989 s, and torque ripple correlates negatively with
  switching counts and THD, where every other sheet shows positive correlations.

**Paper.** Xiaolei Shi. "Model-free predictive control for PMSM based on a nonlinear
autoregressive exogenous model and an adaptive recursive least squares algorithm." *PLOS One*
2026; 21(7): e0354803.
[doi:10.1371/journal.pone.0354803](https://doi.org/10.1371/journal.pone.0354803) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC13405074).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at
   [doi:10.1371/journal.pone.0354803](https://doi.org/10.1371/journal.pone.0354803), go to
   Supporting information and download **S1 File** (`pone.0354803.s001.zip`). Unzip it and open
   `Supporting Information/data.xlsx`, sheet **`ESO`**. The cells are runs 1–10 (rows 2–11) of
   column B "Settling time (s)" (B2:B11), column C "Overshoot (%)" (C2:C11) and column F
   "Torque ripple (Nm)" (F2:F11). `s1_data.csv` in this repository is a transcription of all
   five sheets of the workbook (150 runs), so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/PLOS-One-2026-PMC13405074-10.1371--journal.pone.0354803-pmsm-control-torque-ripple.git
   cd PLOS-One-2026-PMC13405074-10.1371--journal.pone.0354803-pmsm-control-torque-ripple
   ```
3. **Install.** You need Python 3. Then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`), whose stream has not changed
   between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   NumPy legacy RandomState, np.random.seed(42), normal draws 0-19 and 40-49
   S1 File data.xlsx, sheet ESO, runs 1-10:
     Settling time (s)    draws 0-9  0.18902 + 0.0011 * z  9 of 9 claimed cells reproduced
     Overshoot (%)        draws 10-19  3.721 + 0.5958 * z  9 of 9 claimed cells reproduced
     Torque ripple (Nm)   draws 40-49  1.21802 + 0.15437 * z  10 of 10 claimed cells reproduced
     not reproduced (listed in README): Settling time (s), run 6: published 0.1879, generated 0.1888
     not reproduced (listed in README): Overshoot (%), run 10: published 2.885, generated 2.88
   28 of 28 claimed cells reproduced.
   ```
   Success is the last line `28 of 28 claimed cells reproduced.` and exit status 0. The script
   also writes `compare.csv` with the published value, the exact generated value and their
   difference for all 30 cells.
5. **Check it by hand, without this repository's code.** Paste into a plain Python session:
   ```python
   import numpy as np
   np.random.seed(42)
   z = np.random.standard_normal(50)
   print(np.round(0.18902 + 0.0011 * z[0:5], 4))    # settling time, runs 1-5
   print(np.round(3.721 + 0.5958 * z[10:15], 3))    # overshoot, runs 1-5
   print(np.round(1.21802 + 0.15437 * z[40:45], 4)) # torque ripple, runs 1-5
   ```
   It prints:
   ```
   [0.1896 0.1889 0.1897 0.1907 0.1888]
   [3.445 3.444 3.865 2.581 2.693]
   [1.332  1.2445 1.2002 1.1715 0.9898]
   ```
   These equal sheet `ESO` cells B2:B6 (0.1896, 0.1889, 0.1897, 0.1907, 0.1888), C2:C6 (3.445,
   3.444, 3.865, 2.581, 2.693) and F2:F6 (1.332, 1.2445, 1.2002, 1.1715, 0.9898).

## Dataset

Section 4.4.2 ("Case 2: with parameter perturbations") describes the data: "To evaluate the
robustness and statistical performance of the proposed and comparative control strategies under
parameter uncertainties, a simulation study with 30 independent runs was conducted. In each run,
the actual motor parameters were subject to both systematic mismatches and stochastic
perturbations: the inductance was set to 0.5 times its rated value with a ± 20% uniformly
distributed random variation, and the resistance was set to 2.0 times its rated value with a ±
20% variation of the same type. Key performance metrics—including settling time, overshoot, RMS
current tracking error, torque ripple, average switching frequency, and current THD—were recorded
for each run. Table 7 presents the mean and standard deviation for each metric".

Table 7 is titled "Performance comparison of control strategies under parameter perturbations."
Its last row, "ESO-based ultra-local model", is the comparison method of a cited study; the text
compares it with the proposed method: "a faster settling time of 0.1536 s compared to 0.1962 s,
and a lower overshoot of 1.56% compared to 3.43%".

Section 4.1 says: "The comparative performance presented in subsections 4.2, 4.3 and 4.4 were
generated using a simulation model developed in MATLAB/Simulink 2018b." The S1 File is
described as "MATLAB codes for NARX model and ARLS algorithm, simulation raw data, and schematic
diagram of the PMSM control structure." The Data Availability statement reads "All relevant data
are within the manuscript and its Supporting information files."

The workbook has one sheet per control strategy (`FCS`, `ARX-ARLS-MFPC`, `NARX-RLS-MFPC`,
`NARX-ARLS-MFPC`, `ESO`), each with 30 runs. The two MATLAB files in the ZIP (`ARLS.m`,
`NARX_Controller.m`) contain no random-number calls.

## Finding

```python
import numpy as np

np.random.seed(42)

# Sheet ESO, runs 1-10, in the sheet's column order
settling_time = np.round(np.random.normal(0.18902, 0.0011, 10), 4)   # draws 0-9:   "Settling time (s)"
overshoot     = np.round(np.random.normal(3.721, 0.5958, 10), 3)     # draws 10-19: "Overshoot (%)"
unmatched     = np.random.normal(size=20)                            # draws 20-39: no column matches them
torque_ripple = np.round(np.random.normal(1.21802, 0.15437, 10), 4)  # draws 40-49: "Torque ripple (Nm)"

print(settling_time.tolist())
print(overshoot.tolist())
print(torque_ripple.tolist())
```

- **Torque ripple, runs 1–10: 10 of 10 cells.** Normal draws 40–49 with mean 1.21802 and SD
  0.15437, printed to 4 decimals.
- **Overshoot, runs 1–9: 9 of 10 cells.** Normal draws 10–19, mean 3.721, SD 0.5958, printed to 3
  decimals. Run 10 is published as 2.885; the stream gives 2.880.
- **Settling time, runs 1–5 and 7–10: 9 of 10 cells.** Normal draws 0–9, mean 0.18902, SD 0.0011,
  printed to 4 decimals. Run 6 is published as 0.1879; the stream gives 0.1888, the same as run 5,
  whose draw is almost identical (−0.23415 against −0.23414).
- The means and SDs are not round numbers. Each is a value with the fewest decimals that
  reproduces every claimed cell; neighbouring values in the last decimal work as well.
- One seed and one stream: the three blocks are consecutive pieces of it, in the sheet's column
  order, with draws 20–39 between overshoot and torque ripple. In the sheet, the two columns
  between them (`i_alpha_RMS`, `i_beta_RMS`) are empty for ESO.
- Runs 11–30 of the ESO sheet, and the switching counts and THD of runs 1–10, are not reproduced
  (see *Not explained*).
- The paper does not say that any recorded metric was drawn from a random-number generator; the
  only random variation it describes for these 30 runs is the ±20% variation of the motor
  inductance and resistance.

Run and check it as described under "How to reproduce".

## Published vs generated values

<table>
<tr><th rowspan="2">Run</th><th colspan="2">Settling time (s)</th><th colspan="2">Overshoot (%)</th><th colspan="2">Torque ripple (Nm)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>0.1896</td><td>0.1896</td><td>3.445</td><td>3.445</td><td>1.332</td><td>1.3320</td></tr>
<tr><td>2</td><td>0.1889</td><td>0.1889</td><td>3.444</td><td>3.444</td><td>1.2445</td><td>1.2445</td></tr>
<tr><td>3</td><td>0.1897</td><td>0.1897</td><td>3.865</td><td>3.865</td><td>1.2002</td><td>1.2002</td></tr>
<tr><td>4</td><td>0.1907</td><td>0.1907</td><td>2.581</td><td>2.581</td><td>1.1715</td><td>1.1715</td></tr>
<tr><td>5</td><td>0.1888</td><td>0.1888</td><td>2.693</td><td>2.693</td><td>0.9898</td><td>0.9898</td></tr>
<tr><td>6</td><td><b>0.1879</b></td><td><b>0.1888</b></td><td>3.386</td><td>3.386</td><td>1.1069</td><td>1.1069</td></tr>
<tr><td>7</td><td>0.1908</td><td>0.1908</td><td>3.118</td><td>3.118</td><td>1.1469</td><td>1.1469</td></tr>
<tr><td>8</td><td>0.1899</td><td>0.1899</td><td>3.908</td><td>3.908</td><td>1.3812</td><td>1.3812</td></tr>
<tr><td>9</td><td>0.1885</td><td>0.1885</td><td>3.18</td><td>3.180</td><td>1.2711</td><td>1.2711</td></tr>
<tr><td>10</td><td>0.1896</td><td>0.1896</td><td><b>2.885</b></td><td><b>2.880</b></td><td>0.9459</td><td>0.9459</td></tr>
</table>

Bold: the two cells that do not reproduce. `compare.csv` has the exact generated values and the
differences.

## Supporting observations (`python checks.py`)

1. **The workbook gives Table 7.** Recomputing the mean ± SD (n − 1) of each sheet's 30 runs
   gives 28 of the 31 printed pairs exactly. The other three differ in the last digit of the mean
   (FCS settling time 0.199757 printed 0.1997; ESO settling time 0.196253 printed 0.1962;
   ARX-ARLS-MFPC switching 16.6357 printed 16.637). The ESO row, including the generated runs
   1–10, gives settling 0.1963 ± 0.0049, overshoot 3.43 ± 0.44 and torque ripple 1.267 ± 0.156.
2. **ESO runs 1–10 differ from runs 11–30.** Settling time: 0.1879–0.1908 s against
   0.1989–0.2 s, with no overlap. Mean torque ripple: 1.1790 against 1.3105 N·m. Mean overshoot:
   3.2505 against 3.5177%.
3. **The metrics of ESO runs 1–10 do not move together.** Torque ripple correlates with switching
   counts and THD at r = +0.96 and +0.99 in ESO runs 11–30, and positively (r = +0.11 to +0.87) in
   all four other sheets. In ESO runs 1–10 it correlates at r = −0.65 and −0.21.
4. **Switching counts and THD of ESO runs 1–10 match no window of the stream.** Over draws
   0–1009 the best 10-draw window correlates at |r| = 0.86, which unrelated values reach; the
   matched columns reach 0.9994 and above. Runs 11–30 of all five columns reach at most 0.77
   against 20-draw windows. The CPU screen of runs 1–10 (`screen/eso_runs_1_10/`)
   reports overshoot and torque ripple and nothing for switching counts or THD.
5. **The two unreproduced cells.** Settling time run 6 is 0.0009 below the generated value;
   overshoot run 10 is 0.005 above it.
6. **A repeated run in another sheet.** In `NARX-RLS-MFPC`, runs 6 and 7 have identical settling
   time, overshoot, i_alpha, i_beta and torque ripple (1.1357), with different switching counts
   (15.169 against 16.114).

## No figure comparison

No figure plots the 30-run metrics: by their captions, Figs 4–8 show three-phase current
responses, current THD values and the forgetting factor λ(k) under fixed parameter ratios, and the 30 runs appear only as the mean ± SD of Table 7, which
`checks.py` recomputes (observation 1).

## Not explained

- **Settling time run 6 (0.1879) and overshoot run 10 (2.885).** Both sit in otherwise reproduced
  columns and differ from the stream by 9 and 5 units of the last printed digit. They may have
  been edited after drawing; we did not find a rule that gives both.
- **Draws 20–39.** No column of the ESO sheet reproduces them. They sit where the empty
  `i_alpha_RMS` and `i_beta_RMS` columns stand in the sheet, which is consistent with two
  10-value columns drawn and not kept, but this is not shown.
- **Switching counts and THD of ESO runs 1–10** are not reproduced by the seed-42 stream
  (`checks.py` observation 4) or by any generator and seed of the screen's index
  (`screen/eso_runs_1_10/`).
- **ESO runs 11–30** are not reproduced: no 20-draw window of the seed-42 stream fits any column
  (best |r| 0.68–0.77, `checks.py` observation 4), and the original screen of the whole workbook
  reported no block there.
- **The other four sheets** (FCS, ARX-ARLS-MFPC, NARX-RLS-MFPC, NARX-ARLS-MFPC): the original
  screen tested all 121 sequences of 8 or more values in the workbook and reported only the ESO
  torque-ripple block.
- **The non-round constants.** The means and SDs of the three blocks (about 0.189, 3.72 and 1.218)
  are not round; we did not find what they were derived from.

## Open checks

- Whether the authors' Simulink model, which is not in the S1 File, produces any of the ESO
  values.
- Whether the means and SDs were chosen to give particular Table 7 entries.
- A CPU rescreen of ESO runs 11–30 alone stopped at the screen's 600-second limit (the machine
  was shared); a rescreen with more time would confirm the original screen's result for them.
- No earlier version (preprint, thesis or conference paper) was found in Europe PMC; other
  sources were not searched.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen,
  2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- `np.random.normal(loc, scale, n)` in NumPy's legacy generator returns `loc + scale * z` for
  standard normal draws `z` (polar method, two values per pair of uniforms). `replay.py` asserts
  that the block form and the `z`-slice form give identical doubles.
- The stream positions count normal draws after `np.random.seed(42)` with no other draw before
  them.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | data.xlsx [ESO] F2:F11 | `np.random.seed(42)`, then `np.random.normal(1.21802, 0.15437, 50)` | — | 40–49 | 10 of 10 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `s1_data.csv` | all five sheets of S1 File `data.xlsx`, transcribed (sheet, run and the seven metric columns) |
| `replay.py` | regenerates ESO runs 1–10 of the three columns with NumPy; writes `compare.csv`; exits non-zero on a mismatch |
| `compare.csv` | published, generated and diff for the 30 cells |
| `checks.py` | Table 7 recomputed, ESO runs 1–10 vs 11–30, correlations, stream windows, repeated rows |
| `screen/` | ESO runs 1–10 screened again (CSV input and `rngdetect screen` output) |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This work was supported by the University Fundamental Research Project of the Liaoning Provincial Department of Education (No. LJ212410169022), awarded to Xiaolei Shi."
