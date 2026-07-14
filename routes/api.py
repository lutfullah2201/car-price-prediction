import os
import sqlite3
from flask import Blueprint, request, jsonify
from models.predictor import CarPriceModel

api_bp = Blueprint('api', __name__)
model = CarPriceModel()
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'app.db')


@api_bp.route('/predict', methods=['POST'])
def api_predict():
    data = request.json or {}
    try:
        predicted_price = model.predict(
            brand=data.get('brand', 'other'),
            year=int(data.get('year', 2015)),
            mileage=float(data.get('mileage', 50000)),
            fuel_type=data.get('fuel_type', 'Petrol'),
            transmission=data.get('transmission', 'Manual'),
            engine_cc=float(data.get('engine_cc', 1500)),
            owners=int(data.get('owners', 1))
        )
        return jsonify({
            'predicted_price': round(float(predicted_price), 2),
            'confidence': 0.85,
            'min_price': round(float(predicted_price) * 0.9, 2),
            'max_price': round(float(predicted_price) * 1.1, 2)
        })
    except Exception as error:
        return jsonify({'error': str(error)}), 400


@api_bp.route('/history', methods=['GET'])
def api_history():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, brand, model, year, predicted_price, created_at FROM predictions ORDER BY id DESC LIMIT 50')
    rows = cursor.fetchall()
    conn.close()
    history = [dict(id=row[0], name=row[1], brand=row[2], model=row[3], year=row[4], predicted_price=row[5], created_at=row[6]) for row in rows]
    return jsonify(history)
