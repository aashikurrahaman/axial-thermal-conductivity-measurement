# How well do brass and stainless steel conduct heat? An axial conduction experiment

*M2 International Master in Transportation and Energy, INSA Hauts-de-France · Heat Transfer lab (Lab 3) · autumn 2026*

How do you measure how well a metal conducts heat? In principle it is simple: push a known amount of heat through a bar, measure how fast the temperature falls along it, and apply Fourier's law. In practice the hard part is knowing **how much heat really goes through the bar**. We clamped three cylindrical samples (brass Ø 25 mm, stainless steel Ø 25 mm, brass Ø 15 mm) between a heated body and a water-cooled body, and read nine thermocouples along the stack at two or three heater settings. That gave 8 runs and 72 temperatures.

This page is my own write-up of our group lab. All the numbers can be regenerated from the raw readings with a short Python script ([`analysis/analyse.py`](analysis/analyse.py)). Where I went beyond the report we handed in, I say so.

| | |
|---|---|
| **Team** | Nirav Prajapati, Ashikur Rahaman, Dhiman Chandra Sarker, Hamza Bassou |
| **Supervisor** | Jérémy Basley |
| **Measurements** | 29 September 2026 (date on the acquisition PC); technical note handed in on 9 October 2026 |
| **Deliverables** | Technical note and a reverse-lecture presentation |
| **Tools** | DIDATEC PCT 010 conduction bench and its acquisition software, Excel, Python |

## In short

- **The temperature profiles behave as they should.** The temperature falls along the stack and the slope grows with heater power. Stainless steel shows a steep drop inside the sample, brass hardly any, and the thinner brass sample has a steeper drop than the thick one.
- **Using the heater's electrical power (method A, what we submitted), conductivity comes out too high and unstable.** Brass gives 114 to 167 W/m·K. Stainless gives 20.5 to 36 W/m·K, which is 1.3 to 2.4 times the handbook value. The same sample moves by up to ±28 % from one run to the next. The reason is that part of the heater power escapes to the room before it reaches the sample.
- **My re-analysis (method B) uses the hot and cold bodies as built-in heat-flux meters.** This takes the heater power out of the calculation. Each sample then stays within **±5 %** across runs. Stainless comes out at **0.154 × the conductivity of brass**, which is 16 to 18 W/m·K if the brass is taken at the handbook 110 W/m·K. That is within 16 % of the handbook value for AISI 304.
- **One typo in the log.** While checking every logged number against our photos of the acquisition screen, I found one typing slip: stainless at 70 %, probe T5, 62.7 °C typed for 52.7 °C. It changes no conductivity value, but it put a false kink in the plotted profile.

## Why it matters

Thermal conductivity decides how fast heat can be pulled out of a battery cell, a power-electronics module or a motor winding. It also decides how well a housing or a wall keeps heat in. Handbook values are a starting point. Real parts are made of specific alloys, joined through imperfect contacts and surrounded by things that leak heat. This lab is a small version of that problem. The physics fits in one line, and the difficulty lies in the experiment: losses, contact resistance, and knowing when the rig has settled.

## The bench

![The DIDATEC PCT 010 bench in the INSA lab](photos/bench_overview.jpg)

*Figure 1. The conduction bench we used (DIDATEC PCT 010, "Conduction thermique des solides"). The axial module is the white, PTFE-sleeved stack at the front, with probe blocks 1–3, 10–12 and 13–15 on top. The white disc at the back right, with probes 16–21, is the radial module, which this write-up does not cover. The front panel holds the ammeter, the voltmeter and the Watlow temperature regulator. Photo taken by our group during the session.*

![Simplified drawing of the axial stack](figures/setup_schematic.svg)

