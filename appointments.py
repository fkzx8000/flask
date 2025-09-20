from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, UserRole, Appointment, AppointmentType, AppointmentStatus, Notification
from datetime import datetime, timedelta

appointments_bp = Blueprint('appointments', __name__)

def check_bookkeeper_or_employee_permission():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    return user and user.role in [UserRole.BOOKKEEPER, UserRole.EMPLOYEE]

def create_notification(user_id, title, message, notification_type='appointment'):
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type
    )
    db.session.add(notification)

@appointments_bp.route('/', methods=['POST'])
@jwt_required()
def book_appointment():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    data = request.get_json()

    required_fields = ['employee_id', 'appointment_type_id', 'start_time']
    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400

    employee = User.query.filter_by(id=data['employee_id'], role=UserRole.EMPLOYEE, is_active=True).first()
    if not employee:
        return jsonify({'error': 'Employee not found or inactive'}), 404

    appointment_type = AppointmentType.query.filter_by(id=data['appointment_type_id'], is_active=True).first()
    if not appointment_type:
        return jsonify({'error': 'Appointment type not found or inactive'}), 404

    try:
        start_time = datetime.fromisoformat(data['start_time'].replace('Z', '+00:00'))
        end_time = start_time + timedelta(minutes=appointment_type.duration_minutes)
    except ValueError:
        return jsonify({'error': 'Invalid start_time format'}), 400

    conflicting_appointment = Appointment.query.filter(
        Appointment.employee_id == data['employee_id'],
        Appointment.start_time < end_time,
        Appointment.end_time > start_time,
        Appointment.status.in_([AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED])
    ).first()

    if conflicting_appointment:
        return jsonify({'error': 'Time slot not available'}), 409

    customer_id = user_id if user.role == UserRole.CUSTOMER else data.get('customer_id')
    if not customer_id:
        return jsonify({'error': 'Customer ID required'}), 400

    appointment = Appointment(
        customer_id=customer_id,
        employee_id=data['employee_id'],
        appointment_type_id=data['appointment_type_id'],
        start_time=start_time,
        end_time=end_time,
        customer_notes=data.get('customer_notes', ''),
        status=AppointmentStatus.PENDING
    )

    db.session.add(appointment)
    db.session.commit()

    create_notification(
        data['employee_id'],
        'New Appointment Request',
        f'New {appointment_type.name} appointment booked for {start_time.strftime("%Y-%m-%d %H:%M")}'
    )

    if user.role in [UserRole.BOOKKEEPER, UserRole.EMPLOYEE]:
        create_notification(
            customer_id,
            'Appointment Booked',
            f'Your {appointment_type.name} appointment has been scheduled for {start_time.strftime("%Y-%m-%d %H:%M")}'
        )

    db.session.commit()

    return jsonify({
        'message': 'Appointment booked successfully',
        'appointment': appointment.to_dict()
    }), 201

