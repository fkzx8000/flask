from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, UserRole
from datetime import datetime
import json

settings_bp = Blueprint('settings', __name__)

def check_bookkeeper_permission():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    return user and user.role == UserRole.BOOKKEEPER

# Add settings model if not exists
class AppSettings(db.Model):
    __tablename__ = 'app_settings'

    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50), default='general')
    is_public = db.Column(db.Boolean, default=False)  # Can be accessed by non-bookkeepers
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'key': self.key,
            'value': self.value,
            'description': self.description,
            'category': self.category,
            'is_public': self.is_public,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class UserSettings(db.Model):
    __tablename__ = 'user_settings'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    key = db.Column(db.String(100), nullable=False)
    value = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = db.relationship('User', backref='user_settings')

    __table_args__ = (db.UniqueConstraint('user_id', 'key', name='_user_setting_key'),)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'key': self.key,
            'value': self.value,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

@settings_bp.route('/app', methods=['GET'])
@jwt_required()
def get_app_settings():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    if user.role == UserRole.BOOKKEEPER:
        settings = AppSettings.query.all()
    else:
        settings = AppSettings.query.filter_by(is_public=True).all()

    settings_dict = {}
    for setting in settings:
        try:
            settings_dict[setting.key] = json.loads(setting.value)
        except json.JSONDecodeError:
            settings_dict[setting.key] = setting.value

    return jsonify({
        'app_settings': settings_dict,
        'detailed_settings': [setting.to_dict() for setting in settings]
    }), 200

@settings_bp.route('/app/<string:key>', methods=['GET'])
@jwt_required()
def get_app_setting(key):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    setting = AppSettings.query.filter_by(key=key).first()

    if not setting:
        return jsonify({'error': 'Setting not found'}), 404

    if not setting.is_public and user.role != UserRole.BOOKKEEPER:
        return jsonify({'error': 'Unauthorized'}), 403

    try:
        value = json.loads(setting.value)
    except json.JSONDecodeError:
        value = setting.value

    return jsonify({
        'key': setting.key,
        'value': value,
        'setting': setting.to_dict()
    }), 200

@settings_bp.route('/app', methods=['POST'])
@jwt_required()
def create_app_setting():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()

    required_fields = ['key', 'value']
    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields: key, value'}), 400

    if AppSettings.query.filter_by(key=data['key']).first():
        return jsonify({'error': 'Setting with this key already exists'}), 400

    if isinstance(data['value'], (dict, list)):
        value_str = json.dumps(data['value'])
    else:
        value_str = str(data['value'])

    setting = AppSettings(
        key=data['key'],
        value=value_str,
        description=data.get('description', ''),
        category=data.get('category', 'general'),
        is_public=data.get('is_public', False)
    )

    db.session.add(setting)
    db.session.commit()

    return jsonify({
        'message': 'App setting created successfully',
        'setting': setting.to_dict()
    }), 201

@settings_bp.route('/app/<string:key>', methods=['PUT'])
@jwt_required()
def update_app_setting(key):
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    setting = AppSettings.query.filter_by(key=key).first()

    if not setting:
        return jsonify({'error': 'Setting not found'}), 404

    data = request.get_json()

    if 'value' in data:
        if isinstance(data['value'], (dict, list)):
            setting.value = json.dumps(data['value'])
        else:
            setting.value = str(data['value'])

    if 'description' in data:
        setting.description = data['description']

    if 'category' in data:
        setting.category = data['category']

    if 'is_public' in data:
        setting.is_public = data['is_public']

    setting.updated_at = datetime.utcnow()

    db.session.commit()

    return jsonify({
        'message': 'App setting updated successfully',
        'setting': setting.to_dict()
    }), 200

@settings_bp.route('/app/<string:key>', methods=['DELETE'])
@jwt_required()
def delete_app_setting(key):
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    setting = AppSettings.query.filter_by(key=key).first()

    if not setting:
        return jsonify({'error': 'Setting not found'}), 404

    db.session.delete(setting)
    db.session.commit()

    return jsonify({'message': 'App setting deleted successfully'}), 200

