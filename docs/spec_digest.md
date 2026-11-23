# Farm Digital Twin & HALO — Specification Digest

This document is the compact token-saving digest of all constants, golden values, tolerances, equations, and section references across the four authoritative specifications:
1. `FarmDigitalTwin_Master_Technical_Reference.pdf` (Master Ref)
2. `FarmTwin_V2_Prompt_Series.pdf` (V2)
3. `Build_Your_Own_Farm_Brain.pdf` (Build-Your-Own)
4. `HALO_Technical_Model_Specification.pdf` (HALO Spec)

---

## 1. Pilot Site & Core Invariants
- **Location**: Jodhpur, NW India (arid zone)
  - Latitude: 26.2389° N
  - Longitude: 73.0243° E
  - Timezone: `Asia/Kolkata` (IST, UTC+05:30; Meridian 82.5° E; Jodhpur is ~9.48° west of IST meridian; true solar noon occurs ~12:36–12:45 IST)
  - CRS: UTM Zone 43N (`EPSG:32643`)
- **Plots (Sub-pixel design fact)**:
  - Plot 1: 800 sq ft = 74.3224 m² (sub-pixel, < 100 m² Sentinel-2 pixel)
  - Plot 2: 600 sq ft = 55.7418 m² (sub-pixel)
  - Plot 3: 1300 sq ft = 120.7740 m² (> 1 Sentinel-2 pixel)
- **Unit Conversions**:
  - `1 sq ft = 0.09290304 m²` (exact)
  - Internal units: mm, mm/day, m, m³/m³, °C, MJ/m²/day (daily) or W/m² (hourly), m², t/ha, kg/ha, INR, kWh, dS/m
  - Conversions only at I/O boundaries; land units (bigha, biswa) never hard-coded.
- **Five-Way Provenance**:
  - `MEASURED`: physical measurement from local instrument or field observation
  - `IMPORTED`: third-party data provider without local sensor
  - `ESTIMATED`: computed from empirical function / pedotransfer with method + uncertainty
  - `MODEL_PREDICTED`: output of simulator/emulator; requires model version + param-set id
  - `MISSING`: null value (null != 0; NASA POWER -999 = MISSING; crop -9.0 = derive at runtime)
  - Append-only observations; separate physical tables; DB trigger forbids MODEL_PREDICTED in observation tables.

---

## 2. Mass-Balance Tolerances & Non-Negotiable Thresholds (R14)
- **Water Balance**: closure within `0.5 mm/season` (raise `MassBalanceError` if violated)
- **Salt Balance**: closure within `1.0 kg/ha/season` (raise `MassBalanceError`)
- **Nitrogen Balance**: closure within `0.5 kg/ha/season` (raise `MassBalanceError`)
- **Carbon Balance**: relative closure within `1e-9` (raise `MassBalanceError`)
- **Zone Area Conservation**: zone areas must sum to plot area within `0.05 sq ft` (`0.0046 m²`).
- **Optimization Allocation Conservation**: allocations must sum to plot area within `0.05 sq ft`.

---

## 3. Golden Reference Values & Tolerances

### 3.1 Solar Position & PV (D6 & Master Ref 11)
- Location: Jodhpur (26.2389 N, 73.0243 E), 1 kWp DC, tilt 26° South, albedo 0.25.
- **True Solar Noon Zenith (1-minute grid scan, tolerance ±0.1°)**:
  - Equinox (2026-03-21): `25.96°` (Analytic: |26.24° - 0.00°| ≈ 26.2°)
  - Summer Solstice (2026-06-21): `2.80°` (Analytic: |26.24° - 23.44°| = 2.80°)
  - Winter Solstice (2026-12-21): `49.66°` (Analytic: 26.24° + 23.44° = 49.68°)
- **Hourly Minimum Zenith (hourly-sampled clock time)**:
  - 2026-03-21: `26.20°`
  - 2026-06-21: `5.39°`
  - 2026-12-21: `50.00°`
