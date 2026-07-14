import os
import sqlite3
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, send_file
from werkzeug.utils import secure_filename
from models.predictor import CarPriceModel
from utils.validators import validate_prediction_form, validate_image_files
from utils.pdf_report import generate_prediction_report
from utils.valuation import build_prediction_context

main_bp = Blueprint('main', __name__)

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'uploads')
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'app.db')
model = CarPriceModel()

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            brand TEXT,
            model TEXT,
            variant TEXT,
            year INTEGER,
            registration_year INTEGER,
            fuel_type TEXT,
            transmission TEXT,
            engine_cc REAL,
            mileage REAL,
            owners INTEGER,
            seller_type TEXT,
            registration_state TEXT,
            city TEXT,
            color TEXT,
            insurance_status TEXT,
            service_history TEXT,
            accident_history TEXT,
            tyre_condition TEXT,
            exterior_condition TEXT,
            interior_condition TEXT,
            engine_condition TEXT,
            airbags INTEGER,
            abs_availability TEXT,
            sunroof TEXT,
            alloy_wheels TEXT,
            navigation_system TEXT,
            reverse_camera TEXT,
            parking_sensors TEXT,
            bluetooth TEXT,
            climate_control TEXT,
            cruise_control TEXT,
            image_files TEXT,
            predicted_price REAL,
            confidence_score REAL,
            health_score REAL,
            created_at TEXT
        )
    ''')
    conn.commit()
    conn.close()


def setup_database(app):
    app.before_first_request(init_db)


@main_bp.route('/', methods=['GET'])
def index():
    return render_template('index.html')


@main_bp.route('/predict', methods=['POST'])
def predict():
    form_data = request.form.to_dict()
    files = request.files.getlist('car_images')
    errors = validate_prediction_form(form_data)
    image_errors = validate_image_files(files)
    if errors or image_errors:
        flash('Please fix the highlighted fields and try again.', 'danger')
        return render_template('index.html', errors=errors, image_errors=image_errors, form_data=form_data)

    saved_images = []
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    for file in files:
        if file and file.filename:
            filename = secure_filename(file.filename)
            target_path = os.path.join(UPLOAD_FOLDER, filename)
            file.save(target_path)
            saved_images.append(filename)

    try:
        predicted_price = model.predict(
            brand=form_data.get('brand'),
            year=int(form_data.get('year', 2015)),
            mileage=float(form_data.get('mileage', 50000)),
            fuel_type=form_data.get('fuel_type'),
            transmission=form_data.get('transmission'),
            engine_cc=float(form_data.get('engine_cc', 1500)),
            owners=int(form_data.get('owners', 1))
        )
        derived_context = build_prediction_context(form_data, predicted_price)
        confidence_score = derived_context['confidence_score']
        health_score = derived_context['health_score']

        prediction_record = {
            'name': form_data.get('name', 'Anonymous'),
            'email': form_data.get('email', ''),
            'brand': form_data.get('brand'),
            'model': form_data.get('model'),
            'variant': form_data.get('variant'),
            'year': int(form_data.get('year', 2015)),
            'registration_year': int(form_data.get('registration_year', form_data.get('year', 2015))),
            'fuel_type': form_data.get('fuel_type'),
            'transmission': form_data.get('transmission'),
            'engine_cc': float(form_data.get('engine_cc', 1500)),
            'mileage': float(form_data.get('mileage', 50000)),
            'owners': int(form_data.get('owners', 1)),
            'seller_type': form_data.get('seller_type'),
            'registration_state': form_data.get('registration_state'),
            'city': form_data.get('city'),
            'color': form_data.get('color'),
            'insurance_status': form_data.get('insurance_status'),
            'service_history': form_data.get('service_history'),
            'accident_history': form_data.get('accident_history'),
            'tyre_condition': form_data.get('tyre_condition'),
            'exterior_condition': form_data.get('exterior_condition'),
            'interior_condition': form_data.get('interior_condition'),
            'engine_condition': form_data.get('engine_condition'),
            'airbags': int(form_data.get('airbags', 2)),
            'abs_availability': form_data.get('abs_availability'),
            'sunroof': form_data.get('sunroof'),
            'alloy_wheels': form_data.get('alloy_wheels'),
            'navigation_system': form_data.get('navigation_system'),
            'reverse_camera': form_data.get('reverse_camera'),
            'parking_sensors': form_data.get('parking_sensors'),
            'bluetooth': form_data.get('bluetooth'),
            'climate_control': form_data.get('climate_control'),
            'cruise_control': form_data.get('cruise_control'),
            'image_files': ','.join(saved_images),
            'predicted_price': predicted_price,
            'confidence_score': confidence_score,
            'health_score': health_score,
            'created_at': datetime.utcnow().isoformat()
        }

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO predictions (
                name, email, brand, model, variant, year, registration_year,
                fuel_type, transmission, engine_cc, mileage, owners, seller_type,
                registration_state, city, color, insurance_status, service_history,
                accident_history, tyre_condition, exterior_condition, interior_condition,
                engine_condition, airbags, abs_availability, sunroof, alloy_wheels,
                navigation_system, reverse_camera, parking_sensors, bluetooth,
                climate_control, cruise_control, image_files, predicted_price,
                confidence_score, health_score, created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ''', tuple(prediction_record.values()))
        prediction_id = cursor.lastrowid
        conn.commit()
        conn.close()
        prediction_record['id'] = prediction_id

        return render_template(
            'result.html',
            prediction=prediction_record,
            prediction_id=prediction_id,
            min_price=derived_context['min_price'],
            max_price=derived_context['max_price'],
            car_rating=derived_context['car_rating'],
            explain_factors=derived_context['explain_factors'],
            market_analysis=derived_context['market_analysis'],
            emi=derived_context['emi'],
            fuel_expense=derived_context['fuel_expense'],
            maintenance=derived_context['maintenance'],
            saved_images=saved_images
        )
    except Exception as error:
        flash(f'Prediction failed: {error}', 'danger')
        return render_template('index.html', form_data=form_data)


@main_bp.route('/history', methods=['GET'])
def history():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, brand, model, year, predicted_price, created_at FROM predictions ORDER BY id DESC LIMIT 25')
    rows = cursor.fetchall()
    conn.close()
    history = [dict(row) for row in rows]
    return render_template('history.html', history=history)


@main_bp.route('/download_report/<int:prediction_id>', methods=['GET'])
def download_report(prediction_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM predictions WHERE id = ?', (prediction_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        flash('Report not found.', 'danger')
        return redirect(url_for('main.history'))

    report_data = dict(row)
    reports_dir = os.path.join(os.path.dirname(__file__), '..', 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    report_path = os.path.join(reports_dir, f'car_valuation_report_{prediction_id}.pdf')
    generate_prediction_report(report_data, report_path)
    return send_file(report_path, as_attachment=True, download_name=f'car_valuation_report_{prediction_id}.pdf')
