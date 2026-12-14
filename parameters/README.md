# Parameter files

Tab-separated doubles, one line = one trial. The base format has **27 columns**;
columns 22–27 are reward delay, cue duration, spout extend, spout settle,
consumption, and spout retract (order confirmed 29 Sep 2026). Four optional
columns follow: 28 `vel threshold`, 29 `reward on touch`, 30 `joystick only`,
31 `repeat trials`. The loader in `Push Behaviour_MCHALABI.vi` reads up to 31
columns (since 5 Nov 2026) and loads any missing optional column as 0, so
27-, 28-, 29- and 30-column files behave as before. Every row of a file must have the same number of columns, and
every file keeps `mag` = 0 except the perturbation files (`training/07_perturbation_*` from 1 Dec,
`training/08_random_pert_only_*` from 9 Dec, `training/08_fixed_pert_only_*` from 10 Dec, and `push_bench_magnet_*`). Which file each recorded session ran is in the session → parameter file
maps in `docs/PROJECT_PLAN.md`; a "not run with a mouse" note below was true when the file was added
and is corrected here once a session shows otherwise.

## Column map (confirmed)

| Index | File column | Field | Notes |
| ---: | ---: | --- | --- |
| 0 | 1 | `home X1` | **ROI slot X — follows the white / push line** (09/09/26 hand test). Pair with col 3. Loader name “X” is not NI-MAX `ai0`. |
| 1 | 2 | `home Y1` | **ROI slot Y — follows the red / lateral line.** Pair with col 4. |
| 2 | 3 | `home X2` | No ×2 on the live loader (checked 09/09/26). |
| 3 | 4 | `home Y2` | |
| 4 | 5 | `home TO` | ms. Object-in-home **and** rest pad touched. |
| 5 | 6 | `start X1` | Unused while `start TO` = 0. |
| 6 | 7 | `start Y1` | |
| 7 | 8 | `start X2` | |
| 8 | 9 | `start Y2` | |
| 9 | 10 | `start TO` | Keep **0**. |
| 10 | 11 | `end X1` | **Push target** (white / `ai1`). Lower V = farther forward. |
| 11 | 12 | `end Y1` | **Lateral** (red / `ai0`). Keep wide around 2.525 V. |
| 12 | 13 | `end X2` | |
| 13 | 14 | `end Y2` | |
| 14 | 15 | `end TO` | ms dwell inside the end box. |
| 15 | 16 | `mag` | Magnet command (V on AO0), sent for `magtime` at trial start (Case 2). **0** in every file except the 1 Dec perturbation files. |
| 16 | 17 | `magtime` | Dummy 25 on zero-force rows. |
| 17 | 18 | `watertime` | ms. 130 / 185 / 240 → 4 / 6 / 8 µl. |
| 18 | 19 | `timeout` | Case 0 inter-trial wait (ms). |
| 19 | 20 | `move time` | Case 3 movement window (ms). **400 is short.** |
| 20 | 21 | `light` | Keep **0**. |
| 21 | 22 | `reward delay` | ms after cue, before spout extend. Stage 6. |
| 22 | 23 | `cue duration` | ms. Bench 50. |
| 23 | 24 | `spout extend` | V. Bench **3.0**. |
| 24 | 25 | `spout settle` | ms. Bench **2000**. |
| 25 | 26 | `consumption` | ms. Bench **2000**. |
| 26 | 27 | `spout retract` | V. Bench **0**. |
| 27 | 28 | `vel threshold` | **Optional, velocity mode (VI built 22 Oct, in mouse sessions since 22 Oct).** `abs(d push) + abs(d lateral)` over a 200-sample look-back, computed on push and lateral smoothed by a 10-sample moving average (since the 22 Oct edit; it was a raw 50-sample lag before); Case 3 pays when above it. 0 = off. 27-column files load it as 0. Current files use 0.006; the 0.012 / 0.015 files were sized for the old raw rule. |
| 28 | 29 | `reward on touch` | **Optional (VI built 4 Nov; user-reported animal-free bench test passed 4 Nov; in mouse sessions since 4 Nov).** 0 = pay on pad release (as before); 1 = pay when the `home TO` hold completes, paw still on the pad (EVENTS code 8 instead of 6), and the paw must lift before the next trial can start. 27- and 28-column files load it as 0; a touch-mode file needs all 29 columns. Ignored when `joystick only` = 1. |
| 29 | 30 | `joystick only` | **Optional (VI built 5 Nov; bench test pending, nothing verified at runtime).** 0 = rest-pad sequence (pad hold, go cue, release or touch per column 29, then joystick). 1 = joystick-only: the rest pad is ignored (no pad hold, no release, no re-arm) and no go cue; a trial arms when the joystick is held in the home box for `home TO` and the ITI has elapsed (EVENTS code 9), then the usual start box, end box / `end TO`, `vel threshold`, `move time` and reward columns apply. 27- to 29-column files load it as 0; a joystick-only file needs all 30 columns. |
| 30 | 31 | `repeat trials` | **Optional (5 Nov; built; in mouse sessions since 6 Nov, where EVENTS confirms a timed-out row repeats and a success advances; the `push_bench_repeat-trials.txt` bench run, which also covers rows with 0, has not been done).** 0 = the next trial uses the next row (as now). 1 = if this row's trial times out (`move time`, EVENTS code 5), the next trial uses the same row again; a success still moves on to the next row. Read from the row that just ran, so a file can mix repeating and non-repeating rows. 27- to 30-column files load it as 0; a repeat file needs all 31 columns. With repeats, trial n is no longer row n: the EVENTS code 3 value is the 1-based row number. |

Velocity-mode files (28 columns): `training/02_micro_touch_velocity_200ms_thr0p012.txt` and `_thr0p015.txt`
(500 rows; home push 2.43-2.53, `home TO` 200, end box 0-1 V so only velocity pays, `move time` 5000).
`training/02_micro_touch_velocity_200ms_thr0p006_smooth_1hr_3ul.txt` is the same as `..._smooth_1hr.txt` (28 columns, 500 rows, `move time` 3600000) except `watertime` = 100 ms (~3 µl; 0.035 µl/ms fit, measured 3.2 µl at 100 ms) instead of 130 ms (~4 µl). Not yet run with a mouse.
`..._smooth_1hr_2ul.txt` is the `_1hr_3ul` file with `watertime` = 70 ms (~2 µl). `..._smooth_3s_2ul.txt` is the same with `move time` = 3000 ms (3 s) instead of 3600000. 70 ms is interpolated between the 50 ms (1.2 µl) and 100 ms (3.2 µl) calibration points (the linear fit gives 71 ms); the fit is only stated valid above ~100 ms, so weigh a 70 ms pulse before using it. Not yet run with a mouse.

`..._smooth_2s_1p5ul.txt` is the `_1hr_2ul` file with `watertime` = 58 ms (~1.5 µl, interpolated between the 50 ms / 1.2 µl and 100 ms / 3.2 µl calibration points; below the range the fit is stated valid for, so measure it before use) and `move time` = 2000 ms (2 s). Not yet run with a mouse.

`training/01_pad_touch_{50,100,200}ms_release_3ul.txt` are the touch-and-release (hold & release) files with `watertime` = 100 ms (~3 µl, measured 3.2 µl) instead of 130 ms (~4 µl); nothing else changed (250 rows, 27 columns). One of them ran with zuchon on 2 Nov (session 2; the pad hold cannot be told from EVENTS).

`02_micro_touch_velocity_50ms_thr0p006_smooth_1hr_3ul.txt` is the `_200ms_..._1hr_3ul` file with `home TO` = 50 ms instead of 200 ms (28 columns, 500 rows, `move time` 3600000, `watertime` 100 ms). Not yet run with a mouse.

`02_micro_touch_velocity_100ms_thr0p006_smooth_1hr_2ul.txt` (29 Oct) is the `_50ms_..._1hr_3ul` file with `home TO` = 100 ms and `watertime` = 70 ms (~2 µl, interpolated as in `_1hr_2ul`; weigh it). 28 columns, 500 rows, `move time` 3600000. `..._100ms_thr0p006_smooth_3s_2ul.txt` is the same with `move time` = 3000 ms (3 s). Not yet run with a mouse.

