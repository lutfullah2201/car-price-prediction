import unittest
import warnings

from models.predictor import CarPriceModel


class ModelCompatibilityTests(unittest.TestCase):
    def test_model_artifacts_load_without_version_warning(self):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            model = CarPriceModel()
            prediction = model.predict(
                brand='Hyundai',
                year=2018,
                mileage=45000,
                fuel_type='Petrol',
                transmission='Manual',
                engine_cc=1500,
                owners=1,
                model_name='i20',
                variant='Sportz',
            )

        self.assertIsInstance(prediction, float)
        self.assertGreater(prediction, 0)
        self.assertGreater(model.validation_error_p90, 0)
        inconsistent_warnings = [
            warning for warning in caught
            if 'InconsistentVersionWarning' in str(warning.message)
            or 'Trying to unpickle estimator' in str(warning.message)
        ]
        self.assertEqual([], inconsistent_warnings)

    def test_same_specs_keep_luxury_and_hatchback_prices_apart(self):
        model = CarPriceModel()
        shared = dict(
            year=2018,
            mileage=50000,
            fuel_type='Petrol',
            transmission='Manual',
            engine_cc=1500,
            owners=1,
            seller_type='Individual',
        )
        i20 = model.predict(brand='Hyundai', model_name='i20', variant='Sportz', **shared)
        creta = model.predict(brand='Hyundai', model_name='Creta', variant='SX', **shared)
        bmw = model.predict(brand='BMW', model_name='320d', variant='Sport Line', **shared)
        bmw_x1 = model.predict(brand='BMW', model_name='X1', variant='xLine', **shared)
        fortuner = model.predict(
            brand='Toyota', model_name='Fortuner', variant='4x4', **shared
        )

        self.assertGreater(bmw, i20 * 2.0)
        self.assertGreater(bmw_x1, i20 * 2.0)
        self.assertGreater(fortuner, i20 * 2.0)
        self.assertGreater(creta, i20 * 1.2)
        self.assertLess(i20, 900000)

    def test_newer_year_and_lower_mileage_increase_predicted_price(self):
        model = CarPriceModel()
        for brand, model_name, variant, fuel, trans, cc in [
            ('Hyundai', 'i20', 'Sportz', 'Petrol', 'Manual', 1197),
            ('BMW', '320d', 'Luxury Line', 'Diesel', 'Automatic', 1995),
        ]:
            p2014 = model.predict(brand, 2014, 50000, fuel, trans, cc, 1, model_name, variant)
            p2018 = model.predict(brand, 2018, 50000, fuel, trans, cc, 1, model_name, variant)
            p2019 = model.predict(brand, 2019, 50000, fuel, trans, cc, 1, model_name, variant)
            p2020 = model.predict(brand, 2020, 50000, fuel, trans, cc, 1, model_name, variant)
            self.assertLess(p2014, p2018)
            self.assertLess(p2018, p2019)
            self.assertLess(p2019, p2020)

        low_km = model.predict('Hyundai', 2018, 20000, 'Petrol', 'Manual', 1197, 1, 'i20', 'Sportz')
        high_km = model.predict('Hyundai', 2018, 120000, 'Petrol', 'Manual', 1197, 1, 'i20', 'Sportz')
        self.assertGreater(low_km, high_km)

    def test_prediction_rejects_years_outside_training_data(self):
        model = CarPriceModel()

        with self.assertRaisesRegex(ValueError, 'outside that range'):
            model.predict(
                brand='Hyundai',
                year=model.year_max + 1,
                mileage=45000,
                fuel_type='Petrol',
                transmission='Manual',
                engine_cc=1500,
                owners=1,
                model_name='i20',
                variant='Sportz',
            )

    def test_prediction_rejects_fuel_types_not_in_training_data(self):
        model = CarPriceModel()

        with self.assertRaisesRegex(ValueError, 'do not cover electric fuel'):
            model.predict(
                brand='Tata',
                year=2018,
                mileage=45000,
                fuel_type='Electric',
                transmission='Manual',
                engine_cc=1500,
                owners=1,
                model_name='Tigor',
                variant='EV',
            )


if __name__ == '__main__':
    unittest.main()
