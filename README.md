# AutoValue AI
This Flask application estimates used-car asking prices in India from vehicle details.

## Prediction data and limitations

The model is trained on the `Car details v3.csv` listings file from the Kaggle
[Vehicle dataset](https://www.kaggle.com/datasets/nehalbirla/vehicle-dataset-from-cardekho).
The Kaggle dataset is licensed under the Open Database License (ODbL) and was
last updated on 2023-01-14. Its `selling_price` values are historical website
prices, not verified completed transactions or live market quotes.

The included source file has 8,128 rows. Training removes exact duplicate rows
and trains on approximately 6,900 unique listings. The dataset covers
manufacture years 1983-2020; predictions outside that range are rejected
because the model has no training examples for them. The estimates may not
reflect price changes after the dataset was collected.
Fuel and seller categories not present in the training data are also rejected
instead of receiving an unsupported estimate.

The price model uses vehicle name (make/model/variant), manufacture year,
kilometres driven, engine capacity, fuel, transmission, seller type, and owner
count. City, registration year, condition, service history, and optional
features are saved for the report but are not model inputs.

Training evaluates a grouped holdout split by vehicle name to avoid placing
the same named car in both training and validation sets. The script prints
MAE, median absolute error, 90th-percentile absolute error, and R-squared
before saving the model. The displayed price range is based on the holdout
90th-percentile absolute error, not a live-market guarantee.

With the included data and current training script, the grouped holdout
reported MAE INR 80,378, median absolute error INR 44,866, 90th-percentile
absolute error INR 142,687, and R-squared 0.853. The median-price baseline
MAE was INR 285,197. These are historical validation results, not a guarantee
of current-market accuracy.

**How to run**
1. Create a virtual environment: `python -m venv venv`
2. Activate it and install requirements: `pip install -r requirements.txt`
3. Generate a Flask session secret: `python -c "import secrets; print(secrets.token_urlsafe(64))"`
4. Put the generated value in a local `.env` file as `SECRET_KEY=<generated-value>`. The `.env` file is ignored by Git.
5. Run training (uses the included dataset and creates model.pkl): `python train_model.py`
6. Start the app: `python app.py`
7. Open http://127.0.0.1:5000 in your browser

The app requires `SECRET_KEY` to be set in the environment or local `.env`;
it will not start with a built-in fallback. For Render, add `SECRET_KEY` in
the service's Environment settings (or import it from your local `.env`).
Use build command `pip install -r requirements.txt && python train_model.py`
and start command `gunicorn app:app`.
