from flask import Flask, jsonify, request
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_caching import Cache
from flask_talisman import Talisman
from prometheus_flask_exporter import PrometheusMetrics
import os
import sys
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime

# Import models and blueprints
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

def create_app():
    app = Flask(__name__)

    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-change-in-production')

    # Database configuration
    database_url = os.environ.get('DATABASE_URL')
    if database_url:
        app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    else:
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///appointment_scheduler.db'

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }

    # Redis configuration
    redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    app.config['CACHE_TYPE'] = 'redis'
    app.config['CACHE_REDIS_URL'] = redis_url

    # Security configuration
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = False
    app.config['JWT_ALGORITHM'] = 'HS256'

    # CORS configuration
    cors_origins = os.environ.get('CORS_ORIGINS', 'http://localhost:3000').split(',')

    # Initialize extensions
    db.init_app(app)
    jwt = JWTManager(app)
    CORS(app, origins=cors_origins)

    # Rate limiting
    limiter = Limiter(
        key_func=get_remote_address,
        default_limits=["200 per day", "50 per hour"]
    )
    limiter.init_app(app)

    # Caching
    cache = Cache(app)

    # Security headers (only in production)
    if os.environ.get('FLASK_ENV') == 'production':
        Talisman(app, force_https=True)

    # Monitoring
    metrics = PrometheusMetrics(app)
    metrics.info('app_info', 'Application info', version='1.0.0')

    return app, limiter, cache

app, limiter, cache = create_app()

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
        'endpoints': {
            'auth': {
                'register': 'POST /auth/register',
                'login': 'POST /auth/login',
                'profile': 'GET /auth/profile'
            },
            'customers': {
                'profile': 'GET /customers/profile',
                'update_profile': 'PUT /customers/profile',
                'appointments': 'GET /customers/appointments',
                'appointment_types': 'GET /customers/appointment-types'
            },
            'employees': {
                'list': 'GET /employees/',
                'create': 'POST /employees/',
                'update': 'PUT /employees/<id>',
                'deactivate': 'DELETE /employees/<id>',
                'appointments': 'GET /employees/<id>/appointments',
                'available': 'GET /employees/available'
            },
            'appointments': {
                'book': 'POST /appointments/',
                'list': 'GET /appointments/',
                'get': 'GET /appointments/<id>',
                'update_status': 'PATCH /appointments/<id>/status',
                'reschedule': 'PUT /appointments/<id>'
            },
            'schedules': {
                'get_employee_schedule': 'GET /schedules/employee/<id>',
                'set_employee_schedule': 'POST /schedules/employee/<id>',
                'bulk_schedule': 'POST /schedules/employee/<id>/bulk',
                'mark_unavailable': 'DELETE /schedules/employee/<id>/date/<date>',
                'available_slots': 'GET /schedules/available-slots'
            },
            'notifications': {
                'list': 'GET /notifications/',
                'mark_read': 'PATCH /notifications/<id>/read',
                'mark_all_read': 'PATCH /notifications/mark-all-read',
                'delete': 'DELETE /notifications/<id>',
                'send': 'POST /notifications/send',
                'send_custom': 'POST /notifications/send-custom',
                'broadcast': 'POST /notifications/broadcast',
                'stats': 'GET /notifications/stats'
            },
            'appointment_types': {
                'list': 'GET /appointment-types/',
                'create': 'POST /appointment-types/',
                'get': 'GET /appointment-types/<id>',
                'update': 'PUT /appointment-types/<id>',
                'delete': 'DELETE /appointment-types/<id>',
                'toggle_status': 'PATCH /appointment-types/<id>/toggle-status',
                'popular': 'GET /appointment-types/popular'
            },
            'calendar': {
                'download_ical': 'GET /calendar/appointment/<id>/ical',
                'export_calendar': 'GET /calendar/user/calendar/export',
                'google_url': 'GET /calendar/google-calendar-url/<id>',
                'outlook_url': 'GET /calendar/outlook-calendar-url/<id>',
                'calendar_feed': 'GET /calendar/calendar-feed/<token>',
                'generate_token': 'POST /calendar/generate-calendar-token'
            },
            'dashboard': {
                'customer': 'GET /dashboard/customer',
                'employee': 'GET /dashboard/employee',
                'bookkeeper': 'GET /dashboard/bookkeeper',
                'revenue_analytics': 'GET /dashboard/analytics/revenue',
                'booking_analytics': 'GET /dashboard/analytics/bookings'
            },
            'assignments': {
                'assign': 'POST /assignments/assign',
                'reassign': 'PATCH /assignments/reassign',
                'bulk_assign': 'POST /assignments/bulk-assign',
                'unassigned': 'GET /assignments/unassigned',
                'workload': 'GET /assignments/employee/<id>/workload',
                'optimal_assignment': 'POST /assignments/optimal-assignment'
            },
            'settings': {
                'app_settings': 'GET /settings/app',
                'app_setting': 'GET /settings/app/<key>',
                'create_app_setting': 'POST /settings/app',
                'update_app_setting': 'PUT /settings/app/<key>',
                'user_settings': 'GET /settings/user',
                'user_setting': 'GET /settings/user/<key>',
                'create_user_setting': 'POST /settings/user',
                'bulk_user_settings': 'POST /settings/user/bulk',
                'defaults': 'GET /settings/defaults',
                'initialize': 'POST /settings/initialize'
            },
            'realtime': {
                'websocket_status': 'GET /realtime/ws/status'
            },
            'meetings': {
                'schedule': 'POST /meetings/schedule',
                'my_meetings': 'GET /meetings/my-meetings',
                'respond': 'PATCH /meetings/<id>/respond',
                'cancel': 'DELETE /meetings/<id>/cancel',
                'available_users': 'GET /meetings/available-users'
            }
        },
        'features': [
            'Customer appointment booking with different types and durations',
            'Employee management and scheduling',
            'Working days and availability management',
            'Real-time notifications for appointments',
            'Bookkeeper controls for sending notifications',
            'Cross-platform API support for mobile apps',
            'JWT authentication and authorization',
            'Calendar integration (Google, Outlook, iCal)',
            'Dashboard and analytics for bookkeepers',
            'Appointment assignment and workload management',
            'Comprehensive settings management',
            'Real-time WebSocket preparation',
            'Push notification structure',
            'Revenue and booking analytics',
            'Bulk operations for efficiency'
        ],
        'use_cases': [
            'Sarah books a 2-hour design consultation with calendar integration',
            'David (bookkeeper) blocks off personal days - clients see unavailability',
            'Bookkeeper sends notifications to all clients about new weekend slots',
            'Emma (employee) sees assigned consultations in her dashboard',
            'Real-time appointment updates across all user types',
            'Automated reminder notifications 24h and 1h before appointments'
        ],
        'technical_stack': {
            'backend': 'Flask + SQLAlchemy',
            'database': 'SQLite (production: PostgreSQL recommended)',
            'authentication': 'JWT with Flask-JWT-Extended',
            'real_time_ready': 'Socket.IO structure prepared',
            'calendar_integration': 'iCal, Google Calendar, Outlook',
            'mobile_ready': 'REST API for Flutter integration'
        }
    })