- **PV Golden Daily Yields (tolerance: GHI/POA ±2%, DC/AC ±3%)**:
  - `2026-03-21`: GHI = 6.578 kWh/m², POA = 7.400 kWh/m², DC = 6.515 kWh, AC = 6.254 kWh
  - `2026-06-21`: GHI = 7.669 kWh/m², POA = 6.828 kWh/m², DC = 6.097 kWh, AC = 5.848 kWh
  - `2026-12-21`: GHI = 4.054 kWh/m², POA = 6.078 kWh/m², DC = 5.410 kWh, AC = 5.198 kWh
- **Inter-Row Pitch Minimum (Master Ref E11.8)**:
  - $P_{\min} = W_c \left(\cos\beta + \frac{\sin\beta}{\tan\alpha_s}\right)$
  - Worked value: $\beta = 20^\circ, W_c = 2\text{ m}, \alpha_s = 25^\circ \implies P_{\min} = 3.35\text{ m}$.

### 3.2 Reference Evapotranspiration (FAO-56 PM, Master Ref 5.2, E5.1–E5.9)
- Uccle reference verification: ET0 ≈ 3.9 mm/day within ±0.05 mm/day.
- Hargreaves fallback: flagged `ESTIMATED`.

### 3.3 Soil Hydraulics & Runoff
- **Curve Number Runoff (E6.6–E6.7)**:
  - $S = \frac{25400}{\text{CN}} - 254$
  - $I_a = 0.2 S$
  - $Q = \frac{(P - 0.2S)^2}{P + 0.8S}$ for $P > 0.2S$, else $0$.
  - Unit check: $\text{CN} = 75, P = 50\text{ mm} \implies S = 84.67\text{ mm}, I_a = 16.93\text{ mm}, Q = 16.06\text{ mm}$.
- **Saxton-Rawls Pedotransfer Functions (Master Ref 6.1, E6.1–E6.5)**:
  - Sand-rich (Sand 0.85, Clay 0.05, OM 1%): $\theta_{\text{wp}} = 0.034, \theta_{\text{fc}} = 0.087, \theta_s = 0.426, K_{\text{sat}} = 2351\text{ mm/day}, \tau = 1.00$
  - Loam (Sand 0.40, Clay 0.20, OM 2%): $\theta_{\text{wp}} = 0.134, \theta_{\text{fc}} = 0.274, \theta_s = 0.446, K_{\text{sat}} = 329\text{ mm/day}, \tau = 0.66$
  - Clay Loam (Sand 0.30, Clay 0.35, OM 2%): $\theta_{\text{wp}} = 0.216, \theta_{\text{fc}} = 0.355, \theta_s = 0.469, K_{\text{sat}} = 90\text{ mm/day}, \tau = 0.42$

### 3.4 Crop Engine & Tunis Wheat Golden (Master Ref 7, V2-03)
- Model: AquaCrop-OSPy 3.1.2 pinned (HALO PoC @ `a1a616f`), SandyLoam, Wheat planted 15 Oct, simulation 1979/10/01 – 1985/05/30, initial water at FC.
- **Tolerances**: Dry Yield ±3%, Seasonal Irrigation ±5 mm, Daily Canopy Cover ±0.01.
- **Rainfed Dry Yield (t/ha)**:
  - Season 1 (1979–80): 8.930
  - Season 2 (1980–81): 8.393
  - Season 3 (1981–82): 9.139
  - Season 4 (1982–83): 8.776
  - Season 5 (1983–84): 8.710
  - Season 6 (1984–85): 8.913
- **Irrigated Seasonal Irrigation (SMT 70 %, mm)**:
  - Season 1: 36.0 mm
  - Season 2: 85.9 mm
  - Season 3: 62.2 mm
  - Season 4: 111.0 mm
  - Season 5: 50.0 mm
  - Season 6: 36.9 mm
- **Growing Degree Days (GDD)**:
  - $T_{\max} = 34, T_{\min} = 18, T_{\text{base}} = 0, T_{\text{upper}} = 26$:
  - Method 1: $T_{\text{avg}} - T_{\text{base}} = \min(26, (34+18)/2) - 0 = 26$
  - Methods 2 & 3: $(\min(26, 34) + \min(26, 18))/2 - 0 = (26 + 18)/2 = 22$