`02_mixed_touch1_cube1_100ms_thr0p006_smooth_5s_1p5ul_3ul.txt` (29 Oct, for zuchon; 28 columns, 500 rows) alternates two row types, starting with a touch row.
Odd rows (1, 3, ...) are the `01_pad_touch_100ms_release_3ul` row with `vel threshold` 0 and `watertime` 58 ms (~1.5 µl, interpolated like `_2s_1p5ul`; weigh it): joystick ignored, paid at pad release.
Even rows are the `02_micro_touch_velocity_50ms_..._1hr_3ul` row with `home TO` 100 and `move time` 5000 (`watertime` stays 100 ms, ~3 µl, measured 3.2 µl): home push 2.43-2.53, paid only for a cube movement (velocity > 0.006) within 5 s of release.
Both rows use ITI 2000 ms. Untested: that the VI applies each row's boxes, `vel threshold` and `watertime` to its own trial, and that a timed-out cube trial moves on to the next row. Bench-test this before a mouse.

`03_push_distance_200ms_20mV_1s_1p5ul.txt` (30 Oct, for anaconda; 28 columns, 500 identical rows) is the first distance-based file (velocity rule off, `vel threshold` 0): pad hold 200 ms with home push 2.438-2.482 V (measured rest band), paid when push < 2.41 V (end box 0-2.41 V, `end TO` 0; well below home so home and end do not overlap), `move time` 1000 ms, ITI 1500 ms, 58 ms water (~1.5 µl, interpolated as in `_2s_1p5ul`; weigh it), cue 50 ms, delay 0, consumption 1000 ms (was 1500), spout columns 0. Consumption is only the water-loop wait before the spout-retract command, so with a fixed spout it does not limit drinking; cutting it makes the water loop (cue + water + consumption ≈ 1.1 s) finish inside the 1.5 s ITI, avoiding the unpaid-success bug without raising the ITI. Choice from the 29 Oct anaconda notebook: 20 mV keeps 71 % of the velocity-paid rewards (30 mV: 52 %, 40 mV: 45 %). Re-centre the home box on the measured rest voltage r before a session (home r ± 0.010, push bound r - 0.020; the 10 mV gap keeps the minimum required push at 10 mV). Not bench-tested, not run with a mouse.

`02_micro_touch_velocity_100ms_thr0p006_smooth_3s_home2p46-2p51_1p5ul.txt` (2 Nov, for blackmamba; 28 columns, 500 identical rows) is the `02_micro_touch_velocity_200ms_thr0p006_smooth_3s_1p5ul.txt` file with `home TO` 100 ms (was 200) and home push 2.46-2.51 V (was 2.43-2.53). Everything else unchanged (`move time` 3000 ms, ITI 1500 ms, 58 ms water ~1.5 µl, velocity threshold 0.006). Not bench-tested; probably the file run with blackmamba on 2 Nov.

`02_mixed_touch1_cube1_100ms_thr0p006_smooth_10s_home2p46-2p51_2ul.txt` (2 Nov, for zuchon; 28 columns, 500 rows) is the `..._smooth_5s_1p5ul_3ul` file with cube-row `move time` 10000 ms, cube-row home push 2.46-2.51 V (was 2.43-2.53), and `watertime` 45 ms (~1 µl) on touch rows, 70 ms (~2 µl) on cube rows. 70 ms is interpolated; 45 ms is extrapolated below the lowest calibration point (50 ms / 1.2 µl, line through 50 and 100 ms), so measure both before use. Touch rows keep the joystick ignored (home 0-5 V). Not bench-tested; run with zuchon on 2 Nov (session 1: 7 successes in 10 trials).

`03_push_distance_200ms_home2p46-2p51_end2p43_1s_1p5ul.txt` (2 Nov) is identical to `03_push_distance_200ms_20mV_1s_1p5ul.txt` except home push 2.46-2.51 V and success when push ≤ 2.43 V (end box 0-2.43 V; 30 mV gap below home). 28 columns, 500 rows. Not bench-tested; run with anaconda on 2 Nov and blackmamba on 6 and 9 Nov.

`03_push_distance_200ms_home2p46-2p51_end2p40_1s_1p5ul.txt` (3 Nov) is identical to the `_end2p43_` file except success when push ≤ 2.40 V (end box 0-2.40 V; 60 mV gap below home). 28 columns, 500 rows. Not bench-tested; run with anaconda on 3 Nov and with blackmamba on 10 Nov (this file or its `home2p45` copy).

`training/01_pad_touch_200ms_release_2ul.txt` (3 Nov) is `01_pad_touch_200ms_release_3ul.txt` with `watertime` = 70 ms (~2 µl, interpolated between the 50 ms / 1.2 µl and 100 ms / 3.2 µl calibration points; weigh it, measure before use). 250 rows, 27 columns, nothing else changed. Not bench-tested; zuchon's 3 Nov session ran one of the three `_release_2ul` files (pad hold not identifiable from EVENTS).

`training/01_pad_touch_100ms_touch_2ul.txt` (4 Nov) is the first reward-on-touch file: the `01_pad_touch_100ms_release_2ul` row with ITI 2000 ms (was 1500, avoids the unpaid-success bug), `vel threshold` 0 and `reward on touch` 1. 500 rows, 29 columns. Used for the 4 Nov animal-free bench test of the touch mode (user-reported OK); run with zuchon on 4, 5 and 11 Nov.

`training/01_pad_touch_200ms_touch_1p5ul.txt` (5 Nov) is `01_pad_touch_100ms_touch_2ul.txt` with `home TO` = 200 ms (was 100) and `watertime` = 58 ms (~1.5 µl, interpolated as in `_2s_1p5ul`; below the range the fit is stated valid for, so measure before use). 500 rows, 29 columns, nothing else changed. Not bench-tested; run with zuchon on 6, 9 and 10 Nov.

`training/02_micro_touch_velocity_200ms_thr0p006_smooth_2s_home2p46-2p51_1p5ul.txt` (5 Nov) is `02_micro_touch_velocity_100ms_thr0p006_smooth_2s_home2p46-2p51_1p5ul.txt` with `home TO` (rest-pad hold) = 200 ms (was 100). Nothing else changed. Not bench-tested, not run with a mouse.

`training/02_micro_touch_velocity_200ms_thr0p006_smooth_1hr_home2p46-2p51_1p5ul.txt` (9 Nov) is the `_2s_home2p46-2p51_1p5ul` file with `move time` = 3600000 ms (1 h) instead of 2000. 500 identical rows, 28 columns. Not bench-tested, not run with a mouse.

`push_bench_joystick-only.txt` (5 Nov) is the first joystick-only file: the `03_push_distance_200ms_home2p46-2p51_end2p40_1s_1p5ul` row with `reward on touch` 0 and `joystick only` 1 appended. 500 rows, 30 columns. Joystick home 2.46-2.51 V held 200 ms, paid when push ≤ 2.40 V within 1 s; the pad is not used. For the pending joystick-only bench test (checklist in `docs/PROJECT_PLAN.md`); not run with a mouse.

`training/02_pad_velocity_100ms_thr0p006_smooth_5s_1p5ul_iti1p5.txt` (30 Oct, for zuchon; 28 columns, 500 identical rows) uses only the cube row of the 29 Oct mixed file (no touch-only trials) with water 58 ms (~1.5 µl, interpolated; weigh it; was 100), ITI 1500 (was 2000) and consumption 1000 ms (was 1500): `home TO` 100, home push 2.43-2.53, end box 0-1 V (only velocity pays), `vel threshold` 0.006, `move time` 5000. Not bench-tested, not run with a mouse.

`training/02_micro_touch_velocity_100ms_thr0p006_smooth_2s_home2p46-2p51_1p5ul.txt` (4 Nov; 28 columns, 500 rows) is the `_3s_home2p46-2p51_1p5ul` file with `move time` 2000 ms (was 3000). Not bench-tested; run with blackmamba on 4 Nov.

`training/04_broad_zone_4-8mm_hold50ms_home2p46-2p51_1s_1p5ul.txt` (4 Nov; 28 columns, 500 rows) is `03_push_distance_200ms_home2p46-2p51_end2p40_1s_1p5ul.txt` with the end push box 2.235-2.365 V (8 / 4 mm from home on the 3 Nov calibration) and `end TO` 50 ms ("hold50ms" in the name; the pad hold `home TO` stays 200 ms). Pushing past 8 mm leaves the zone. Re-centre on the measured rest voltage if it is not ~2.47 V. Not bench-tested; run with anaconda on 4 and 5 Nov.

