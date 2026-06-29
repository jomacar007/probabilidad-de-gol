"""
simulation_engine.py
Motor de Simulación Monte Carlo con Proceso de Poisson No-Homogéneo.

Modela la probabilidad de que el marcador se mantenga empatado
durante un horizonte temporal dado, usando tasas de gol empíricas
por tramo de partido (distribución real basada en 2.93 goles/partido).
"""

import numpy as np
from typing import Dict, List


class MonteCarloSimulationEngine:
    """
    Simula trayectorias de partidos de fútbol mediante un Proceso de Poisson
    No-Homogéneo (NHPP), donde la tasa de llegada de goles lambda(t) varía
    minuto a minuto según distribuciones empíricas reales.

    Args:
        base_lambdas (np.ndarray): Vector de 90 elementos con la tasa de gol
            lambda por minuto (intensidad del proceso de Poisson).
        num_simulations (int): Número de trayectorias Monte Carlo a simular.
    """

    def __init__(self, base_lambdas: np.ndarray, num_simulations: int = 10_000):
        if len(base_lambdas) != 90:
            raise ValueError("base_lambdas debe tener exactamente 90 elementos (un lambda por minuto).")
        self.base_lambdas = base_lambdas
        self.num_simulations = num_simulations

    def simulate_remaining_time(
        self,
        current_minute: int,
        home_goals: int,
        away_goals: int,
        time_horizons: List[int],
    ) -> Dict[int, float]:
        """
        Estima la probabilidad de que el empate sobreviva para cada horizonte temporal.

        Para cada simulación, genera una secuencia de eventos de Poisson en los
        minutos restantes del partido. Si se anota algún gol en los primeros
        `horizon` minutos del tiempo restante, la posición "muere" (deja de ser empate).

        Args:
            current_minute (int): Minuto actual del partido (0-89).
            home_goals (int): Goles del equipo local al momento actual.
            away_goals (int): Goles del equipo visitante al momento actual.
            time_horizons (List[int]): Lista de horizontes en minutos a evaluar.

        Returns:
            Dict[int, float]: Mapa horizonte → probabilidad de supervivencia del empate.
        """
        if home_goals != away_goals:
            # Fuera de empate: probabilidad 0 en todos los horizontes
            return {h: 0.0 for h in time_horizons}

        remaining_minutes = 90 - current_minute
        if remaining_minutes <= 0:
            return {h: 1.0 for h in time_horizons}

        # Lambdas del tiempo restante del partido
        lambdas_remaining = self.base_lambdas[current_minute:90]

        # Matriz de goles: shape (num_simulations, remaining_minutes)
        # Cada celda es un número de Poisson(lambda_t) para ese minuto y simulación
        rng = np.random.default_rng(seed=None)
        goal_matrix = rng.poisson(
            lam=lambdas_remaining,
            size=(self.num_simulations, remaining_minutes)
        )

        # Suma acumulada de goles a lo largo del tiempo para cada simulación
        cumulative_goals = np.cumsum(goal_matrix, axis=1)

        survival_probs: Dict[int, float] = {}
        for horizon in time_horizons:
            actual_horizon = min(horizon, remaining_minutes)
            # Una simulación "sobrevive" si no hay ningún gol en los primeros
            # `actual_horizon` minutos del tiempo restante
            survived = np.sum(cumulative_goals[:, actual_horizon - 1] == 0)
            survival_probs[horizon] = float(survived) / self.num_simulations

        return survival_probs
