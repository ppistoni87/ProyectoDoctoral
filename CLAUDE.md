# CLAUDE.md — AI Assistant Guide for ProyectoDoctoral

## Project Overview

**ProyectoDoctoral** is an interactive RACI Matrix Dashboard built with Python and Streamlit, designed for hybrid Data and Development teams. It allows teams to define, visualize, and validate responsibility assignments across tasks and roles.

- **Language:** Python 3
- **Framework:** Streamlit (>= 1.28.0)
- **Primary data library:** pandas (>= 2.0.0)
- **UI language:** Spanish (labels, comments, variable names for domain concepts)

---

## Repository Structure

```
ProyectoDoctoral/
├── raci_dashboard.py   # Single-file Streamlit application (382 lines)
├── requirements.txt    # pip dependencies (streamlit, pandas)
└── README.md           # Minimal placeholder
```

This is an intentionally lean codebase. Everything lives in **`raci_dashboard.py`**. Do not create additional modules unless a feature explicitly requires it.

---

## Running the Application

```bash
# Install dependencies
pip install -r requirements.txt

# Launch the Streamlit app
streamlit run raci_dashboard.py
```

There is no build step, compilation, or bundling. The app is served directly by Streamlit on `localhost:8501` by default.

---

## Architecture of `raci_dashboard.py`

The file is divided into clearly labelled sections using ASCII dividers:

| Section | Lines | Purpose |
|---|---|---|
| Module docstring | 1–11 | Installation and execution instructions |
| Imports | 13–14 | `streamlit`, `pandas` |
| Page config | 17–21 | Streamlit page layout (wide mode) |
| Custom CSS | 23–46 | Inline CSS for metric cards and legend badges |
| Constants | 48–65 | `RACI_VALUES`, `ROLES`, `RACI_COLORS` |
| Default data | 68–91 | `build_default_df()` — 10 tasks × 6 roles |
| RACI validation | 94–152 | `validate_raci()` — business rules enforcement |
| Styling functions | 155–179 | `_cell_css()`, `_highlight_invalid()` |
| Session state | 182–184 | Initialise `st.session_state.raci_df` |
| Sidebar | 187–216 | Filters + legend + reset button |
| Row filtering | 219–228 | Apply role/value filters to the DataFrame |
| Main content | 231–382 | Metrics, editor, validation display, chart, export |

---

## Key Concepts

### RACI Values
- **R — Responsible:** Executes the task.
- **A — Accountable:** Approves/owns the final outcome. Exactly **one** per task is required.
- **C — Consulted:** Provides input before decisions.
- **I — Informed:** Notified after decisions.

### Validation Rules (`validate_raci`)
1. **Error:** Each task must have **exactly one A** (Accountable). Zero or multiple A values are invalid.
2. **Warning:** Each task should have **at least one R** (Responsible). A task with no executor is flagged.

Validation runs against **`edited_df`** (the live editor state) for inline feedback, and also against **`df_source`** (session state snapshot) for the top-level metrics.

### Session State
The matrix is stored in `st.session_state.raci_df`. Every edit from `st.data_editor` is written back to session state immediately after rendering. The "Restaurar datos por defecto" button calls `build_default_df()` and triggers `st.rerun()`.

### Pandas Compatibility
The codebase supports both pandas 1.x and 2.x. When applying `Styler.map` (renamed from `applymap` in pandas 2.0), a `try/except AttributeError` pattern is used:

```python
try:
    styler = styler.map(_cell_css, subset=role_cols)
except AttributeError:
    styler = styler.applymap(_cell_css, subset=role_cols)
```

Do not remove this compatibility guard.

---

## Code Conventions

### Naming
- **Functions:** `snake_case`. Private/internal helpers are prefixed with `_` (e.g., `_cell_css`, `_highlight_invalid`).
- **Constants:** `UPPER_SNAKE_CASE` (e.g., `RACI_VALUES`, `RACI_COLORS`).
- **UI labels and comments:** Spanish. Code identifiers remain in English.

### Section Headers
Use the established ASCII divider style for any new sections:
```python
# ── Section Name ──────────────────────────────────────────────────────────────
```

### Docstrings
Functions have short docstrings in Spanish explaining their purpose. The `validate_raci` function includes an explicit Chain of Thought comment block — preserve this pattern for validation logic.

### No Type Hints
The existing codebase does not use type annotations. Do not add them to existing functions unless asked.

---

## Roles and Default Tasks

### Roles (6 total)
```
Data Engineer, Data Scientist, Backend Dev, QA, Product Owner, CTO
```
These are defined in the `ROLES` constant and drive column configuration throughout the app.

### Default Tasks (10 total, defined in `build_default_df`)
```
Diseno de ETL, Code Review, Despliegue a Produccion, Mantenimiento de API,
Reporte de Calidad de Datos, Modelado de Datos, Monitoreo de Pipelines,
Pruebas de Integracion, Documentacion Tecnica, Gestion de Backlog
```

When modifying default data, keep the RACI matrix valid by default (exactly one A and at least one R per task).

---

## Dependencies

| Package | Min Version | Purpose |
|---|---|---|
| `streamlit` | 1.28.0 | Web framework, session state, data editor, charts |
| `pandas` | 2.0.0 | DataFrame operations, CSV export, `Styler` |

There is no lock file. Minimum version pins are intentional — do not tighten them unnecessarily. If adding a dependency, append it to `requirements.txt` with a `>=` constraint.

---

## Testing

There is currently **no test suite**. Validation logic is exercised inline within the application.

If adding tests in the future:
- Use `pytest`
- Focus on `validate_raci()` (pure function, no Streamlit dependency)
- Use `build_default_df()` as a fixture baseline

---

## What to Avoid

- **Do not split into multiple files** unless a feature clearly requires it. The single-file approach is intentional for this project's scope.
- **Do not add a build system** (Makefile, setup.py, pyproject.toml) unless explicitly requested.
- **Do not change the Spanish UI text** without explicit instruction — the audience is Spanish-speaking.
- **Do not add type hints or docstrings** to unchanged functions.
- **Do not remove the pandas 1.x/2.x compatibility guard** around `Styler.map`.
- **Do not persist data to disk** — the app is intentionally in-memory only (session state only).

---

## Common Tasks

### Add a new role
1. Append the role name to the `ROLES` list constant.
2. Add the role column to `build_default_df()` with valid RACI values per row.
3. No other changes required — column config is generated dynamically from `ROLES`.

### Add a new default task
Add a row to each column in the `data` dict inside `build_default_df()`. Ensure the new row has exactly one `"A"` and at least one `"R"`.

### Change the color scheme
Update the `RACI_COLORS` dict. Each entry has `"bg"` (background), `"fg"` (foreground), and `"label"` (sidebar legend text).

### Add a new RACI validation rule
Extend the `validate_raci()` function. Follow the existing pattern: append a dict with keys `idx`, `tarea`, `tipo` (`"error"` or `"warning"`), and `msg` to the `issues` list. Document the rule rationale in the Chain of Thought comment block.

---

## Git Workflow

- **Default branch:** `master`
- **Feature branches:** follow the `claude/<description>-<id>` naming pattern (used by automated tooling)
- Commit messages should be descriptive and reference the features or changes made
- There are no CI/CD pipelines or pre-commit hooks configured

---

## Project Context

This project is part of a doctoral research effort ("ProyectoDoctoral"). The RACI dashboard serves as a tool for studying or demonstrating team responsibility models in hybrid Data/Dev organizations. Keep this academic and organizational framing in mind when suggesting features or changes.