# Health check endpoint
@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for load balancers and monitoring"""
    try:
        # Check database connection
        db.session.execute(db.text('SELECT 1'))
        db_status = 'healthy'
    except Exception as e:
        db_status = f'unhealthy: {str(e)}'

    # Check Redis connection (if configured)
    redis_status = 'healthy'
    try:
        if hasattr(cache, 'cache') and hasattr(cache.cache, '_write_client'):
            cache.cache._write_client.ping()
        else:
            # Try simple cache operation
            cache.set('health_check', 'ok', timeout=1)
            cache.get('health_check')
    except Exception as e:
        redis_status = f'unhealthy: {str(e)}'

    health_data = {
        'status': 'healthy' if db_status == 'healthy' and redis_status == 'healthy' else 'unhealthy',
        'timestamp': datetime.utcnow().isoformat(),
        'version': '1.0.0',
        'services': {
            'database': db_status,
            'redis': redis_status
        },
        'environment': os.environ.get('FLASK_ENV', 'development')
    }

    status_code = 200 if health_data['status'] == 'healthy' else 503
    return jsonify(health_data), status_code

# Readiness probe
@app.route('/ready', methods=['GET'])
def readiness_check():
    """Readiness check for Kubernetes deployments"""
    try:
        # More thorough checks for readiness
        db.session.execute(db.text('SELECT COUNT(*) FROM user'))
        return jsonify({'status': 'ready', 'timestamp': datetime.utcnow().isoformat()}), 200
    except Exception as e:
        return jsonify({'status': 'not_ready', 'error': str(e), 'timestamp': datetime.utcnow().isoformat()}), 503

# Liveness probe
@app.route('/live', methods=['GET'])
def liveness_check():
    """Liveness check for Kubernetes deployments"""
    return jsonify({'status': 'alive', 'timestamp': datetime.utcnow().isoformat()}), 200

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found', 'message': 'The requested resource was not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Internal server error', 'message': 'An unexpected error occurred'}), 500

@app.errorhandler(429)
def rate_limit_handler(e):
    return jsonify({'error': 'Rate limit exceeded', 'message': 'Too many requests'}), 429

# Request logging middleware
@app.before_request
def log_request_info():
    """Log request information for monitoring"""
    if request.endpoint not in ['health_check', 'readiness_check', 'liveness_check']:
        app.logger.info(f'{request.remote_addr} - {request.method} {request.url}')

# Logging configuration
def setup_logging(app):
    """Configure application logging"""
    if not app.debug and not app.testing:
        # Create logs directory if it doesn't exist
        if not os.path.exists('logs'):
            os.mkdir('logs')

        # Set up file handler with rotation
        file_handler = RotatingFileHandler('logs/appointment_scheduler.log', maxBytes=10240000, backupCount=10)
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)

        app.logger.setLevel(logging.INFO)
        app.logger.info('Appointment Scheduler startup')

# Set up logging
setup_logging(app)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)