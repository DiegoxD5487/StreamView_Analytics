"""Presupuesto de producción de la selección activa."""

from __future__ import annotations

import pandas as pd


def production_budget(df: pd.DataFrame) -> tuple[float | None, int]:
    """Devuelve la mediana y el número de películas con presupuesto positivo."""
    budgets = df.loc[df["type"].eq("Movie") & df["budget"].gt(0), "budget"]
    return (float(budgets.median()) if not budgets.empty else None, len(budgets))
