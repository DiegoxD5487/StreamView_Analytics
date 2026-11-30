"""Pruebas básicas de reproducibilidad de StreamView (stdlib unittest)."""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import load_data, filter_data, portfolio_metrics, genre_aggregates, valid_ratings  # noqa: E402
from budget import production_budget  # noqa: E402


class TestStreamView(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = load_data(ROOT / "datos" / "STREAMVIEW_POWERBI.csv")

    def test_catalog_unique_records(self):
        self.assertEqual(len(self.df), 31991)
        self.assertTrue(self.df.content_id.is_unique)

    def test_content_types(self):
        counts = portfolio_metrics(self.df)
        self.assertEqual(counts["movies"], 16000)
        self.assertEqual(counts["series"], 15991)

    def test_fundamental_metrics(self):
        counts = portfolio_metrics(self.df)
        self.assertAlmostEqual(counts["rating"], 6.63008, places=5)
        self.assertAlmostEqual(counts["rating_median"], 6.70)
        self.assertEqual(counts["rating_titles"], 27431)
        self.assertTrue(math.isclose(counts["popularity"], 42.6254292, rel_tol=1e-5))
        self.assertAlmostEqual(counts["popularity_median"], 22.071)
        self.assertEqual(production_budget(self.df), (10_500_000, 4847))
        self.assertTrue(math.isclose(counts["revenue_budget_ratio"], 2.9165544, rel_tol=1e-5))
        self.assertEqual(counts["financial_titles"], 3540)

    def test_budget_median_uses_positive_movie_budgets_without_revenue_requirement(self):
        sample = self.df.head(4).assign(
            type=["Movie", "Movie", "Movie", "TV Show"],
            budget=[100, 300, 0, 10_000],
            revenue=[0, 600, 100, 100],
            datos_financieros_validos=["No", "Sí", "No", "Sí"],
        )
        self.assertEqual(production_budget(sample), (200, 2))
        self.assertEqual(portfolio_metrics(sample)["financial_titles"], 1)
        self.assertEqual(production_budget(filter_data(sample, types=["TV Show"])), (None, 0))

    def test_filters(self):
        self.assertEqual(len(filter_data(self.df, types=["Movie"])), 16000)
        self.assertEqual(len(filter_data(self.df, types=["TV Show"])), 15991)
        self.assertEqual(len(filter_data(self.df, types=[])), 0)
        self.assertGreater(len(filter_data(self.df, years=(2010, 2010))), 0)
        self.assertGreater(len(filter_data(self.df, country="Japón")), 0)
        self.assertGreater(len(filter_data(self.df, country="Canadá")), 0)
        self.assertNotIn("Japan", set(self.df["country_principal"].unique()))
        self.assertNotIn("Canada", set(self.df["country_principal"].unique()))

    def test_ratings_require_votes_and_a_valid_score(self):
        sample = self.df.head(6).assign(
            vote_count=[0, 8, 15, 2, None, 3],
            vote_average=[10, 0, 8, None, 9, 11],
            genre_principal="Prueba",
        )
        ratings = valid_ratings(sample)
        self.assertEqual(ratings.dropna().tolist(), [0.0, 8.0])
        metrics = portfolio_metrics(sample)
        self.assertEqual(metrics["rating_titles"], 2)
        self.assertEqual(metrics["rating"], 4)
        self.assertEqual(metrics["rating_median"], 4)
        group = genre_aggregates(sample).iloc[0]
        self.assertEqual(group["contenidos"], 6)
        self.assertEqual(group["titulos_valorados"], 2)
        self.assertEqual(group["valoracion_mediana"], 4)
        self.assertEqual(sample["vote_average"].iloc[0], 10)

    def test_no_valid_ratings(self):
        sample = self.df.head(2).assign(vote_count=0, genre_principal="Prueba")
        for selection in (sample, sample.iloc[:0]):
            metrics = portfolio_metrics(selection)
            self.assertEqual(metrics["rating_titles"], 0)
            self.assertTrue(math.isnan(metrics["rating"]))
            self.assertTrue(math.isnan(metrics["rating_median"]))
        group = genre_aggregates(sample).iloc[0]
        self.assertEqual(group["titulos_valorados"], 0)
        self.assertTrue(math.isnan(group["valoracion_mediana"]))

    def test_aggregations(self):
        metrics = genre_aggregates(self.df)
        self.assertGreater(len(metrics), 10)
        self.assertEqual(metrics["contenidos"].sum() +
                         self.df.genre_principal.eq("No informado").sum(), len(self.df))


if __name__ == "__main__":
    unittest.main()