`training/04_broad_zone_4-8mm_hold50ms_home2p46-2p51_1s_1p5ul_repeat.txt` (9 Nov; 31 columns, 500 identical rows) is `05_narrow_zone_4p5-6p5mm_hold50ms_home2p46-2p51_1s_1p5ul.txt` (`repeat trials` = 1) with the end push box widened back to 2.235-2.365 V (4-8 mm, as in the `04_broad_zone` file). Not bench-tested; run with anaconda on 9 Nov and blackmamba on 11 and 12 Nov (this file or its `home2p45` copy). Its source, the 2 mm `05_narrow_zone_4p5-6p5mm_...` file, ran with anaconda on 6 Nov.

`training/05_narrow_zone_4p5-7p5mm_hold50ms_home2p46-2p51_1s_1p5ul_repeat.txt` (10 Nov; 31 columns, 500 identical rows) is that repeat broad-zone file with the end push box 2.251-2.349 V (7.5 / 4.5 mm: a 3 mm band centered on the 4-8 mm zone). Bounds use the same 4 mm = 2.365 V / 8 mm = 2.235 V interpolation as `05_narrow_zone_4p5-6p5mm_...` (0.0325 V/mm, rounded to mV); the voltage midpoint stays 2.300 V. `repeat trials` stays 1. The 4.5-6.5 mm file is a different band (2 mm, centered at 5.5 mm). Not bench-tested; run with anaconda on 10-13 Nov and blackmamba on 13 Nov (this file or its `home2p45` copy).

`home2p45-2p51` copies (10 Nov): each training file whose home push box was 2.46-2.51 V has a duplicate with column 1 = 2.45 and column 3 still 2.51. The name token `home2p46-2p51` is `home2p45-2p51`. Row count, column count and every other field match the source. The mixed-file copy changes only the 250 cube rows; its touch rows stay home 0-5 V. Originals are unchanged. Not bench-tested. Sessions from 10 Nov ran some of these files or their originals; EVENTS cannot tell the two home boxes apart.

- `02_micro_touch_velocity_100ms_thr0p006_smooth_2s_home2p45-2p51_1p5ul.txt`
- `02_micro_touch_velocity_100ms_thr0p006_smooth_3s_home2p45-2p51_1p5ul.txt`
- `02_micro_touch_velocity_200ms_thr0p006_smooth_1hr_home2p45-2p51_1p5ul.txt`
- `02_micro_touch_velocity_200ms_thr0p006_smooth_2s_home2p45-2p51_1p5ul.txt`
- `02_mixed_touch1_cube1_100ms_thr0p006_smooth_10s_home2p45-2p51_2ul.txt`
- `03_push_distance_200ms_home2p45-2p51_end2p40_1s_1p5ul.txt`
- `03_push_distance_200ms_home2p45-2p51_end2p43_1s_1p5ul.txt`
- `04_broad_zone_4-8mm_hold50ms_home2p45-2p51_1s_1p5ul.txt`
- `04_broad_zone_4-8mm_hold50ms_home2p45-2p51_1s_1p5ul_repeat.txt`
- `05_narrow_zone_4p5-6p5mm_hold50ms_home2p45-2p51_1s_1p5ul.txt`
- `05_narrow_zone_4p5-7p5mm_hold50ms_home2p45-2p51_1s_1p5ul_repeat.txt`

**Home box opened on the back side (8 Dec):** in every `training/06_spout_*` and `training/07_perturbation_pilot_*` file, `home X2` (column 3, the high end of the home push box) is 5.00 on all rows (was 2.51 or 2.52), so home is push 2.45-5.00 V: any cube position at or behind 2.45 V (forward push lowers the voltage). Only that column changed. The seven `06_spout_*` files with `home2p45-2p51` / `home2p45-2p52` in their name were renamed to `home2p45-5`. Where an entry below says home 2.45-2.51 or 2.45-2.52 V, that was the value until 8 Dec, including for every session run with these files before then; the pre-8 Dec versions are in git history. `06_delay_*`, `07_expert`, `08_shadow` and the `push_bench_*` files are unchanged. Not bench-tested with the new bound.

`training/06_spout_move_narrow_zone_4p5-7p5mm_hold50ms_home2p45-5_1s_1p5ul_repeat.txt` (13 Nov; 31 columns, 500 identical rows) is `05_narrow_zone_4p5-7p5mm_hold50ms_home2p45-2p51_1s_1p5ul_repeat.txt` with `spout extend` (column 24) = 2.00 V, `spout settle` (column 25) = 200 ms, `consumption` = 1500 ms, and ITI (`timeout`) = 2800 ms. `spout retract` (column 27) = 1.00 V. There is no retract-settle column: the water loop writes the retract command and ends. 200 ms settle is a starting value, not a measured travel time. The water loop (cue 50 + settle 200 + water 58 + consumption 1500 = 1808 ms) runs in parallel with the ITI, and both start at success. The retract write is at 1.81 s; a 2.0 s ITI let the go cue start 0.19 s later, while a 2 V to 1 V move is 6 mm and takes about 0.24 s at the actuator's 25 mm/s no-load speed. 2800 ms gives about 1 s after the retract write before the go cue can fire. A 5000 ms ITI was tried the same day so the post-move actuator whine would finish before the go cue, and rejected: that interval is too long for the task. The whine is the L12-I position loop, not a file setting. Set `Session start spout (V)` to 2.0 before Run so the spout is already out; the first success still writes 2.00 V, waits 200 ms, delivers water, waits 1500 ms, then writes 1.00 V. A timeout leaves it at 2.0 V. Later successes extend from 1.00 V again. Normal Stop still retracts to 0 V. Reload the file after this edit; a running VI keeps the copy it loaded. Bench runs `spoutretracttest1-5` on 13 Nov were not written up. Run with anaconda on 13 Nov (session 1: 4 successes in 149 trials over 15 min; session 2 went back to the fixed-spout file).

