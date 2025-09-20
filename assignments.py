from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, UserRole, Appointment, AppointmentStatus, Notification, EmployeeSchedule
from datetime import datetime, timedelta
from sqlalchemy import func

assignments_bp = Blueprint('assignments', __name__)

def check_bookkeeper_permission():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    return user and user.role == UserRole.BOOKKEEPER

def create_notification(user_id, title, message, notification_type='assignment'):
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type
    )
    db.session.add(notification)

@assignments_bp.route('/assign', methods=['POST'])
@jwt_required()
def assign_appointment():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()

    required_fields = ['appointment_id', 'employee_id']
    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields: appointment_id, employee_id'}), 400

    appointment = Appointment.query.get(data['appointment_id'])
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404

    new_employee = User.query.filter_by(id=data['employee_id'], role=UserRole.EMPLOYEE, is_active=True).first()
    if not new_employee:
        return jsonify({'error': 'Employee not found or inactive'}), 404

    old_employee_id = appointment.employee_id
    old_employee = User.query.get(old_employee_id) if old_employee_id else None

    conflicting_appointment = Appointment.query.filter(
        Appointment.employee_id == data['employee_id'],
        Appointment.id != appointment.id,
        Appointment.start_time < appointment.end_time,
        Appointment.end_time > appointment.start_time,
        Appointment.status.in_([AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED])
    ).first()

    if conflicting_appointment:
        return jsonify({'error': 'Employee has a conflicting appointment at this time'}), 409

    schedule = EmployeeSchedule.query.filter_by(
        employee_id=data['employee_id'],
        date=appointment.start_time.date(),
        is_available=True
    ).first()

    if not schedule:
        return jsonify({'error': 'Employee is not available on this date'}), 409

    appointment_time = appointment.start_time.time()
    if not (schedule.start_time <= appointment_time <= schedule.end_time):
        return jsonify({'error': 'Appointment time is outside employee working hours'}), 409

    appointment.employee_id = data['employee_id']
    appointment.updated_at = datetime.utcnow()

    if 'notes' in data:
        appointment.notes = data['notes']

    db.session.commit()

    create_notification(
        data['employee_id'],
        'New Appointment Assigned',
        f'You have been assigned a {appointment.appointment_type.name} appointment on {appointment.start_time.strftime("%Y-%m-%d %H:%M")}'
    )

    create_notification(
        appointment.customer_id,
        'Appointment Updated',
        f'Your {appointment.appointment_type.name} appointment has been assigned to {new_employee.username}'
    )

    if old_employee and old_employee_id != data['employee_id']:
        create_notification(
            old_employee_id,
            'Appointment Reassigned',
            f'Your {appointment.appointment_type.name} appointment on {appointment.start_time.strftime("%Y-%m-%d %H:%M")} has been reassigned'
        )

    db.session.commit()

    return jsonify({
        'message': 'Appointment assigned successfully',
        'appointment': appointment.to_dict(),
        'previous_employee': old_employee.to_dict() if old_employee else None,
        'new_employee': new_employee.to_dict()
    }), 200

@assignments_bp.route('/reassign', methods=['PATCH'])
@jwt_required()
def reassign_appointment():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()

    required_fields = ['appointment_id', 'new_employee_id']
    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields: appointment_id, new_employee_id'}), 400

    appointment = Appointment.query.get(data['appointment_id'])
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404

    new_employee = User.query.filter_by(id=data['new_employee_id'], role=UserRole.EMPLOYEE, is_active=True).first()
    if not new_employee:
        return jsonify({'error': 'New employee not found or inactive'}), 404

    old_employee = User.query.get(appointment.employee_id)

    if appointment.employee_id == data['new_employee_id']:
        return jsonify({'error': 'Appointment is already assigned to this employee'}), 400

    conflicting_appointment = Appointment.query.filter(
        Appointment.employee_id == data['new_employee_id'],
        Appointment.id != appointment.id,
        Appointment.start_time < appointment.end_time,
        Appointment.end_time > appointment.start_time,
        Appointment.status.in_([AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED])
    ).first()

    if conflicting_appointment:
        return jsonify({'error': 'New employee has a conflicting appointment'}), 409

    schedule = EmployeeSchedule.query.filter_by(
        employee_id=data['new_employee_id'],
        date=appointment.start_time.date(),
        is_available=True
    ).first()

    if not schedule:
        return jsonify({'error': 'New employee is not available on this date'}), 409

    appointment_time = appointment.start_time.time()
    if not (schedule.start_time <= appointment_time <= schedule.end_time):
        return jsonify({'error': 'Appointment time is outside new employee working hours'}), 409

    appointment.employee_id = data['new_employee_id']
    appointment.updated_at = datetime.utcnow()

    if 'reason' in data:
        appointment.notes = (appointment.notes or '') + f"\nReassigned: {data['reason']}"

    db.session.commit()

    create_notification(
        data['new_employee_id'],
        'Appointment Assigned',
        f'You have been assigned a {appointment.appointment_type.name} appointment on {appointment.start_time.strftime("%Y-%m-%d %H:%M")}'
    )

    create_notification(
        appointment.customer_id,
        'Appointment Reassigned',
        f'Your {appointment.appointment_type.name} appointment has been reassigned to {new_employee.username}'
    )

    if old_employee:
        create_notification(
            old_employee.id,
            'Appointment Reassigned',
            f'Your {appointment.appointment_type.name} appointment on {appointment.start_time.strftime("%Y-%m-%d %H:%M")} has been reassigned to {new_employee.username}'
        )

    db.session.commit()

    return jsonify({
        'message': 'Appointment reassigned successfully',
        'appointment': appointment.to_dict(),
        'previous_employee': old_employee.to_dict() if old_employee else None,
        'new_employee': new_employee.to_dict()
    }), 200