### 3.5 Salinity & Nutrients (Master Ref 8, 9)
- **Initial Salt Mass**: $S_0 = 6400 \cdot \text{EC}_e \cdot \theta_s \cdot dz$
- **Maas-Hoffman Yield Response**: $Y_r = 100 - b(\text{EC}_e - a)$
  - Wheat: $a = 6.0\text{ dS/m}, b = 7.1\%\text{ per dS/m} \implies \text{EC}_e = 10.0 \implies Y_r = 100 - 7.1(4.0) = 71.6\%$
- **Sodium Adsorption Ratio (SAR)**: $\text{SAR} = \frac{\text{Na}}{\sqrt{(\text{Ca} + \text{Mg})/2}}$
  - $\text{Na}=10, \text{Ca}=3, \text{Mg}=2 \implies \text{SAR} = \frac{10}{\sqrt{2.5}} = 6.32 \implies \text{ESP} \approx 7.5\%$
- **Leaching Requirement (LR)**: $\text{LR} = \frac{\text{EC}_{\text{iw}}}{5\text{EC}_e^* - \text{EC}_{\text{iw}}}$
  - $\text{EC}_{\text{iw}} = 1.5, \text{EC}_e^* = 3.0 \implies \text{LR} = \frac{1.5}{15 - 1.5} = 0.111$; ET = 600 mm $\implies$ Gross = $600 / (1 - 0.111) = 675\text{ mm}$
  - Steady-state LF = 0.2 with $\text{EC}_{\text{iw}} = 1.5 \implies \text{drainage EC} = 1.5 / 0.2 = 7.5\text{ dS/m}$.
- **Justes Nitrogen Dilution Curve**: $N_c = a \cdot W^{-b}$
  - Wheat: $a = 5.35, b = 0.442$; at biomass $W = 5\text{ t/ha} \implies N_c = 5.35 \cdot 5^{-0.442} = 2.63\% \implies 131\text{ kg N/ha}$.
- **Phosphorus/Potassium Yield Response**: $\text{RY} = 1 - \exp[-c(S + eF)]$
- **Gypsum Requirement (GR)**:
  - $\text{GR} = 1, d = 0.15\text{ m}, \rho_b = 1.4\text{ t/m}^3 \implies \text{GR} = 1808\text{ kg/ha}$.

### 3.6 Soil Organic Carbon (RothC, Master Ref 10)
- 5 pools: DPM, RPM, BIO, HUM (active) and IOM (inert).
- Decomposition rate constants: $k = [10.0, 0.3, 0.66, 0.02, 0.0]\text{ yr}^{-1}$.
- Clay content $20\% \implies x = 1.67(1.85 + 1.60 e^{-0.0786 \cdot 20}) = 3.644$; Fractions: $\text{CO}_2 = 0.785, \text{BIO} = 0.099, \text{HUM} = 0.116$.
- Temperature rate factor $a(T)$ at 10 / 25 / 35 °C = $1.10 / 3.80 / 5.76$.
- Maximum topsoil moisture deficit: $\text{TSMD}_{\max} = -42\text{ mm}$.
- Total Organic Carbon (TOC): $16.7\text{ t C/ha}$ for OC 0.5%, bulk density 1.45 g/cm³, depth 23 cm.
- Plant-cover factor switch: $c = 0.6$ (vegetated) / $1.0$ (bare), default ON.
- Analytic checks: C balance $1e-9$, 1-pool decay $C_0 e^{-10t}$, 1000-year equilibrium within 0.1%.

### 3.7 Spacing & Planting Geometry (V2-02)
- Rectangular density: $\rho = \frac{10000}{s_r \cdot s_p}\text{ plants/ha}$
- Triangular density: $A = \frac{\sqrt{3}}{2} s^2 \implies \rho = \frac{11547}{s^2}\text{ plants/ha}$
- Small plot border fraction: $f_{\text{border}} = 1 - \frac{(W - 2b)(L - 2b)}{W \cdot L}$
  - For $20 \times 40\text{ ft}$ ($6.10 \times 12.19\text{ m}$), border width $b = 0.5\text{ m}$: $f_{\text{border}} = 23.3\%$.
