"""
market_comparison.py
Analizador de Cuotas de Mercado vs. Probabilidades del Modelo de Poisson.

Detecta si existe "edge" (ventaja estadística) comparando las probabilidades
implícitas de las cuotas reales contra las estimadas por el simulador.
"""

from typing import Dict, Any


class MarketOddsAnalyzer:
    """
    Compara las cuotas ofrecidas por una casa de apuestas con las probabilidades
    teóricas calculadas por el modelo de Poisson, detectando discrepancias
    (edges) explotables por el trader.

    El overround (margen de la casa) se extrae directamente de las cuotas
    brutas y se elimina para obtener probabilidades justas implícitas.
    """

    def analyze_market(
        self,
        odds_a: float,
        odds_draw: float,
        odds_b: float,
        poisson_draw_prob: float,
    ) -> Dict[str, Any]:
        """
        Analiza el mercado 1X2 y lo confronta con la probabilidad del modelo.

        Args:
            odds_a (float): Cuota decimal del equipo local (victoria A).
            odds_draw (float): Cuota decimal del empate (X).
            odds_b (float): Cuota decimal del equipo visitante (victoria B).
            poisson_draw_prob (float): Probabilidad de empate estimada por Poisson (+5 min).

        Returns:
            Dict con:
                - "overround_porcentaje": margen de la casa en %.
                - "probabilidades_brutas": dict con prob implícita bruta de cada resultado.
                - "probabilidades_justas": dict con prob ajustada (sin margen de casa).
                - "cuota_justa_empate": cuota sin margen para el empate.
                - "edge_bruto": diferencia entre P_modelo y P_implícita_justa del mercado.
                - "tiene_valor": bool, True si el modelo detecta ventaja positiva.
        """
        # Probabilidades implícitas brutas (incluyen el margen de la casa)
        prob_a_bruta = 1.0 / odds_a
        prob_draw_bruta = 1.0 / odds_draw
        prob_b_bruta = 1.0 / odds_b

        total_bruto = prob_a_bruta + prob_draw_bruta + prob_b_bruta
        overround = (total_bruto - 1.0) * 100  # en %

        # Probabilidades justas (normalizadas, sin margen)
        prob_a_justa = prob_a_bruta / total_bruto
        prob_draw_justa = prob_draw_bruta / total_bruto
        prob_b_justa = prob_b_bruta / total_bruto

        # Cuota justa del empate según el mercado
        cuota_justa_empate = 1.0 / prob_draw_justa if prob_draw_justa > 0 else float("inf")

        # Edge: si el modelo de Poisson estima una prob mayor que el mercado implica,
        # existe valor positivo para el holder de la posición de empate.
        edge_bruto = poisson_draw_prob - prob_draw_justa

        return {
            "overround_porcentaje": round(overround, 4),
            "probabilidades_brutas": {
                "local": round(prob_a_bruta, 4),
                "empate": round(prob_draw_bruta, 4),
                "visitante": round(prob_b_bruta, 4),
            },
            "probabilidades_justas": {
                "local": round(prob_a_justa, 4),
                "empate": round(prob_draw_justa, 4),
                "visitante": round(prob_b_justa, 4),
            },
            "cuota_justa_empate": round(cuota_justa_empate, 4),
            "edge_bruto": round(edge_bruto, 6),
            "tiene_valor": edge_bruto > 0,
        }
