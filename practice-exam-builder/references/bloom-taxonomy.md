# Bloom Taxonomy Reference (Math, Statistics & Natural Sciences)

Standardizes revised 6-level Bloom taxonomy with 2-way mapping to Vietnam MOET's 4 levels (`NB`, `TH`, `VD`, `VDC`).

## 1. Bloom ↔ VN Mapping

| # | `bloom` | `vn_level` | Cognitive Demand |
| :-: | :--- | :-: | :--- |
| 1 | `remember` | `NB` | Recall definitions, symbols, SI units, standard formulas; direct lookup from tables/graphs without transformation. |
| 2 | `understand` | `TH` | Interpret physical/statistical meaning; 1-step algebraic rewrite or direct formula substitution; check validity conditions. |
| 3 | `apply` | `VD` | **Formula-hidden real-world problem:** never name the law/formula; student extracts data from context, converts units, identifies the model, and runs 2–3 steps. |
| 4 | `analyze` | `VD` | **Multi-data real-world problem:** tables, process graphs, reaction/pedigree diagrams; decompose coupled variables, compare states, or diagnose deviations. |
| 5 | `evaluate` | `VDC` | **Hard problem + real-world context** (`computational` or `creative_method`): chain multiple laws/stages to check safety thresholds, optimize cost/efficiency, or make constrained quantitative decisions. |
| 6 | `create` | `VDC` | **Hard problem + real-world context** (primarily `creative_method`): non-routine modeling; define variables/objective functions, discover invariants, or design an optimal multi-constraint plan. |

### `VD` & `VDC` Design Rules
- **`VD` (`apply` / `analyze`) — Hide the formula:** Never hint *"Using Law X / Formula Y"*; embed naturally in real-world/experimental context.
- **`VDC` (`evaluate` / `create`) — Classify `vdc_type` in `blueprint.json`:**
  - `computational`: multi-stage chained calculations or long experimental data processing requiring disciplined execution under time pressure.
  - `creative_method`: cannot be solved by template plug-in; requires original modeling, clever substitution/reference frame, or multi-constraint optimization.
- Avoid pure abstract theory puzzles unless explicitly requested.

## 2. Default Presets

Use when the user specifies no custom distribution (declare preset in the report):

- **`practice`:** `NB` (`remember`) ~20% · `TH` (`understand`) ~30% · `VD` (`apply` ~25% + `analyze` ~15%) ~40% · `VDC` (`evaluate`/`create`) ~10%. *(For short 4–6 item drills, `VDC` may be 0–1.)*
- **`thpt-math` (22 items, 2025 MOET format):**
  - Part I (`choice`, 12 items): ~6 `NB`, ~4 `TH`, ~2 `VD` (`apply`).
  - Part II (`true_false`, 4 items × 4 sub-items): monotonic progression per item — `a)` `NB`/`TH`, `b)` `TH`/`VD`, `c)` `VD`, `d)` `VD`/`VDC`. Keep sub-items independently verifiable; prefer real-world/data contexts.
  - Part III (`short`, 6 items): ~3 `VD` (`apply`/`analyze`), ~3 `VDC` (`evaluate`/`create`), concrete real-world quantitative answers.

## 3. Bloom Alignment Gate (Pre-Export Checklist)

1. **No Bloom inflation:** Do not tag 1-step substitution as `analyze`/`evaluate`; either downgrade the tag or upgrade the task.
2. **`VD`/`VDC` compliance:** All `VD` items hide formula names; all `VDC` items include `context` and `vdc_type` (`computational` | `creative_method`).
3. **Blueprint match:** Pass `tools/validate_blueprint.py` against `exam.json`.
4. **Monotonic `true_false`:** `a) → b) → c) → d)` must be non-decreasing in Bloom level and logically independent.
5. **Clean student PDF:** Keep `show_bloom_tags: false` unless a self-study labeled edition is requested.
