from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, UserRole, EmployeeSchedule, AppointmentType
from datetime import datetime, date, time, timedelta

schedules_bp = Blueprint('schedules', __name__)

def check_bookkeeper_permission():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    return user and user.role == UserRole.BOOKKEEPER

@schedules_bp.route('/employee/<int:employee_id>', methods=['GET'])
@jwt_required()
def get_employee_schedule(employee_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user or (user.role != UserRole.BOOKKEEPER and user.id != employee_id):
        return jsonify({'error': 'Unauthorized'}), 403

    employee = User.query.filter_by(id=employee_id, role=UserRole.EMPLOYEE).first()
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    query = EmployeeSchedule.query.filter_by(employee_id=employee_id)

    if start_date:
        try:
            start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
            query = query.filter(EmployeeSchedule.date >= start_date_obj)
        except ValueError:
            return jsonify({'error': 'Invalid start_date format. Use YYYY-MM-DD'}), 400

    if end_date:
        try:
            end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
            query = query.filter(EmployeeSchedule.date <= end_date_obj)
        except ValueError:
            return jsonify({'error': 'Invalid end_date format. Use YYYY-MM-DD'}), 400

    schedules = query.order_by(EmployeeSchedule.date).all()

    return jsonify({
        'schedules': [schedule.to_dict() for schedule in schedules]
    }), 200

@schedules_bp.route('/employee/<int:employee_id>', methods=['POST'])
@jwt_required()
def set_employee_schedule(employee_id):
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    employee = User.query.filter_by(id=employee_id, role=UserRole.EMPLOYEE).first()
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    data = request.get_json()

    required_fields = ['date', 'start_time', 'end_time']
    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields: date, start_time, end_time'}), 400

    try:
        schedule_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        start_time_obj = datetime.strptime(data['start_time'], '%H:%M').time()
        end_time_obj = datetime.strptime(data['end_time'], '%H:%M').time()
    except ValueError:
        return jsonify({'error': 'Invalid date or time format'}), 400

    if start_time_obj >= end_time_obj:
        return jsonify({'error': 'Start time must be before end time'}), 400

    existing_schedule = EmployeeSchedule.query.filter_by(
        employee_id=employee_id,
        date=schedule_date
    ).first()

    if existing_schedule:
        existing_schedule.start_time = start_time_obj
        existing_schedule.end_time = end_time_obj
        existing_schedule.is_available = data.get('is_available', True)
        existing_schedule.notes = data.get('notes', '')
        message = 'Schedule updated successfully'
    else:
        schedule = EmployeeSchedule(
            employee_id=employee_id,
            date=schedule_date,
            start_time=start_time_obj,
            end_time=end_time_obj,
            is_available=data.get('is_available', True),
            notes=data.get('notes', '')
        )
        db.session.add(schedule)
        message = 'Schedule created successfully'

    db.session.commit()

    updated_schedule = EmployeeSchedule.query.filter_by(
        employee_id=employee_id,
        date=schedule_date
    ).first()

    return jsonify({
        'message': message,
        'schedule': updated_schedule.to_dict()
    }), 201 if not existing_schedule else 200

@schedules_bp.route('/employee/<int:employee_id>/bulk', methods=['POST'])
@jwt_required()
def set_bulk_employee_schedule(employee_id):
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    employee = User.query.filter_by(id=employee_id, role=UserRole.EMPLOYEE).first()
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    data = request.get_json()

    required_fields = ['start_date', 'end_date', 'working_days', 'start_time', 'end_time']
    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400

    try:
        start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
        end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()
        start_time_obj = datetime.strptime(data['start_time'], '%H:%M').time()
        end_time_obj = datetime.strptime(data['end_time'], '%H:%M').time()
    except ValueError:
        return jsonify({'error': 'Invalid date or time format'}), 400

    if start_date > end_date:
        return jsonify({'error': 'Start date must be before or equal to end date'}), 400

    working_days = data['working_days']
    if not isinstance(working_days, list) or not all(day in range(7) for day in working_days):
        return jsonify({'error': 'Working days must be a list of integers 0-6 (Monday=0, Sunday=6)'}), 400

    created_schedules = []
    current_date = start_date

    while current_date <= end_date:
        if current_date.weekday() in working_days:
            existing_schedule = EmployeeSchedule.query.filter_by(
                employee_id=employee_id,
                date=current_date
            ).first()

            if existing_schedule:
                existing_schedule.start_time = start_time_obj
                existing_schedule.end_time = end_time_obj
                existing_schedule.is_available = data.get('is_available', True)
                existing_schedule.notes = data.get('notes', '')
            else:
                schedule = EmployeeSchedule(
                    employee_id=employee_id,
                    date=current_date,
                    start_time=start_time_obj,
                    end_time=end_time_obj,
                    is_available=data.get('is_available', True),
                    notes=data.get('notes', '')
                )
                db.session.add(schedule)
                created_schedules.append(current_date.isoformat())

        current_date += timedelta(days=1)

    db.session.commit()

    return jsonify({
        'message': f'Bulk schedule created for {len(created_schedules)} days',
        'created_dates': created_schedules
    }), 201

@schedules_bp.route('/employee/<int:employee_id>/date/<date_str>', methods=['DELETE'])
@jwt_required()
def mark_employee_unavailable(employee_id, date_str):
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    employee = User.query.filter_by(id=employee_id, role=UserRole.EMPLOYEE).first()
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    try:
        schedule_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400

    schedule = EmployeeSchedule.query.filter_by(
        employee_id=employee_id,
        date=schedule_date
    ).first()

    if schedule:
        schedule.is_available = False
        schedule.notes = request.get_json().get('notes', 'Marked unavailable') if request.get_json() else 'Marked unavailable'
        message = 'Employee marked as unavailable for this date'
    else:
        schedule = EmployeeSchedule(
            employee_id=employee_id,
            date=schedule_date,
            start_time=time(9, 0),
            end_time=time(17, 0),
            is_available=False,
            notes='Marked unavailable'
        )
        db.session.add(schedule)
        message = 'Day off created for employee'

    db.session.commit()

    return jsonify({
        'message': message,
        'schedule': schedule.to_dict()
    }), 200

@schedules_bp.route('/available-slots', methods=['GET'])
@jwt_required()
def get_available_slots():
    date_str = request.args.get('date')
    appointment_type_id = request.args.get('appointment_type_id')
    employee_id = request.args.get('employee_id')

    if not date_str or not appointment_type_id:
        return jsonify({'error': 'Date and appointment_type_id are required'}), 400

    try:
        requested_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400

    appointment_type = AppointmentType.query.filter_by(id=appointment_type_id, is_active=True).first()
    if not appointment_type:
        return jsonify({'error': 'Appointment type not found'}), 404

    employees_query = User.query.filter_by(role=UserRole.EMPLOYEE, is_active=True)
    if employee_id:
        employees_query = employees_query.filter_by(id=employee_id)

    employees = employees_query.all()
    available_slots = []

    for employee in employees:
        schedule = EmployeeSchedule.query.filter_by(
            employee_id=employee.id,
            date=requested_date,
            is_available=True
        ).first()

        if not schedule:
            continue

        start_datetime = datetime.combine(requested_date, schedule.start_time)
        end_datetime = datetime.combine(requested_date, schedule.end_time)

        current_time = start_datetime
        while current_time + timedelta(minutes=appointment_type.duration_minutes) <= end_datetime:
            slot_end = current_time + timedelta(minutes=appointment_type.duration_minutes)

            conflicting_appointment = db.session.query(db.exists().where(
                db.and_(
                    db.or_(
                        db.and_(
                            db.column('start_time') <= current_time,
                            db.column('end_time') > current_time
                        ),
                        db.and_(
                            db.column('start_time') < slot_end,
                            db.column('end_time') >= slot_end
                        ),
                        db.and_(
                            db.column('start_time') >= current_time,
                            db.column('end_time') <= slot_end
                        )
                    ),
                    db.column('employee_id') == employee.id,
                    db.column('status').in_(['pending', 'confirmed'])
                )
            )).scalar()

            if not conflicting_appointment:
                available_slots.append({
                    'employee': employee.to_dict(),
                    'start_time': current_time.isoformat(),
                    'end_time': slot_end.isoformat(),
                    'duration_minutes': appointment_type.duration_minutes
                })

            current_time += timedelta(minutes=30)

    return jsonify({
        'available_slots': available_slots,
        'date': date_str,
        'appointment_type': appointment_type.to_dict()
    }), 200