@assignments_bp.route('/bulk-assign', methods=['POST'])
@jwt_required()
def bulk_assign_appointments():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()

    required_fields = ['appointment_ids', 'employee_id']
    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields: appointment_ids (array), employee_id'}), 400

    employee = User.query.filter_by(id=data['employee_id'], role=UserRole.EMPLOYEE, is_active=True).first()
    if not employee:
        return jsonify({'error': 'Employee not found or inactive'}), 404

    appointments = Appointment.query.filter(Appointment.id.in_(data['appointment_ids'])).all()

    if len(appointments) != len(data['appointment_ids']):
        return jsonify({'error': 'Some appointments not found'}), 404

    conflicts = []
    successful_assignments = []

    for appointment in appointments:
        conflicting_appointment = Appointment.query.filter(
            Appointment.employee_id == data['employee_id'],
            Appointment.id != appointment.id,
            Appointment.start_time < appointment.end_time,
            Appointment.end_time > appointment.start_time,
            Appointment.status.in_([AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED])
        ).first()

        schedule = EmployeeSchedule.query.filter_by(
            employee_id=data['employee_id'],
            date=appointment.start_time.date(),
            is_available=True
        ).first()

        appointment_time = appointment.start_time.time()
        schedule_conflict = not schedule or not (schedule.start_time <= appointment_time <= schedule.end_time)

        if conflicting_appointment or schedule_conflict:
            conflicts.append({
                'appointment_id': appointment.id,
                'appointment_time': appointment.start_time.isoformat(),
                'reason': 'Time conflict' if conflicting_appointment else 'Outside working hours'
            })
        else:
            old_employee_id = appointment.employee_id
            appointment.employee_id = data['employee_id']
            appointment.updated_at = datetime.utcnow()

            create_notification(
                data['employee_id'],
                'Multiple Appointments Assigned',
                f'You have been assigned {len([a for a in appointments if a.id not in [c["appointment_id"] for c in conflicts]])} new appointments'
            )

            create_notification(
                appointment.customer_id,
                'Appointment Updated',
                f'Your {appointment.appointment_type.name} appointment has been assigned to {employee.username}'
            )

            successful_assignments.append(appointment.id)

    db.session.commit()

    return jsonify({
        'message': f'Bulk assignment completed. {len(successful_assignments)} successful, {len(conflicts)} conflicts',
        'successful_assignments': successful_assignments,
        'conflicts': conflicts,
        'employee': employee.to_dict()
    }), 200 if not conflicts else 207

@assignments_bp.route('/unassigned', methods=['GET'])
@jwt_required()
def get_unassigned_appointments():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    unassigned_appointments = Appointment.query.filter(
        Appointment.employee_id.is_(None),
        Appointment.status == AppointmentStatus.PENDING
    ).order_by(Appointment.created_at.desc()).all()

    return jsonify({
        'unassigned_appointments': [appointment.to_dict() for appointment in unassigned_appointments],
        'count': len(unassigned_appointments)
    }), 200