- Initial Canopy Cover (CC0): $\text{CC}_0 = \rho \cdot \text{seed\_cover}(\text{cm}^2) \cdot 10^{-8}$. Must use explicit zone population, not generic defaults.
  - Sorghum: 148,148 plants/ha (Indian typical) vs 74,000 (AquaCrop default)
  - Cotton: 49,383 plants/ha vs 120,000
  - Potato: 83,333 plants/ha vs 40,000
- Yield-Density Response:
  - Holliday: $Y = \frac{\rho}{\alpha + \beta \rho}$
  - Economic optimum: $\rho^* = \frac{\sqrt{P \alpha / c_{\text{plant}}} - \alpha}{\beta}$
  - Unit check: $\alpha = 0.5, \beta = 0.01, P = 20, c_{\text{plant}} = 0.4 \implies \rho^* = 450\text{ plants/ha}, Y = 90$.
- Stand Feasibility: Stand rejected if $< 2$ full rows or $< 4$ plants/row.

### 3.8 Hydraulics (V2-06)
- Emitter discharge: $q = k \cdot h^x$ ($x \approx 0.5$ turbulent, $x = 0$ pressure compensating).
- Hazen-Williams head loss: $h_f = 10.67 \frac{L \cdot Q^{1.852}}{C^{1.852} D^{4.871}}$
  - Unit check: $L = 50\text{ m}, D = 32\text{ mm}, C = 150, Q = 1.8\text{ m}^3\text{/h} \implies h_f = 0.73\text{ m}$.
- Emission Uniformity: $\text{EU} = 100 \left(1 - \frac{1.27 \text{CV}}{\sqrt{n}}\right) \frac{q_{\min}}{q_{\text{avg}}}$.
- Pump Power: $P_{\text{kW}} = \frac{\rho g Q H}{1000 \eta}$
  - Unit check 1: $Q = 1.8\text{ m}^3\text{/h}, H = 35\text{ m}, \eta = 0.45 \implies P = 0.38\text{ kW}$.
  - Unit check 2: $H = 30\text{ m}, \eta = 0.50 \implies 0.1635\text{ kWh/m}^3$.

### 3.9 Shading & Agrivoltaics (V2-07, Master Ref 11, 12)
- Shadow length: $L = h / \tan(\alpha)$
- Solar noon elevation: $\alpha_{\text{noon}} = 90^\circ - |\phi - \delta|$
  - Jodhpur Dec ($\delta \approx -23.44^\circ$): $\alpha \approx 40.3^\circ$; $3\text{ m}$ obstacle casts $\sim 3.5\text{ m}$ shadow.
  - Jodhpur June ($\delta \approx +23.44^\circ$): $\alpha \approx 87.2^\circ$; $3\text{ m}$ obstacle casts $\sim 0.15\text{ m}$ shadow.
- Sky View Factor (SVF): $\text{SVF} = 1 - \frac{a}{\sqrt{a^2 + h^2}}$
- Beam transmission: $\tau_{\text{beam}} = 1 - \frac{w}{P}$
- Agrivoltaic crop shade response: $\text{RY}(f) = \frac{Y_{\text{shaded}}}{Y_{\text{open}}} = f^\beta$ ($\beta < 1$ shade tolerant, $\beta = 1$ proportional, $\beta > 1$ shade sensitive).
- Land Equivalent Ratio: $\text{LER} = \text{RY} + \frac{E_{\text{AV}}}{E_{\text{ref}}}$.

### 3.10 Sensitivity & Value of Information (Master Ref 14, 16)
- Ishigami benchmark recovery (N = 2¹⁴, tolerance ±0.03):
  - First-order Sobol indices: $S_1 = (0.314, 0.442, 0.000)$
  - Total Sobol indices: $S_T = (0.558, 0.442, 0.244)$
- Preposterior VOI properties: $\text{EVSI} \le \text{EVPI}$; $\text{EVPI} = 0$ when a single decision dominates all scenarios.

### 3.11 Optimization & Finance (Master Ref 13, 16)
- CVaR MILP Prototype (Rockafellar-Uryasev):
  - 3 plots $\times$ 3 options $\times$ 50 scenarios, $\alpha = 0.8, \lambda = 0.5, \text{budget} = 5.0$ lakh INR.
  - Optimal objective: `2.98`, Mean NPV: `5.379`, CVaR: `0.581`.
  - When $\lambda = 0$, matches expected-value optimum.
