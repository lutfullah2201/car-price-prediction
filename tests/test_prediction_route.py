import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from flask import Flask

from routes import main as main_module


class PredictionRouteTests(unittest.TestCase):
    def test_prediction_with_all_fields_saves_and_renders_result(self):
        form_data = {
            'brand': 'Hyundai',
            'model': 'i20',
            'variant': 'Sportz',
            'year': '2018',
            'registration_year': '2018',
            'fuel_type': 'Petrol',
            'transmission': 'Manual',
            'engine_cc': '1500',
            'mileage': '45000',
            'owners': '1',
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            database_path = os.path.join(temp_dir, 'app.db')
            app = Flask(
                __name__,
                template_folder=os.path.join(
                    os.path.dirname(os.path.dirname(__file__)), 'templates'
                ),
            )
            app.secret_key = 'test'
            app.register_blueprint(main_module.main_bp)

            with patch.object(main_module, 'DB_PATH', database_path), patch.object(
                main_module.model, 'predict', return_value=55000.0
            ):
                main_module.init_db()
                response = app.test_client().post('/predict', data=form_data)

                self.assertEqual(response.status_code, 200)
                self.assertIn(b'Premium valuation dashboard', response.data)

                connection = sqlite3.connect(database_path)
                try:
                    row = connection.execute(
                        'SELECT brand, predicted_price FROM predictions'
                    ).fetchone()
                finally:
                    connection.close()

        self.assertEqual(row, ('Hyundai', 55000.0))


if __name__ == '__main__':
    unittest.main()
