# Question Craft & Distractor Engineering

## 1. Reusable Question Patterns
- **Pairwise contrast:** Place two easily confused statements about the same concept side-by-side; require distinguishing them or spotting the counterexample.
- **Inverse condition/parameter:** Give a target property/outcome and ask for the required condition or parameter (verify all boundary conditions).
- **Structure shortcut:** Design numbers where recognizing a structural invariant (e.g., trace under similarity, symmetry) yields a short, elegant solution.
- **Composite-component trap:** Test formulas with multiple additive terms (e.g., mixture variance = within + between) where omitting one term generates a plausible distractor.
- **Target-quantity distinction:** Distinguish intermediate state vs. displacement/delta vs. requested quantity (e.g., $x^2$ vs. $x$).
- **Normalization clarity:** When weights/probabilities don't sum to 1, explicitly state whether normalization is required.

## 2. Solve-First, Perturb-Process Workflow (for `choice` & false `true_false` items)
Never invent 4 options arbitrarily. Execute in order:
1. **Draft stem:** State task, assumptions, symbols, units, and rounding; write no options yet.
2. **Solve & lock answer:** Compute the complete step-by-step solution and **freeze** the final result as the correct option.
3. **Perturb solution steps:** Inject specific realistic errors at vulnerable steps and compute forward to generate 3 distinct distractors (optionally draft 4–6 candidates and keep the 3 sharpest).
4. **Normalize & polish:** Eliminate duplicates/equivalents and implausible outliers; match formatting (fractions/decimals/radicals/units) across all 4 options; balance A/B/C/D across the test.

## 3. Bloom-Matched Distractor Error Bank

| Bloom Level | Primary Perturbation Types |
| :--- | :--- |
| **`remember` / `understand` (`NB`/`TH`)** | Symbol mix-up, inverted definition/formula, sign flip, wrong standard unit, ignored domain condition. |
| **`apply` (`VD`)** | Missing unit conversion ($\text{min}\to\text{s}$, $\text{cm}\to\text{m}$, $\%\to\text{decimal}$), omitted factor/efficiency/normalization (`1/2`, `2`, `n-1` vs `n`), dropped additive term, stopping at intermediate value. |
| **`analyze` / `evaluate` / `create` (`VD`/`VDC`)** | Ignored boundary/feasibility constraint, swapped limiting vs. excess reagent, wrong conditional-probability denominator, unconstrained local extremum instead of constrained optimum, answering wrong target quantity. |
