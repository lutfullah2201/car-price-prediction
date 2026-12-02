import os

import joblib

from utils.pricing import (
    LinearLogPriceModel,
    build_feature_record,
    feature_frame,
)
from utils.vehicle_identity import brand_key, match_model_key, normalize_text, trim_tier


BASE_DIR = os.path.dirname(__file__)
MODEL_PATH = os.path.join(BASE_DIR, '..', 'model.pkl')


class CarPriceModel:
    def __init__(self):
        artifact = joblib.load(MODEL_PATH)
        required = {'model_params', 'engine_lookup', 'metrics'}
        if not isinstance(artifact, dict) or not required.issubset(artifact):
            raise ValueError(
                'The saved model uses an outdated format. Run python train_model.py.'
            )

        self.estimator = LinearLogPriceModel(**artifact['model_params'])
        self.engine_lookup = artifact['engine_lookup']
        self.metrics = artifact['metrics']
        self.year_min = artifact['year_min']
        self.year_max = artifact['year_max']
        self.training_rows = artifact['training_rows']
        self.supported_fuel_types = set(artifact['supported_fuel_types'])
        self.supported_seller_types = set(artifact['supported_seller_types'])
        self.data_source = artifact['data_source']
        self.data_updated = artifact['data_updated']

    @property
    def validation_mae(self):
        return self.metrics['validation_mae']

    @property
    def validation_error_p90(self):
        return self.metrics['validation_error_p90']

    def predict(
        self,
        brand,
        year,
        mileage,
        fuel_type,
        transmission,
        engine_cc,
        owners,
        model_name='',
        variant='',
        seller_type='Individual',
    ):
        year = int(year)
        if year < self.year_min or year > self.year_max:
            raise ValueError(
                f'The training listings cover manufacture years '
                f'{self.year_min}-{self.year_max}; this year is outside that range.'
            )

        fuel_type = str(fuel_type).strip().lower()
        if fuel_type not in self.supported_fuel_types:
            supported = ', '.join(sorted(self.supported_fuel_types))
            raise ValueError(
                f'The training listings do not cover {fuel_type} fuel. '
                f'Supported fuel types: {supported}.'
            )

        seller_type = str(seller_type or 'unknown').strip().lower()
        if seller_type not in self.supported_seller_types:
            supported = ', '.join(sorted(self.supported_seller_types))
            raise ValueError(
                f'The training listings do not cover {seller_type} sellers. '
                f'Supported seller types: {supported}.'
            )

        brand_name = brand_key(brand)
        identity_text = normalize_text(' '.join(
            part for part in (brand_name, model_name, variant) if part
        ))
        model_family = match_model_key(identity_text)
        tier = trim_tier(identity_text)
        features = feature_frame([build_feature_record(
            brand=brand_name,
            model_key=model_family,
            year=year,
            kilometres=float(mileage),
            engine_cc=float(engine_cc),
            owners=int(owners),
            fuel_type=fuel_type,
            transmission=str(transmission).strip().lower(),
            seller_type=seller_type,
            tier=tier,
            engine_lookup=self.engine_lookup,
        )])
        predicted = self.estimator.predict(features)[0]
        return round(float(predicted), 2)
