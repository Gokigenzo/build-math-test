# Subject-Specific Design & Grading Guide

Specialized for **Mathematics**, **Statistical Data Analysis**, **Physics**, **Chemistry**, and **Biology**. Apply alongside [bloom-taxonomy.md](bloom-taxonomy.md).

## Mathematics
- **Conventions:** State definitions, domains, and notation matching the source.
- **`NB`/`TH`:** Formula recognition, reading variation tables/graphs, 1-step differentiation/integration, invertibility/domain checks.
- **`VD`/`VDC`:** Real-world modeling & optimization (material cost, container volume, velocity/distance, Oxyz architecture/navigation, Markov transitions, constrained systems). Pure proofs only if requested.
- **Grading:** Award credit for model setup, key transformations, constraints, and final answer; accept equivalent forms/bases.

## Statistical Data Analysis
- **Conventions:** Specify observation unit, population vs. sample, denominator, missing-data handling, units, and rounding.
- **`NB`/`TH`:** Frequency table/chart reading, descriptive stats (mean, median, variance, 2×2 probabilities), metric interpretation.
- **`VD`/`VDC`:** Real survey/biomedical/QA/business datasets — Bayes' theorem, confidence intervals, hypothesis testing at level $\alpha$, subgroup comparison (incl. Simpson's paradox), sample-size design, expected-value/risk decisions.
- **Grading:** Verify probability sums = 1, sample sizes, and significance levels; grade calculation and conclusion separately (no causal claims unless study design supports it).

## Physics
- **Conventions:** Prefer SI units; state constants ($g$, $R$, $N_A$, $c$, $\text{J}$/$\text{MeV}$) and rounding rules explicitly.
- **`NB`/`TH`:** SI units, direct graph/table reading, °C ↔ K conversion, single-process work/heat, basic half-life/mass defect.
- **`VD`/`VDC`:** Real devices & lab data — $p\text{–}V$/$p\text{–}T$ thermodynamic cycles, heating with efficiency, tire/tank gas pressure, medical/archaeological decay, circuit power & safety thresholds, multi-stage thermal balance.
- **Grading:** Check physical validity (sign, order of magnitude, efficiency $< 100\%$, $T > 0\text{ K}$); grade unit conversion, governing equations, and final value with units.

## Chemistry
- **Conventions:** Specify atomic masses, conditions (standard $25^\circ\text{C}$, $1\text{ bar}$, $V_m = 24{,}79\text{ L/mol}$ unless source specifies otherwise), physical states, and yield $H\%$.
- **`NB`/`TH`:** Oxidation states, functional groups, equilibrium expressions, 1-step molarity/pH/$\Delta_r H^\circ$.
- **`VD`/`VDC`:** Lab, industrial & environmental contexts — multi-step synthesis yield, titration data, ore/alloy mixtures with limiting reagents, fuel heat output, buffer/fertilizer formulation, pollutant levels vs. regulatory limits.
- **Grading:** Verify mass/element/electron conservation and limiting reagent; grade conservation setup, yield/purity handling, and rounding.

## Biology
- **Conventions:** Define allele/genotype symbols, inheritance mode (complete/incomplete dominance, sex-linked, Hardy–Weinberg equilibrium), and ecological/biochemical units.
- **`NB`/`TH`:** DNA/RNA/protein structure, trophic levels, 1-step nucleotide/H-bond counts, basic Mendelian ratios.
- **`VD`/`VDC`:** Real pedigrees, population genetics, breeding & ecology — conditional genetic-counseling probabilities, carrier frequency (Hardy–Weinberg), photosynthesis/respiration tables vs. light/$\text{CO}_2$, energy-transfer efficiency, breeding/ecosystem optimization.
- **Grading:** Verify allele/genotype frequencies sum to 1, probabilities $\in [0,1]$, and biological feasibility; grade inheritance deduction separately from probability computation.
