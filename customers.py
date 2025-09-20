from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, UserRole, Appointment, AppointmentType
from datetime import datetime

customers_bp = Blueprint('customers', __name__)

@customers_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_customer_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user or user.role != UserRole.CUSTOMER:
        return jsonify({'error': 'Customer not found'}), 404

    return jsonify(user.to_dict()), 200

@customers_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_customer_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user or user.role != UserRole.CUSTOMER:
        return jsonify({'error': 'Customer not found'}), 404

    data = request.get_json()

    if 'username' in data:
        existing_user = User.query.filter_by(username=data['username']).first()
        if existing_user and existing_user.id != user.id:
            return jsonify({'error': 'Username already exists'}), 400
        user.username = data['username']

    if 'email' in data:
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user and existing_user.id != user.id:
            return jsonify({'error': 'Email already exists'}), 400
        user.email = data['email']

    if 'phone' in data:
        user.phone = data['phone']

    db.session.commit()

    return jsonify({
        'message': 'Profile updated successfully',
        'user': user.to_dict()
    }), 200

@customers_bp.route('/appointments', methods=['GET'])
@jwt_required()
def get_customer_appointments():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user or user.role != UserRole.CUSTOMER:
        return jsonify({'error': 'Customer not found'}), 404

    status_filter = request.args.get('status')

    query = Appointment.query.filter_by(customer_id=user_id)

    if status_filter:
        query = query.filter_by(status=status_filter)

    appointments = query.order_by(Appointment.start_time).all()

    return jsonify({
        'appointments': [appointment.to_dict() for appointment in appointments]
    }), 200

@customers_bp.route('/appointment-types', methods=['GET'])
@jwt_required()
def get_appointment_types():
    appointment_types = AppointmentType.query.filter_by(is_active=True).all()

    return jsonify({
        'appointment_types': [apt_type.to_dict() for apt_type in appointment_types]
    }), 200