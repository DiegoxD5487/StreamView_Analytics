"""Cálculos auxiliares reproducibles para el dashboard StreamView EFT.

Todos los resultados son descriptivos de un catálogo académico; ninguna medida
se presenta como reproducciones, retención o rentabilidad de la plataforma.
"""
from __future__ import annotations

import pandas as pd
from core import genre_aggregates, country_aggregates, language_aggregates


def most_common_genre(df: pd.DataFrame) -> tuple[str, int]:
    g = genre_aggregates(df).sort_values('contenidos', ascending=False)
    return (str(g.iloc[0]['genre_principal']), int(g.iloc[0]['contenidos'])) if not g.empty else ('Sin datos', 0)


def most_common_country(df: pd.DataFrame) -> tuple[str, int]:
    c = country_aggregates(df).sort_values('contenidos', ascending=False)
    return (str(c.iloc[0]['country_principal']), int(c.iloc[0]['contenidos'])) if not c.empty else ('Sin datos', 0)


def opportunities(df: pd.DataFrame, min_titles: int = 100) -> pd.DataFrame:
    """Heurística transparente, no predicción: demanda relativa vs amplitud del catálogo."""
    out = genre_aggregates(df, min_titles=min_titles).copy()
    if out.empty:
        return pd.DataFrame(columns=['Género', 'Contenidos', 'Popularidad media', 'Valoración media',
                                     'Índice orientativo', 'Acción de revisión'])
    # Percentiles describen el grupo de géneros elegibles, y cambian con los filtros.
    pop_rank = out['popularidad'].rank(pct=True)
    rating_rank = out['valoracion'].rank(pct=True)
    low_offer_rank = 1 - out['contenidos'].rank(pct=True)
    out['indice'] = (0.5 * pop_rank + 0.3 * rating_rank + 0.2 * low_offer_rank) * 100
    mean_pop = float(out['popularidad'].mean())
    mean_count = float(out['contenidos'].mean())
    def action(row: pd.Series) -> str:
        if row['popularidad'] >= mean_pop and row['contenidos'] < mean_count:
            return 'Explorar expansión'
        if row['popularidad'] >= mean_pop:
            return 'Consolidar oferta'
        if row['contenidos'] >= mean_count:
            return 'Revisar saturación'
        return 'Monitorear'
    out['accion'] = out.apply(action, axis=1)
    return out.sort_values('indice', ascending=False).rename(columns={
        'genre_principal': 'Género', 'contenidos': 'Contenidos',
        'popularidad': 'Popularidad media', 'valoracion': 'Valoración media',
        'indice': 'Índice orientativo', 'accion': 'Acción de revisión',
    })[['Género', 'Contenidos', 'Popularidad media', 'Valoración media',
        'Índice orientativo', 'Acción de revisión']].reset_index(drop=True)


def comparable_movies(df: pd.DataFrame, min_budget: float = 1_000_000,
                      min_votes: int = 100) -> pd.DataFrame:
    """Evita multiplicadores extremos causados por presupuestos simbólicos.

    No descarta ni modifica los originales: solo filtra un gráfico de comparación.
    """
    valid = (
        df['type'].eq('Movie') & df['datos_financieros_validos'].eq('Sí') &
        df['budget'].gt(0) & df['budget'].ge(min_budget) & df['revenue'].gt(0)
    )
    if min_votes > 0:
        valid &= df['vote_count'].fillna(0).ge(min_votes)
    out = df.loc[valid].copy()
    if out.empty:
        return out.assign(multiplo=pd.Series(dtype='float64'))
    out['multiplo'] = out['revenue'] / out['budget']
    return out


def languages_for_chart(df: pd.DataFrame, min_titles: int = 30) -> pd.DataFrame:
    out = language_aggregates(df).query('contenidos >= @min_titles').copy()
    aliases = {
        'en':'Inglés','es':'Español','fr':'Francés','ja':'Japonés','ko':'Coreano',
        'zh':'Chino','hi':'Hindi','pt':'Portugués','ru':'Ruso','de':'Alemán',
        'ta':'Tamil','te':'Telugu','th':'Tailandés','it':'Italiano',
        'id':'Indonesio','tr':'Turco','tl':'Filipino','bn':'Bengalí',
        'ar':'Árabe','nl':'Neerlandés','cs':'Checo','el':'Griego',
        'sv':'Sueco','hu':'Húngaro','pl':'Polaco','af':'Afrikáans',
        'sk':'Eslovaco','lv':'Letón','ca':'Catalán','uk':'Ucraniano',
    }
    out['idioma_etiqueta'] = out['language'].map(lambda x: f"{aliases.get(x, x.upper())} ({x})")
    return out


