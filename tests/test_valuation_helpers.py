import unittest

from utils.valuation import build_prediction_context


class ValuationHelperTests(unittest.TestCase):
    def test_build_prediction_context_returns_derived_metrics(self):
        form_data = {
            'year': '2018',
            'mileage': '45000',
            'owners': '1',
            'service_history': 'Full',
            'accident_history': 'No',
        }

        context = build_prediction_context(form_data, 55000.0, 25000.0)

        self.assertEqual(context['min_price'], 30000.0)
        self.assertEqual(context['max_price'], 80000.0)
        self.assertIn('Single owner', context['explain_factors'])
        self.assertEqual(context['maintenance']['total'], 45000)


if __name__ == '__main__':
    unittest.main()
