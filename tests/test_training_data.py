import unittest

from train_model import load_training_data
from utils.validators import validate_prediction_form


class TrainingDataTests(unittest.TestCase):
    def test_real_listing_data_is_cleaned_and_deduplicated(self):
        data = load_training_data()

        self.assertGreater(len(data), 6000)
        self.assertFalse(data.duplicated().any())
        self.assertTrue((data['price'] > 0).all())
        self.assertTrue(data['car_name'].str.len().gt(0).all())
        self.assertTrue(data['year'].between(1983, 2020).all())

    def test_form_year_validation_uses_training_coverage(self):
        data = {
            'brand': 'Maruti',
            'model': '800',
            'variant': 'AC',
            'year': '1988',
            'registration_year': '1988',
            'fuel_type': 'Petrol',
            'transmission': 'Manual',
            'engine_cc': '796',
            'mileage': '70000',
            'owners': '1',
        }

        self.assertNotIn(
            'year',
            validate_prediction_form(data, min_year=1983, max_year=2020),
        )
        data['year'] = '2021'
        self.assertIn(
            'year',
            validate_prediction_form(data, min_year=1983, max_year=2020),
        )


if __name__ == '__main__':
    unittest.main()
