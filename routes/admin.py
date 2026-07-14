import os
import sqlite3
from flask import Blueprint, render_template, session, redirect, url_for

admin_bp = Blueprint('admin', __name__)
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'app.db')


def login_required():
    return 'user_id' in session


@admin_bp.route('/', methods=['GET'])
def dashboard():
    if not login_required():
        return redirect(url_for('auth.login'))
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) AS total_predictions FROM predictions')
    total_predictions = cursor.fetchone()['total_predictions']
    cursor.execute('SELECT COUNT(*) AS total_users FROM users')
    total_users = cursor.fetchone()['total_users']
    cursor.execute('SELECT brand, COUNT(*) AS popularity FROM predictions GROUP BY brand ORDER BY popularity DESC LIMIT 5')
    popular_brands = cursor.fetchall()
    cursor.execute('SELECT AVG(predicted_price) AS avg_price FROM predictions')
    avg_price = cursor.fetchone()['avg_price'] or 0
    cursor.execute('SELECT DATE(created_at) AS day, COUNT(*) AS count FROM predictions GROUP BY DATE(created_at) ORDER BY day DESC LIMIT 7')
    daily_predictions = cursor.fetchall()
    conn.close()
    return render_template('admin.html', total_predictions=total_predictions, total_users=total_users,
                           popular_brands=popular_brands, avg_price=round(avg_price, 2), daily_predictions=daily_predictions)