@assignments_bp.route('/employee/<int:employee_id>/workload', methods=['GET'])
@jwt_required()
def get_employee_workload(employee_id):
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    employee = User.query.filter_by(id=employee_id, role=UserRole.EMPLOYEE).first()
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404

    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    if not start_date:
        start_date = datetime.now().date()
    else:
        try:
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Invalid start_date format. Use YYYY-MM-DD'}), 400

    if not end_date:
        end_date = start_date + timedelta(days=7)
    else:
        try:
            end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Invalid end_date format. Use YYYY-MM-DD'}), 400

    appointments = Appointment.query.filter(
        Appointment.employee_id == employee_id,
        func.date(Appointment.start_time) >= start_date,
        func.date(Appointment.start_time) <= end_date,
        Appointment.status.in_([AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED])
    ).order_by(Appointment.start_time).all()

    schedules = EmployeeSchedule.query.filter(
        EmployeeSchedule.employee_id == employee_id,
        EmployeeSchedule.date >= start_date,
        EmployeeSchedule.date <= end_date
    ).all()

    total_scheduled_hours = 0
    total_available_hours = 0

    for schedule in schedules:
        if schedule.is_available:
            start_datetime = datetime.combine(schedule.date, schedule.start_time)
            end_datetime = datetime.combine(schedule.date, schedule.end_time)
            available_hours = (end_datetime - start_datetime).total_seconds() / 3600
            total_available_hours += available_hours

    for appointment in appointments:
        appointment_hours = (appointment.end_time - appointment.start_time).total_seconds() / 3600
        total_scheduled_hours += appointment_hours

    utilization_rate = (total_scheduled_hours / total_available_hours * 100) if total_available_hours > 0 else 0

    workload_by_date = {}
    current_date = start_date
    while current_date <= end_date:
        date_str = current_date.isoformat()
        date_appointments = [apt for apt in appointments if apt.start_time.date() == current_date]
        date_schedule = next((s for s in schedules if s.date == current_date), None)

        if date_schedule and date_schedule.is_available:
            available_hours = (datetime.combine(current_date, date_schedule.end_time) -
                             datetime.combine(current_date, date_schedule.start_time)).total_seconds() / 3600
        else:
            available_hours = 0

        scheduled_hours = sum((apt.end_time - apt.start_time).total_seconds() / 3600 for apt in date_appointments)

        workload_by_date[date_str] = {
            'date': date_str,
            'appointments_count': len(date_appointments),
            'scheduled_hours': scheduled_hours,
            'available_hours': available_hours,
            'utilization_rate': (scheduled_hours / available_hours * 100) if available_hours > 0 else 0,
            'appointments': [apt.to_dict() for apt in date_appointments]
        }

        current_date += timedelta(days=1)

    return jsonify({
        'employee': employee.to_dict(),
        'period': {
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat()
        },
        'summary': {
            'total_appointments': len(appointments),
            'total_scheduled_hours': total_scheduled_hours,
            'total_available_hours': total_available_hours,
            'utilization_rate': round(utilization_rate, 2)
        },
        'workload_by_date': workload_by_date
    }), 200

@assignments_bp.route('/optimal-assignment', methods=['POST'])
@jwt_required()
def suggest_optimal_assignment():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()

    if not data or 'appointment_id' not in data:
        return jsonify({'error': 'appointment_id is required'}), 400

    appointment = Appointment.query.get(data['appointment_id'])
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404

    available_employees = User.query.filter_by(role=UserRole.EMPLOYEE, is_active=True).all()

    suggestions = []

    for employee in available_employees:
        conflicting_appointment = Appointment.query.filter(
            Appointment.employee_id == employee.id,
            Appointment.start_time < appointment.end_time,
            Appointment.end_time > appointment.start_time,
            Appointment.status.in_([AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED])
        ).first()

        schedule = EmployeeSchedule.query.filter_by(
            employee_id=employee.id,
            date=appointment.start_time.date(),
            is_available=True
        ).first()

        is_available = True
        reasons = []

        if conflicting_appointment:
            is_available = False
            reasons.append('Has conflicting appointment')

        if not schedule:
            is_available = False
            reasons.append('Not scheduled to work this day')
        else:
            appointment_time = appointment.start_time.time()
            if not (schedule.start_time <= appointment_time <= schedule.end_time):
                is_available = False
                reasons.append('Outside working hours')

        if is_available:
            current_workload = Appointment.query.filter(
                Appointment.employee_id == employee.id,
                func.date(Appointment.start_time) == appointment.start_time.date(),
                Appointment.status.in_([AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED])
            ).count()

            suggestions.append({
                'employee': employee.to_dict(),
                'available': True,
                'current_workload': current_workload,
                'reasons': ['Available'],
                'priority_score': 10 - current_workload
            })
        else:
            suggestions.append({
                'employee': employee.to_dict(),
                'available': False,
                'current_workload': 0,
                'reasons': reasons,
                'priority_score': 0
            })

    suggestions.sort(key=lambda x: x['priority_score'], reverse=True)

    return jsonify({
        'appointment': appointment.to_dict(),
        'suggestions': suggestions,
        'available_employees_count': len([s for s in suggestions if s['available']]),
        'best_suggestion': suggestions[0] if suggestions and suggestions[0]['available'] else None
    }), 200