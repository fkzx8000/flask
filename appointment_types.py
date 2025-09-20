from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, UserRole, AppointmentType
from datetime import datetime

appointment_types_bp = Blueprint('appointment_types', __name__)

def check_bookkeeper_permission():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    return user and user.role == UserRole.BOOKKEEPER

@appointment_types_bp.route('/', methods=['GET'])
@jwt_required()
def get_appointment_types():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    if user.role == UserRole.BOOKKEEPER:
        appointment_types = AppointmentType.query.all()
    else:
        appointment_types = AppointmentType.query.filter_by(is_active=True).all()

    return jsonify({
        'appointment_types': [apt_type.to_dict() for apt_type in appointment_types]
    }), 200

@appointment_types_bp.route('/', methods=['POST'])
@jwt_required()
def create_appointment_type():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()

    required_fields = ['name', 'duration_minutes']
    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields: name, duration_minutes'}), 400

    if AppointmentType.query.filter_by(name=data['name']).first():
        return jsonify({'error': 'Appointment type with this name already exists'}), 400

    appointment_type = AppointmentType(
        name=data['name'],
        description=data.get('description', ''),
        duration_minutes=data['duration_minutes'],
        price=data.get('price', 0.0),
        is_active=data.get('is_active', True)
    )

    db.session.add(appointment_type)
    db.session.commit()

    return jsonify({
        'message': 'Appointment type created successfully',
        'appointment_type': appointment_type.to_dict()
    }), 201

@appointment_types_bp.route('/<int:type_id>', methods=['GET'])
@jwt_required()
def get_appointment_type(type_id):
    appointment_type = AppointmentType.query.get(type_id)

    if not appointment_type:
        return jsonify({'error': 'Appointment type not found'}), 404

    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if user.role != UserRole.BOOKKEEPER and not appointment_type.is_active:
        return jsonify({'error': 'Appointment type not found'}), 404

    return jsonify(appointment_type.to_dict()), 200

@appointment_types_bp.route('/<int:type_id>', methods=['PUT'])
@jwt_required()
def update_appointment_type(type_id):
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    appointment_type = AppointmentType.query.get(type_id)

    if not appointment_type:
        return jsonify({'error': 'Appointment type not found'}), 404

    data = request.get_json()

    if 'name' in data:
        existing_type = AppointmentType.query.filter_by(name=data['name']).first()
        if existing_type and existing_type.id != type_id:
            return jsonify({'error': 'Appointment type with this name already exists'}), 400
        appointment_type.name = data['name']

    if 'description' in data:
        appointment_type.description = data['description']

    if 'duration_minutes' in data:
        appointment_type.duration_minutes = data['duration_minutes']

    if 'price' in data:
        appointment_type.price = data['price']

    if 'is_active' in data:
        appointment_type.is_active = data['is_active']

    db.session.commit()

    return jsonify({
        'message': 'Appointment type updated successfully',
        'appointment_type': appointment_type.to_dict()
    }), 200

@appointment_types_bp.route('/<int:type_id>', methods=['DELETE'])
@jwt_required()
def delete_appointment_type(type_id):
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    appointment_type = AppointmentType.query.get(type_id)

    if not appointment_type:
        return jsonify({'error': 'Appointment type not found'}), 404

    appointment_type.is_active = False
    db.session.commit()

    return jsonify({'message': 'Appointment type deactivated successfully'}), 200

@appointment_types_bp.route('/<int:type_id>/toggle-status', methods=['PATCH'])
@jwt_required()
def toggle_appointment_type_status(type_id):
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    appointment_type = AppointmentType.query.get(type_id)

    if not appointment_type:
        return jsonify({'error': 'Appointment type not found'}), 404

    appointment_type.is_active = not appointment_type.is_active
    db.session.commit()

    status = 'activated' if appointment_type.is_active else 'deactivated'

    return jsonify({
        'message': f'Appointment type {status} successfully',
        'appointment_type': appointment_type.to_dict()
    }), 200

@appointment_types_bp.route('/popular', methods=['GET'])
@jwt_required()
def get_popular_appointment_types():
    popular_types = db.session.query(
        AppointmentType.id,
        AppointmentType.name,
        AppointmentType.description,
        AppointmentType.duration_minutes,
        AppointmentType.price,
        db.func.count(db.text('appointment.id')).label('booking_count')
    ).outerjoin(
        db.text('appointment'),
        db.text('appointment_type.id = appointment.appointment_type_id')
    ).filter(
        AppointmentType.is_active == True
    ).group_by(
        AppointmentType.id
    ).order_by(
        db.desc(db.text('booking_count'))
    ).limit(5).all()

    popular_list = []
    for apt_type in popular_types:
        popular_list.append({
            'id': apt_type.id,
            'name': apt_type.name,
            'description': apt_type.description,
            'duration_minutes': apt_type.duration_minutes,
            'price': apt_type.price,
            'booking_count': apt_type.booking_count
        })

    return jsonify({
        'popular_appointment_types': popular_list
    }), 200