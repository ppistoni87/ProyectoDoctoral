"""
Tablero Interactivo de Matriz RACI
===================================
Equipo hibrido de Datos y Desarrollo.

Instalacion:
    pip install streamlit pandas

Ejecucion:
    streamlit run raci_dashboard.py
"""

import streamlit as st
import pandas as pd


# ── Configuracion de pagina ──────────────────────────────────────────────────
st.set_page_config(
    page_title="Matriz RACI - Data & Dev",
    layout="wide",
)

# ── CSS personalizado ────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; }
    div[data-testid="stMetric"] {
        background-color: #f8f9fa;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 12px 16px;
    }
    div[data-testid="stMetric"] label { font-size: 0.85rem; }
    .legend-badge {
        display: inline-block;
        padding: 2px 12px;
        border-radius: 4px;
        font-weight: bold;
        margin-right: 4px;
        font-size: 0.9rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Constantes ───────────────────────────────────────────────────────────────
RACI_VALUES = ["R", "A", "C", "I"]

ROLES = [
    "Data Engineer",
    "Data Scientist",
    "Backend Dev",
    "QA",
    "Product Owner",
    "CTO",
]

RACI_COLORS = {
    "R": {"bg": "#2980b9", "fg": "#ffffff", "label": "Responsible - Ejecuta la tarea"},
    "A": {"bg": "#c0392b", "fg": "#ffffff", "label": "Accountable - Aprueba / responde final"},
    "C": {"bg": "#f39c12", "fg": "#1a1a1a", "label": "Consulted - Se le consulta"},
    "I": {"bg": "#95a5a6", "fg": "#ffffff", "label": "Informed - Se le informa"},
}


# ── Datos por defecto ────────────────────────────────────────────────────────
def build_default_df() -> pd.DataFrame:
    """Construye el DataFrame inicial con tareas tipicas de un equipo Data/Dev."""
    data = {
        "Proceso / Tarea": [
            "Diseno de ETL",
            "Code Review",
            "Despliegue a Produccion",
            "Mantenimiento de API",
            "Reporte de Calidad de Datos",
            "Modelado de Datos",
            "Monitoreo de Pipelines",
            "Pruebas de Integracion",
            "Documentacion Tecnica",
            "Gestion de Backlog",
        ],
        "Data Engineer":  ["R", "C", "R", "C", "R", "R", "R", "C", "R", "I"],
        "Data Scientist": ["C", "C", "I", "I", "C", "R", "I", "I", "C", "I"],
        "Backend Dev":    ["C", "R", "R", "R", "I", "C", "C", "R", "R", "I"],
        "QA":             ["I", "R", "C", "C", "C", "I", "C", "R", "I", "I"],
        "Product Owner":  ["I", "I", "A", "I", "I", "C", "I", "A", "A", "R"],
        "CTO":            ["A", "A", "I", "A", "A", "A", "A", "I", "I", "A"],
    }
    return pd.DataFrame(data)


# ── Validacion RACI ──────────────────────────────────────────────────────────
def validate_raci(df: pd.DataFrame, roles: list) -> list:
    """
    Valida la matriz RACI fila por fila.

    Cadena de razonamiento (Chain of Thought):
      1. Cada tarea DEBE tener exactamente un Accountable (A).
         - Sin A  => riesgo operativo: nadie responde por el resultado final.
         - Mas de un A => dilucion de responsabilidad: si todos responden, nadie responde.
      2. Cada tarea DEBERIA tener al menos un Responsible (R).
         - Sin R => la tarea no tiene ejecutor asignado.
    """
    issues = []

    for idx, row in df.iterrows():
        task = row.get("Proceso / Tarea", f"Fila {idx}")
        if not str(task).strip():
            continue

        role_values = [str(row.get(r, "")).strip().upper() for r in roles]
        a_count = role_values.count("A")
        r_count = role_values.count("R")

        # Regla 1: exactamente un A
        if a_count == 0:
            issues.append({
                "idx": idx,
                "tarea": task,
                "tipo": "error",
                "msg": (
                    f'"{task}" - Sin Accountable (A). '
                    f"Toda tarea necesita un responsable final."
                ),
            })
        elif a_count > 1:
            culprits = [r for r in roles if str(row.get(r, "")).strip().upper() == "A"]
            issues.append({
                "idx": idx,
                "tarea": task,
                "tipo": "error",
                "msg": (
                    f'"{task}" - {a_count} Accountables '
                    f'({", ".join(culprits)}). Debe haber exactamente uno.'
                ),
            })

        # Regla 2: al menos un R
        if r_count == 0:
            issues.append({
                "idx": idx,
                "tarea": task,
                "tipo": "warning",
                "msg": (
                    f'"{task}" - Sin Responsible (R). '
                    f"Nadie ejecuta esta tarea."
                ),
            })

    return issues


# ── Funciones de estilo ──────────────────────────────────────────────────────
def _cell_css(val) -> str:
    """Retorna CSS inline para colorear una celda segun su valor RACI."""
    v = str(val).strip().upper()
    if v in RACI_COLORS:
        c = RACI_COLORS[v]
        return (
            f"background-color: {c['bg']}; color: {c['fg']}; "
            "font-weight: bold; text-align: center; border-radius: 4px;"
        )
    return "text-align: center; color: #ccc;"


def _highlight_invalid(row, invalid_indices: set):
    """Marca en rojo el nombre de tarea si la fila tiene errores de validacion."""
    styles = [""] * len(row)
    if row.name in invalid_indices:
        try:
            pos = list(row.index).index("Proceso / Tarea")
            styles[pos] = (
                "background-color: #ffcdd2; color: #b71c1c; font-weight: bold;"
            )
        except ValueError:
            pass
    return styles


# ── Estado de sesion ─────────────────────────────────────────────────────────
if "raci_df" not in st.session_state:
    st.session_state.raci_df = build_default_df()


# ── Barra lateral ────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Filtros")

    filter_role = st.selectbox(
        "Filtrar tareas por rol",
        options=["-- Todos --"] + ROLES,
        help="Muestra solo las tareas donde este rol tiene asignacion.",
    )

    filter_values = st.multiselect(
        "Tipos de asignacion a mostrar",
        options=RACI_VALUES,
        default=RACI_VALUES,
        help="Filtra filas donde el rol seleccionado tenga estos valores RACI.",
    )

    st.divider()
    st.subheader("Leyenda RACI")
    for code, info in RACI_COLORS.items():
        st.markdown(
            f'<span class="legend-badge" style="background-color:{info["bg"]};'
            f'color:{info["fg"]};">{code}</span> {info["label"]}',
            unsafe_allow_html=True,
        )

    st.divider()
    if st.button("Restaurar datos por defecto", use_container_width=True):
        st.session_state.raci_df = build_default_df()
        st.rerun()


# ── Filtro de filas ──────────────────────────────────────────────────────────
df_source = st.session_state.raci_df.copy()

if filter_role != "-- Todos --" and filter_values:
    mask = df_source[filter_role].apply(
        lambda x: str(x).strip().upper() in [v.upper() for v in filter_values]
    )
    df_filtered = df_source[mask].copy()
else:
    df_filtered = df_source.copy()


# ── Contenido principal ──────────────────────────────────────────────────────
st.title("Tablero Interactivo - Matriz RACI")
st.markdown("**Equipo hibrido de Datos y Desarrollo**")

# ── Metricas rapidas ─────────────────────────────────────────────────────────
issues_all = validate_raci(df_source, ROLES)
errors_count = sum(1 for i in issues_all if i["tipo"] == "error")
warnings_count = sum(1 for i in issues_all if i["tipo"] == "warning")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Tareas", len(df_source))
m2.metric("Roles", len(ROLES))
m3.metric("Errores RACI", errors_count)
m4.metric("Advertencias", warnings_count)

st.divider()

# ── Editor interactivo ───────────────────────────────────────────────────────
st.subheader("Editor de Matriz")
st.caption(
    "Haz clic en cualquier celda de rol para cambiar el valor RACI. "
    "Usa el boton + inferior para agregar filas."
)

column_config = {
    "Proceso / Tarea": st.column_config.TextColumn(
        "Proceso / Tarea",
        width="large",
        required=True,
    ),
}
for role in ROLES:
    column_config[role] = st.column_config.SelectboxColumn(
        role,
        options=RACI_VALUES + [""],
        default="",
        width="small",
        required=False,
    )

edited_df = st.data_editor(
    st.session_state.raci_df,
    column_config=column_config,
    num_rows="dynamic",
    use_container_width=True,
    hide_index=True,
    key="raci_editor",
)

# Persistir cambios en el estado de sesion
st.session_state.raci_df = edited_df

st.divider()

# ── Validacion de reglas RACI ────────────────────────────────────────────────
st.subheader("Validacion de Reglas RACI")

issues = validate_raci(edited_df, ROLES)

if not issues:
    st.success("Todas las tareas cumplen las reglas RACI (exactamente 1 A y al menos 1 R).")
else:
    for issue in issues:
        if issue["tipo"] == "error":
            st.error(issue["msg"])
        else:
            st.warning(issue["msg"])

st.divider()

# ── Vista con formato condicional ────────────────────────────────────────────
st.subheader("Vista con Formato Condicional")

if filter_role != "-- Todos --":
    st.info(
        f"Mostrando tareas donde **{filter_role}** tiene asignacion: "
        f"{', '.join(filter_values)}"
    )

view_df = df_filtered.copy()
invalid_indices = {i["idx"] for i in issues}
role_cols = [r for r in ROLES if r in view_df.columns]

# Aplicar estilos con compatibilidad pandas 1.x / 2.x
styler = view_df.style
try:
    styler = styler.map(_cell_css, subset=role_cols)
except AttributeError:
    styler = styler.applymap(_cell_css, subset=role_cols)

styler = styler.apply(_highlight_invalid, axis=1, invalid_indices=invalid_indices)

st.dataframe(styler, use_container_width=True, hide_index=True, height=420)

st.divider()

# ── Distribucion de responsabilidades ────────────────────────────────────────
st.subheader("Distribucion de Responsabilidades")

summary_rows = []
for role in ROLES:
    counts = (
        edited_df[role]
        .apply(lambda x: str(x).strip().upper())
        .value_counts()
    )
    summary_rows.append({
        "Rol": role,
        "R (Responsible)": int(counts.get("R", 0)),
        "A (Accountable)": int(counts.get("A", 0)),
        "C (Consulted)": int(counts.get("C", 0)),
        "I (Informed)": int(counts.get("I", 0)),
    })

summary_df = pd.DataFrame(summary_rows)

col_table, col_chart = st.columns([2, 3])

with col_table:
    st.dataframe(summary_df, use_container_width=True, hide_index=True)

with col_chart:
    chart_df = summary_df.set_index("Rol")
    st.bar_chart(
        chart_df,
        color=["#2980b9", "#c0392b", "#f39c12", "#95a5a6"],
    )

st.divider()

# ── Exportar ─────────────────────────────────────────────────────────────────
st.subheader("Exportar Datos")

exp1, exp2 = st.columns(2)
with exp1:
    csv_matrix = edited_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Descargar Matriz (CSV)",
        data=csv_matrix,
        file_name="matriz_raci.csv",
        mime="text/csv",
        use_container_width=True,
    )
with exp2:
    csv_summary = summary_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Descargar Resumen (CSV)",
        data=csv_summary,
        file_name="resumen_raci.csv",
        mime="text/csv",
        use_container_width=True,
    )