`training/06_spout_blocks_2mm_3mm_narrow.txt` (16 Nov; 31 columns, 500 rows in four blocks) is the first moving-spout file with mixed rows. All rows are built from `05_narrow_zone_4p5-7p5mm_hold50ms_home2p45-2p51_1s_1p5ul_repeat.txt`: home 2.45-2.51 V, `home TO` 200, `move time` 1000, 58 ms water, cue 50, delay 0, `repeat trials` 1.
- Rows 1-30: that file with `spout extend` = `spout retract` = 2.00 V, so the spout stays out at 2 V. Timing as in the source: settle 0, consumption 1000, ITI 1500.
- Rows 31-60: pad + velocity: pad release, then paid when `vel threshold` 0.006 exceeded (the rule of the `02_micro_touch_velocity_200ms_thr0p006_smooth_2s_home2p45-2p51_1p5ul` file): end box 0-1.00 V so only velocity pays, `end TO` 0, `move time` 2000 ms (the velocity file's value; the other blocks use 1000).
- Rows 61-110: success when push ≤ 2.425 V (end box 0-2.425, about 2 mm on the 3 Nov table), `end TO` 0.
- Rows 111-160: the same with push ≤ 2.395 V (about 3 mm, interpolated between the 2 and 4 mm table points), `end TO` 0.
- Rows 161-500: the full 4.5-7.5 mm zone (2.251-2.349 V, `end TO` 50).
- Rows 31-500 move the spout: extend 2.00 V, settle 300 ms, consumption 3500 ms, retract 1.00 V, ITI 5000 ms. The water loop writes the retract command 3.91 s after the success (cue 50 + settle 300 + water 58 + consumption 3500). The ITI starts at the success, so the go cue cannot come until about 1.1 s after the retract write. The 6 mm return takes about 0.24 s at no load. The ITI also applies after timeouts.

With `repeat trials` = 1 a row only advances on a success, so each block length counts rewards, not trials. The EVENTS code 3 value gives the row. Set `Session start spout (V)` to 2.0. The mm values come from the 3 Nov calibration, which predates the 15.1 mm cube; re-centre home on the measured rest. Mixed rows depend on the 5 Nov row-mapping fix, which has not yet been bench-tested with distinct rows, so run `push_bench_spout-loop.txt` first. Not bench-tested, not run with a mouse.

`training/06_spout_blocks_narrow30_then_2mm.txt` (17 Nov; 31 columns, 500 rows) is that block file with the velocity, 3 mm and later zone blocks removed. Rows 1-30 are its stationary-spout zone rows (4.5-7.5 mm, 2.251-2.349 V, `end TO` 50, extend = retract = 2.00 V, settle 0, consumption 1000, ITI 1500). Rows 31-500 are its 2 mm rows (push ≤ 2.425 V, end box 0-2.425, `end TO` 0, no far wall, `vel threshold` 0, spout 2.00 → 1.00 V, settle 300) with consumption 5500 ms and ITI 7000 ms, each 2000 ms longer than the source 2 mm rows. The retract write is at 5.91 s (cue 50 + settle 300 + water 58 + consumption 5500), so the 7000 ms ITI still leaves about 1.1 s after that write. `repeat trials` stays 1, so the first block is 30 zone rewards, then up to 470 rewards of the 2 mm push. Set `Session start spout (V)` to 2.0. Not bench-tested, not run with a mouse.

`training/06_spout_blocks_narrow30_then_2mm_spout2p6-3p5.txt` (17 Nov; 31 columns, 500 rows) is `06_spout_blocks_narrow30_then_2mm.txt` with new spout voltages and shorter moving-spout timing. Rows 1-30 hold the spout at 3.50 V (extend = retract = 3.50; settle 0, consumption 1000, ITI 1500 as before). Rows 31-500 move it 3.50 V extended → 2.60 V retracted (was 2.00 → 1.00), settle 300 (unchanged), consumption 3000 ms and ITI 4000 ms (were 5500 / 7000; first set to 3500 / 4300, which the bench file below tested, then shortened on 17 Nov). The pair was picked on the rig on 17 Nov because the post-move L12-I whine was minimal for it (user-reported, by ear, not quantified). On the 6 mm/V bench scale (5 V = 30 mm) the travel is about 5.4 mm, roughly 0.22 s at the 25 mm/s no-load speed. The retract write is at 3.41 s (cue 50 + settle 300 + water 58 + consumption 3000), so the 4000 ms ITI leaves about 0.59 s for the return before the go cue can fire, and the water loop is idle before the next trial can arm (no unpaid-success overlap). Return travel with the tube is not measured. 3.5 V is about 9 mm further out than the 2.0 V extend of the earlier files, so check the spout-to-mouth position at 3.5 V before running. Set `Session start spout (V)` to 3.5. The 3000 / 4000 timing itself has not been bench-run (it has a larger margin than the tested 3500 / 4300). Run with anaconda 18 Nov (identified from EVENTS).

`training/06_spout_blocks_narrow30_then_velocity_spout2p6-3p5_cons4s_iti5s.txt` (18 Nov; 31 columns, 500 rows; first pushed as `..._narrow30_then_2mm_..._cons5s_iti6s.txt` and changed before use) is that file with velocity-paid rows 31-500, longer drinking, and home push 2.45-2.52 V on every row (upper bound was 2.51). Rows 1-30 are otherwise unchanged (4.5-7.5 mm zone, spout held at 3.5 V). Rows 31-500 use the velocity rule of the `06_spout_blocks_2mm_3mm_narrow` velocity block: pad release, then paid when `vel threshold` 0.006 is exceeded, end box 0-1.00 V so push distance never pays, `end TO` 0, `move time` 2000 ms; spout 3.5 → 2.6 V, settle 300, consumption 4000 ms, ITI 5000 ms. Retract write at 4.41 s, so the same ~0.59 s margin before the go cue can fire. Set `Session start spout (V)` to 3.5. Not bench-tested; run with blackmamba 18 Nov (identified from EVENTS).

`training/06_spout_blocks_narrow30_then_2mm_spout2p6-3p5_cons2s_iti3s.txt` (19 Nov; 31 columns, 500 rows) is `06_spout_blocks_narrow30_then_2mm_spout2p6-3p5.txt` with consumption 2000 ms and ITI 3000 ms on rows 31-500 (were 3000 / 4000); nothing else changed (rows 1-30 identical; home 2.45-2.51 V). Retract write at 2.41 s (cue 50 + settle 300 + water 58 + consumption 2000), so the same ~0.59 s margin before the go cue can fire. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse.

`training/06_spout_blocks_narrow30_then_zone_spout2p6-3p5_cons2s_iti3s.txt` (19 Nov; 31 columns, 500 rows) is `06_spout_blocks_narrow30_then_velocity_spout2p6-3p5_cons4s_iti5s.txt` with rows 31-500 paid on the 4.5-7.5 mm zone instead of velocity: end box 2.251-2.349 V, `end TO` 50, `vel threshold` 0; consumption 2000 ms and ITI 3000 ms (were 4000 / 5000). Home push 2.45-2.52 V on every row, as in the source. Rows 1-30 are unchanged (same zone, spout held at 3.5 V, `move time` 1000, consumption 1000, ITI 1500); rows 31-500 keep the source's `move time` 2000 and the moving spout 3.5 → 2.6 V, settle 300. Retract write at 2.41 s, ~0.59 s margin before the go cue. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse.

`training/06_spout_2mm_spout2p6-3p5_home2p45-5_move2s_cons2s_iti3s.txt` (20 Nov; 31 columns, 500 identical rows) has no stationary-spout block: every row is row 31 of `06_spout_blocks_narrow30_then_2mm_spout2p6-3p5_cons2s_iti3s.txt` (push ≤ 2.425 V, about 2 mm, end box 0-2.425, `end TO` 0 so reaching it pays, `vel threshold` 0; spout 3.5 → 2.6 V, settle 300, consumption 2000 ms, ITI 3000 ms; 58 ms water, cue 50, `home TO` 200, `repeat trials` 1) with home push 2.45-2.52 V (was 2.51) and `move time` 2000 ms (was 1000). Retract write at 2.41 s, ~0.59 s margin before the go cue. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse.
`..._move1s_cons2s_iti3s.txt` (23 Nov) is the same file with `move time` 1000 ms (1 s) instead of 2000; every other column is identical. Not bench-tested, not run with a mouse.
`training/06_spout_3p3mm_spout2p6-3p5_home2p45-5_move1s_cons2s_iti3s.txt` (24 Nov; 31 columns, 500 identical rows) is that `move1s` file with the push threshold (`end X2`, column 13) at 2.387 V instead of 2.425 V: the midpoint between the 2 mm threshold and the near edge of the 4.5-7.5 mm zone (2.349 V). About 3.3 mm on the zone files' 0.0325 V/mm interpolation. End box 0-2.387, `end TO` 0, so reaching it pays and there is no far wall; every other column is identical. Not bench-tested, not run with a mouse.
`training/06_spout_broad_zone_4-8mm_hold50ms_spout2p6-3p5_home2p45-5_move1s_cons2s_iti3s.txt` (26 Nov; 31 columns, 500 identical rows) is that `3p3mm` file paid on the broad 4-8 mm zone instead of a threshold: end push box 2.235-2.365 V (as in the `04_broad_zone_4-8mm_*` files) and `end TO` 50 ms, so the cube must stay in the zone for 50 ms and pushing past 8 mm leaves it. Every other column is identical (home 2.45-2.52 V, `move time` 1000, spout 3.5 → 2.6 V, settle 300, consumption 2000, ITI 3000, 58 ms water, `repeat trials` 1). Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse.

`training/06_spout_narrow_zone_4p5-7p5mm_hold50ms_spout2p6-3p5_home2p45-5_move1s_cons2s_iti3s.txt` (27 Nov; 31 columns, 500 identical rows) is that broad-zone file with the end push box narrowed to 2.251-2.349 V (the 4.5-7.5 mm zone of the `05_narrow_zone_4p5-7p5mm_*` files). Only columns 11 and 13 differ; `end TO` stays 50 ms and every other column is identical. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse.

`training/06_spout_narrow_zone_4p5-7p5mm_hold50ms_spout2p6-3p5_home2p45-5_move1p5s_cons2s_iti3s.txt` (3 Dec; 31 columns, 500 identical rows) is that file with `move time` 1500 ms instead of 1000; every other column is identical, and each row equals the baseline row of the perturbation pilot. Made as the stand-in record for anaconda's 3 Dec session, which actually loaded the pilot file (its 3 Dec version, `07_perturbation_pilot_30baseline_100random_100fixed_270washout_move1p5s.txt` at commit `994c987`) with the Bürkert supply unplugged (no force): the mouse saw this task, but that session's EVENTS still has code 3 at the 2 / 3.3 mm onsets, codes 20 / 21 at 1 / 4 / 7 V and Case 1 stall timeouts with no code 3. Not bench-tested.

`training/07_perturbation_pilot_50baseline_100random_100fixed_250washout_move1p5s.txt` (1 Dec; renamed and changed 4 Dec from `..._30baseline_100random_100fixed_270washout_move1p5s.txt`; 31 columns, 500 rows; the first perturbation file, for blackmamba) is `06_spout_narrow_zone_4p5-7p5mm_hold50ms_spout2p6-3p5_home2p45-5_move1s_cons2s_iti3s.txt` with `move time` 1500 ms (was 1000) and per-row `mag` (column 16), `magtime` (column 17) and `start X2` (column 8); every other column is the same on every row. Column 8 sets when the magnet fires: Case 1 waits until push ≤ `start X2`, then Case 2 logs code 3 and sets the magnet occurrence. 5.00 = at paw release, 2.425 V ≈ 2 mm and 2.387 V ≈ 3.3 mm (the `06_spout_2mm` / `06_spout_3p3mm` thresholds). Perturbed rows drive AO0 at `mag` V for `magtime` = 200 ms (one pulse, codes 20 / 21; changed 3 Dec from 1 / 3 / 5 V and 100 ms to 1 / 4 / 7 V and 300 ms, and on 4 Dec from 300 to 200 ms); `mag` 0 rows keep the dummy `magtime` 25.
- Rows 1-50, baseline: `mag` 0, onset at release (30 rows until 4 Dec).
- Rows 51-150, random: 86 perturbed rows, 1 / 4 / 7 V × onset 2 / 3.3 mm (14-15 of each), and 14 catch rows (`mag` 0, onset at release); no condition twice in a row. Same sequence as before 4 Dec, shifted by 20 rows.
- Rows 151-250, fixed: 95 rows of 4 V at 2 mm and 5 catch rows (`mag` 0, onset at 2 mm) at block positions 56, 63, 74, 82, 91 (rows 206, 213, 224, 232, 241): none in the first 50 fixed trials, then 10 % catch (one per 10 trials of positions 51-100, 7-11 trials apart). Until 4 Dec: 93 + 7 catch at positions 35-78.
- Rows 251-500, washout: `mag` 0, onset at release (270 rows until 4 Dec; the file stays at 500 rows).

Block diagram (one tile per trial): `docs/images/perturbation_pilot_blocks.png` / `.svg` (dark) and `perturbation_pilot_blocks_light.png` / `.svg`, drawn from this file by `scripts/plot_perturbation_blocks.py` (`--theme light` for the light one; rerun after editing the file).

`repeat trials` = 1 on every row (intentional for now): blocks count rewards, washout starts after 250 rewards, and a timed-out perturbed row comes back with the same condition. Force per volt at the cube is not measured (22 Nov coil current: 1 V 0.074 A, 3 V 0.121 A, 5 V 0.18 A; 7 V not measured, current Bürkert setting gives 0.220 A at 10 V). Case 1 movement timeout built in the VI on 1 Dec, not bench-tested yet (`docs/PROJECT_PLAN.md`, "Case 1 movement timeout"): on rows with a 2.425 / 2.387 V start threshold, a mouse that releases and does not push that far should get a timeout (code 5, no code 3 / 20 / 21) at `move time` after release. Set `Session start spout (V)` to 3.5. Not bench-tested. Run with anaconda on 3 Dec with the Bürkert supply unplugged, so no force (user-reported; see the `move1p5s` narrow-zone file above).

`training/07_perturbation_pilot_50baseline_100random_100fixed7V_250washout_move1p5s.txt` (5 Dec; 31 columns, 500 rows) is that pilot file with the fixed block at 7 V (the highest random-block voltage) instead of 4 V: only `mag` (column 16) of the 95 perturbed rows 151-250 changes, 4 → 7. Onset stays 2 mm (2.425 V), `magtime` 200, and the 5 catch rows, baseline, random and washout rows are identical. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse; the Bürkert short-pulse issue in `docs/PROJECT_PLAN.md` (Known bugs) applies.

`training/07_perturbation_pilot_50baseline_100random_100fixed1V_250washout_move1p5s.txt` (6 Dec; 31 columns, 500 rows) is the same 1 / 4 / 7 V pilot with the fixed block at 1 V (the lowest random-block voltage): only `mag` of the 95 perturbed rows 151-250 changes, 4 → 1; onset 2 mm, `magtime` 200, catch rows and other blocks identical. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse; the Bürkert short-pulse issue applies.

`training/07_perturbation_pilot_50baseline_100random_100fixed4V3p3mm_250washout_move1p5s.txt` (7 Dec; 31 columns, 500 rows) is the same 1 / 4 / 7 V pilot with the fixed block at 4 V and onset 3.3 mm: only `start X2` (column 8) of rows 151-250 changes, 2.425 → 2.387, including the 5 catch rows (rows 206, 213, 224, 232, 241; `mag` 0, onset now at 3.3 mm, matching the block's onset). `mag`, `magtime` and the other blocks are identical. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse; the Bürkert short-pulse issue applies.

`training/07_perturbation_pilot_1-3-5V_50baseline_100random_100fixed3V_250washout_move1p5s.txt` (5 Dec; 31 columns, 500 rows) is the same pilot at 1 / 3 / 5 V: only `mag` (column 16) changes, 4 → 3 and 7 → 5 in rows 51-250. The random block keeps the same sequence and onsets (1 / 3 / 5 V × 2 / 3.3 mm, 14-15 each, 14 catch rows, no condition twice in a row), and the fixed block is 95 rows of 3 V at 2 mm plus the same 5 catch rows. `magtime` stays 200 ms. Set `Session start spout (V)` to 3.5. No matching 1-3-5 V bench file yet. Not bench-tested, not run with a mouse; the Bürkert short-pulse issue applies.

`training/07_perturbation_pilot_1-2p25-3p5V_50baseline_100random_100fixed2p25V_250washout_move1p5s.txt` (6 Dec; 31 columns, 500 rows) is the same pilot at 1 / 2.25 / 3.5 V: only `mag` (column 16) changes, 4 → 2.25 and 7 → 3.5 in rows 51-250 (first file with non-integer `mag` values). Same random sequence and onsets, 14 catch rows; the fixed block is 95 rows of 2.25 V (the middle voltage, as in the other variants) at 2 mm plus the same 5 catch rows. `magtime` stays 200 ms. Set `Session start spout (V)` to 3.5. No matching bench file yet. Not bench-tested, not run with a mouse; the Bürkert short-pulse issue applies.

`training/07_perturbation_pilot_1-2p25-3p5V_50ms_50baseline_100random_100fixed2p25V_250washout_move1p5s.txt` (7 Dec; 31 columns, 500 rows) is that 1 / 2.25 / 3.5 V file with 50 ms pulses: only `magtime` (column 17) of the 181 perturbed rows changes, 200 → 50; `mag` 0 rows keep the dummy 25. Same sequence, onsets and fixed block (2.25 V at 2 mm). Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse. The Bürkert did not follow 200 ms pulses reliably with `SEt2` (Known bugs in `docs/PROJECT_PLAN.md`); whether it reaches current within 50 ms with `SEt3` is unknown, so check the coil current on the bench before using it.

`training/07_perturbation_pilot_1-2p25-3p5V_50ms_50baseline_100random_100fixed1V_250washout_move1p5s.txt` (8 Dec; 31 columns, 500 rows) is that 50 ms file with the fixed block at 1 V (the lowest random-block voltage) instead of 2.25 V: only `mag` (column 16) of the 95 perturbed rows 151-250 changes, 2.25 → 1. Onset stays 2 mm (2.425 V), `magtime` 50; the 5 catch rows (206, 213, 224, 232, 241), baseline, random and washout rows are identical. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse; the 50 ms pulse caveat above applies.

`training/07_perturbation_pilot_1-2p25-3p5V_50ms_50baseline_100random_100fixed3p5V_250washout_move1p5s.txt` (10 Dec; 31 columns, 500 rows) is that 50 ms file with the fixed block at 3.5 V (the highest random-block voltage) instead of 1 V: only `mag` (column 16) of the 95 perturbed rows 151-250 changes, 1 → 3.5. Onset stays 2 mm (2.425 V), `magtime` 50; the 5 catch rows (206, 213, 224, 232, 241), baseline, random and washout rows are identical. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse; the 50 ms pulse caveat above applies.

`training/08_random_pert_only_1-4-7V_100ms_50base_2x100random_250wash_move1p5s.txt` (9 Dec; 31 columns, 500 rows) is the 1 / 4 / 7 V pilot with 100 ms pulses and two random blocks instead of random + fixed. Rows 1-50 baseline and 251-500 washout are identical to the pilot file. Rows 51-150 are the pilot's random block with `magtime` (column 17) 200 → 100 on its 86 perturbed rows (`mag` 0 rows keep the dummy 25). Rows 151-250 are an exact copy of rows 51-150: same sequence, onsets and 14 catch rows. Rows 150 → 151 are different conditions, so no condition repeats back to back across the seam. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse. The Bürkert short-pulse caveat applies: check on the bench that the coil reaches current within 100 ms.

`training/08_fixed_pert_only_1V-4V_100ms_50base_2x100fixed_250wash_move1p5s.txt` (10 Dec; 31 columns, 500 rows) has two fixed blocks and no random block, all with 100 ms pulses at onset 2 mm (2.425 V). Rows 1-50 baseline and 251-500 washout are identical to the pilot file. Rows 51-150: 95 rows of 1 V plus 5 catch rows (`mag` 0, `magtime` 25, onset at 2 mm) at block positions 56, 63, 74, 82, 91 (rows 106, 113, 124, 132, 141), the same positions as every pilot fixed block (none in the first 50, then one per 10 trials). Rows 151-250: the same block at 4 V, catch rows 206, 213, 224, 232, 241. Every other column equals the pilot rows. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse; the 100 ms Bürkert caveat above applies.

`training/08_fixed_pert_only_4V-1V_100ms_50base_2x100fixed_250wash_move1p5s.txt` (11 Dec; 31 columns, 500 rows) is that file with the two fixed blocks swapped: rows 51-150 are the 4 V block, rows 151-250 the 1 V block (both 100 ms at 2 mm, catch rows 106, 113, 124, 132, 141 and 206, 213, 224, 232, 241). Baseline and washout are identical; same rows, reordered. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse; the 100 ms Bürkert caveat applies.

`training/08_fixed_pert_only_3V_100ms_50base_4x50fixed_250wash_move1p5s.txt` (12 Dec; 31 columns, 500 rows) has four 50-trial fixed blocks of 3 V, 100 ms at 2 mm (2.425 V). Rows 1-50 baseline and 251-500 washout are identical to the pilot file. Rows 51-100: 50 perturbed rows, no catch. Rows 101-150, 151-200 and 201-250: 45 perturbed rows plus 5 catch rows (`mag` 0, `magtime` 25, onset at 2 mm) at block positions 6, 13, 24, 32, 41, the positions the pilot's fixed-block catches have in its second 50 trials (56, 63, 74, 82, 91 minus 50); catch rows 106, 113, 124, 132, 141, 156, 163, 174, 182, 191, 206, 213, 224, 232, 241. Every other column equals the pilot rows. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse; the 100 ms Bürkert caveat applies.

`training/08_fixed_pert_only_1V_...`, `..._4V_...` and `..._5V_100ms_50base_4x50fixed_250wash_move1p5s.txt` (12 Dec; 31 columns, 500 rows) are that 3 V file with the 185 perturbed rows at 1 V, 4 V and 5 V: only `mag` (column 16) changes; blocks, onset, `magtime` 100 and catch rows are identical. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse; the 100 ms Bürkert caveat applies.

`training/08_pert_catch_trials_4V_100ms_50base_4x50_15pert_250wash_move1p5s.txt` (13 Dec; 31 columns, 500 rows) is the 4 V 4x50 file with force and no-force rows swapped in rows 51-250: the 185 perturbed rows become no-force rows (`mag` 0, `magtime` 25, onset still 2.425 V) and the 15 catch rows become 4 V, 100 ms pulses at 2 mm (rows 106, 113, 124, 132, 141, 156, 163, 174, 182, 191, 206, 213, 224, 232, 241). Rows 51-100 therefore have no force, so the session is effectively 100 unperturbed trials before the first probe. Only columns 16-17 differ; rows 1-50 and 251-500 are identical. Set `Session start spout (V)` to 3.5. Not bench-tested, not run with a mouse; the 100 ms Bürkert caveat applies.

`training/08_prob50_pert_4V_100ms_50base_200prob50_250wash_move1p5s.txt` (14 Dec; 31 columns, 500 rows) is the 4 V 4x50 file with rows 51-250 replaced by a 50 % force block: 100 rows of 4 V, 100 ms at 2 mm (`mag` 4, `magtime` 100, `start X2` 2.425) and 100 no-force rows (`mag` 0, `magtime` 25, onset still 2.425 V, like the catch rows), pseudo-random with 25 of each per 50-row block and at most 3 of the same in a row (Python `random.Random(20261214)`). Forced rows: 53, 55, 58, 60, 61, 65, 68, 70, 71, 72, 74, 76, 79, 81, 82, 83, 85, 86, 87, 89, 92, 94, 95, 99, 100, 102, 105, 106, 107, 109, 110, 111, 113, 115, 117, 118, 119, 121, 122, 125, 129, 132, 136, 137, 140, 141, 143, 144, 147, 150, 151, 152, 154, 155, 158, 162, 166, 168, 170, 171, 175, 177, 178, 181, 183, 184, 185, 188, 189, 191, 193, 195, 197, 198, 200, 201, 202, 204, 205, 206, 208, 210, 211, 212, 215, 217, 219, 223, 224, 226, 228, 231, 234, 235, 239, 243, 244, 246, 248, 250. Only columns 16-17 differ from the 4x50 file; rows 1-50 and 251-500 are identical. Purpose: adaptation at 50 % force probability (between 13 Dec ~7.5 % and 12 Dec ~90 %) and single-trial learning (effect of force on trial n-1 on trial n). With `repeat trials` = 1 a timed-out row repeats with the same condition, so label trials by the code 3 row. Set `Session start spout (V)` to 3.5. Not bench-tested; the 100 ms Bürkert caveat applies.

`push_bench_magnet_1-4-7V_onset2mm-3p3mm_200ms_nocue.txt` (1 Dec; renamed and changed 3 Dec from `push_bench_magnet_1-3-5V_onset2mm-3p3mm_nocue.txt`, and 4 Dec from `..._300ms_nocue.txt`; 31 columns, 18 rows) is the animal-free bench file for the perturbation pilot: pilot rows with no water (`watertime` 0), no reward cue (`cue duration` 0; the go cue still sounds, it has no file column) and the spout held at 2.6 V (extend = retract = 2.60; set `Session start spout (V)` to 2.6). Rows 1-6 are 1 V, 7-12 4 V, 13-18 7 V (were 1 / 3 / 5 V until 3 Dec, matching the pilot); in each group three rows with onset at 2 mm (2.425 V), then three at 3.3 mm (2.387 V); `magtime` 200 (100 until 3 Dec, 300 until 4 Dec, matching the pilot), `move time` 1500, zone 4.5-7.5 mm with `end TO` 50. `repeat trials` = 1, so each row needs a zone hold to advance. Checks:
- code 20 value = the row's `mag`, code 21 about 200 ms later, AO0 back at 0 V after every pulse;
- code 3 value = row (`scripts/check_row_mapping.py`);
- latency from the `ai1` threshold crossing to code 20 (and to visible cube motion);
- release without pushing for > 1.5 s (Case 1 timeout, built 1 Dec): code 5 about `move time` after code 6, no code 3 / 20 / 21 for that trial, the same row again (`repeat trials`), then a normal next trial;
- Normal Stop during a pulse;
- at 7 V: coil current on the Bürkert display (expect < 0.22 A, the 10 V reading; never above 0.58 A), cube still pushable by hand, Ledex not hot after the six 200 ms pulses.

Not bench-tested.

`push_bench_spout2p6-3p5_water-loop.txt` (17 Nov; 31 columns, 23 rows) is the bench file for that training file, animal-free, built while it had consumption 3500 / ITI 4300 (kept at those values as the record of what was tested). Rows 1-3 are its stationary rows 1-3 (4.5-7.5 mm zone, spout held at 3.5 V); rows 4-23 are its row 31 at that time (push ≤ 2.425 V, spout 3.5 → 2.6 V, settle 300, consumption 3500, ITI 4300), repeated 20 times. `repeat trials` = 1. Set `Session start spout (V)` to 3.5. Trigger each trial by hand: finger on the pad, wait for the go cue, lift, push the cube; to stress the ITI, re-touch the pad and hold the cube home straight after each success. Checks:
- codes 13 / 18 = 3.5 / 3.5 on rows 1-3 and 3.5 / 2.6 from row 4;
- code 4 → code 18 ≈ 3.91 s; code 18 → next code 7 ≥ ~0.39 s, and by eye and ear the spout is back at 2.6 V (and any whine has stopped) before the go cue;
- every code 4 has codes 10-18 (no unpaid success);
- `scripts/check_row_mapping.py` reports 0 problems.

Bench run 17 Nov: user-reported OK (works fine by observation); the EVENTS checks above were not analysed.

`push_bench_spout-loop.txt` (16 Nov; 31 columns, 43 rows) is that block file, shortened for an animal-free bench run. Rows 1-3 are the stationary 2 V block, rows 4-6 the pad + velocity block, rows 7-9 the 2 mm block, rows 10-12 the 3 mm block. Rows 13-28 are the full zone with ITI 5000; rows 29-43 are the same with ITI 4600, which leaves about 0.7 s after the retract write, to judge whether the ITI can be shorter. Every row has `repeat trials` = 1. Checks:
- the spout stays at 2 V on rows 1-3 (codes 13 / 18 = 2.0) and goes 2 → 1 V from row 4 (the velocity rows also need a cube movement above 0.006 to pay: flick the cube after release);
- no go cue or arming (code 7 / 6) comes before the code 18 retract plus travel, even with a finger kept on the pad and the joystick held home;
- every code 4 has codes 10-18 (no unpaid success);
- `scripts/check_row_mapping.py` reports 0 problems.

Not bench-tested.

`push_bench_row-mapping.txt` (5 Nov) is the bench file for the parameter-row mapping fix (`docs/PROJECT_PLAN.md`, "Parameter-row mapping"). 40 rows, 28 columns. Odd rows are touch-and-release (all boxes 0-5 V, pay at pad release); even rows need a push (home push 2.43-2.53 V, end push 0-2.40 V). Every row has its own `watertime` (50 + row number, 51-90 ms) and `move time` (2000 + 50 × row number, 2050-4000 ms), so `scripts/check_row_mapping.py` can tell which row each code 15 value and timeout came from. All rows `home TO` 100, ITI 2000, cue 50 ms, delay 0, consumption 1500, spout columns 0, `mag` 0, `vel threshold` 0. No animal. Not bench-tested.

`push_bench_repeat-trials.txt` (5 Nov) is the bench file for `repeat trials`: `push_bench_row-mapping.txt` with `reward on touch` 0, `joystick only` 0 and `repeat trials` appended. 40 rows, 31 columns. `repeat trials` is 0 on rows 4, 8, ..., 40 and 1 on every other row, so even rows 2, 6, 10, ... repeat after a timeout and rows 4, 8, 12, ... do not; odd rows pay at release and test that a success still advances with the flag on. `scripts/check_row_mapping.py` follows the repeats (expected row, code 3 value, `watertime`, timeout length). No animal. Not bench-tested.

`training/01_pad_touch_50ms_release_2ul.txt` and `training/01_pad_touch_100ms_release_2ul.txt` (3 Nov) are the matching `_3ul` files with `watertime` = 70 ms (~2 µl, interpolated as above; measure before use). 250 rows, 27 columns, nothing else changed. Not bench-tested; zuchon's 3 Nov session ran one of the `_release_2ul` files.

Raw-rule history (before the 22 Oct smoothing edit): noise on 20-21 Oct (paw on pad, cube untouched) had a 99.99th percentile of 7.8-8.0 mV and a max of 9-11.6 mV (same at lag 10-50 ms); with the 50 ms lag, 0.012 gave 0 noise onsets in 224 min. Bench-tested without a mouse on 22 Oct (touch pays, slow micro-push pays at lag 50). The smoothed rule's noise max is ~0.0045, hence the 0.006 files.

Restored historical day-one files (exact copies from git, kept so every recorded session has its file;
session map in `docs/PROJECT_PLAN.md`): `training/02_micro_push_day1_restpad_home2p475.txt` (16 Oct: home 2.475-2.51,
success < 2.47, `home TO` 50, ITI 1500), `training/02_micro_push_day1_restpad_home2p44-2p49_hold100_end2p35.txt` and
`_hold100_end2p40.txt` (19 Oct: home 2.44-2.49, `home TO` 100, success < 2.35 / < 2.40, ITI 1500). The current
`_home2p44-2p49.txt` (from 20 Oct) has `home TO` 50 and success < 2.40.

Boxes are two corners `(X1, Y1, X2, Y2)`. Write the smaller voltage first in
each pair. **Do not trust the words X and Y.** The names in the loader are not
the NI-MAX channel names. White / push goes in the **X** columns (1, 3, 11, 13).
Red / lateral goes in the **Y** columns (2, 4, 12, 14). A 09/09/26 file with
the forward band in the Y slots paid out only when red moved. The 27-column
files already use this order; user confirmed that on 29 Sep 2026. Likely
cause: after `joysticklickframe_push` was reordered to `[Y, X, rest pad]`, Case 3
still compares index 0 to the X box and index 1 to the Y box.

## Shared settings

Scale measured 3 Nov 2026 on the current mount: **0.0295 V/mm** over 0–8 mm
(lower V = forward; 10 mV ≈ 0.34 mm; `calibration/joystick-volts-mm.md`). The
older stage files below were written with the 08/09/26 eyeball 0.030 V/mm.

Home voltage is not a fixed rig constant. It changes when the joystick shaft
or the object is fitted or removed. Remeasure before loading a file from
another mechanical setup.

The table below is the **08–09 Sep** calibration (rest **2.50 V**). It still
describes `02_micro_push.txt` and stages 03–08. It is not the current
object-on setup. For that setup use
`training/02_micro_push_day1_5s_8ul.txt` (rest about **2.25 V**, home
2.225–2.350, `home TO` 1 ms, reward 0.00–2.22) or the two pad-contact shaping files.
User confirmed those later files on 29 Sep 2026.

| Field | Value | Why |
| --- | --- | --- |
| Home X (push) | 2.46–2.54 | Rest 2.50 ± 0.035 |
| Home / end Y (lateral) | 2.40–2.65 | Wide so red noise does not fail the trial |
| `home TO` | 250 ms | User 09/09/26 |
| `start TO` | 0 | Rest pad + home replace the start-box wait |
| `watertime` | 185 ms | ~6 µl |
| `timeout` (ITI) | 1000 ms | |
| `move time` | 30000 ms | Clock still starts at Case 2, not paw lift |
| `mag` / `magtime` / `light` | 0 / 25 / 0 | No resistance yet |
| `reward delay` | 0 ms stages 2–5; stage 6 ramps 0/250/500/1000; 500 ms expert/shadow | Final default can move to 1000 ms after validation |
| `cue duration` | 50 ms | |
| `spout extend` / `retract` | 3.0 V / 0 V | |
| `spout settle` / `consumption` | 2000 / 2000 ms | |

Advance a stage after the criterion on **two consecutive days**. Change only
one important thing at a time.

## Files that exist

This table covers the original stage files and bench presets; files added from
16 Oct 2026 on (touch-and-release, velocity, mixed, distance, broad-zone,
reward-on-touch and joystick-only) are described above, and the session → file
map is in `docs/PROJECT_PLAN.md`.

| File | Stage | Push end box (X) | ~mm from rest | `end TO` | Rows | Extra |
| --- | --- | --- | --- | --- | --- | --- |
| [push_bench_wide-zone.txt](push_bench_wide-zone.txt) | Hand test | 2.20–2.35 | 5–10 mm, wide | 50 | 80 | delay 0 |
| [push_bench_full-system.txt](push_bench_full-system.txt) | No-joystick/base-movement full-system hand test | 0.00–2.22 | manually move base from expert-file home | 0 | 20 | expert home/start and 250 ms rest-pad gate; 500 ms reward delay; cue, spout 0→3→0 V, 6 µl water; `mag=0` |
| [push_bench_full-system_nocue.txt](push_bench_full-system_nocue.txt) | Same as full-system bench test, silent | 0.00–2.22 | same as above | 0 | 20 | identical except `cue duration` = 0 ms (column 23), so the buzzer is not held HIGH |
| [training/01_pad_contact_shaping_50ms.txt](training/01_pad_contact_shaping_50ms.txt) | 1b supervised pad-contact shaping | 0.00–5.00 | Joystick ignored within 0–5 V | **0** | 125 | 50 ms pad gate (`home TO`); 2 s ITI; 8 µl; fixed 3 V spout |
| [training/01_pad_contact_shaping_250ms.txt](training/01_pad_contact_shaping_250ms.txt) | 1b supervised pad-contact shaping, longer hold | 0.00–5.00 | Joystick ignored within 0–5 V | **0** | 125 | 250 ms pad gate (`home TO`); otherwise identical to the 50 ms file |
| [training/02_micro_push.txt](training/02_micro_push.txt) | 2 Discovery | 2.15–2.45 | past ~1.7 mm, no far wall | **0** | 200 | delay 0 |
| [training/02_micro_push_day1_5s_8ul.txt](training/02_micro_push_day1_5s_8ul.txt) | 2 Day-1 pilot | 0.00–2.22 | permissive threshold from 28/09 live rest 2.25 V and 2.225–2.350 home | **0** | 250 | 1 ms home/rest-pad contact gate; 5 s move; 8 µl; fixed 3 V spout |
| [training/02_micro_push_day1_restpad.txt](training/02_micro_push_day1_restpad.txt) | 2 Day-1 rest pad + micro push (16 Oct) | 0.00-2.47 | home 2.47-2.56 (measured 2.48-2.525 at baseline, object on) | **0** | 250 | 100 ms home + capacitive pad gate; 3 s move; 4 ul (130 ms); 2 s ITI; spout columns 0 V (no spout motion) |
| [training/03_proximal_zone.txt](training/03_proximal_zone.txt) | 3 Proximal | 2.35–2.45 | 1.7–5.0 mm | 50 | 400 | delay 0 |
| [training/04_zone_translate_1.txt](training/04_zone_translate_1.txt) | 4 Shift 1 | 2.31–2.41 | 3.0–6.3 mm | 50 | 400 | delay 0 |
| [training/04_zone_translate_2.txt](training/04_zone_translate_2.txt) | 4 Shift 2 | 2.26–2.36 | 4.7–8.0 mm | 50 | 400 | delay 0 |
| [training/04_zone_translate_3.txt](training/04_zone_translate_3.txt) | 4 Final broad | 2.24–2.35 | 5.0–8.7 mm | 50 | 400 | delay 0 |
| [training/05_zone_refine.txt](training/05_zone_refine.txt) | 5 Refine | 2.27–2.34 | 5.3–7.7 mm, ~2.3 mm wide | 50 | 400 | delay 0 |
| [training/06_delay_0.txt](training/06_delay_0.txt) | 6 Delay 0 | same as expert | same | 50 | 400 | reward delay **0** |
| [training/06_delay_250.txt](training/06_delay_250.txt) | 6 Delay 250 | same | same | 50 | 400 | delay **250** |
| [training/06_delay_500.txt](training/06_delay_500.txt) | 6 Delay 500 | same | same | 50 | 400 | delay **500** |
| [training/06_delay_1000.txt](training/06_delay_1000.txt) | 6 Delay 1000 | same | same | 50 | 400 | delay **1000** |
| [training/07_expert.txt](training/07_expert.txt) | 7 Expert | same as refine | same | 50 | 500 | delay **500** |
| [training/08_shadow.txt](training/08_shadow.txt) | 8 Shadow | same as expert | same | 50 | 300 | delay **500** |

`08_shadow` is geometrically identical to expert (`mag = 0`). The 50 / 75 / 100 / 75
block labels are not in the file; they are session notes until the magnet exists.

Do not load `Full_shoterPull_Training_Task_RIG1` for the push task.

## Full-system bench test

Use `push_bench_full-system.txt` without an animal and without the joystick
fitted; move the base by hand. Its home and start fields are copied exactly
from the older expert-mouse file `training/07_expert.txt`: push/white
2.46–2.54 V, lateral/red 2.40–2.65 V, `home TO=250 ms`, and `start TO=0`.
The success threshold remains the wider bench range 0.00–2.22 V rather than
the expert file's narrow target. Before Run:

1. Keep the Class 3B laser keyed off. Leave the Bürkert/Ledex 12 V supply unplugged.
   The file commands `mag=0`.
2. Stop the manual-reward and standalone rest-pad test VIs. Prime the water line
   until it is bubble-free.
3. Position the base so both live signals are inside the expert home box:
   push/white 2.46–2.54 V and lateral/red 2.40–2.65 V. Set the
   front-panel rest-pad threshold from the live signal; use about 2.5 V
   (the capacitive pad outputs 0 V / 5 V).
4. Set `Session start spout (V)` to **0.0 V** so this test visibly exercises
   both protraction and retraction.

Suggested sequence:

1. Leave the pad untouched and confirm no trial starts.
2. Activate the pad while the object is home, then do not push for 5 s.
   Confirm the movement timeout returns to Case 0 with no cue, water or spout
   motion.
3. Activate the pad again and push the white/push signal below 2.22 V within
   5 s. Confirm one 50 ms cue, 500 ms delay, spout protraction to 3 V,
   2000 ms settle, one 185 ms water pulse (~6 µl), 1500 ms consumption, and
   retraction to 0 V.
4. Repeat several successes, then press normal Stop during idle and during a
   reward sequence on separate runs. Confirm all loops stop, the spout ends
   retracted, acquisition indicators did not freeze, and no DAQ error appears.

The parameter file can select criteria and output timings, but operator
actions determine whether the rest-pad gate, timeout and success branches are
actually exercised. It does not test the magnet; magnet tests follow
`MAGNET_COMMISSIONING.md`.

## Stages that are **not** a parameter file

| Stage | Why | What to do instead |
| --- | --- | --- |
| 1 Habituation (cue → water, no push) | Water loop only wakes on Case 4 | Run `deliverWater_RIG1_cue.vi` once per manual reward. It gives a fixed 50 ms cue, then water for the front-panel `Water on time (ms)` value. |
| Pad-contact shaping (supervised fallback) | Rewards pad contact without requiring joystick movement | Use `training/01_pad_contact_shaping_50ms.txt` (or `_250ms`) only after a hand-contact bench test. Its full-range home/end boxes make joystick position irrelevant within 0–5 V. It does not require release-to-rearm, so held contact can earn another reward after each 2 s ITI; supervise reward count and stop if this is not intended. |
| 6 Delay / retractable spout | Files exist (`06_delay_*`) | Load 0 → 250 → 500; use 1000 only if desired and tolerated. Do not change the zone in those sessions. |
| 8 Shadow block labels | No column for block ID; magnet not yet force-calibrated | Run `08_shadow` as one 300-trial zero-force session. Split 50/75/100/75 later if needed. |
| 9 Experiment (Baseline / Random / Fixed / Washout) | Now one parameter file (1 Dec) | `training/07_perturbation_pilot_50baseline_100random_100fixed_250washout_move1p5s.txt` (see above). Force per volt at the cube is not measured yet. |

## Front panel during these files

The loader and water loop in the repository VI read columns 22–27 from the
file. That extension was runtime-tested on the rig on 09/09/26 and imported
on 21/09/26. The 27/09/26 cluster-order fix for `reward delay` and
`spout retract` is in the same VI. Log the selected filename with the session.

For `02_micro_push_day1_5s_8ul.txt`, set the front-panel
`Session start spout (V)` control to **3.0 V** before Run. The file also writes
3.0 V for both extend and retract, so the spout remains extended throughout
the session; normal Stop still retracts it. Bench testing on 27/09/26 corrected
the loader/water-loop cluster-order mismatch for `reward delay` and
`spout retract`. The front-panel captions were corrected separately without
changing the working underlying labels.

## Loader

`Push Behaviour_MCHALABI.vi` on `master` loads up to 31 columns and the
water loop uses columns 22–27. Loader cases 21–26 are `reward delay`,
`cue duration`, `spout extend`, `spout settle`, `consumption`, and
`spout retract`; cases 27–30 are `vel threshold`, `reward on touch`,
`joystick only`, and `repeat trials`, each added as the LAST entry of the
`exp values` and `exp para array` clusters (default 0). A new optional column
needs the same pattern: new last cluster entry, new loader case, Array Subset
length + 1.

On 27/09/26 the loader cluster and the water-loop cluster had `reward delay`
and `spout retract` swapped because the clusters were the same type of
numbers in a different order. That mismatch was fixed on the rig and is in
the repository VI. The front-panel captions were corrected without renaming
the working labels.

Habituation (cue→water with no push) is still a separate LabVIEW mode. These
columns do not create that.
