import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# =====================
# CONFIGURACIÓN DE PÁGINA
# =====================
st.set_page_config(
    page_title="Dashboard de Producción Petrolera",
    page_icon="🛢️",
    layout="wide"
)

# =====================
# TÍTULO PRINCIPAL
# =====================
st.title("🛢️ Dashboard de Producción Petrolera")
st.markdown("**Diagnóstico Dinámico Multifásico - Flujo Diario por Pozo**")

# =====================
# CARGA DE DATOS
# =====================
@st.cache_data
def cargar_datos():
    df = pd.read_csv("produccion_limpia.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values(by=["Well_ID", "Date"]).reset_index(drop=True)
    # Filtrar solo pozos productores
    df = df[df["Well_Type"].str.lower() == "producer"].copy()
    return df

df = cargar_datos()

# =====================
# FILTRO POR POZO
# =====================
pozos = sorted(df["Well_ID"].unique().tolist())

pozo_seleccionado = st.selectbox(
    "🔎 Selecciona un pozo productor",
    pozos
)

# Filtrar datos del pozo seleccionado
df_well = df[df["Well_ID"] == pozo_seleccionado].copy()

# =====================
# DETECTAR CAMBIOS DE LIFT SYSTEM
# =====================
if "Lift_change_flag" in df_well.columns:
    fechas_cambio = df_well[df_well["Lift_change_flag"] == 1]
else:
    df_well["Lift_Changed"] = (
        df_well["Lift_system"] != df_well["Lift_system"].shift(1)
    )
    df_well.iloc[0, df_well.columns.get_loc("Lift_Changed")] = False
    fechas_cambio = df_well[df_well["Lift_Changed"] == True]

# =====================
# GRÁFICO TRIVARIABLE
# =====================
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.alpha"] = 0.2
plt.rcParams["grid.linestyle"] = "--"

fig, ax1 = plt.subplots(figsize=(15, 8))
ax2 = ax1.twinx()
ax3 = ax1.twinx()
ax3.spines["right"].set_position(("axes", 1.08))

# VARIABLE 1: PETRÓLEO (Eje Izquierdo - Verde)
(line1,) = ax1.plot(
    df_well["Date"],
    df_well["Oil_rate_bbl_d"],
    color="#2ca02c",
    linewidth=2.5,
    label="Oil Rate (bbl/d)",
)
ax1.set_ylabel("Petróleo: Oil Rate (bbl/d)", color="#2ca02c", fontsize=11)
ax1.tick_params(axis="y", labelcolor="#2ca02c")

# VARIABLE 2: AGUA (Eje Derecho 1 - Azul)
(line2,) = ax2.plot(
    df_well["Date"],
    df_well["Water_rate_bbl_d"],
    color="#1f77b4",
    linewidth=1.5,
    linestyle="-",
    alpha=0.7,
    label="Water Rate (bbl/d)",
)
ax2.set_ylabel("Agua: Water Rate (bbl/d)", color="#1f77b4", fontsize=11)
ax2.tick_params(axis="y", labelcolor="#1f77b4")

# VARIABLE 3: GAS (Eje Derecho 2 - Rosa/Fucsia)
(line3,) = ax3.plot(
    df_well["Date"],
    df_well["Gas_rate_mscf_d"],
    color="#e377c2",
    linewidth=1.5,
    linestyle="-.",
    alpha=0.8,
    label="Gas Rate (mscf/d)",
)
ax3.set_ylabel("Gas: Gas Rate (mscf/d)", color="#e377c2", fontsize=11)
ax3.tick_params(axis="y", labelcolor="#e377c2")

# Líneas de cambio de Lift_system
for idx, row in fechas_cambio.iterrows():
    fecha = row["Date"]
    nuevo_sistema = row["Lift_system"]

    ax1.axvline(x=fecha, color="red", linestyle=":", linewidth=2, alpha=0.9)

    y_pos = (
        df_well["Oil_rate_bbl_d"].max() * 0.85
        if df_well["Oil_rate_bbl_d"].max() > 0
        else 100
    )
    ax1.annotate(
        f"Cambio a:\n{nuevo_sistema}",
        xy=(fecha, y_pos),
        xytext=(10, 10),
        textcoords="offset points",
        arrowprops=dict(arrowstyle="->", color="red", connectionstyle="arc3"),
        bbox=dict(boxstyle="round,pad=0.3", fc="yellow", alpha=0.7),
        fontsize=8,
        fontweight="bold",
    )

# Formatear Eje X con fechas + sistema de levantamiento
ax1.set_xlabel("Línea de Tiempo Operativa (Fecha)", fontsize=12, labelpad=15)

ticks_indices = np.linspace(0, len(df_well) - 1, 8, dtype=int)
dates_sampled = df_well["Date"].iloc[ticks_indices]
lift_sampled = df_well["Lift_system"].iloc[ticks_indices]

x_labels = [
    f"{d.strftime('%Y-%m-%d')}\n({l})"
    for d, l in zip(dates_sampled, lift_sampled)
]

ax1.set_xticks(dates_sampled)
ax1.set_xticklabels(x_labels, rotation=15, ha="right", fontsize=9)

plt.title(
    f"Diagnóstico Dinámico Multifásico (Flujo Diario) - Pozo: {pozo_seleccionado}\n"
    f"[Validación del Comportamiento Conjunto de Tasas antes de Intervención]",
    fontsize=13,
    fontweight="bold",
    pad=15,
)

lines = [line1, line2, line3]
labels = [l.get_label() for l in lines]
ax1.legend(lines, labels, loc="upper left", frameon=True, shadow=True)

plt.tight_layout()
st.pyplot(fig)
plt.close()