@settings_bp.route('/user', methods=['GET'])
@jwt_required()
def get_user_settings():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    settings = UserSettings.query.filter_by(user_id=user_id).all()

    settings_dict = {}
    for setting in settings:
        try:
            settings_dict[setting.key] = json.loads(setting.value)
        except json.JSONDecodeError:
            settings_dict[setting.key] = setting.value

    return jsonify({
        'user_settings': settings_dict,
        'detailed_settings': [setting.to_dict() for setting in settings]
    }), 200

@settings_bp.route('/user/<string:key>', methods=['GET'])
@jwt_required()
def get_user_setting(key):
    user_id = get_jwt_identity()

    setting = UserSettings.query.filter_by(user_id=user_id, key=key).first()

    if not setting:
        return jsonify({'error': 'Setting not found'}), 404

    try:
        value = json.loads(setting.value)
    except json.JSONDecodeError:
        value = setting.value

    return jsonify({
        'key': setting.key,
        'value': value,
        'setting': setting.to_dict()
    }), 200

@settings_bp.route('/user', methods=['POST'])
@jwt_required()
def create_user_setting():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    data = request.get_json()

    required_fields = ['key', 'value']
    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields: key, value'}), 400

    existing_setting = UserSettings.query.filter_by(user_id=user_id, key=data['key']).first()
    if existing_setting:
        return jsonify({'error': 'User setting with this key already exists'}), 400

    if isinstance(data['value'], (dict, list)):
        value_str = json.dumps(data['value'])
    else:
        value_str = str(data['value'])

    setting = UserSettings(
        user_id=user_id,
        key=data['key'],
        value=value_str
    )

    db.session.add(setting)
    db.session.commit()

    return jsonify({
        'message': 'User setting created successfully',
        'setting': setting.to_dict()
    }), 201

@settings_bp.route('/user/<string:key>', methods=['PUT'])
@jwt_required()
def update_user_setting(key):
    user_id = get_jwt_identity()

    setting = UserSettings.query.filter_by(user_id=user_id, key=key).first()

    if not setting:
        return jsonify({'error': 'Setting not found'}), 404

    data = request.get_json()

    if not data or 'value' not in data:
        return jsonify({'error': 'Value is required'}), 400

    if isinstance(data['value'], (dict, list)):
        setting.value = json.dumps(data['value'])
    else:
        setting.value = str(data['value'])

    setting.updated_at = datetime.utcnow()

    db.session.commit()

    return jsonify({
        'message': 'User setting updated successfully',
        'setting': setting.to_dict()
    }), 200

@settings_bp.route('/user/<string:key>', methods=['DELETE'])
@jwt_required()
def delete_user_setting(key):
    user_id = get_jwt_identity()

    setting = UserSettings.query.filter_by(user_id=user_id, key=key).first()

    if not setting:
        return jsonify({'error': 'Setting not found'}), 404

    db.session.delete(setting)
    db.session.commit()

    return jsonify({'message': 'User setting deleted successfully'}), 200

@settings_bp.route('/user/bulk', methods=['POST'])
@jwt_required()
def bulk_update_user_settings():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    data = request.get_json()

    if not data or 'settings' not in data or not isinstance(data['settings'], dict):
        return jsonify({'error': 'Settings object is required'}), 400

    updated_settings = []
    created_settings = []

    for key, value in data['settings'].items():
        setting = UserSettings.query.filter_by(user_id=user_id, key=key).first()

        if isinstance(value, (dict, list)):
            value_str = json.dumps(value)
        else:
            value_str = str(value)

        if setting:
            setting.value = value_str
            setting.updated_at = datetime.utcnow()
            updated_settings.append(key)
        else:
            new_setting = UserSettings(
                user_id=user_id,
                key=key,
                value=value_str
            )
            db.session.add(new_setting)
            created_settings.append(key)

    db.session.commit()

    return jsonify({
        'message': 'User settings updated successfully',
        'updated_settings': updated_settings,
        'created_settings': created_settings,
        'total_processed': len(updated_settings) + len(created_settings)
    }), 200

