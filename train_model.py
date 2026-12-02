import os
import re

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, median_absolute_error, r2_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import OneHotEncoder

from utils.pricing import (
    CATEGORICAL_COLUMNS,
    NUMERIC_COLUMNS,
    LinearLogPriceModel,
    build_engine_lookup,
    build_feature_record,
    feature_frame,
)
from utils.vehicle_identity import brand_key, match_model_key, trim_tier


BASE_DIR = os.path.dirname(__file__)
DATA_PATH = os.path.join(BASE_DIR, 'data', 'car_details_v3.csv')
MODEL_PATH = os.path.join(BASE_DIR, 'model.pkl')
OWNER_COUNTS = {
    'first owner': 1,
    'second owner': 2,
    'third owner': 3,
    'fourth & above owner': 4,
    'test drive car': 0,
}


def _normalize_text(values):
    return (
        values.fillna('unknown')
        .astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r'\s+', ' ', regex=True)
    )


def load_training_data(path=DATA_PATH):
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f'Training data not found: {path}. See the dataset source in README.md.'
        )

    raw = pd.read_csv(path)
    required_columns = {
        'name', 'year', 'selling_price', 'km_driven',
        'fuel', 'seller_type', 'transmission', 'owner', 'engine',
    }
    missing_columns = required_columns.difference(raw.columns)
    if missing_columns:
        raise ValueError(
            'Training dataset is missing required columns: '
            + ', '.join(sorted(missing_columns))
        )

    owner_labels = _normalize_text(raw['owner'])
    clean = pd.DataFrame({
        'car_name': _normalize_text(raw['name']),
        'year': pd.to_numeric(raw['year'], errors='coerce'),
        'km_driven': pd.to_numeric(raw['km_driven'], errors='coerce'),
        'engine_cc': pd.to_numeric(
            raw['engine'].astype('string').str.extract(
                r'([\d.]+)\s*cc', flags=re.IGNORECASE
            )[0],
            errors='coerce',
        ),
        'owners': owner_labels.map(OWNER_COUNTS),
        'fuel_type': _normalize_text(raw['fuel']),
        'transmission': _normalize_text(raw['transmission']),
        'seller_type': _normalize_text(raw['seller_type']),
        'price': pd.to_numeric(raw['selling_price'], errors='coerce'),
    })

    clean = clean.dropna(
        subset=['car_name', 'year', 'km_driven', 'owners', 'price']
    )
    clean = clean[
        (clean['car_name'] != '')
        & (clean['year'] >= 1900)
        & (clean['km_driven'] >= 0)
        & (clean['price'] > 0)
    ]
    clean = clean.drop_duplicates().reset_index(drop=True)
    if clean.empty:
        raise ValueError('The training dataset has no valid vehicle records.')

    clean['year'] = clean['year'].astype(int)
    clean['owners'] = clean['owners'].astype(int)
    clean['brand'] = clean['car_name'].map(lambda name: brand_key('', name))
    clean['model_key'] = clean['car_name'].map(match_model_key)
    clean['trim_tier'] = clean['car_name'].map(trim_tier)
    return clean


def _build_features(frame, engine_lookup):
    records = [
        build_feature_record(
            brand=row.brand,
            model_key=row.model_key,
            year=row.year,
            kilometres=row.km_driven,
            engine_cc=row.engine_cc,
            owners=row.owners,
            fuel_type=row.fuel_type,
            transmission=row.transmission,
            seller_type=row.seller_type,
            tier=row.trim_tier,
            engine_lookup=engine_lookup,
        )
        for row in frame.itertuples(index=False)
    ]
    return feature_frame(records)


