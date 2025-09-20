from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, UserRole, Appointment, AppointmentType, AppointmentStatus, EmployeeSchedule, Notification
from datetime import datetime, date, timedelta
from sqlalchemy import func, and_, or_

dashboard_bp = Blueprint('dashboard', __name__)

def check_bookkeeper_permission():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    return user and user.role == UserRole.BOOKKEEPER

@dashboard_bp.route('/customer', methods=['GET'])
@jwt_required()
def customer_dashboard():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user or user.role != UserRole.CUSTOMER:
        return jsonify({'error': 'Unauthorized'}), 403

    today = date.today()

    upcoming_appointments = Appointment.query.filter(
        Appointment.customer_id == user_id,
        Appointment.start_time >= datetime.now(),
        Appointment.status.in_([AppointmentStatus.CONFIRMED, AppointmentStatus.PENDING])
    ).order_by(Appointment.start_time).limit(5).all()

    past_appointments_count = Appointment.query.filter(
        Appointment.customer_id == user_id,
        Appointment.start_time < datetime.now(),
        Appointment.status == AppointmentStatus.COMPLETED
    ).count()

    pending_appointments_count = Appointment.query.filter(
        Appointment.customer_id == user_id,
        Appointment.status == AppointmentStatus.PENDING
    ).count()

    unread_notifications = Notification.query.filter_by(
        user_id=user_id,
        is_read=False
    ).count()

    next_appointment = Appointment.query.filter(
        Appointment.customer_id == user_id,
        Appointment.start_time >= datetime.now(),
        Appointment.status.in_([AppointmentStatus.CONFIRMED, AppointmentStatus.PENDING])
    ).order_by(Appointment.start_time).first()

    favorite_appointment_types = db.session.query(
        AppointmentType.id,
        AppointmentType.name,
        AppointmentType.duration_minutes,
        AppointmentType.price,
        func.count(Appointment.id).label('booking_count')
    ).join(
        Appointment, AppointmentType.id == Appointment.appointment_type_id
    ).filter(
        Appointment.customer_id == user_id
    ).group_by(
        AppointmentType.id
    ).order_by(
        func.count(Appointment.id).desc()
    ).limit(3).all()

    return jsonify({
        'user': user.to_dict(),
        'stats': {
            'upcoming_appointments': len(upcoming_appointments),
            'past_appointments': past_appointments_count,
            'pending_appointments': pending_appointments_count,
            'unread_notifications': unread_notifications
        },
        'upcoming_appointments': [apt.to_dict() for apt in upcoming_appointments],
        'next_appointment': next_appointment.to_dict() if next_appointment else None,
        'favorite_appointment_types': [
            {
                'id': apt.id,
                'name': apt.name,
                'duration_minutes': apt.duration_minutes,
                'price': apt.price,
                'booking_count': apt.booking_count
            } for apt in favorite_appointment_types
        ]
    }), 200

@dashboard_bp.route('/employee', methods=['GET'])
@jwt_required()
def employee_dashboard():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user or user.role != UserRole.EMPLOYEE:
        return jsonify({'error': 'Unauthorized'}), 403

    today = date.today()

    today_appointments = Appointment.query.filter(
        Appointment.employee_id == user_id,
        func.date(Appointment.start_time) == today,
        Appointment.status.in_([AppointmentStatus.CONFIRMED, AppointmentStatus.PENDING])
    ).order_by(Appointment.start_time).all()

    upcoming_appointments = Appointment.query.filter(
        Appointment.employee_id == user_id,
        Appointment.start_time >= datetime.now(),
        Appointment.status.in_([AppointmentStatus.CONFIRMED, AppointmentStatus.PENDING])
    ).order_by(Appointment.start_time).limit(10).all()

    pending_appointments_count = Appointment.query.filter(
        Appointment.employee_id == user_id,
        Appointment.status == AppointmentStatus.PENDING
    ).count()

    completed_today = Appointment.query.filter(
        Appointment.employee_id == user_id,
        func.date(Appointment.start_time) == today,
        Appointment.status == AppointmentStatus.COMPLETED
    ).count()

    unread_notifications = Notification.query.filter_by(
        user_id=user_id,
        is_read=False
    ).count()

    next_appointment = Appointment.query.filter(
        Appointment.employee_id == user_id,
        Appointment.start_time >= datetime.now(),
        Appointment.status.in_([AppointmentStatus.CONFIRMED, AppointmentStatus.PENDING])
    ).order_by(Appointment.start_time).first()

    schedule_today = EmployeeSchedule.query.filter_by(
        employee_id=user_id,
        date=today
    ).first()

    return jsonify({
        'user': user.to_dict(),
        'stats': {
            'todays_appointments': len(today_appointments),
            'upcoming_appointments': len(upcoming_appointments),
            'pending_appointments': pending_appointments_count,
            'completed_today': completed_today,
            'unread_notifications': unread_notifications
        },
        'todays_appointments': [apt.to_dict() for apt in today_appointments],
        'upcoming_appointments': [apt.to_dict() for apt in upcoming_appointments],
        'next_appointment': next_appointment.to_dict() if next_appointment else None,
        'schedule_today': schedule_today.to_dict() if schedule_today else None
    }), 200

