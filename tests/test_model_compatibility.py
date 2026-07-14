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
            )

        self.assertIsInstance(prediction, float)
        inconsistent_warnings = [
            warning for warning in caught
            if 'InconsistentVersionWarning' in str(warning.message)
            or 'Trying to unpickle estimator' in str(warning.message)
        ]
        self.assertEqual([], inconsistent_warnings)


if __name__ == '__main__':
    unittest.main()
