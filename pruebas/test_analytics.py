"""Pruebas para la página de decisiones; los registros fuente no deben alterarse."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core import load_data, filter_data, portfolio_metrics
from analytics import (opportunities,comparable_movies,languages_for_chart,
                       most_common_genre,most_common_country,genre_evidence,
                       genre_decision_matrix,financial_comparison_metrics)
ROOT=Path(__file__).resolve().parents[1]

class TestAnalytics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df=load_data(ROOT/'datos'/'STREAMVIEW_POWERBI.csv')
    def test_top_categories(self):
        self.assertEqual(most_common_genre(self.df)[0],'Drama')
        self.assertEqual(most_common_country(self.df)[0],'Estados Unidos')
    def test_country_changes_other_metrics(self):
        one=filter_data(self.df,country='Japón')
        two=filter_data(self.df,country='Estados Unidos')
        self.assertTrue(0<len(one)<len(self.df))
        self.assertTrue(0<len(two)<len(self.df))
        self.assertNotEqual(portfolio_metrics(one)['total'],portfolio_metrics(two)['total'])
    def test_opportunity_has_explicit_coverage(self):
        table=opportunities(self.df,min_titles=100)
        self.assertTrue((table['Contenidos']>=100).all())
        self.assertTrue(table['Índice orientativo'].between(0,100).all())
    def test_finance_comparable_removes_symbolic_budgets(self):
        original=self.df.copy()
        films=comparable_movies(self.df,min_budget=1_000_000,min_votes=100)
        self.assertTrue((films['budget']>=1_000_000).all())
        self.assertTrue((films['vote_count']>=100).all())
        self.assertLess(float(films['multiplo'].max()),1000)
        self.assertTrue(self.df.equals(original))
    def test_all_languages_and_genres_in_content_potential(self):
        langs=languages_for_chart(self.df)
        expected_langs=self.df.loc[self.df['language'].ne('No informado'),'language'].nunique()
        self.assertEqual(len(langs),expected_langs)
        self.assertTrue(langs.idioma_etiqueta.str.contains(r'\(').all())
        genres=genre_evidence(self.df)
        expected_genres=self.df.loc[self.df['genre_principal'].ne('No informado'),'genre_principal'].nunique()
        self.assertEqual(len(genres),expected_genres)

    def test_decision_matrix_uses_title_medians(self):
        sample = self.df.head(6).assign(
            genre_principal=['A', 'A', 'A', 'B', 'B', 'B'],
            popularity=[1, 2, 100, 5, 6, 7],
            vote_count=[10, 10, 0, 10, 10, 10],
            vote_average=[6, 8, 0, 7, 8, 9],
        )
        matrix = genre_decision_matrix(sample).set_index('Género')
        self.assertEqual(matrix.loc['A', 'Popularidad mediana'], 2)
        self.assertEqual(matrix.loc['A', 'Valoración mediana'], 7)
        self.assertEqual(matrix.loc['A', 'Títulos valorados'], 2)
        self.assertEqual(matrix.loc['A', 'Foco de revisión'], 'Revisar exposición')
        self.assertEqual(matrix.loc['B', 'Foco de revisión'], 'Mantener y medir')
        without_votes = genre_decision_matrix(sample.assign(vote_count=0)).set_index('Género')
        self.assertTrue(without_votes['Valoración mediana'].isna().all())
        for column in ('Foco de revisión', 'Popularidad mediana'):
            self.assertTrue(matrix[column].equals(without_votes[column]))

    def test_decision_matrix_needs_two_eligible_genres_to_classify(self):
        drama = filter_data(self.df, genre='Drama')
        matrix = genre_decision_matrix(drama)
        self.assertEqual(matrix['Foco de revisión'].tolist(), ['Sin comparación'])
        self.assertTrue(genre_decision_matrix(drama.iloc[:0]).empty)
        without_ratings = drama.assign(vote_count=0)
        self.assertEqual(genre_decision_matrix(without_ratings)['Foco de revisión'].tolist(),
                         ['Sin comparación'])

    def test_full_catalog_retains_low_vote_and_unknown_groups(self):
        matrix = genre_decision_matrix(self.df).set_index('Género')
        self.assertEqual(len(matrix), 28)
        self.assertEqual(matrix.loc['Soap', 'Votos medianos'], 2)
        self.assertEqual(matrix.loc['Soap', 'Foco de revisión'], 'Evaluar piloto')
        self.assertEqual(matrix.loc['Unknown', 'Foco de revisión'], 'Validar clasificación')

    def test_finance_displays_median_and_aggregate_for_same_sample(self):
        metrics = financial_comparison_metrics(self.df)
        self.assertEqual(metrics['eligible'], 3132)
        self.assertAlmostEqual(metrics['gross_multiple'], 2.94225842)
        self.assertAlmostEqual(metrics['median_multiple'], 1.74421608)
        without_vote_filter = financial_comparison_metrics(self.df, min_votes=0)
        self.assertEqual(without_vote_filter['eligible'], 3386)
        self.assertAlmostEqual(without_vote_filter['median_multiple'], 1.68275185)
        series = financial_comparison_metrics(filter_data(self.df, types=['TV Show']))
        self.assertIsNone(series['gross_multiple'])
        self.assertIsNone(series['median_multiple'])

if __name__=='__main__':
    unittest.main()
