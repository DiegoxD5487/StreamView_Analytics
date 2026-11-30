"""Datos y métricas del dashboard de StreamView Analytics.

Los datos de entrada provienen del proyecto académico StreamView. Las métricas de
popularidad y valoración se interpretan únicamente según su fuente, no como
estadísticas reales de uso de la plataforma.
"""
from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pandas as pd

REQUIRED = {
    "content_id", "type", "release_year", "genre_principal", "country_principal",
    "language", "popularity", "vote_average", "vote_count", "budget", "revenue",
    "datos_financieros_validos",
}


def load_data(source: str | Path | BytesIO) -> pd.DataFrame:
    """Carga CSV exportado por ETL (UTF-8-SIG, ;, decimal coma)."""
    df = pd.read_csv(source, sep=";", decimal=",", encoding="utf-8-sig", low_memory=False)
    missing = REQUIRED.difference(df.columns)
    if missing:
        raise ValueError("Faltan columnas obligatorias: " + ", ".join(sorted(missing)))

    for col in ("release_year", "popularity", "vote_average", "vote_count", "budget", "revenue"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in ("type", "genre_principal", "country_principal", "language"):
        df[col] = df[col].fillna("No informado").astype(str).str.strip().replace("", "No informado")
    if df["content_id"].isna().any() or df["content_id"].duplicated().any():
        raise ValueError("Se detectaron content_id nulos o duplicados.")
    return df


def filter_data(
    df: pd.DataFrame,
    types: list[str] | None = None,
    years: tuple[int, int] | None = None,
    genre: str | None = None,
    country: str | None = None,
) -> pd.DataFrame:
    mask = pd.Series(True, index=df.index)
    if types is not None:
        mask &= df["type"].isin(types)
    if years is not None:
        mask &= df["release_year"].between(years[0], years[1], inclusive="both")
    if genre and genre != "Todos":
        mask &= df["genre_principal"].eq(genre)
    if country and country != "Todos":
        mask &= df["country_principal"].eq(country)
    return df.loc[mask].copy()


def valid_ratings(df: pd.DataFrame) -> pd.Series:
    """Conserva la nota de 0 a 10 cuando el título tiene votos."""
    ratings = df["vote_average"]
    return ratings.where(df["vote_count"].gt(0) & ratings.between(0, 10))


def portfolio_metrics(df: pd.DataFrame) -> dict:
    with_budget = df.loc[df["type"].eq("Movie") & df["budget"].gt(0)]
    valid = with_budget.loc[
        with_budget["datos_financieros_validos"].eq("Sí") & with_budget["revenue"].gt(0)
    ]
    budget = float(valid["budget"].sum())
    revenue = float(valid["revenue"].sum())
    ratings = valid_ratings(df)
    return {
        "total": int(df["content_id"].nunique()),
        "movies": int(df.loc[df["type"].eq("Movie"), "content_id"].nunique()),
        "series": int(df.loc[df["type"].eq("TV Show"), "content_id"].nunique()),
        "rating": float(ratings.mean()),
        "rating_median": float(ratings.median()) if ratings.count() else float("nan"),
        "rating_titles": int(ratings.count()),
        "popularity": float(df["popularity"].mean()),
        "popularity_median": float(df["popularity"].median()) if not df.empty else float("nan"),
        "popularity_titles": int(df["popularity"].count()),
        "budget_median": float(with_budget["budget"].median()) if not with_budget.empty else None,
        "budget_titles": len(with_budget),
        "revenue_budget_ratio": revenue / budget if budget > 0 else None,
        "revenue_budget_delta": revenue - budget if budget > 0 else None,
        "financial_titles": len(valid),
    }


def genre_aggregates(df: pd.DataFrame, min_titles: int = 1) -> pd.DataFrame:
    nonmissing = df.loc[df["genre_principal"].ne("No informado")].copy()
    nonmissing["vote_average"] = valid_ratings(nonmissing)
    metrics = (nonmissing.groupby("genre_principal", observed=True)
               .agg(contenidos=("content_id", "nunique"),
                    popularidad=("popularity", "mean"),
                    popularidad_mediana=("popularity", "median"),
                    titulos_con_popularidad=("popularity", "count"),
                    valoracion=("vote_average", "mean"),
                    valoracion_mediana=("vote_average", "median"),
                    titulos_valorados=("vote_average", "count"))
               .reset_index())
    return metrics.loc[metrics["contenidos"] >= min_titles]


def country_aggregates(df: pd.DataFrame) -> pd.DataFrame:
    nonmissing = df.loc[df["country_principal"].ne("No informado")]
    return (nonmissing.groupby("country_principal", observed=True)
            .agg(contenidos=("content_id", "nunique"), popularidad=("popularity", "mean"))
            .reset_index())


def language_aggregates(df: pd.DataFrame) -> pd.DataFrame:
    nonmissing = df.loc[df["language"].ne("No informado")]
    return (nonmissing.groupby("language", observed=True)
            .agg(contenidos=("content_id", "nunique"), popularidad=("popularity", "mean"),
                 popularidad_mediana=("popularity", "median"),
                 titulos_con_popularidad=("popularity", "count"))
            .reset_index())