- Financial Metrics:
  - Cashflow: $-\text{INR } 1000$ at $t=0$, $+\text{INR } 300$ at $t=1..5$, discount rate $10\% \implies \text{NPV} = 137.24\text{ INR}, \text{IRR} = 15.24\%$.
  - Equal Monthly Installment (EMI): Principal 1,00,000, 12% annual rate, 12 months $\implies \text{EMI} = 8885\text{ INR}$.

---

## 4. Evidence from Flagship Experiments (Build-Your-Own)
- **E1 (FastTwin Emulator)**:
  - 1,800 simulated wheat seasons.
  - Season-blocked split: $R^2 \approx 0.82$, 90% conformal coverage = `0.94`.
  - Random split: apparent coverage collapses to `0.42` (massive leakage).
  - Unseen soil extrapolation: $R^2 = -0.21$; input-range guard flags 100% of out-of-range soils.
  - Crop failure: MAE is 3.4× higher during failure; model failure via classifier + conditional regression.
- **E2 (Data Efficiency & Multiplier)**:
  - Multiplier yield-gap model achieves $-65\%$ error at $n=16$ seasons.
  - Hierarchical pooling stabilizes farm-level predictions.
- **E3 (Residual ML Gate — D1 Override)**:
  - Residual ML requires several hundred pooled plot-seasons to beat generic/calibrated physical models.
  - Ladder gate: Generic $\to$ Multiplier $\to$ Calibrated physical $\to$ Hybrid ML. Skill score $SS = 1 - \frac{\text{RMSE}_{\text{candidate}}}{\text{RMSE}_{\text{baseline}}} > 0$.
- **E4 (Planner Exactness)**:
  - Exact CVaR MILP solves in `21 ms` on CPU. Learned planner is rejected; keep exact solver.

---

## 5. HALO Model Specification (HALO Spec)
- **Hyperparameters (App. C & config.py)**:
  - Set Encoder: ISAB $\times 4$, $m = 16$ inducing points, hidden dimension $d = 128$, heads $= 4$, PMA seeds $= 4$, context embedding dimension $e_z = 256$.
  - Spline Flow Head: 8 coupling layers, 3 hidden layers $\times 128$, 8 bins, tail bound 5.
  - Flow Matching Head: 4 layers $\times 256$, 50 integration steps.
  - Optimization: AdamW lr $3\times 10^{-4}$ with cosine decay, weight decay $1\times 10^{-4}$, gradient clip $5.0$.
  - Batch size: 512.
  - Observation token masking: Beta(2, 2) dropout distribution.
  - Posterior draws: $M = 256$ for runtime inference (1000 for SBC).
  - Discrepancy Prior ($\Delta$): yield bias log $\sigma = 0.10$, phenology timing $\pm 5\text{--}10\text{ d}$, stress multiplier $\times [0.7, 1.3]$, sensor bias $\sigma = 0.03$.
  - Conformal alpha: $\alpha = 0.1$ (target 90% coverage), $\ge 3$ held-out seasons.
  - Typicality percentile threshold: 0.99.
  - Inference Latency Target: $\le 10\text{ ms/zone}$ on CPU.
- **Diagnostics Targets (HALO 5.7 & 8)**:
  - B1 (SBC/TARP): KS test $p > 0.01$, TARP coverage error within $\pm 0.05$.
  - B2 (C2ST vs MCMC): Classifier 2-Sample Test $\le 0.60$, posterior mean error $\le 0.1$ prior SD, $\ge 10^4\times$ faster.
  - B3 (Hierarchical pooling): $\ge 20\%$ lower error at $n \le 5$ seasons.
  - B4 (Discrepancy audit): Conformal coverage $\ge 0.85$ under injected simulator discrepancy.
  - B5 (Field validation): Positive CRPS skill score, 90% coverage in $[0.80, 0.97]$.
  - B6 (Sequential design): Top-1 measurement choice agreement $\ge 80\%$.
  - B7 (PlotPure unmixing): fCover RMSE $\le 0.10$ for $55\text{--}125\text{ m}^2$ plots.
  - B8 (Operational latency): $\le 10\text{ ms/zone}$, bit-reproducible training.