def _fit_log_price_model(frame, engine_lookup, alpha=0.3):
    features = _build_features(frame, engine_lookup)
    log_target = np.log(frame['price'].to_numpy(dtype=float))

    preprocessing = ColumnTransformer(
        transformers=[
            ('numeric', 'passthrough', NUMERIC_COLUMNS),
            (
                'categorical',
                OneHotEncoder(handle_unknown='ignore'),
                CATEGORICAL_COLUMNS,
            ),
        ],
        remainder='drop',
    )
    design_matrix = preprocessing.fit_transform(features)
    regressor = Ridge(alpha=alpha)
    regressor.fit(design_matrix, log_target)

    encoder = preprocessing.named_transformers_['categorical']
    feature_names = list(NUMERIC_COLUMNS)
    for col, categories in zip(CATEGORICAL_COLUMNS, encoder.categories_):
        for category in categories:
            feature_names.append(f'{col}_{category}')

    weights = {
        name: float(coef)
        for name, coef in zip(feature_names, regressor.coef_)
    }
    train_log_preds = regressor.predict(design_matrix)
    smearing_factor = float(np.mean(np.exp(log_target - train_log_preds)))
    min_log_price = float(log_target.min() - 0.5)
    max_log_price = float(log_target.max() + 0.5)

    model_params = {
        'intercept': float(regressor.intercept_),
        'weights': weights,
        'smearing_factor': smearing_factor,
        'min_log_price': min_log_price,
        'max_log_price': max_log_price,
    }
    return LinearLogPriceModel(**model_params), model_params


def _score(actual, predicted, train_prices):
    absolute_errors = np.abs(actual - predicted)
    baseline_prediction = float(np.median(train_prices))
    return {
        'validation_mae': float(mean_absolute_error(actual, predicted)),
        'validation_median_absolute_error': float(
            median_absolute_error(actual, predicted)
        ),
        'validation_r2': float(r2_score(actual, predicted)),
        'validation_error_p90': float(np.quantile(absolute_errors, 0.9)),
        'baseline_mae': float(
            mean_absolute_error(actual, np.full(len(actual), baseline_prediction))
        ),
    }


def train_model():
    data = load_training_data()
    train_indices, test_indices = next(
        GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42).split(
            data, data['price'], groups=data['car_name']
        )
    )
    train_frame = data.iloc[train_indices]
    test_frame = data.iloc[test_indices]

    train_engine_lookup = build_engine_lookup(train_frame)
    validation_model, _ = _fit_log_price_model(train_frame, train_engine_lookup)
    test_features = _build_features(test_frame, train_engine_lookup)
    predictions = validation_model.predict(test_features)
    metrics = _score(
        test_frame['price'].to_numpy(dtype=float),
        predictions,
        train_frame['price'].to_numpy(dtype=float),
    )

    engine_lookup = build_engine_lookup(data)
    _, model_params = _fit_log_price_model(data, engine_lookup)
    artifact = {
        'model_params': model_params,
        'engine_lookup': engine_lookup,
        'metrics': metrics,
        'training_rows': int(len(data)),
        'year_min': int(data['year'].min()),
        'year_max': int(data['year'].max()),
        'supported_fuel_types': sorted(data['fuel_type'].unique().tolist()),
        'supported_seller_types': sorted(data['seller_type'].unique().tolist()),
        'data_source': 'Kaggle Vehicle dataset, Car details v3.csv',
        'data_updated': '2023-01-14',
        'sklearn_version': sklearn.__version__,
    }
    joblib.dump(artifact, MODEL_PATH)

    print(f'Training rows after cleaning/deduplication: {len(data)}')
    print(f'Manufacture year coverage: {artifact["year_min"]}-{artifact["year_max"]}')
    print(f'Grouped holdout MAE: INR {metrics["validation_mae"]:,.0f}')
    print(
        'Grouped holdout median absolute error: '
        f'INR {metrics["validation_median_absolute_error"]:,.0f}'
    )
    print(
        'Grouped holdout 90th-percentile absolute error: '
        f'INR {metrics["validation_error_p90"]:,.0f}'
    )
    print(f'Grouped holdout R2: {metrics["validation_r2"]:.3f}')
    print(f'Median-price baseline MAE: INR {metrics["baseline_mae"]:,.0f}')
    print(f'Saved model: {MODEL_PATH}')


if __name__ == '__main__':
    train_model()
