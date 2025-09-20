from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, UserRole, Appointment, EmployeeSchedule
from datetime import datetime, date, time

employees_bp = Blueprint('employees', __name__)

def check_bookkeeper_permission():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    return user and user.role == UserRole.BOOKKEEPER

@employees_bp.route('/', methods=['GET'])
@jwt_required()
def get_employees():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    employees = User.query.filter_by(role=UserRole.EMPLOYEE, is_active=True).all()

    return jsonify({
        'employees': [employee.to_dict() for employee in employees]
    }), 200

@employees_bp.route('/', methods=['POST'])
@jwt_required()
def create_employee():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()

    if not data or 'username' not in data or 'email' not in data or 'password' not in data:
        return jsonify({'error': 'Missing required fields'}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400

    employee = User(
        username=data['username'],
        email=data['email'],
        role=UserRole.EMPLOYEE,
        phone=data.get('phone')
    )
    employee.set_password(data['password'])

    db.session.add(employee)
    db.session.commit()

    return jsonify({
        'message': 'Employee created successfully',
        'employee': employee.to_dict()
    }), 201

@employees_bp.route('/<int:employee_id>', methods=['PUT'])
@jwt_required()
def update_employee(employee_id):
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    employee = User.query.filter_by(id=employee_id, role=UserRole.EMPLOYEE).first()

    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    data = request.get_json()

    if 'username' in data:
        existing_user = User.query.filter_by(username=data['username']).first()
        if existing_user and existing_user.id != employee.id:
            return jsonify({'error': 'Username already exists'}), 400
        employee.username = data['username']

    if 'email' in data:
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user and existing_user.id != employee.id:
            return jsonify({'error': 'Email already exists'}), 400
        employee.email = data['email']

    if 'phone' in data:
        employee.phone = data['phone']

    if 'is_active' in data:
        employee.is_active = data['is_active']

    db.session.commit()

    return jsonify({
        'message': 'Employee updated successfully',
        'employee': employee.to_dict()
    }), 200

@employees_bp.route('/<int:employee_id>', methods=['DELETE'])
@jwt_required()
def deactivate_employee(employee_id):
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    employee = User.query.filter_by(id=employee_id, role=UserRole.EMPLOYEE).first()

    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    employee.is_active = False
    db.session.commit()

    return jsonify({'message': 'Employee deactivated successfully'}), 200

@employees_bp.route('/<int:employee_id>/appointments', methods=['GET'])
@jwt_required()
def get_employee_appointments(employee_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user or (user.role != UserRole.BOOKKEEPER and user.id != employee_id):
        return jsonify({'error': 'Unauthorized'}), 403

    employee = User.query.filter_by(id=employee_id, role=UserRole.EMPLOYEE).first()

    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    status_filter = request.args.get('status')
    date_filter = request.args.get('date')

    query = Appointment.query.filter_by(employee_id=employee_id)

    if status_filter:
        query = query.filter_by(status=status_filter)

    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            query = query.filter(db.func.date(Appointment.start_time) == filter_date)
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400

    appointments = query.order_by(Appointment.start_time).all()

    return jsonify({
        'appointments': [appointment.to_dict() for appointment in appointments]
    }), 200

@employees_bp.route('/available', methods=['GET'])
@jwt_required()
def get_available_employees():
    date_str = request.args.get('date')
    time_str = request.args.get('time')

    if not date_str or not time_str:
        return jsonify({'error': 'Date and time parameters required'}), 400

    try:
        appointment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        appointment_time = datetime.strptime(time_str, '%H:%M').time()
    except ValueError:
        return jsonify({'error': 'Invalid date or time format'}), 400

    available_employees = User.query.filter_by(role=UserRole.EMPLOYEE, is_active=True).all()

    available_list = []
    for employee in available_employees:
        schedule = EmployeeSchedule.query.filter_by(
            employee_id=employee.id,
            date=appointment_date,
            is_available=True
        ).first()

        if schedule and schedule.start_time <= appointment_time <= schedule.end_time:
            conflicting_appointment = Appointment.query.filter(
                Appointment.employee_id == employee.id,
                db.func.date(Appointment.start_time) == appointment_date,
                Appointment.start_time <= datetime.combine(appointment_date, appointment_time),
                Appointment.end_time > datetime.combine(appointment_date, appointment_time),
                Appointment.status.in_(['pending', 'confirmed'])
            ).first()

            if not conflicting_appointment:
                available_list.append(employee.to_dict())

    return jsonify({
        'available_employees': available_list
    }), 200