from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from models import db
from auth import auth_bp
from meetings import meetings_bp
from customers import customers_bp
from employees import employees_bp
from appointments import appointments_bp
from schedules import schedules_bp
from notifications import notifications_bp
from appointment_types import appointment_types_bp
from calendar_integration import calendar_bp
from dashboard import dashboard_bp
from realtime_events import realtime_bp
from assignments import assignments_bp
from settings import settings_bp
import os
from datetime import datetime

app = Flask(__name__)

# Basic configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-change-in-production')

# Database configuration
database_url = os.environ.get('DATABASE_URL')
if database_url:
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///appointment_scheduler.db'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
jwt = JWTManager(app)

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(meetings_bp, url_prefix='/meetings')
app.register_blueprint(customers_bp, url_prefix='/customers')
app.register_blueprint(employees_bp, url_prefix='/employees')
app.register_blueprint(appointments_bp, url_prefix='/appointments')
app.register_blueprint(schedules_bp, url_prefix='/schedules')
app.register_blueprint(notifications_bp, url_prefix='/notifications')
app.register_blueprint(appointment_types_bp, url_prefix='/appointment-types')
app.register_blueprint(calendar_bp, url_prefix='/calendar')
app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
app.register_blueprint(realtime_bp, url_prefix='/realtime')
app.register_blueprint(assignments_bp, url_prefix='/assignments')
app.register_blueprint(settings_bp, url_prefix='/settings')

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        'message': 'Appointment Scheduler API for Cover Designer',
        'version': '1.0.0',
        'status': 'running',
        'endpoints': {
            'auth': {
                'register': 'POST /auth/register',
                'login': 'POST /auth/login',
                'profile': 'GET /auth/profile'
            },
            'appointments': {
                'book': 'POST /appointments/',
                'list': 'GET /appointments/',
                'get': 'GET /appointments/<id>',
                'update_status': 'PATCH /appointments/<id>/status'
            },
            'appointment_types': {
                'list': 'GET /appointment-types/',
                'create': 'POST /appointment-types/',
                'update': 'PUT /appointment-types/<id>'
            }
        }
    })

# Simple health check
@app.route('/health', methods=['GET'])
def health_check():
    try:
        db.session.execute(db.text('SELECT 1'))
        db_status = 'healthy'
    except Exception as e:
        db_status = f'unhealthy: {str(e)}'

    return jsonify({
        'status': 'healthy' if db_status == 'healthy' else 'unhealthy',
        'timestamp': datetime.utcnow().isoformat(),
        'database': db_status,
        'environment': os.environ.get('FLASK_ENV', 'development')
    })

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)