# app.py
import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px

# Importaciones locales del núcleo del sistema
from simulation_engine import MonteCarloSimulationEngine
from strategy_optimizer import SportsTradingPortfolioOptimizer
from market_comparison import MarketOddsAnalyzer

# --- CONFIGURACIÓN ESTRUCTURAL DE LA INTERFAZ ---
st.set_page_config(
    page_title="Auditor Cuántico de Scalping v1.0",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CARGA RETENIDA DE LA DISTRIBUCIÓN EMPÍRICA BASE ---
@st.cache_data
def obtener_linea_base_goles() -> np.ndarray:
    """
    Retorna la distribución empírica de goles minuto a minuto fijada en la investigación.
    Media global: 2.93 goles/partido distribuidos por tramos de aceleración temporal.
    """
    base_lambdas = np.zeros(90)
    base_lambdas[0:15]  = (2.93 * 0.11) / 15   # Tramo 1: 11% de los goles
    base_lambdas[15:30] = (2.93 * 0.13) / 15   # Tramo 2: 13% de los goles
    base_lambdas[30:45] = (2.93 * 0.16) / 15   # Tramo 3: 16% de los goles
    base_lambdas[45:60] = (2.93 * 0.15) / 15   # Tramo 4: 15% de los goles
    base_lambdas[60:75] = (2.93 * 0.19) / 15   # Tramo 5: 19% de los goles
    base_lambdas[75:90] = (2.93 * 0.26) / 15   # Tramo 6: 26% de los goles (Máxima densidad)
    return base_lambdas


LINEA_BASE_LAMBDA = obtener_linea_base_goles()

# --- ENTRADAS DE CONTROL EN EL PANEL LATERAL ---
st.sidebar.header("📊 Variables de Control")

# 1. Datos del Capital y Posición
st.sidebar.subheader("Configuración de Posición")
posicion_inicial = st.sidebar.number_input(
    "Capital Expuesto Inicial (USD)",
    min_value=1.0,
    value=100.0,
    step=10.0
)

# 2. Estado del Partido en Tiempo Real
st.sidebar.subheader("Estado del Partido (Live)")
minuto_actual = st.sidebar.slider(
    "Minuto de Juego Corriente",
    min_value=0,
    max_value=89,
    value=70
)

col_g1, col_g2 = st.sidebar.columns(2)
with col_g1:
    goles_local = col_g1.number_input("Goles Local", min_value=0, value=0, step=1)
with col_g2:
    goles_visitante = col_g2.number_input("Goles Visitante", min_value=0, value=0, step=1)

# 3. Datos Manuales del Mercado Fijo
st.sidebar.subheader("Cuotas del Mercado Manual")
col_o1, col_o2, col_o3 = st.sidebar.columns(3)
with col_o1:
    cuota_local = col_o1.number_input("Cuota Local (A)", min_value=1.01, value=2.50, step=0.05)
with col_o2:
    cuota_empate = col_o2.number_input("Cuota Empate", min_value=1.01, value=3.20, step=0.05)
with col_o3:
    cuota_visitante = col_o3.number_input("Cuota Vis. (B)", min_value=1.01, value=2.90, step=0.05)

# 4. Parámetro de Aversión al Riesgo
st.sidebar.subheader("Optimización de Cartera")
gamma = st.sidebar.slider(
    "Aversión al Riesgo (Gamma γ)",
    min_value=0.0,
    max_value=4.0,
    value=1.5,
    step=0.1,
    help="0.0: Busca maximizar el Retorno (Hold). Valores altos priorizan la mitigación de varianza (Scalping)."
)

# --- PROCESAMIENTO MATEMÁTICO CENTRAL ---
motor_simulacion = MonteCarloSimulationEngine(LINEA_BASE_LAMBDA, num_simulations=10_000)
optimizador = SportsTradingPortfolioOptimizer(posicion_inicial)
analizador_mercado = MarketOddsAnalyzer()

horizontes_temporales = [5, 10, 15, 20]
es_empate = (goles_local == goles_visitante)

# --- PANTALLA PRINCIPAL ---
st.title("🛡️ Auditor Técnico de Scalping y Frontera Eficiente")
st.markdown(
    "Análisis estadístico basado en un Proceso de Poisson No-Homogéneo "
    "y Optimización de Carteras de Markowitz."
)
st.markdown("---")

if not es_empate:
    st.error(
        "⚠️ ALERTA DE MATRIZ OPERATIVA: El marcador actual no refleja un escenario de empate. "
        "La posición se asume perdida o fuera de rango de cobertura del simulador."
    )
else:
    with st.spinner("Corriendo 10,000 simulaciones estocásticas de tiempo de gol..."):
        probabilidades_supervivencia = motor_simulacion.simulate_remaining_time(
            current_minute=minuto_actual,
            home_goals=goles_local,
            away_goals=goles_visitante,
            time_horizons=horizontes_temporales
        )

    optimizacion = optimizador.find_optimal_strategy(
        survival_probabilities=probabilidades_supervivencia,
        risk_aversion=gamma
    )

    estrategia_optima = optimizacion["estrategia_optima"]
    datos_frontera = optimizacion["frontera_eficiente"]

    prob_modelo_5m = probabilidades_supervivencia[5]

    analisis_mercado = analizador_mercado.analyze_market(
        odds_a=cuota_local,
        odds_draw=cuota_empate,
        odds_b=cuota_visitante,
        poisson_draw_prob=prob_modelo_5m
    )

    # --- MÉTRICAS CLAVE ---
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)

    ev_optimo  = estrategia_optima["metricas_financieras"]["scalping"]["valor_esperado"]
    std_optimo = estrategia_optima["metricas_financieras"]["scalping"]["desviacion_estandar"]
    edge_detectado = analisis_mercado["edge_bruto"]

    with col_m1:
        st.metric(label="Estado de Posición", value="EMPATADO", delta=f"Minuto {minuto_actual}")
    with col_m2:
        st.metric(label="Valor Esperado Óptimo (EV)", value=f"{ev_optimo:.2f} USD")
    with col_m3:
        st.metric(label="Desviación Estándar (σ)", value=f"{std_optimo:.2f} USD")
    with col_m4:
        st.metric(
            label="Ventaja vs Mercado (Edge +5m)",
            value=f"{edge_detectado * 100:+.2f}%",
            delta="CON VALOR" if edge_detectado > 0 else "SIN VALOR",
            delta_color="normal" if edge_detectado > 0 else "inverse"
        )

    st.markdown("---")

    # --- PANELES DE INFORMACIÓN ---
    col_izq, col_der = st.columns([1, 1])

    with col_izq:
        st.subheader("📋 Plan de Retiro Progresivo (Estrategia Óptima)")
        vector_retiros = estrategia_optima["vector_retiros"]

        if not vector_retiros:
            st.info(
                "Estrategia óptima determinada: **HOLD TOTAL**. "
                "El modelo matemático concluye que no se debe fraccionar la posición "
                "bajo el nivel actual de aversión al riesgo."
            )
        else:
            df_plan = pd.DataFrame(vector_retiros, columns=["Minutos Horizonte", "% a Retirar de Posición Inicial"])
            df_plan["Monto Exacto a Retirar"] = df_plan["% a Retirar de Posición Inicial"].apply(
                lambda x: f"{(x / 100.0) * posicion_inicial:.2f} USD"
            )
            st.table(df_plan)

        st.subheader("🎲 Probabilidades de Retención Continua del Empate")
        tabla_probabilidades = []
        for h, p in probabilidades_supervivencia.items():
            tabla_probabilidades.append({
                "Horizonte Temporal": f"+{h} minutos (Minuto {minuto_actual + h})",
                "Probabilidad Matemática": f"{p * 100:.2f}%"
            })
        st.table(pd.DataFrame(tabla_probabilidades))

    with col_der:
        st.subheader("📈 Gráfico de la Frontera Eficiente de Markowitz")

        df_plot = pd.DataFrame(datos_frontera)
        df_plot["Asignación de Retiro"] = df_plot["allocation"].astype(str)
        df_plot["Categoría"] = "Estrategias Alternativas"

        # Marcar el punto óptimo
        mask_optimo = (
            np.isclose(df_plot["ev"], ev_optimo, atol=1e-3) &
            np.isclose(df_plot["std_dev"], std_optimo, atol=1e-3)
        )
        df_plot.loc[mask_optimo, "Categoría"] = "ÓPTIMA SELECCIONADA"

        fig = px.scatter(
            df_plot,
            x="std_dev",
            y="ev",
            color="Categoría",
            hover_data=["Asignación de Retiro", "utility"],
            labels={
                "std_dev": "Riesgo: Desviación Estándar (USD)",
                "ev": "Retorno Esperado: EV (USD)"
            },
            color_discrete_map={
                "Estrategias Alternativas": "#7F8C8D",
                "ÓPTIMA SELECCIONADA": "#E74C3C"
            }
        )
        fig.update_traces(marker=dict(size=12, line=dict(width=1, color="White")))
        fig.update_layout(legend=dict(yanchor="bottom", y=0.01, xanchor="right", x=0.99))
        st.plotly_chart(fig, use_container_width=True)
        st.caption(
            "Eje X (Riesgo Financiero). Eje Y (Rendimiento Esperado). "
            "El punto rojo representa la asignación exacta que maximiza tu "
            "función de utilidad bajo el factor Gamma (γ) fijado."
        )

    # --- PANEL DE AUDITORÍA ---
    st.markdown("---")
    st.subheader("🔍 Reporte de Consistencia de Precios")

    col_inf1, col_inf2 = st.columns(2)
    with col_inf1:
        st.markdown(f"""
* **Margen de Comisión de la Casa (Overround):** {analisis_mercado['overround_porcentaje']:.2f}%
* **Probabilidad Implícita del Mercado (Empate):** {analisis_mercado['probabilidades_brutas']['empate'] * 100:.2f}%
* **Cuota Justa Calculada por Poisson (Modelo):** {analisis_mercado['cuota_justa_empate']:.2f}
        """)

    with col_inf2:
        if edge_detectado < 0:
            st.warning(
                f"**Recomendación de Auditoría:** La cuota real ingresada ({cuota_empate}) "
                f"subestima el riesgo. Implica una probabilidad del "
                f"{analisis_mercado['probabilidades_brutas']['empate'] * 100:.1f}%, "
                f"superior al {prob_modelo_5m * 100:.1f}% real que arroja el simulador "
                f"para los próximos 5 minutos. El Hold puro tiene expectativas negativas; "
                f"se aconseja ejecutar scalping inmediato."
            )
        else:
            st.success(
                f"**Recomendación de Auditoría:** Se ha detectado un Edge positivo de "
                f"{edge_detectado * 100:+.2f}%. El modelo de Poisson estima una probabilidad "
                f"de empate ({prob_modelo_5m * 100:.1f}%) superior a la implícita en el "
                f"mercado ({analisis_mercado['probabilidades_justas']['empate'] * 100:.1f}%). "
                f"Mantener la posición (Hold) puede ser estadísticamente favorable."
            )
