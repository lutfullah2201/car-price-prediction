import os

from dotenv import load_dotenv
from flask import Flask
from routes import main as main_module
from routes.api import api_bp
from routes import auth as auth_module
from routes.auth import auth_bp
from routes.admin import admin_bp

load_dotenv()

secret_key = os.environ.get('SECRET_KEY', '').strip()
if not secret_key:
    raise RuntimeError(
        'SECRET_KEY must be set in the environment or local .env file.'
    )

app = Flask(__name__)
app.config['SECRET_KEY'] = secret_key
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

main_module.init_db()
auth_module.init_auth_table()
app.register_blueprint(main_module.main_bp)
app.register_blueprint(api_bp, url_prefix='/api')
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp, url_prefix='/admin')

if __name__ == '__main__':
    app.run(debug=True)
