import os
import joblib
import numpy as np

BASE_DIR = os.path.dirname(__file__)
MODEL_PATH = os.path.join(BASE_DIR, '..', 'model.pkl')
ENCODER_PATH = os.path.join(BASE_DIR, '..', 'encoder.pkl')


class CarPriceModel:
    def __init__(self):
        self.model = joblib.load(MODEL_PATH)
        self.encoder = joblib.load(ENCODER_PATH)

    def predict(self, brand, year, mileage, fuel_type, transmission, engine_cc, owners):
        X_cat = [[brand, fuel_type, transmission]]
        X_num = [[year, mileage, engine_cc, owners]]
        X_cat_enc = self.encoder.transform(X_cat)
        X = np.hstack([X_cat_enc, np.array(X_num)])
        prediction = self.model.predict(X)[0]
        return round(float(prediction), 2)