@dashboard_bp.route('/bookkeeper', methods=['GET'])
@jwt_required()
def bookkeeper_dashboard():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    today = date.today()
    this_week_start = today - timedelta(days=today.weekday())
    this_month_start = today.replace(day=1)

    todays_appointments = Appointment.query.filter(
        func.date(Appointment.start_time) == today,
        Appointment.status.in_([AppointmentStatus.CONFIRMED, AppointmentStatus.PENDING])
    ).order_by(Appointment.start_time).all()

    pending_appointments = Appointment.query.filter(
        Appointment.status == AppointmentStatus.PENDING
    ).order_by(Appointment.created_at.desc()).limit(10).all()

    total_customers = User.query.filter_by(role=UserRole.CUSTOMER, is_active=True).count()
    total_employees = User.query.filter_by(role=UserRole.EMPLOYEE, is_active=True).count()

    appointments_this_week = Appointment.query.filter(
        Appointment.start_time >= this_week_start,
        Appointment.start_time < this_week_start + timedelta(days=7)
    ).count()

    appointments_this_month = Appointment.query.filter(
        Appointment.start_time >= this_month_start,
        Appointment.start_time < this_month_start + timedelta(days=32)
    ).count()

    revenue_this_month = db.session.query(
        func.sum(AppointmentType.price)
    ).join(
        Appointment, AppointmentType.id == Appointment.appointment_type_id
    ).filter(
        Appointment.start_time >= this_month_start,
        Appointment.status == AppointmentStatus.COMPLETED
    ).scalar() or 0

    popular_appointment_types = db.session.query(
        AppointmentType.id,
        AppointmentType.name,
        AppointmentType.duration_minutes,
        AppointmentType.price,
        func.count(Appointment.id).label('booking_count')
    ).join(
        Appointment, AppointmentType.id == Appointment.appointment_type_id
    ).filter(
        Appointment.start_time >= this_month_start
    ).group_by(
        AppointmentType.id
    ).order_by(
        func.count(Appointment.id).desc()
    ).limit(5).all()

    employee_performance = db.session.query(
        User.id,
        User.username,
        func.count(Appointment.id).label('appointments_count'),
        func.avg(AppointmentType.price).label('avg_appointment_value')
    ).join(
        Appointment, User.id == Appointment.employee_id
    ).join(
        AppointmentType, Appointment.appointment_type_id == AppointmentType.id
    ).filter(
        User.role == UserRole.EMPLOYEE,
        Appointment.start_time >= this_month_start,
        Appointment.status == AppointmentStatus.COMPLETED
    ).group_by(
        User.id
    ).order_by(
        func.count(Appointment.id).desc()
    ).all()

    recent_customers = User.query.filter_by(
        role=UserRole.CUSTOMER
    ).order_by(User.created_at.desc()).limit(5).all()

    appointment_status_stats = db.session.query(
        Appointment.status,
        func.count(Appointment.id).label('count')
    ).filter(
        Appointment.start_time >= this_month_start
    ).group_by(
        Appointment.status
    ).all()

    return jsonify({
        'stats': {
            'todays_appointments': len(todays_appointments),
            'pending_appointments': len(pending_appointments),
            'total_customers': total_customers,
            'total_employees': total_employees,
            'appointments_this_week': appointments_this_week,
            'appointments_this_month': appointments_this_month,
            'revenue_this_month': float(revenue_this_month)
        },
        'todays_appointments': [apt.to_dict() for apt in todays_appointments],
        'pending_appointments': [apt.to_dict() for apt in pending_appointments],
        'popular_appointment_types': [
            {
                'id': apt.id,
                'name': apt.name,
                'duration_minutes': apt.duration_minutes,
                'price': apt.price,
                'booking_count': apt.booking_count
            } for apt in popular_appointment_types
        ],
        'employee_performance': [
            {
                'employee_id': emp.id,
                'employee_name': emp.username,
                'appointments_count': emp.appointments_count,
                'avg_appointment_value': float(emp.avg_appointment_value or 0)
            } for emp in employee_performance
        ],
        'recent_customers': [customer.to_dict() for customer in recent_customers],
        'appointment_status_stats': {
            status.name: count for status, count in appointment_status_stats
        }
    }), 200