@appointments_bp.route('/<int:appointment_id>', methods=['GET'])
@jwt_required()
def get_appointment(appointment_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404

    if user.role == UserRole.CUSTOMER and appointment.customer_id != user_id:
        return jsonify({'error': 'Unauthorized'}), 403

    if user.role == UserRole.EMPLOYEE and appointment.employee_id != user_id:
        return jsonify({'error': 'Unauthorized'}), 403

    return jsonify(appointment.to_dict()), 200

@appointments_bp.route('/<int:appointment_id>/status', methods=['PATCH'])
@jwt_required()
def update_appointment_status(appointment_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404

    data = request.get_json()
    if not data or 'status' not in data:
        return jsonify({'error': 'Status is required'}), 400

    new_status = data['status']

    try:
        new_status_enum = AppointmentStatus(new_status)
    except ValueError:
        return jsonify({'error': 'Invalid status'}), 400

    if user.role == UserRole.CUSTOMER:
        if appointment.customer_id != user_id:
            return jsonify({'error': 'Unauthorized'}), 403
        if new_status_enum not in [AppointmentStatus.CANCELLED]:
            return jsonify({'error': 'Customers can only cancel appointments'}), 403

    elif user.role == UserRole.EMPLOYEE:
        if appointment.employee_id != user_id and user.role != UserRole.BOOKKEEPER:
            return jsonify({'error': 'Unauthorized'}), 403

    appointment.status = new_status_enum
    appointment.updated_at = datetime.utcnow()

    if 'notes' in data and user.role in [UserRole.EMPLOYEE, UserRole.BOOKKEEPER]:
        appointment.notes = data['notes']

    db.session.commit()

    status_messages = {
        AppointmentStatus.CONFIRMED: 'confirmed',
        AppointmentStatus.CANCELLED: 'cancelled',
        AppointmentStatus.COMPLETED: 'completed'
    }

    if new_status_enum in status_messages:
        create_notification(
            appointment.customer_id,
            f'Appointment {status_messages[new_status_enum].title()}',
            f'Your {appointment.appointment_type.name} appointment has been {status_messages[new_status_enum]}'
        )
        db.session.commit()

    return jsonify({
        'message': f'Appointment status updated to {new_status}',
        'appointment': appointment.to_dict()
    }), 200

@appointments_bp.route('/', methods=['GET'])
@jwt_required()
def get_appointments():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    status_filter = request.args.get('status')
    date_filter = request.args.get('date')
    employee_filter = request.args.get('employee_id')

    if user.role == UserRole.CUSTOMER:
        query = Appointment.query.filter_by(customer_id=user_id)
    elif user.role == UserRole.EMPLOYEE:
        query = Appointment.query.filter_by(employee_id=user_id)
    elif user.role == UserRole.BOOKKEEPER:
        query = Appointment.query
    else:
        return jsonify({'error': 'Unauthorized'}), 403

    if status_filter:
        try:
            status_enum = AppointmentStatus(status_filter)
            query = query.filter_by(status=status_enum)
        except ValueError:
            return jsonify({'error': 'Invalid status filter'}), 400

    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            query = query.filter(db.func.date(Appointment.start_time) == filter_date)
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400

    if employee_filter and user.role == UserRole.BOOKKEEPER:
        query = query.filter_by(employee_id=employee_filter)

    appointments = query.order_by(Appointment.start_time).all()

    return jsonify({
        'appointments': [appointment.to_dict() for appointment in appointments]
    }), 200

@appointments_bp.route('/<int:appointment_id>', methods=['PUT'])
@jwt_required()
def reschedule_appointment(appointment_id):
    if not check_bookkeeper_or_employee_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404

    data = request.get_json()
    if not data or 'start_time' not in data:
        return jsonify({'error': 'New start_time is required'}), 400

    try:
        new_start_time = datetime.fromisoformat(data['start_time'].replace('Z', '+00:00'))
        new_end_time = new_start_time + timedelta(minutes=appointment.appointment_type.duration_minutes)
    except ValueError:
        return jsonify({'error': 'Invalid start_time format'}), 400

    conflicting_appointment = Appointment.query.filter(
        Appointment.employee_id == appointment.employee_id,
        Appointment.id != appointment_id,
        Appointment.start_time < new_end_time,
        Appointment.end_time > new_start_time,
        Appointment.status.in_([AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED])
    ).first()

    if conflicting_appointment:
        return jsonify({'error': 'New time slot not available'}), 409

    old_start_time = appointment.start_time
    appointment.start_time = new_start_time
    appointment.end_time = new_end_time
    appointment.updated_at = datetime.utcnow()

    db.session.commit()

    create_notification(
        appointment.customer_id,
        'Appointment Rescheduled',
        f'Your appointment has been moved from {old_start_time.strftime("%Y-%m-%d %H:%M")} to {new_start_time.strftime("%Y-%m-%d %H:%M")}'
    )
    db.session.commit()

    return jsonify({
        'message': 'Appointment rescheduled successfully',
        'appointment': appointment.to_dict()
    }), 200