def genre_evidence(df: pd.DataFrame, min_titles: int = 100) -> pd.DataFrame:
    """Cobertura y respaldo de votos por género principal de la selección activa.

    El recuento de títulos evita categorías demasiado escasas; la mediana de
    votos evita confundir una popularidad media alta con evidencia de recepción.
    """
    basic = genre_aggregates(df, min_titles=min_titles).copy()
    if basic.empty:
        return basic.assign(votos_medianos=pd.Series(dtype='float64'),
                            porcentaje_catalogo=pd.Series(dtype='float64'))
    med = (df.loc[df['genre_principal'].ne('No informado')]
           .groupby('genre_principal')['vote_count'].median())
    basic['votos_medianos'] = basic['genre_principal'].map(med).fillna(0)
    basic['porcentaje_catalogo'] = basic['contenidos'] / len(df) * 100 if len(df) else 0.0
    return basic


def genre_decision_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Compara oferta y popularidad de los géneros informados de la selección."""
    columns = ['Género', 'Títulos', 'Participación (%)', 'Popularidad mediana',
               'Valoración mediana', 'Títulos valorados', 'Cobertura de valoración (%)',
               'Votos medianos', 'Foco de revisión']
    genres = genre_evidence(df, min_titles=1)
    if genres.empty:
        return pd.DataFrame(columns=columns)
    comparable = genres.loc[genres['genre_principal'].ne('Unknown')].dropna(
        subset=['popularidad_mediana']
    )
    pop_middle = comparable['popularidad_mediana'].median()
    count_middle = comparable['contenidos'].median()

    def focus(row: pd.Series) -> str:
        if row['genre_principal'] == 'Unknown':
            return 'Validar clasificación'
        if pd.isna(row['popularidad_mediana']):
            return 'Sin dato de popularidad'
        if len(comparable) < 2:
            return 'Sin comparación'
        high_presence = row['contenidos'] >= count_middle
        if row['popularidad_mediana'] < pop_middle:
            return 'Revisar exposición' if high_presence else 'Monitorear'
        return 'Mantener y medir' if high_presence else 'Evaluar piloto'

    genres['accion'] = genres.apply(focus, axis=1)
    genres['Cobertura de valoración (%)'] = genres['titulos_valorados'] / genres['contenidos'] * 100
    priority_order = {
        'Evaluar piloto': 0, 'Mantener y medir': 1, 'Revisar exposición': 2,
        'Monitorear': 3, 'Sin comparación': 4, 'Sin dato de popularidad': 5,
        'Validar clasificación': 6,
    }
    genres['orden'] = genres['accion'].map(priority_order)
    genres = genres.sort_values(['orden', 'popularidad_mediana'], ascending=[True, False])
    genres = genres.rename(columns={
        'genre_principal': 'Género', 'contenidos': 'Títulos',
        'porcentaje_catalogo': 'Participación (%)',
        'popularidad_mediana': 'Popularidad mediana', 'valoracion_mediana': 'Valoración mediana',
        'titulos_valorados': 'Títulos valorados',
        'votos_medianos': 'Votos medianos', 'accion': 'Foco de revisión',
    })
    return genres[columns].reset_index(drop=True)


def financial_comparison_metrics(df: pd.DataFrame, min_budget: float = 1_000_000,
                                 min_votes: int = 100) -> dict:
    """Usa exactamente el mismo universo que la visualización financiera.

    Ratio = suma recaudación / suma presupuesto; nunca promedio de ratios.
    """
    comparable = comparable_movies(df, min_budget=min_budget, min_votes=min_votes)
    total_films = int(df.loc[df['type'].eq('Movie'), 'content_id'].nunique())
    eligible = int(comparable['content_id'].nunique())
    total_budget = float(comparable['budget'].sum())
    total_revenue = float(comparable['revenue'].sum())
    return {
        'eligible': eligible,
        'total_films': total_films,
        'coverage': eligible / total_films if total_films else None,
        'gross_multiple': total_revenue / total_budget if total_budget > 0 else None,
        'median_multiple': float(comparable['multiplo'].median()) if eligible else None,
        'total_budget': total_budget,
        'total_revenue': total_revenue,
    }