*Figure 2. My simplified drawing of the axial stack (not to scale; the lab manual's sketch is not reproduced here). A heater cartridge warms the hot body. Heat then crosses the 30 mm sample and leaves through the water-cooled cold body. Nine probes, 10 mm apart, measure the temperature: three in each piece. A PTFE sleeve and silicone putty reduce the heat lost to the room, and conductive paste improves the two contacts.*

<p align="center">
  <img src="photos/axial_stack_closeup.jpg" width="49%" alt="Close-up of the axial stack with probe blocks 1-3, 10-12 and 13-15">
  <img src="photos/control_panel.jpg" width="49%" alt="Front panel with ammeter, voltmeter and Watlow regulator">
</p>

*Figure 3. Left: the axial stack with the brass Ø 25 mm sample clamped in place. Probe blocks 1–3 sit on the hot body, 10–12 on the sample and 13–15 on the cold body. The water connections are on the right, next to the red clamp lever. Right: the front panel, with the ammeter (mA), the voltmeter (V) and the Watlow EZ-ZONE regulator that sets the heater output.*

| Sample | Diameter | Length | Probes in the sample | Heater settings tested |
|---|---|---|---|---|
| Brass | 25 mm | 30 mm | T10, T11, T12 | 30 %, 70 %, 100 % |
| Stainless steel | 25 mm | 30 mm | T4, T5, T6 | 30 %, 70 %, 100 % |
| Brass | 15 mm | 30 mm | T7, T8, T9 | 70 %, 100 % |

The hot body always carries T1–T3 and the cold body T13–T15. The exact alloys of the samples were not given to us.

### How we measured

1. Opened the cooling water and checked that it was circulating. Switched the bench to axial mode and started the acquisition software.
2. Checked for conductive paste on both contact faces, placed the brass Ø 25 mm sample between the hot and cold bodies, and clamped it.
3. Set the heater level on the regulator and waited the 5–10 minutes the lab manual recommends.
4. Read the nine temperatures, and took a photo of the screen as a back-up.
5. Repeated at the next heater level, then for the stainless sample and the brass Ø 15 mm sample, in that order.

To know the heater power, we read the panel meters at 100 %: **U = 200 V and I = 0.195 A, so P = 39.0 W**. The heater is rated 50 W. For the lower settings we scaled this in proportion, **P = setting × 39.0 W**: 11.7 W at 30 %, 27.3 W at 70 % and 39.0 W at 100 %.

![Screenshot of the acquisition software for brass D25 at 70 %](photos/screen_brass_d25_70pct.jpg)

*Figure 4. The acquisition software during the brass Ø 25 mm run at 70 %, as photographed by our group. The plot shows the nine active probes from the hot side (1–3, red) through the sample (4–6, yellow) to the cold side (7–9, blue). The column on the right lists all fifteen channels. The ones not in the stack (here T4–T9) belong to the samples waiting on the bench.*

## The physics in a few lines

In steady state, with no heat escaping sideways, the same heat flow Φ crosses every slice of the stack, and Fourier's law links it to the temperature slope:

$$\Phi = -\lambda\thinspace A\thinspace \frac{dT}{dx} \quad\Longrightarrow\quad \lambda = \frac{\Phi}{A\thinspace \lvert dT/dx\rvert}$$

The slope inside the sample comes from a least-squares line through its three probes. With equal 10 mm spacing, that is simply $(T_{s3}-T_{s1})/20\ \text{mm}$. The only open question is where Φ comes from:

| | Where Φ comes from | What it assumes |
|---|---|---|
| **Method A: heater power** (our report) | $\Phi = \text{setting}\times U I$ | Every watt of the heater crosses the sample: no losses, and the rig has fully settled |
| **Method B: heat-flux meters** (my re-analysis) | $\lambda_s A_s \lvert g_s\rvert = \lambda_b A_b \lvert g_b\rvert$, where $g_b$ is the mean of the hot-body and cold-body slopes | The heat flowing right next to the sample equals the heat flowing through it |

Method B gives each sample's conductivity relative to the bodies: $\lambda_s/\lambda_b = (A_b/A_s)\thinspace \lvert g_b\rvert/\lvert g_s\rvert$, taking the bodies as 25 mm in diameter. Comparing two samples cancels the unknown body material altogether. To turn the ratios into W/m·K you need one material of known conductivity. Standard comparative test methods such as ASTM E1225 work the same way, with reference bars of known λ. Here I used the brass Ø 25 mm sample and anchored it at 110 W/m·K, the handbook value for cartridge brass at room temperature (Incropera, Table A.1).

## Raw readings

All temperatures in °C. Positions run from the hot end (x = 10 mm) to the cold end (x = 90 mm). s1–s3 are the sample's own probes (see the table above).

| Probe | x (mm) | Brass Ø25 30 % | 70 % | 100 % | Stainless Ø25 30 % | 70 % | 100 % | Brass Ø15 70 % | 100 % |
|---|---|---|---|---|---|---|---|---|---|
| T1 | 10 | 43.6 | 72.6 | 83.7 | 71.1 | 86.9 | 140.2 | 109.8 | 116.2 |
| T2 | 20 | 41.5 | 68.1 | 78.3 | 69.0 | 84.1 | 136.1 | 104.7 | 110.4 |
| T3 | 30 | 39.8 | 64.0 | 73.1 | 67.2 | 81.7 | 132.3 | 99.8 | 105.1 |
| s1 | 40 | 37.7 | 58.4 | 66.0 | 57.6 | 69.0 | 112.1 | 85.4 | 89.8 |
| s2 | 50 | 35.0 | 52.6 | 59.2 | 45.4 | **52.7**¹ | 82.7 | 68.6 | 72.2 |
| s3 | 60 | 33.5 | 49.4 | 55.3 | 34.4 | 38.3 | 56.4 | 60.6 | 63.4 |
| T13 | 70 | 31.5 | 45.1 | 50.2 | 29.1 | 31.4 | 42.8 | 49.8 | 51.6 |
| T14 | 80 | 29.7 | 41.0 | 45.1 | 27.8 | 29.7 | 39.3 | 44.7 | 46.0 |
| T15 | 90 | 27.7 | 37.0 | 40.5 | 26.1 | 27.7 | 35.6 | 39.9 | 41.2 |

¹ Typed as 62.7 in our log; the screen showed 52.7 (see [Checking the log against the photos](#checking-the-log-against-the-photos)). The CSV keeps the logged value, and the script applies the correction openly.

The full set, one row per probe, is in [`data/temperatures_logged.csv`](data/temperatures_logged.csv).

## Results

![Temperature profiles for the three samples](figures/temperature_profiles.svg)

*Figure 5. Temperature along the stack for every run, all on the same temperature scale. For brass Ø 25 mm the line runs almost straight through all three pieces, because the sample conducts about as well as the bodies around it. Stainless steel shows a cliff inside the sample: it conducts about seven times worse than the bodies, so it needs a far steeper slope to carry the heat. The brass Ø 15 mm sample is steeper than the Ø 25 mm one because the same heat has to squeeze through 2.8 times less cross-section. The grey cross is the stainless 70 % value as it was typed in our log; the line uses the value on the screen.*

### Temperature slopes

The first three columns are least-squares slopes over three probes, in K/m. "Cold vs hot body" shows how much weaker the slope is in the cold body than in the hot body. That is a direct sign of heat escaping between the two.

| Run | Heater power (W) | Hot body | Sample | Cold body | Cold vs hot body |
|---|---|---|---|---|---|
| Brass Ø25, 30 % | 11.7 | −190 | −210 | −190 | 0 % |
| Brass Ø25, 70 % | 27.3 | −430 | −450 | −405 | −6 % |
| Brass Ø25, 100 % | 39.0 | −530 | −535 | −485 | −8 % |
| Stainless Ø25, 30 % | 11.7 | −195 | −1160 | −150 | −23 % |
| Stainless Ø25, 70 % | 27.3 | −260 | −1535 | −185 | −29 % |
| Stainless Ø25, 100 % | 39.0 | −395 | −2785 | −360 | −9 % |
| Brass Ø15, 70 % | 27.3 | −500 | −1240 | −495 | −1 % |
| Brass Ø15, 100 % | 39.0 | −555 | −1320 | −520 | −6 % |

### Thermal conductivity, both methods

| Run | Mean sample temperature (°C) | Method A: λ (W/m·K) | Method B: λ / λ of bodies | Method B: relative to brass Ø25 | Method B: λ (W/m·K), brass Ø25 = 110 |
|---|---|---|---|---|---|
| Brass Ø25, 30 % | 35.4 | 113.5 (151.3 if 40 %, see [note](#a-note-on-the-first-power-level-30--or-40-)) | 0.905 | 0.98 | 107 |
| Brass Ø25, 70 % | 53.5 | 123.6 | 0.928 | 1.00 | 110 |
| Brass Ø25, 100 % | 60.2 | 148.5 | 0.949 | 1.02 | 113 |
| Stainless Ø25, 30 % | 45.8 | 20.5 | 0.149 | 0.160 | 17.6 |
| Stainless Ø25, 70 % | 53.3 | 36.2 | 0.145 | 0.156 | 17.2 |
| Stainless Ø25, 100 % | 83.7 | 28.5 | 0.136 | 0.146 | 16.1 |
| Brass Ø15, 70 % | 71.5 | 124.6 | 1.114 | 1.20 | 132 |
| Brass Ø15, 100 % | 75.1 | 167.2 | 1.131 | 1.22 | 134 |

Summed up per sample:

| Sample | Method A: mean (largest deviation) | Method B: mean (largest deviation) | Handbook (Incropera, Table A.1) |
|---|---|---|---|
| Brass Ø25 | 128.5 W/m·K (±15.5 %) | 110 W/m·K by construction (±2.4 %) | 110 (cartridge brass, 300 K) |
| Stainless Ø25 | 28.4 W/m·K (±27.7 %) | **17.0 W/m·K (±5.3 %)** | 15.2–15.9 at 46–84 °C (AISI 304) |
| Brass Ø15 | 145.9 W/m·K (±14.6 %) | 133 W/m·K (±0.7 %) | 110 (cartridge brass, 300 K) |

The handbook range for stainless is interpolated between 14.9 W/m·K at 300 K and 16.6 W/m·K at 400 K, at the mean sample temperature of each run.

![Conductivity by method compared with handbook values](figures/conductivity_by_method.svg)

*Figure 6. Each dot is one run. The orange dots (method A) scatter widely and sit to the right of the handbook marks, which means too high. The blue dots (method B) cluster tightly. For brass Ø 25 mm they sit at 110 by construction, since that is the anchor. The real test is the stainless row, where method B lands just above the handbook band and method A lies far to its right.*

## What we found

1. **Method A overestimates, and more so as the rig gets hotter.** The heater body loses heat to the room through the sleeve and the frame before that heat reaches the sample. For brass Ø 25 mm, the coolest run gives 113.5 W/m·K, close to the handbook. The same sample then climbs to 148.5 W/m·K at 100 %. The bodies tell the same story: the share of the heater power that reaches the stack falls to 0.94 and then 0.80 of its first-level value as the setting goes up.
2. **Stainless steel suffers most.** It conducts six to seven times worse than brass. For the same power the hot body therefore runs much hotter (71–140 °C against 44–84 °C with brass), loses more heat, and takes longer to settle. The 70 % stainless reading looks unsettled. At 30 %, 70 % and 100 %, its hot side sat about 46, 61 and 115 K above room temperature. A settled rig would show rises roughly in proportion to the power (1 : 2.3 : 3.3). The 70 % run, at 1 : 1.3, is the odd one out, and it also gives the worst method A value, 36.2 W/m·K.
3. **Method B is robust.** The heat flow measured right next to the sample does not care how much the heater lost upstream. Run to run, each sample stays within ±2.4 % (brass Ø25), ±5.3 % (stainless) and ±0.7 % (brass Ø15), against ±14.6 % to ±27.7 % for method A. **Stainless conducts 0.154 times as well as our brass Ø 25 mm sample**, with a range of 0.146 to 0.160. The handbook ratio for AISI 304 against cartridge brass is about 0.14 at room temperature.
4. **The two brass samples do not agree.** The Ø 15 mm sample reads 1.21 times the Ø 25 mm one. They may simply be different brasses, which can differ by more than that. Two more things make me cautious about the Ø 15 mm gradient. Its middle probe reads 4.4 K below the straight line through the outer two, in both runs, against 0.6–1.6 K for the other samples. And its 100 % run was probably not fully settled, as the next section shows.
5. **Heat escapes between the hot and cold body, mostly around stainless.** The cold-body slope is 0–8 % weaker than the hot-body slope with brass Ø 25 mm, and 9–29 % weaker with stainless. Method B handles this by averaging the two, but for stainless that average is only good to about ±15 %.

## A note on the first power level (30 % or 40 %?)

Our own records disagree about the first heater level of the very first run (brass Ø 25 mm):

| Source | First level |
|---|---|
| Our technical note and our final spreadsheet | 30 % |
| The instruction sheet of the first version of our spreadsheet | 40 % |
| Handwritten note on our photo of that reading | "D25 40%" |
| Handwritten note on our photo of the first stainless reading | "30%" |

<p align="center">
  <img src="photos/screen_brass_d25_first_level_note.jpg" width="49%" alt="Screen photo of the first brass reading, annotated D25 40%">
  <img src="photos/screen_stainless_30pct_note.jpg" width="49%" alt="Screen photo of the first stainless reading, annotated 30%">
</p>

*Figure 7. Left: our photo of the first brass reading, annotated "D25 40%". The six probes of the two samples still waiting on the bench (T4–T9) read 25.3 to 26.3 °C, about room temperature. Right: the first stainless reading, annotated "30%". The PC clock shows 11:43 on 29/09/2026.*

The data can test this, because the bodies measure the heat that actually arrives. Relative to the first level, the share of heater power reaching the stack at 70 % and 100 % would be:

- **0.94 and 0.80 if the first level was 30 %.** This falls steadily as the rig gets hotter and loses more heat, which is what you would expect.
- **1.26 and 1.07 if it was 40 %.** This would mean the coolest run lost the most heat, which is hard to explain. Its hot-body and cold-body slopes are identical (−190 K/m), so it does not look unsettled either.

I therefore used 30 % for the main tables, but I cannot prove it. With 40 %, method A would give 151.3 W/m·K for that run instead of 113.5. Method B does not depend on the heater setting at all.

## Checking the log against the photos

We photographed the acquisition screen for every run. Going through those photos against the spreadsheet, almost every value matched exactly. Two exceptions:

- **Stainless at 70 %, probe T5:** the screen shows **52.7 °C** both in the yellow box and in the right-hand column, and the plotted point sits near 53 °C. The log says 62.7 °C. It is a typing slip, and it made the logged profile look kinked (69.0 → 62.7 → 38.3 instead of 69.0 → 52.7 → 38.3). The three-probe slope uses only the outer probes, so no conductivity value changes.

  ![Zoom on the stainless 70 % screen photo showing T5 = 52,7](photos/screen_stainless_70pct_T5_zoom.png)

  *Figure 8. Enlarged crop of our screen photo for stainless at 70 %, probes 4–6 (the sample) and 7–8: 69,0 · 52,7 · 38,3. The full photo is [`photos/screen_stainless_70pct.jpg`](photos/screen_stainless_70pct.jpg).*

- **Brass Ø 15 mm at 100 %:** every probe on the photo reads 0.0 to 0.4 K higher than the logged values, with the largest differences on the hot side. The photo and the log were taken at slightly different moments, while the bench was still warming up. That suggests this run had not fully settled.

## Differences from the report we handed in

For anyone comparing this page with our technical note:

- **Slopes.** The tables in the body of our note used a straight-line fit through all nine probes: hot body, sample and cold body together. That blends three materials and two contacts into one slope. It roughly works for brass Ø25, where everything conducts alike, but not for stainless, where it gave −672 K/m instead of −1160 K/m inside the sample (at 30 %). Our conclusion switched to the three-probe sample slopes, and those are the ones used here.
- **First power level.** The conclusion computed both first-level values (151.3 W/m·K for brass, 27.4 W/m·K for stainless) with 15.6 W, i.e. 40 %, while the tables say 30 %. For stainless our photo note says 30 %, so 20.5 W/m·K is the consistent value. For brass, see [the note above](#a-note-on-the-first-power-level-30--or-40-).
- **New on this page:** method B, the T5 correction, the checks against the photos, and every figure except the photos.

## How sure are we?

These are my own estimates. The bench documentation we had gave no sensor specifications.

- **Probe offsets.** During the first run, the six probes of the two idle samples, all at room temperature, read 25.3 to 26.3 °C. Individual probes can therefore disagree by about ±0.5 K. That matters most when the temperature differences are small. In the coolest brass run the two outer sample probes are only 4.2 K apart, so a 0.5 K offset would shift that slope, and λ with it, by about 12 %. At 100 % the gap is 10.7 K, and the same offset matters less than 5 %.
- **Probe positions.** The 10 mm spacing is nominal. An error of ±0.5 mm on each outer probe changes a slope by about ±3.5 %.
- **Heat flow (method B).** For stainless the hot-body and cold-body slopes differ by up to 29 %. Taking their average leaves about ±15 % on the heat that actually crossed the sample.
- **Heater power.** We measured U and I only at 100 % and assumed the power scales in proportion to the setting. Method A depends on that assumption; method B does not.
- **Steady state.** We waited a fixed 5–10 minutes rather than watching for the readings to stop moving. For stainless and for the Ø 15 mm sample, that was probably not always enough.
- **Reference value.** Method B needs one known conductivity. If our brass is not 110 W/m·K, every method B value in W/m·K scales with it. The ratios do not.

## If I ran it again

- **Wait for a steady reading, not a fixed time.** For example, wait until no probe drifts by more than 0.1 K per minute, and write down the time of every reading.
- **Run a zero-heat check first.** With the heater off and everything at room temperature, any differences between probes are their offsets, and they can be subtracted.
- **Include a reference sample of known conductivity.** That turns method B into a proper comparative measurement.
- **Record room temperature and cooling-water flow.** They control the losses and the cold-side temperature.
- **Keep photographing the screen.** It caught a typo, and it settled the timing questions.

## Reproduce the numbers

Python 3 (standard library only):

```
python analysis/analyse.py
```

The script reads [`data/temperatures_logged.csv`](data/temperatures_logged.csv), applies the one documented correction, and prints the slopes and conductivities for both methods, along with the check on the first power level. It writes [`data/results.csv`](data/results.csv) and redraws [`figures/temperature_profiles.svg`](figures/temperature_profiles.svg) and [`figures/conductivity_by_method.svg`](figures/conductivity_by_method.svg). If you open the SVG files directly in a browser, hovering over a point shows its value.

```
├── README.md
├── analysis/analyse.py            the whole analysis, standard library only
├── data/
│   ├── temperatures_logged.csv    72 readings as logged (one row per probe and run)
│   └── results.csv                slopes and conductivities per run, written by the script
├── figures/
│   ├── setup_schematic.svg        my drawing of the stack
│   ├── temperature_profiles.svg
│   └── conductivity_by_method.svg
└── photos/                        our photos from the session (metadata removed)
```

## References

1. F. P. Incropera, D. P. DeWitt, T. L. Bergman and A. S. Lavine, *Fundamentals of Heat and Mass Transfer*, Wiley, Table A.1 (thermophysical properties of selected metallic solids).
2. ASTM E1225, *Standard Test Method for Thermal Conductivity of Solids Using the Guarded-Comparative-Longitudinal Heat Flow Technique*, ASTM International.
3. J. Fourier, *Théorie analytique de la chaleur*, Paris, 1822.
4. INSA Hauts-de-France, M2 Transport & Energy, *Lab 3: Thermal conductivity of materials*, laboratory manual (course material, not reproduced here).

---

*Measurements and the original technical note: Nirav Prajapati, Ashikur Rahaman, Dhiman Chandra Sarker and Hamza Bassou, supervised by Jérémy Basley. Photos: taken by our group during the session. This write-up, the Python re-analysis, the schematic and the charts: Ashikur Rahaman.*
