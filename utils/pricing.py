import math

import numpy as np
import pandas as pd

from utils.vehicle_identity import LUXURY_BRANDS


NUMERIC_COLUMNS = [
    'year_centered',
    'year_2010',
    'year_2015',
    'lux_year',
    'log_km',
    'log_engine',
    'owners',
]
CATEGORICAL_COLUMNS = [
    'brand',
    'brand_model',
    'fuel_type',
    'transmission',
    'seller_type',
    'trim_tier',
]
FEATURE_COLUMNS = NUMERIC_COLUMNS + CATEGORICAL_COLUMNS


class LinearLogPriceModel:
    """Version-independent linear log-price predictor backed by plain dicts."""

    def __init__(self, intercept, weights, smearing_factor, min_log_price, max_log_price):
        self.intercept = float(intercept)
        self.weights = {str(key): float(value) for key, value in weights.items()}
        self.smearing_factor = float(smearing_factor)
        self.min_log_price = float(min_log_price)
        self.max_log_price = float(max_log_price)

    def predict_log_one(self, record):
        score = self.intercept
        for col in NUMERIC_COLUMNS:
            score += self.weights.get(col, 0.0) * float(record[col])
        for col in CATEGORICAL_COLUMNS:
            key = f'{col}_{record[col]}'
            score += self.weights.get(key, 0.0)
        return float(np.clip(score, self.min_log_price, self.max_log_price))

    def predict(self, records):
        if isinstance(records, pd.DataFrame):
            rows = records.to_dict(orient='records')
        else:
            rows = list(records)
        return np.array([
            math.exp(self.predict_log_one(row)) * self.smearing_factor
            for row in rows
        ])


def build_engine_lookup(frame):
    """Build hierarchical median engine CC lookup tables from training data."""
    valid = frame.dropna(subset=['engine_cc'])
    valid = valid[valid['engine_cc'] > 0]
    model_medians = {
        f'{brand}|{model_key}': float(group['engine_cc'].median())
        for (brand, model_key), group in valid.groupby(['brand', 'model_key'])
    }
    brand_medians = {
        brand: float(group['engine_cc'].median())
        for brand, group in valid.groupby('brand')
    }
    global_median = float(valid['engine_cc'].median()) if not valid.empty else 1200.0
    return {
        'model': model_medians,
        'brand': brand_medians,
        'global': global_median,
    }


def resolve_engine_cc(brand, model_key, engine_cc, engine_lookup):
    """Return a positive engine capacity, falling back to model/brand medians."""
    if engine_cc is not None and not pd.isna(engine_cc):
        value = float(engine_cc)
        if value > 0:
            return value
    model_val = engine_lookup['model'].get(f'{brand}|{model_key}')
    if model_val is not None and model_val > 0:
        return float(model_val)
    brand_val = engine_lookup['brand'].get(brand)
    if brand_val is not None and brand_val > 0:
        return float(brand_val)
    return float(engine_lookup['global'])


def build_feature_record(
    brand,
    model_key,
    year,
    kilometres,
    engine_cc,
    owners,
    fuel_type,
    transmission,
    seller_type,
    tier,
    engine_lookup,
):
    """Build a single normalized feature dict shared by training and inference."""
    yr = float(year)
    resolved_cc = resolve_engine_cc(brand, model_key, engine_cc, engine_lookup)
    is_luxury = 1.0 if brand in LUXURY_BRANDS else 0.0
    return {
        'year_centered': yr - 2015.0,
        'year_2010': max(0.0, yr - 2010.0),
        'year_2015': max(0.0, yr - 2015.0),
        'lux_year': is_luxury * (yr - 2015.0),
        'log_km': math.log1p(max(float(kilometres), 0.0)),
        'log_engine': math.log(max(resolved_cc, 100.0)),
        'owners': int(owners),
        'brand': brand,
        'brand_model': f'{brand}|{model_key}',
        'fuel_type': fuel_type,
        'transmission': transmission,
        'seller_type': seller_type,
        'trim_tier': tier,
    }


def feature_frame(records):
    return pd.DataFrame(records, columns=FEATURE_COLUMNS)
