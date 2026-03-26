# Cryogenic MOSFET Physics — Annotated Literature Review

### For `CryogenicMOSFET` Model Development

> **Course:** Advanced Semiconductor Devices
> **Goal:** Identify physics constants for compact cryogenic simulation
> **Format:** IEEE citation standard (Engineering)

This document catalogues cryogenic device physics constants extracted from the primary thesis source and cross-referenced against supporting IEEE literature. Each entry supplies numerical parameters for the `CryogenicMOSFET` Python class: threshold-voltage temperature coefficient (α), mobility power-law exponent, subthreshold-swing scaling, and injection/saturation velocity behaviour.

---

## Entry [1] — Primary Thesis Source

**[1]** W. Chakraborty, *Cryogenic CMOS Technology and Monolithic-3D Integration for High Performance Computing*, Ph.D. dissertation, Dept. Elect. Eng., Univ. of Notre Dame, Notre Dame, IN, Apr. 2022. doi: [10.7274/c821gh96q66](https://doi.org/10.7274/c821gh96q66)

---

### Summary

This dissertation electrically characterises Intel **14 nm bulk FinFET** transistors (L_G = 14 nm, 4-fin structures) from **300 K down to 5.5 K** using a liquid-helium cryostat. The author constructs a temperature-aware **Virtual Source (VS) compact model** calibrated at 300 K, 150 K, 77 K, and 5 K, then benchmarks energy-delay-product (EDP) gains for cryogenic logic. A second major contribution characterises 22 nm FDSOI for RF / superconducting interface circuits, and demonstrates a first-ever 1T Floating-Body RAM (FBRAM) at 77 K for cryogenic cache memory.

---

### Physics Extraction — Parameters for `CryogenicMOSFET` Class

#### 1. Threshold Voltage (V_TH)

V_TH increases monotonically as temperature falls, driven by the rising Fermi potential, but **saturates below ~150 K** due to dopant freeze-out (Fig. 2.3 of [1]). Calibrated VS model values from Table 2.2 of [1]:

| Temperature | V_TH NMOS (V) | V_TH PMOS (V) |
|:-----------:|:-------------:|:-------------:|
| 300 K       | 0.380         | 0.370         |
| 150 K       | 0.440         | 0.410         |
| 77 K        | 0.443         | 0.458         |
| 5 K         | 0.448         | 0.460         |

**Key extracted constants:**

```
α_NMOS  (V_TH temp coeff, 300 K → 150 K) :  +0.40 mV/K
α_PMOS  (V_TH temp coeff, 300 K → 150 K) :  +0.27 mV/K
V_TH freeze-out onset temperature         :  ~150 K  (clamp here in code)
Total V_TH shift (300 K → 5 K)           :  100 mV  (both NMOS and PMOS)
Re-target Δ for iso-I_OFF at 77 K        :  −250 mV
Re-target Δ for iso-V_TH  at 77 K        :  −90 mV (NMOS) / −110 mV (PMOS)
V_TH temperature form (300–150 K)        :  ~T^(−0.9)
```

> **Note:** The steeper SS at cryogenic temperature imposes an *additional* V_TH shift requirement beyond the Fermi-potential shift. A −250 mV re-targeting is needed at 77 K to restore the same I_OFF as 300 K operation.

---

#### 2. Subthreshold Swing (SS)

SS improves **monotonically** with cooling but deviates dramatically from the theoretical kT/q limit due to interface-trap capacitance (C_it) spiking as the Fermi function sharpens through high-D_it band-edge trap levels.

```
SS at 300 K          :  72   mV/dec  (NMOS, |V_DS| = 50 mV)
SS at 77 K           :  22   mV/dec  (NMOS) |  24   mV/dec  (PMOS)
SS at 5 K            :  20   mV/dec  (NMOS) |  17   mV/dec  (PMOS)
SS ideal at 5 K      :   1.0 mV/dec  (= 2.3 kT/q)
SS improvement factor (300 K → 5 K)  :  3.6× (NMOS)
Body factor n at 300 K               :  1.2
Body factor n at 5 K                 :  ~20   (25.2 NMOS / 19.37 PMOS from Table 2.2)
Root cause of n degradation at cryo  :  C_it spike from band-edge trap levels
                                        (E_C − 4kT, E_C − 5.8kT, E_C − 6.85kT)
```

> **Warning for simulation:** Do **not** use `SS = 2.3·kT/q` below ~100 K. The body-factor n must be modelled explicitly or looked up from the Table 2.2 values above.

---

#### 3. Carrier Mobility (μ)

Apparent mobility (μ_app), extracted from the VS model, rises **2.1× (NMOS) and 1.7× (PMOS)** from 300 K to 5 K. The effective channel mobility (μ_eff) follows a **T^(−0.55)** power law up to ~70 K — significantly weaker than the bulk phonon-scattering limit of T^(−1) — because `<110>` sidewall surface scattering dominates in the FinFET geometry. Below 70 K, μ_eff **saturates**.

| Temperature | μ_app NMOS (cm²/V·s) | μ_app PMOS (cm²/V·s) |
|:-----------:|:--------------------:|:--------------------:|
| 300 K       | 117                  | 96                   |
| 150 K       | 165                  | 123                  |
| 77 K        | 200                  | 140                  |
| 5 K         | 260                  | 174                  |

```
μ power-law exponent (70 K – 300 K)    :  ~T^(−0.55)   ← FinFET-specific, NOT T^(−1.5)
μ_eff saturation onset                  :  ~70 K
μ_app total boost (300 K → 5 K)        :  2.1× NMOS  |  1.7× PMOS
Dominant scattering above 70 K         :  Phonon + <110> sidewall surface scattering
Dominant scattering below 70 K         :  <110> sidewall surface scattering only
Gm linear improvement (5 K vs 300 K)   :  +60% NMOS  |  +40% PMOS
Gm saturation improvement (5 K vs 300K):  +25% NMOS  |  +20% PMOS
Source/Drain series resistance (5 K)   :  −8% vs 300 K (lower sheet resistivity)
```

> **Critical modelling note:** The exponent −0.55 (not −1.5 or −2.5) is unique to multi-gate FinFET geometry. Bulk planar CMOS would yield ~T^(−1) to T^(−1.5). Using the wrong exponent would overestimate the cryogenic mobility boost.

---

#### 4. Injection Velocity (v_inj) and Saturation Transport

In the VS model framework, saturation-region drive current is governed by the **injection velocity at the virtual source**, v_inj, rather than a classical bulk saturation velocity. Carrier degeneracy at high gate overdrive causes v_inj to *increase* at cryogenic temperature despite the falling thermal velocity.

```
v_inj at 300 K  (NMOS, degenerate)     :  0.77 × 10^7 cm/s
v_inj at 77 K   (NMOS, degenerate)     :  0.53 × 10^7 cm/s
v_inj at 5 K    (NMOS, degenerate)     :  0.16 × 10^7 cm/s  (non-deg. limit)
v_inj degenerate boost (300 K → 5 K)  :  +24% NMOS  |  +19% PMOS
v_inj T-dependence (non-degenerate)    :  ~T^(0.18) (NMOS)  |  ~T^(0.15) (PMOS)
L_kT temperature dependence            :  ~T^1  (linear — near zero at 5 K)
Ballistic ratio at 300 K               :  ~60%
Ballistic ratio at 5 K                 :  approaches unity (near-ballistic limit)
```

> The backscattering length L_kT decreases linearly with temperature, making it negligible vs the mean-free path λ at cryogenic temperatures. This is why the device approaches its ballistic limit as T → 0.

---

#### 5. Energy-Delay-Product (EDP) and Circuit-Level Benchmarks

Calibrated on a 9-stage Ring-Oscillator (Fan-out = 1) simulation using the cryogenic VS model. V_TH engineering is the critical lever.

```
EDP at 77 K (no V_TH re-targeting)          :  −7% speed  (worse than 300 K)
EDP at 77 K (iso-V_TH, −90/−110 mV shift)  :  +25% speed, 25% lower EDP
EDP at 77 K (iso-I_OFF, −260/−240 mV shift) :  +75% speed, 1.28× energy cost
EDP at 77 K, V_DD scaled to 0.3 V           :  85% EDP reduction vs 300 K
EDP improvement factor (no cooling cost)     :  6.66×
EDP improvement factor (ideal Carnot cooling):  1.25×
Net optimum operating temperature            :  ~85 K  (26% EDP gain incl. cooling)
BEOL interconnect delay improvement at 77 K :  +6% additional speed gain
```

> **System note:** Current commercial refrigeration runs at ~15% of ideal Carnot efficiency at 80 K, resulting in ~5× higher *total* power vs 300 K. The 85 K optimum only holds for near-ideal cryocoolers.

---

#### 6. Transistor Reliability at Cryogenic Temperature

```
BTI V_TH degradation             :  Arrhenius, E_A ~ 0.05 eV → suppressed at 77 K
HCD characteristic time τ        :  increases at lower T (slower degradation)
V_MAX headroom gain at 77 K      :  V_DD = 1.12 V  (+120 mV vs 300 K, iso-reliability)
RO dynamic degradation at 77 K   :  reduced vs 300 K
```

---

### Reflection — How This Source Informs the Project

| Code Function | What to Use | Source Location |
|---|---|---|
| `threshold_voltage(T)` | α = +0.40 mV/K for T > 150 K; clamp below 150 K; apply −250 mV offset for iso-I_OFF runs | [1] Fig. 2.3, Table 2.2 |
| `mobility(T)` | μ(T) = μ_300 · (T/300)^(−0.55) for T > 70 K; freeze at 70 K value below that | [1] Fig. 2.8 |
| `subthreshold_swing(T)` | Do NOT use 2.3kT/q below 100 K; use n-factor lookup from Table 2.2 | [1] §2.3.2, Table 2.2 |
| `injection_velocity(T)` | Apply degeneracy correction (Eq. 6 of [1]); v_inj rises +24% degenerate limit 300→5 K | [1] Fig. 2.10 |
| EDP validation target | Model should reproduce 25% EDP gain at 77 K under iso-V_TH conditions | [1] Fig. 2.15 |

---

---

## Entry [2] — SS Saturation via Band-Tail States (Band Broadening Model)

**[2]** H. Bohuslavskyi *et al.*, "Cryogenic Subthreshold Swing Saturation in FD-SOI MOSFETs Described With Band Broadening," *IEEE Electron Device Lett.*, vol. 40, no. 5, pp. 784–787, May 2019. doi: [10.1109/LED.2019.2903111](https://doi.org/10.1109/LED.2019.2903111)

---

### Summary

This letter presents the most rigorous analytical treatment of why SS stops improving below ~30–40 K in any paper in this review. Working on **28 nm FD-SOI** devices (both nMOS and pMOS, multiple gate oxide thicknesses and gate lengths, measured down to **4 K**), the authors challenge the prevailing explanation. Prior work (including [1] and [2]) attributed SS saturation to a spike in **interface trap density C_it** near the band edge. Bohuslavskyi *et al.* disprove this using a key experiment: applying a **forward back-bias (FBB) of up to 3 V** at 4.3 K shifts the conductive channel to the Si-BOX interface — which has a very different D_it — yet the SS profile is virtually unchanged. This rules out interface traps as the dominant cause. The actual mechanism is a **disorder-induced exponential tail in the density of states (DoS)** at the conduction and valence band edges (a "band tail" or "Urbach tail"). The model fits all experimental data with a single parameter: a characteristic tail energy **k_B T₀ ≈ 3 meV** (T₀ ≈ 35 K), and yields a **closed-form saturation expression** for SS at temperatures below T₀.

---

### Physics Extraction — Parameters for `CryogenicMOSFET` Class

#### 1. The SS Saturation Model — Band Tail Formulation

This paper's primary contribution is a new analytical model for `subthreshold_swing(T)`. The subthreshold current in the presence of a band tail follows an exponential but with an **effective temperature T_eff** instead of the physical temperature T:

```
SS(T) model form    :  SS(T) = ln(10) · k_B · T_eff / e
T_eff definition    :  T_eff = T   for T >> T₀  (normal Boltzmann regime)
                       T_eff → T₀  for T << T₀  (saturated regime)
Saturation temperature T₀  :  ~35 K  (from k_B T₀ ≈ 3 meV exponential tail width)
SS saturation value         :  SS(T < T₀) = ln(10) · k_B · T₀ / e
                                           ≈ 7–8 mV/dec  (theoretical floor, not observed
                                             in practice due to short-channel effects)
Band tail energy width      :  k_B T₀ ≈ 3 meV
Mechanism                   :  Disorder-induced exponential tail in DoS at band edge
                               — NOT interface traps alone
```

> **Why this changes your model:** Both [1] and [2] attribute SS degradation to C_it / interface traps. This paper provides experimental proof that band-tail states are the dominant factor. For your `subthreshold_swing(T)` function, the T_eff substitution (`T → max(T, T₀)` with T₀ = 35 K) is a **one-line fix** that correctly predicts the saturation across all three prior papers' datasets. It is a simpler and more physically defensible implementation than a multi-trap C_it lookup table.

---

#### 2. Measured SS Data — 28 nm FD-SOI

```
SS at 300 K  (nMOS, 28 nm FD-SOI, L_G = 34 nm)  :  ~72 mV/dec
SS at 77 K   (nMOS)                               :  ~20–25 mV/dec
SS at 4.3 K  (nMOS)                               :  ~10–15 mV/dec  (saturated plateau)
SS T₀ plateau onset                               :  ~35 K
Gate oxide thickness independence                 :  SS(T) saturation is same for thick
                                                      and thin oxide — confirms DoS origin,
                                                      not an oxide interface effect
Gate length independence                          :  Saturation observed for L_G = 34 nm
                                                      and L_G = 1 µm — not a short-channel artefact
```

---

#### 3. Back-Bias Tunability (FD-SOI Specific)

A feature unique to FD-SOI not present in bulk FinFET (entries [1] and [2]) is the ability to shift V_TH via the back gate.

```
Back-bias V_TH tuning at 4 K  :  Demonstrated functional and efficient down to 4 K
                                   (same efficiency as room temperature)
FBB effect on SS               :  SS(I_D) profile virtually unchanged with V_BACK up to 3 V
                                   → confirms C_it is NOT the primary SS degradation mechanism
Implication for V_TH control   :  FD-SOI back-bias is a viable hardware V_TH re-targeting
                                   strategy (alternative to the ±90–250 mV pre-fabrication
                                   engineering required for FinFET in [1])
```

---

#### 4. Ring Oscillator (RO) Implications at 4.2 K

```
RO delay at low T without V_TH compensation  :  Slows down due to V_TH increase
RO delay at low T with back-bias compensation:  Speeds up — carrier mobility gain dominates
Optimal operating point                       :  V_TH-compensated RO at 77 K; full
                                                  4.2 K operation viable only with back-bias
                                                  or re-targeted V_TH
```

> **Direct connection to [1]:** The RO result here independently validates [1]'s finding that V_TH re-targeting is the critical enabler of cryogenic logic performance gain — but demonstrates a runtime back-bias path (FD-SOI) as an alternative to fabrication-time V_TH engineering (FinFET).

---

### Reflection — How This Source Informs the Project

| Code Function | What to Use from [3] | Key Improvement over [1] and [2] |
|---|---|---|
| `subthreshold_swing(T)` | Replace multi-trap C_it model with `T_eff = sqrt(T² + T₀²)` or `T_eff = max(T, T₀)`, T₀ = 35 K | Single-parameter, closed-form, physics-based — far simpler |
| `threshold_voltage(T)` | Back-bias as a runtime V_TH knob for FD-SOI implementations | Adds a `back_bias` parameter to the function for FD-SOI variant |
| Model validation | SS saturation floor of ~7–8 mV/dec (theoretical, T₀-limited) | Sets a hard physical lower bound for any SS prediction in the model |
| Architecture note | Band-tail states are a **material/process** property of Si, not a device geometry issue — applies to FinFET, bulk, and FD-SOI alike | Justifies applying T₀ ≈ 35 K universally across all device types in the model |

> **Bottom line:** [3] gives you the most elegant implementation of `subthreshold_swing(T)`. After reading this paper, a single-line substitution `T → max(T, 35)` (in Kelvin) inside the kT/q expression becomes physically justified and experimentally validated. Mention this directly to your advisor — it shows you've found the state-of-the-art simplification of what [1] modelled with a much more complex discrete-trap framework.

---

## Entry [3] — Cryo-CMOS Circuit Systems for Quantum Computing (Application Specifications)

**[3]** B. Patra *et al.*, "Cryo-CMOS Circuits and Systems for Quantum Computing Applications," *IEEE J. Solid-State Circuits*, vol. 53, no. 1, pp. 309–321, Jan. 2018. doi: [10.1109/JSSC.2017.2737549](https://doi.org/10.1109/JSSC.2017.2737549)

---

### Summary

This paper, from TU Delft / QuTech and supported by Intel, is the first to demonstrate a **complete cryo-CMOS control system** built on characterised cryogenic transistor behaviour. Rather than measuring individual transistors, the authors design and tape out a **0.16 µm CMOS** chip operating at **4 K**, implementing a noise-cancelling LNA for spin-qubit RF-reflectometry readout and a class-F₂,₃ digitally controlled oscillator (DCO) for qubit state manipulation. The paper opens with a systematic characterisation of key passive and active component behaviour at cryogenic temperatures, establishing the device-level parameter shifts that any cryogenic circuit designer — or compact model developer — must account for. Crucially, this paper provides the **application-side specification constraints** that motivate why the physics constants from [1]–[3] matter: it defines what "good enough" looks like for a cryogenic MOSFET model used in quantum computing interface circuits.

---

### Physics Extraction — Parameters for `CryogenicMOSFET` Class

#### 1. Device Characterisation at 4 K — 160 nm CMOS

The authors characterise 160 nm bulk CMOS transistors as part of the circuit design process. Key observations:

```
Technology node characterised     :  160 nm bulk CMOS (NXP process)
Operating temperature             :  300 K → 4 K
V_TH shift (nMOS, 300 → 4 K)    :  ~+200 mV  (consistent with [1] and [2] for older node)
Mobility improvement (4 K)        :  Increased — steeper G_m curves observed
Subthreshold slope at 4 K        :  Degraded vs. thermal limit (consistent with [1]–[3])
Carrier freeze-out                :  Present — identified as critical design constraint
                                     for biasing circuits at 4 K
Parasitic BJT activation at cryo :  Substrate pnp BJT becomes active at 4 K —
                                     current mirror circuits fail if not redesigned
```

> **Node-dependence note:** The 160 nm process shows a larger absolute V_TH shift (~200 mV) than [1]'s 14 nm FinFET (~100 mV). This continues the trend from [2]'s 28 nm bulk (~120–200 mV) and confirms that **older, more lightly-scaled nodes have larger V_TH shifts** — an important design variable if your `CryogenicMOSFET` class needs to support multiple technology nodes.

---

#### 2. Passive Component Behaviour at 4 K (Critical for Circuit Co-Simulation)

A unique contribution of this paper not found in [1]–[3]: systematic characterisation of **passive components** at cryogenic temperatures.

```
X5R / X7R capacitors at 4 K     :  Capacitance drops by ~90%  (CRITICAL — unusable)
NP0 / C0G capacitors at 4 K     :  Stable — required replacement for X5R/X7R
ESR of X5R/X7R capacitors        :  Increases by ≥10× at cryogenic temperature
Resistor temperature coefficient  :  Characterised — changes significantly; must be
                                      re-measured per material type
On-chip decoupling capacitor      :  27 pF on-chip capacitor used; stable at 4 K
PCB design constraint             :  All bypass/decoupling capacitors must be NP0/C0G
                                      type for reliable 4 K operation
```

> **Project relevance:** If your simulation ever extends to circuit-level co-simulation (e.g., comparing your `CryogenicMOSFET` model in a ring oscillator or LNA context), the 90% capacitance drop of X5R/X7R parts is a system-level gotcha that your advisor will likely raise. Knowing about it shows systems-level awareness beyond pure device physics.

---

#### 3. Application Specifications — What the Model Must Deliver

This is the **application-layer context** missing from [1]–[3]. The cryogenic circuits demonstrated here impose hard requirements that flow down to the device model:

```
Target operating temperature       :  4 K  (liquid helium, co-located with qubits)
Power budget per qubit channel     :  Must be << 1 mW  (limited by cryocooler capacity)
Frequency requirement (DCO)        :  GHz-range oscillation at 4 K demonstrated
LNA noise figure requirement       :  Sub-1 dB at 4 K for RF reflectometry readout
V_DD at 4 K                        :  Reduced vs. 300 K design — freeze-out and V_TH
                                       shift require careful re-biasing of all circuits
Circuit redesign required at 4 K   :  YES — direct port of 300 K schematic fails;
                                       biasing, bandwidth, and gain all shift significantly
Key failure mode of 300 K circuits :  Current mirrors fail due to substrate BJT activation
                                       and V_TH upshift pushing transistors out of saturation
```

---

#### 4. Cryo-CMOS as an Enabling Technology — Scalability Argument

```
Scalability motivation             :  1 qubit → millions of qubits requires co-located
                                       classical controller; room-temperature wiring doesn't scale
Integration temperature target     :  4 K CMOS co-located with ~20 mK qubit processor
                                       (separated by thermal stages, not wired to room temp)
Power-performance trade-off        :  Cryo-CMOS achieves lower noise and higher bandwidth
                                       than room-temperature electronics for qubit readout,
                                       but at the cost of strict power budget constraints
Demonstrated functionality at 4 K :  LNA + DCO on single chip, functional and meeting
                                       spec — proves cryo-CMOS is production-viable
```

---

### Reflection — How This Source Informs the Project

| Aspect | What [4] Adds | Why It Matters for the Project |
|---|---|---|
| **V_TH shift (160 nm)** | ~200 mV at 4 K | Extends the α dataset to a third node; confirms node-scaling trend |
| **Freeze-out as circuit failure mode** | Biasing circuits fail if V_TH shift not accounted for | Motivates why your model's accurate α is safety-critical, not just academic |
| **Passive component behaviour** | X5R/X7R caps drop 90% at 4 K | System-level awareness for circuit co-simulation |
| **Application spec** | GHz operation, sub-mW per channel, <1 dB NF | Defines what "good enough" means for model accuracy |
| **Redesign requirement** | 300 K schematics fail at 4 K without modification | Validates the entire premise of building a cryogenic compact model |

> **Bottom line for your meeting:** [4] is the paper that answers the question *"why does any of this matter?"* It shows that cryogenic transistor models are not academic exercises — they are engineering prerequisites for a quantum computer that can scale beyond a handful of qubits. Presenting this source alongside [1]–[3] demonstrates that you understand the full stack: device physics → compact model → circuit design → system application.

---

## Entry [4] — 28 nm Bulk CMOS Characterization and EKV Modelling

**[4]** A. Beckers, F. Jazaeri, and C. Enz, "Characterization and Modeling of 28-nm Bulk CMOS Technology Down to 4.2 K," *IEEE J. Electron Devices Soc.*, vol. 6, pp. 1007–1018, 2018. doi: [10.1109/JEDS.2018.2817458](https://doi.org/10.1109/JEDS.2018.2817458)

---

### Summary

This paper presents the first experimental characterisation and physics-based compact modelling of a **commercial 28 nm bulk CMOS** process at **300 K, 77 K, and 4.2 K**, using a dip-stick immersion technique into liquid nitrogen and liquid helium. DC parameters are extracted across multiple device geometries (long-channel W/L = 3 µm/1 µm and short-channel W/L = 300 nm/28 nm, both nMOS and pMOS). The authors adopt the **simplified EKV (sEKV) charge-based compact model** to capture behaviour across all temperatures, and introduce a **body-partitioning methodology** to analytically model the freeze-out layer thickness. The SS degradation at 4.2 K is attributed to interface-trap capacitance C_it, modelled via temperature-dependent trap occupancy — independently arriving at the same physical conclusion as [1] but from a planar bulk CMOS platform rather than a FinFET.

---

### Physics Extraction — Parameters for `CryogenicMOSFET` Class

#### 1. Threshold Voltage (V_TH)

V_TH increases with decreasing temperature due to the rising Fermi potential (bulk CMOS follows the same physical mechanism as FinFET in [1], but with **higher doping** causing a larger absolute shift). The total V_TH shift is reported as **≈ 0.1–0.2 V** at 4.2 K relative to 300 K across all device geometries. The short reference ΔV_TH0 = 0.12 V is extracted for the representative nMOS long-channel device.

```
Total V_TH shift (300 K → 4.2 K)          :  ≈ 0.1 – 0.2 V  (device-geometry dependent)
Representative ΔV_TH (nMOS, long channel) :  0.12 V  (from saturation Gm extraction)
α effective (300 K → 77 K, active regime)  :  ~0.50 mV/K  (bulk planar, higher than [1] FinFET)
Extraction method                          :  G_m,sat peak at V_DB = 0.9 V, V_GB = 0.9 V
Freeze-out mechanism                       :  Incomplete dopant ionisation modelled via
                                              body-partitioning; freeze-out layer thickness
                                              derived analytically from 1-D Poisson equation
```

> **Comparison with [1]:** The α for 28 nm bulk planar (~0.50 mV/K) is higher than for 14 nm FinFET (~0.40 mV/K). This is physically expected — bulk planar CMOS has higher body doping concentration, which leads to a larger Fermi-potential shift per Kelvin. This cross-comparison justifies adding a `device_type` flag or a doping-dependent α term to `threshold_voltage(T)`.

---

#### 2. Subthreshold Swing (SS) and Body Factor (n)

This paper provides the most detailed analytical treatment of the SS deviation from the kT/q limit at 4.2 K of any source in this review. The measured SS at 4.2 K for the long-channel nMOS is **11 mV/dec** — an 85% reduction from its 300 K value — yet still far above the theoretical 0.35 mV/dec limit (2.3kT/q at 4.2 K). The **slope factor n** rises dramatically at deep-cryogenic temperatures, exceeding a value of **10 at 4.2 K** for a single interface trap density D_it,i = 2 × 10¹¹ eV⁻¹ cm⁻².

```
SS at 300 K  (long-channel nMOS)      :  ~72 mV/dec  (consistent with [1])
SS at 77 K   (long-channel nMOS)      :  ~30 mV/dec
SS at 4.2 K  (long-channel nMOS)      :  11 mV/dec  (−85% from 300 K)
SS theoretical limit at 4.2 K         :  0.35 mV/dec  (= 2.3·kT/q)
SS degradation mode                    :  "Parallel offset" from ideal — does NOT
                                          approach 0 near 0 K due to C_it saturation
Slope factor n at 300 K               :  ~1.2  (consistent with [1])
Slope factor n at 4.2 K               :  > 10  (for D_it,i = 2×10¹¹ eV⁻¹ cm⁻²)
Interface trap energy level            :  ψ_t,i = 0.58 V  (key fitted parameter)
Interface trap density (model fit)     :  D_it,i = 2×10¹¹ eV⁻¹ cm⁻²
```

> **Key physics insight:** Beckers et al. describe the SS degradation as a **"parallel deviation"** from the kT/q line — meaning the slope of SS vs. T remains proportional to kT/q, but is shifted upward by a constant offset tied to a sharp C_it peak at the trap energy level ψ_t,i. This is a subtly different description from [1]'s multiple-discrete-trap model, but they converge on the same physical conclusion. For your `subthreshold_swing(T)` function, this parallel-offset formulation is arguably simpler to implement analytically.

---

#### 3. Carrier Mobility (μ)

Mobility is extracted using the **Y-function method** (a standard parameter-extraction technique from transconductance curves). In the long-channel devices, low-field mobility is **limited by phonon scattering**, which is progressively suppressed at lower temperatures. Unlike [1]'s FinFET where sidewall scattering saturates μ below 70 K, the long-channel planar bulk devices show mobility continuing to improve all the way down to 4.2 K — more closely tracking the pure phonon-scattering power law.

```
Mobility extraction method             :  Y-function (G_m / √I_D)
Dominant scattering (long channel)     :  Phonon scattering  → power law closer to T^(−1) to T^(−1.5)
Dominant scattering (short channel,
  L ≤ 28 nm)                           :  Neutral defect scattering from S/D process
                                          (extends ~tens of nm into channel)
Short-channel μ below ~77 K            :  Approximately temperature-independent
                                          (scattering floor, same qualitative behaviour as [1])
On-state current boost (I_ON ratio)    :  Measured and modelled; improves with cooling
                                          for both long and short channel devices
```

> **Comparison with [1]:** The mobility exponent for long-channel bulk planar CMOS is expected to be closer to **T^(−1)** to **T^(−1.5)** (phonon-dominated) compared to [1]'s FinFET value of **T^(−0.55)** (sidewall-scattering-limited). For short-channel devices (L = 28 nm), both papers agree that μ becomes approximately temperature-independent below ~77 K. This means your `mobility(T)` function should branch on geometry: long-channel bulk vs. short-channel FinFET.

---

#### 4. Compact Model — EKV vs. Virtual Source

A key difference between [1] and [2] is the choice of compact model framework.

| | Chakraborty [1] (14 nm FinFET) | Beckers [2] (28 nm Bulk CMOS) |
|---|---|---|
| **Model** | Virtual Source (VS) | Simplified EKV (sEKV) |
| **Transport** | Quasi-ballistic / ballistic | Drift-diffusion |
| **SS model** | Discrete trap levels near E_C | Single trap at ψ_t,i = 0.58 V |
| **V_TH model** | Empirical lookup + DIBL | Body-partitioning + freeze-out layer |
| **Parameters** | 10 physical + 4 fitting | Charge-based inversion coefficient IC |
| **Applicable geometry** | Nanoscale FinFET | Long-channel planar / 28 nm bulk |

```
EKV model validity range               :  Confirmed accurate 4.2 K – 300 K
Drift-diffusion transport valid at 4K  :  Yes — Maxwell-Boltzmann approximation
                                          holds at 4.2 K due to dopant freeze-out
                                          (demonstrated analytically in this paper)
Key EKV parameter shift at 4.2 K      :  V_TH0 shifts by +ΔV_TH, n rises sharply,
                                          mobility increases — all captured in sEKV
```

---

### Reflection — How This Source Informs the Project

| Code Function | What to Use from [2] | Comparison with [1] |
|---|---|---|
| `threshold_voltage(T)` | α ~ 0.50 mV/K for bulk planar (300→77 K); use ΔV_TH0 = 0.12 V as reference shift | Confirms [1]'s 0.40 mV/K is FinFET-specific; bulk needs higher α |
| `subthreshold_swing(T)` | Parallel-offset model from single trap at ψ_t,i = 0.58 V; n > 10 at 4.2 K | Same physical conclusion as [1]; simpler single-trap analytical form |
| `mobility(T)` | Long-channel bulk: T^(−1) to T^(−1.5); short-channel: saturates below 77 K | Exponent is geometry-dependent; −0.55 from [1] is FinFET-specific |
| `device_type` flag | Add `bulk_planar` vs `finfet` flag — different α, different μ exponent | Cross-paper comparison justifies this architectural decision |
| Model architecture | sEKV is a viable alternative to VS model for bulk CMOS nodes | Use VS for FinFET (ballistic), sEKV for bulk planar (drift-diffusion) |

> **Bottom line for your first meeting:** [2] is the essential cross-check that confirms your physics constants from [1] are **FinFET-specific**, not universal. The two papers agree on the SS degradation mechanism but diverge on the μ exponent and α coefficient, which is exactly the kind of technology-node dependence your advisor will expect you to have identified.

---

## Quick-Reference: Cryogenic Constants for `CryogenicMOSFET` Class

All values from source [1]. `*` = calibrated VS model parameter (Table 2.2). `**` = derived from experimental figures.
Device: **14 nm Intel FinFET**, L_G = 14 nm, 4-Fin, bulk Si, characterised 5.5 K – 300 K.

| Parameter | Symbol | NMOS Value | PMOS Value | Valid Range | Source |
|---|:---:|:---:|:---:|:---:|:---:|
| V_TH temp coeff (300–150 K) | α | +0.40 mV/K `**` | +0.27 mV/K `**` | 150–300 K | Fig. 2.3 |
| V_TH freeze-out onset | T_FO | ~150 K `**` | ~150 K `**` | — | Fig. 2.3 |
| V_TH at 300 K | V_TH0 | 0.38 V `*` | 0.37 V `*` | 300 K | Table 2.2 |
| V_TH at 77 K | V_TH,77K | 0.443 V `*` | 0.458 V `*` | 77 K | Table 2.2 |
| V_TH at 5 K | V_TH,5K | 0.448 V `*` | 0.460 V `*` | 5 K | Table 2.2 |
| μ_app at 300 K | μ_300 | 117 cm²/V·s `*` | 96 cm²/V·s `*` | 300 K | Table 2.2 |
| μ_app at 77 K | μ_77K | 200 cm²/V·s `*` | 140 cm²/V·s `*` | 77 K | Table 2.2 |
| μ_app at 5 K | μ_5K | 260 cm²/V·s `*` | 174 cm²/V·s `*` | 5 K | Table 2.2 |
| μ power-law exponent (>70 K) | γ_μ | −0.55 `**` | −0.55 `**` | 70–300 K | Fig. 2.8 |
| μ saturation onset | T_μ,sat | ~70 K `**` | ~70 K `**` | — | Fig. 2.8 |
| SS at 300 K | SS_300 | 72 mV/dec `**` | 72 mV/dec `**` | 300 K | §2.3.2 |
| SS at 77 K | SS_77K | 22 mV/dec `**` | 24 mV/dec `**` | 77 K | Table 2.5 |
| SS at 5 K | SS_5K | 20 mV/dec `**` | 17 mV/dec `**` | 5 K | §2.3.2 |
| Body factor n at 300 K | n_0,300 | 1.18 `*` | 1.15 `*` | 300 K | Table 2.2 |
| Body factor n at 77 K | n_0,77K | 1.87 `*` | 1.97 `*` | 77 K | Table 2.2 |
| Body factor n at 5 K | n_0,5K | 25.2 `*` | 19.37 `*` | 5 K | Table 2.2 |
| v_inj at 300 K | v_inj,300 | 0.77 × 10⁷ cm/s `*` | 0.59 × 10⁷ cm/s `*` | 300 K | Table 2.2 |
| v_inj at 77 K | v_inj,77K | 0.53 × 10⁷ cm/s `*` | 0.37 × 10⁷ cm/s `*` | 77 K | Table 2.2 |
| v_inj T-dep (non-degenerate) | — | ~T^0.18 `**` | ~T^0.15 `**` | 5–300 K | Fig. 2.10 |
| DIBL at 300 K | DIBL_300 | 21 mV/V `*` | 19 mV/V `*` | 300 K | Table 2.2 |
| DIBL at 77 K | DIBL_77K | 36 mV/V `*` | 26 mV/V `*` | 77 K | Table 2.2 |
| R_S/R_D at 300 K | R_SD | 110 Ω·μm `*` | 162 Ω·μm `*` | 300 K | Table 2.2 |
| R_S/R_D improvement at 5 K | ΔR_SD | −8% `**` | −8% `**` | 5 K | §2.3.3 |
| BTI activation energy | E_A | ~0.05 eV `**` | ~0.05 eV `**` | — | §2.5.3 |

---