@settings_bp.route('/defaults', methods=['GET'])
@jwt_required()
def get_default_settings():
    """Get default settings for the application"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    default_app_settings = {
        'business_hours': {
            'monday': {'start': '09:00', 'end': '17:00', 'enabled': True},
            'tuesday': {'start': '09:00', 'end': '17:00', 'enabled': True},
            'wednesday': {'start': '09:00', 'end': '17:00', 'enabled': True},
            'thursday': {'start': '09:00', 'end': '17:00', 'enabled': True},
            'friday': {'start': '09:00', 'end': '17:00', 'enabled': True},
            'saturday': {'start': '10:00', 'end': '16:00', 'enabled': False},
            'sunday': {'start': '10:00', 'end': '16:00', 'enabled': False}
        },
        'booking_settings': {
            'advance_booking_days': 30,
            'cancellation_hours': 24,
            'auto_confirm_bookings': False,
            'allow_same_day_booking': True
        },
        'notification_settings': {
            'email_notifications': True,
            'sms_notifications': False,
            'push_notifications': True,
            'reminder_24h': True,
            'reminder_1h': True
        },
        'appearance': {
            'brand_color': '#2563eb',
            'logo_url': '',
            'business_name': 'Cover Designer Studio'
        }
    }

    default_user_settings = {
        'notifications': {
            'email_enabled': True,
            'push_enabled': True,
            'appointment_reminders': True,
            'schedule_updates': True
        },
        'preferences': {
            'timezone': 'UTC',
            'date_format': 'YYYY-MM-DD',
            'time_format': '24h',
            'language': 'en'
        },
        'privacy': {
            'profile_visibility': 'private',
            'contact_preferences': ['email']
        }
    }

    if user.role == UserRole.EMPLOYEE:
        default_user_settings['work_preferences'] = {
            'preferred_hours': {'start': '09:00', 'end': '17:00'},
            'break_duration': 30,
            'max_daily_appointments': 8
        }

    return jsonify({
        'default_app_settings': default_app_settings,
        'default_user_settings': default_user_settings,
        'user_role': user.role.value
    }), 200

@settings_bp.route('/initialize', methods=['POST'])
@jwt_required()
def initialize_default_settings():
    """Initialize default settings for the application"""
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()
    force_reset = data.get('force_reset', False) if data else False

    default_settings = [
        {
            'key': 'business_hours',
            'value': json.dumps({
                'monday': {'start': '09:00', 'end': '17:00', 'enabled': True},
                'tuesday': {'start': '09:00', 'end': '17:00', 'enabled': True},
                'wednesday': {'start': '09:00', 'end': '17:00', 'enabled': True},
                'thursday': {'start': '09:00', 'end': '17:00', 'enabled': True},
                'friday': {'start': '09:00', 'end': '17:00', 'enabled': True},
                'saturday': {'start': '10:00', 'end': '16:00', 'enabled': False},
                'sunday': {'start': '10:00', 'end': '16:00', 'enabled': False}
            }),
            'description': 'Business operating hours for each day of the week',
            'category': 'business',
            'is_public': True
        },
        {
            'key': 'booking_settings',
            'value': json.dumps({
                'advance_booking_days': 30,
                'cancellation_hours': 24,
                'auto_confirm_bookings': False,
                'allow_same_day_booking': True
            }),
            'description': 'Appointment booking configuration',
            'category': 'booking',
            'is_public': True
        },
        {
            'key': 'notification_settings',
            'value': json.dumps({
                'email_notifications': True,
                'sms_notifications': False,
                'push_notifications': True,
                'reminder_24h': True,
                'reminder_1h': True
            }),
            'description': 'Global notification preferences',
            'category': 'notifications',
            'is_public': False
        }
    ]

    created_count = 0
    updated_count = 0

    for setting_data in default_settings:
        existing_setting = AppSettings.query.filter_by(key=setting_data['key']).first()

        if existing_setting:
            if force_reset:
                for key, value in setting_data.items():
                    if key != 'key':
                        setattr(existing_setting, key, value)
                existing_setting.updated_at = datetime.utcnow()
                updated_count += 1
        else:
            new_setting = AppSettings(**setting_data)
            db.session.add(new_setting)
            created_count += 1

    db.session.commit()

    return jsonify({
        'message': 'Default settings initialized successfully',
        'created_settings': created_count,
        'updated_settings': updated_count,
        'force_reset': force_reset
    }), 200