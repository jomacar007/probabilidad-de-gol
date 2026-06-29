# 🛡️ Auditor Cuántico de Scalping v1.0

Herramienta de análisis estadístico en tiempo real para traders de apuestas deportivas en vivo (in-play betting). Combina simulación estocástica con optimización de carteras para decidir la estrategia óptima de retiro parcial de posición.

---

## ¿Qué hace?

Dado un partido de fútbol en curso con marcador empatado, el sistema:

1. **Simula 10,000 trayectorias de partido** usando un Proceso de Poisson No-Homogéneo (las tasas de gol varían por tramo horario, con mayor densidad en los últimos 15 minutos).
2. **Calcula la probabilidad de supervivencia del empate** para los horizontes +5, +10, +15 y +20 minutos.
3. **Optimiza la estrategia de retiro** evaluando combinaciones discretas de retiro parcial bajo la función de utilidad media-varianza de Markowitz: `U = EV - (γ/2) × Var`.
4. **Detecta edge de mercado** comparando las probabilidades del modelo contra las implícitas en las cuotas reales de la casa.

---

## Arquitectura

```
scalping_auditor/
├── app.py                  # Interfaz Streamlit (UI principal)
├── simulation_engine.py    # Motor Monte Carlo (Proceso de Poisson NH)
├── strategy_optimizer.py   # Optimizador de cartera (Markowitz)
├── market_comparison.py    # Análisis de cuotas y detección de edge
├── requirements.txt
└── README.md
```

---

## Instalación y uso local

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-usuario/scalping-auditor.git
cd scalping-auditor

# 2. Crear entorno virtual (opcional pero recomendado)
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar la aplicación
streamlit run app.py
```

La app se abre en `http://localhost:8501`.

---

## Panel de control

| Variable | Descripción |
|----------|-------------|
| **Capital Expuesto** | Monto apostado en USD |
| **Minuto de juego** | Minuto actual del partido (0–89) |
| **Marcador** | Goles local y visitante |
| **Cuotas 1X2** | Cuotas decimales del mercado (manual) |
| **Gamma (γ)** | Aversión al riesgo: 0 = maximizar EV, 4 = minimizar varianza |

---

## Base empírica de la distribución de goles

La tasa lambda por minuto está calibrada a una media de **2.93 goles/partido** con la siguiente distribución real por tramos:

| Tramo | Minutos | % de goles |
|-------|---------|------------|
| 1 | 0–14 | 11% |
| 2 | 15–29 | 13% |
| 3 | 30–44 | 16% |
| 4 | 45–59 | 15% |
| 5 | 60–74 | 19% |
| 6 | 75–89 | **26%** ← máxima densidad |

---

## Deploy en Streamlit Cloud

1. Haz fork o sube el repositorio a GitHub.
2. Ve a [share.streamlit.io](https://share.streamlit.io).
3. Selecciona el repo, rama `main` y archivo `app.py`.
4. Haz clic en **Deploy**.

No se necesitan secrets ni variables de entorno adicionales.

---

## Advertencia

Esta herramienta es exclusivamente para fines de investigación y análisis estadístico. No constituye asesoramiento financiero ni garantiza rentabilidad. Las apuestas deportivas implican riesgo de pérdida total del capital. Úsala bajo tu propia responsabilidad y respetando la legislación vigente en tu jurisdicción.