@dashboard_bp.route('/analytics/revenue', methods=['GET'])
@jwt_required()
def revenue_analytics():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    period = request.args.get('period', 'month')

    if period == 'week':
        start_date = date.today() - timedelta(days=7)
    elif period == 'month':
        start_date = date.today().replace(day=1)
    elif period == 'year':
        start_date = date.today().replace(month=1, day=1)
    else:
        try:
            start_date = datetime.strptime(request.args.get('start_date'), '%Y-%m-%d').date()
        except:
            start_date = date.today().replace(day=1)

    revenue_by_type = db.session.query(
        AppointmentType.name,
        AppointmentType.price,
        func.count(Appointment.id).label('bookings'),
        func.sum(AppointmentType.price).label('total_revenue')
    ).join(
        Appointment, AppointmentType.id == Appointment.appointment_type_id
    ).filter(
        Appointment.start_time >= start_date,
        Appointment.status == AppointmentStatus.COMPLETED
    ).group_by(
        AppointmentType.id
    ).order_by(
        func.sum(AppointmentType.price).desc()
    ).all()

    revenue_by_employee = db.session.query(
        User.username,
        func.count(Appointment.id).label('completed_appointments'),
        func.sum(AppointmentType.price).label('total_revenue')
    ).join(
        Appointment, User.id == Appointment.employee_id
    ).join(
        AppointmentType, Appointment.appointment_type_id == AppointmentType.id
    ).filter(
        Appointment.start_time >= start_date,
        Appointment.status == AppointmentStatus.COMPLETED
    ).group_by(
        User.id
    ).order_by(
        func.sum(AppointmentType.price).desc()
    ).all()

    total_revenue = sum(item.total_revenue for item in revenue_by_type)
    total_bookings = sum(item.bookings for item in revenue_by_type)

    return jsonify({
        'period': period,
        'start_date': start_date.isoformat(),
        'summary': {
            'total_revenue': float(total_revenue),
            'total_bookings': total_bookings,
            'average_booking_value': float(total_revenue / total_bookings) if total_bookings > 0 else 0
        },
        'revenue_by_type': [
            {
                'appointment_type': item.name,
                'price_per_booking': float(item.price),
                'bookings': item.bookings,
                'total_revenue': float(item.total_revenue)
            } for item in revenue_by_type
        ],
        'revenue_by_employee': [
            {
                'employee_name': item.username,
                'completed_appointments': item.completed_appointments,
                'total_revenue': float(item.total_revenue)
            } for item in revenue_by_employee
        ]
    }), 200

@dashboard_bp.route('/analytics/bookings', methods=['GET'])
@jwt_required()
def booking_analytics():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    period = request.args.get('period', 'month')

    if period == 'week':
        start_date = date.today() - timedelta(days=7)
        date_format = '%Y-%m-%d'
        date_trunc = func.date(Appointment.start_time)
    elif period == 'month':
        start_date = date.today().replace(day=1)
        date_format = '%Y-%m-%d'
        date_trunc = func.date(Appointment.start_time)
    elif period == 'year':
        start_date = date.today().replace(month=1, day=1)
        date_format = '%Y-%m'
        date_trunc = func.strftime('%Y-%m', Appointment.start_time)
    else:
        start_date = date.today().replace(day=1)
        date_format = '%Y-%m-%d'
        date_trunc = func.date(Appointment.start_time)

    bookings_over_time = db.session.query(
        date_trunc.label('date'),
        func.count(Appointment.id).label('booking_count')
    ).filter(
        Appointment.start_time >= start_date
    ).group_by(
        date_trunc
    ).order_by(
        date_trunc
    ).all()

    bookings_by_status = db.session.query(
        Appointment.status,
        func.count(Appointment.id).label('count')
    ).filter(
        Appointment.start_time >= start_date
    ).group_by(
        Appointment.status
    ).all()

    peak_hours = db.session.query(
        func.strftime('%H', Appointment.start_time).label('hour'),
        func.count(Appointment.id).label('booking_count')
    ).filter(
        Appointment.start_time >= start_date
    ).group_by(
        func.strftime('%H', Appointment.start_time)
    ).order_by(
        func.count(Appointment.id).desc()
    ).all()

    return jsonify({
        'period': period,
        'start_date': start_date.isoformat(),
        'bookings_over_time': [
            {
                'date': str(item.date),
                'booking_count': item.booking_count
            } for item in bookings_over_time
        ],
        'bookings_by_status': {
            status.name: count for status, count in bookings_by_status
        },
        'peak_hours': [
            {
                'hour': f"{item.hour}:00",
                'booking_count': item.booking_count
            } for item in peak_hours
        ]
    }), 200