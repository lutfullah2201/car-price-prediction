# Simple training script that creates a synthetic dataset and trains a RandomForestRegressor.
import pandas as pd, numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
import joblib, os

BASE_DIR = os.path.dirname(__file__)
# Create synthetic dataset
np.random.seed(42)
n = 1200
brands = ['Maruti', 'Hyundai', 'Honda', 'Toyota', 'Ford', 'Mahindra', 'Tata', 'Kia', 'Skoda', 'BMW']
fuels = ['Petrol', 'Diesel', 'CNG', 'Electric']
trans = ['Manual', 'Automatic']

data = {
    'brand': np.random.choice(brands, n),
    'year': np.random.randint(2005, 2024, n),
    'mileage': np.random.randint(5000, 250000, n),
    'fuel_type': np.random.choice(fuels, n),
    'transmission': np.random.choice(trans, n),
    'engine_cc': np.random.randint(800, 3500, n),
    'owners': np.random.randint(0, 4, n)
}

df = pd.DataFrame(data)
# Synthetic price formula (for demo only)
base_price = 50000 + (df['engine_cc'] * 8) + ( (2024 - df['year']) * -1500 )
brand_factor = df['brand'].map({b: (i+1)*1000 for i,b in enumerate(brands)})
fuel_factor = df['fuel_type'].map({'Petrol':0, 'Diesel':2000, 'CNG':-5000, 'Electric':10000})
trans_factor = df['transmission'].map({'Manual':0, 'Automatic':3000})
noise = np.random.normal(0, 40000, n)
df['price'] = (base_price + brand_factor + fuel_factor + trans_factor - df['mileage']*0.05 + noise).abs().round(2)

# Prepare features
X_cat = df[['brand','fuel_type','transmission']]
X_num = df[['year','mileage','engine_cc','owners']]
ohe = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
X_cat_enc = ohe.fit_transform(X_cat)
X = np.hstack([X_cat_enc, X_num.values])
y = df['price'].values

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.15, random_state=42)
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
# Save model and encoder
joblib.dump(model, os.path.join(BASE_DIR, 'model.pkl'))
joblib.dump(ohe, os.path.join(BASE_DIR, 'encoder.pkl'))

# Print a small evaluation
from sklearn.metrics import mean_squared_error
preds = model.predict(X_test)
rmse = mean_squared_error(y_test, preds)
rmse = np.sqrt(rmse)
print('Training finished. RMSE:', rmse)
