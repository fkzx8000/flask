from flask import Blueprint, request, jsonify, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Appointment, AppointmentStatus
from datetime import datetime, timedelta
import uuid

calendar_bp = Blueprint('calendar', __name__)

def generate_ical_event(appointment):
    """Generate iCal format for appointment"""
    start_time = appointment.start_time.strftime('%Y%m%dT%H%M%S')
    end_time = appointment.end_time.strftime('%Y%m%dT%H%M%S')
    created_time = appointment.created_at.strftime('%Y%m%dT%H%M%SZ')

    ical_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Cover Designer Scheduler//EN
BEGIN:VEVENT
UID:{uuid.uuid4()}@coverdesigner.com
DTSTART:{start_time}
DTEND:{end_time}
DTSTAMP:{created_time}
SUMMARY:{appointment.appointment_type.name}
DESCRIPTION:Appointment with {appointment.employee.username}\\nType: {appointment.appointment_type.name}\\nDuration: {appointment.appointment_type.duration_minutes} minutes\\nNotes: {appointment.customer_notes or 'No notes'}
LOCATION:Cover Designer Studio
STATUS:CONFIRMED
BEGIN:VALARM
TRIGGER:-PT24H
ACTION:EMAIL
SUMMARY:Reminder: {appointment.appointment_type.name} tomorrow
DESCRIPTION:Don't forget your appointment tomorrow at {appointment.start_time.strftime('%H:%M')}
END:VALARM
BEGIN:VALARM
TRIGGER:-PT1H
ACTION:DISPLAY
DESCRIPTION:Your appointment starts in 1 hour
END:VALARM
END:VEVENT
END:VCALENDAR"""

    return ical_content

@calendar_bp.route('/appointment/<int:appointment_id>/ical', methods=['GET'])
@jwt_required()
def download_ical(appointment_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404

    if user.role.value == 'customer' and appointment.customer_id != user_id:
        return jsonify({'error': 'Unauthorized'}), 403

    if user.role.value == 'employee' and appointment.employee_id != user_id:
        return jsonify({'error': 'Unauthorized'}), 403

    ical_content = generate_ical_event(appointment)

    response = make_response(ical_content)
    response.headers['Content-Type'] = 'text/calendar'
    response.headers['Content-Disposition'] = f'attachment; filename=appointment_{appointment_id}.ics'

    return response

@calendar_bp.route('/user/calendar/export', methods=['GET'])
@jwt_required()
def export_user_calendar():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    if user.role.value == 'customer':
        query = Appointment.query.filter_by(customer_id=user_id)
    elif user.role.value == 'employee':
        query = Appointment.query.filter_by(employee_id=user_id)
    else:
        query = Appointment.query

    if start_date:
        try:
            start_date_obj = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(Appointment.start_time >= start_date_obj)
        except ValueError:
            return jsonify({'error': 'Invalid start_date format. Use YYYY-MM-DD'}), 400

    if end_date:
        try:
            end_date_obj = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
            query = query.filter(Appointment.start_time < end_date_obj)
        except ValueError:
            return jsonify({'error': 'Invalid end_date format. Use YYYY-MM-DD'}), 400

    appointments = query.filter(
        Appointment.status.in_([AppointmentStatus.CONFIRMED, AppointmentStatus.PENDING])
    ).all()

    ical_content = "BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//Cover Designer Scheduler//EN\n"

    for appointment in appointments:
        start_time = appointment.start_time.strftime('%Y%m%dT%H%M%S')
        end_time = appointment.end_time.strftime('%Y%m%dT%H%M%S')
        created_time = appointment.created_at.strftime('%Y%m%dT%H%M%SZ')

        if user.role.value == 'customer':
            summary = f"{appointment.appointment_type.name} with {appointment.employee.username}"
            description = f"Appointment Type: {appointment.appointment_type.name}\\nEmployee: {appointment.employee.username}\\nDuration: {appointment.appointment_type.duration_minutes} minutes"
        else:
            summary = f"{appointment.appointment_type.name} - {appointment.customer.username}"
            description = f"Customer: {appointment.customer.username}\\nType: {appointment.appointment_type.name}\\nDuration: {appointment.appointment_type.duration_minutes} minutes"

        if appointment.customer_notes:
            description += f"\\nNotes: {appointment.customer_notes}"

        ical_content += f"""BEGIN:VEVENT
UID:{uuid.uuid4()}@coverdesigner.com
DTSTART:{start_time}
DTEND:{end_time}
DTSTAMP:{created_time}
SUMMARY:{summary}
DESCRIPTION:{description}
LOCATION:Cover Designer Studio
STATUS:{"CONFIRMED" if appointment.status == AppointmentStatus.CONFIRMED else "TENTATIVE"}
BEGIN:VALARM
TRIGGER:-PT24H
ACTION:EMAIL
SUMMARY:Reminder: {summary} tomorrow
DESCRIPTION:Don't forget your appointment tomorrow at {appointment.start_time.strftime('%H:%M')}
END:VALARM
END:VEVENT
"""

    ical_content += "END:VCALENDAR"

    response = make_response(ical_content)
    response.headers['Content-Type'] = 'text/calendar'
    response.headers['Content-Disposition'] = f'attachment; filename={user.username}_calendar.ics'

    return response

@calendar_bp.route('/google-calendar-url/<int:appointment_id>', methods=['GET'])
@jwt_required()
def get_google_calendar_url(appointment_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404

    if user.role.value == 'customer' and appointment.customer_id != user_id:
        return jsonify({'error': 'Unauthorized'}), 403

    if user.role.value == 'employee' and appointment.employee_id != user_id:
        return jsonify({'error': 'Unauthorized'}), 403

    start_time = appointment.start_time.strftime('%Y%m%dT%H%M%S')
    end_time = appointment.end_time.strftime('%Y%m%dT%H%M%S')

    title = f"{appointment.appointment_type.name}"
    if user.role.value == 'customer':
        title += f" with {appointment.employee.username}"
    else:
        title += f" - {appointment.customer.username}"

    description = f"Appointment Type: {appointment.appointment_type.name}\\nDuration: {appointment.appointment_type.duration_minutes} minutes"
    if appointment.customer_notes:
        description += f"\\nNotes: {appointment.customer_notes}"

    location = "Cover Designer Studio"

    google_url = f"https://calendar.google.com/calendar/render?action=TEMPLATE&text={title}&dates={start_time}/{end_time}&details={description}&location={location}"

    return jsonify({
        'google_calendar_url': google_url,
        'appointment': appointment.to_dict()
    }), 200

@calendar_bp.route('/outlook-calendar-url/<int:appointment_id>', methods=['GET'])
@jwt_required()
def get_outlook_calendar_url(appointment_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404

    if user.role.value == 'customer' and appointment.customer_id != user_id:
        return jsonify({'error': 'Unauthorized'}), 403

    if user.role.value == 'employee' and appointment.employee_id != user_id:
        return jsonify({'error': 'Unauthorized'}), 403

    start_time = appointment.start_time.strftime('%Y-%m-%dT%H:%M:%S')
    end_time = appointment.end_time.strftime('%Y-%m-%dT%H:%M:%S')

    title = f"{appointment.appointment_type.name}"
    if user.role.value == 'customer':
        title += f" with {appointment.employee.username}"
    else:
        title += f" - {appointment.customer.username}"

    body = f"Appointment Type: {appointment.appointment_type.name}\\nDuration: {appointment.appointment_type.duration_minutes} minutes"
    if appointment.customer_notes:
        body += f"\\nNotes: {appointment.customer_notes}"

    location = "Cover Designer Studio"

    outlook_url = f"https://outlook.live.com/calendar/0/deeplink/compose?subject={title}&startdt={start_time}&enddt={end_time}&body={body}&location={location}"

    return jsonify({
        'outlook_calendar_url': outlook_url,
        'appointment': appointment.to_dict()
    }), 200

@calendar_bp.route('/calendar-feed/<string:user_token>', methods=['GET'])
def get_calendar_feed(user_token):
    """Public calendar feed for external calendar applications"""
    try:
        import base64
        import json
        decoded_token = base64.b64decode(user_token).decode('utf-8')
        token_data = json.loads(decoded_token)
        user_id = token_data['user_id']
    except:
        return jsonify({'error': 'Invalid calendar token'}), 400

    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    if user.role.value == 'customer':
        appointments = Appointment.query.filter_by(customer_id=user_id).filter(
            Appointment.status.in_([AppointmentStatus.CONFIRMED, AppointmentStatus.PENDING])
        ).all()
    elif user.role.value == 'employee':
        appointments = Appointment.query.filter_by(employee_id=user_id).filter(
            Appointment.status.in_([AppointmentStatus.CONFIRMED, AppointmentStatus.PENDING])
        ).all()
    else:
        return jsonify({'error': 'Invalid user role for calendar feed'}), 403

    ical_content = "BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//Cover Designer Scheduler//EN\nCALSCALE:GREGORIAN\nMETHOD:PUBLISH\n"

    for appointment in appointments:
        start_time = appointment.start_time.strftime('%Y%m%dT%H%M%S')
        end_time = appointment.end_time.strftime('%Y%m%dT%H%M%S')
        created_time = appointment.created_at.strftime('%Y%m%dT%H%M%SZ')
        updated_time = appointment.updated_at.strftime('%Y%m%dT%H%M%SZ')

        if user.role.value == 'customer':
            summary = f"{appointment.appointment_type.name} with {appointment.employee.username}"
        else:
            summary = f"{appointment.appointment_type.name} - {appointment.customer.username}"

        ical_content += f"""BEGIN:VEVENT
UID:appointment-{appointment.id}@coverdesigner.com
DTSTART:{start_time}
DTEND:{end_time}
DTSTAMP:{created_time}
LAST-MODIFIED:{updated_time}
SUMMARY:{summary}
DESCRIPTION:{appointment.appointment_type.description or ''}
LOCATION:Cover Designer Studio
STATUS:{"CONFIRMED" if appointment.status == AppointmentStatus.CONFIRMED else "TENTATIVE"}
END:VEVENT
"""

    ical_content += "END:VCALENDAR"

    response = make_response(ical_content)
    response.headers['Content-Type'] = 'text/calendar; charset=utf-8'
    response.headers['Cache-Control'] = 'no-cache'

    return response

@calendar_bp.route('/generate-calendar-token', methods=['POST'])
@jwt_required()
def generate_calendar_token():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    import base64
    import json

    token_data = {
        'user_id': user_id,
        'generated_at': datetime.utcnow().isoformat()
    }

    token = base64.b64encode(json.dumps(token_data).encode('utf-8')).decode('utf-8')

    calendar_feed_url = f"{request.url_root}calendar/calendar-feed/{token}"

    return jsonify({
        'calendar_token': token,
        'calendar_feed_url': calendar_feed_url,
        'instructions': {
            'google_calendar': 'Copy the calendar_feed_url and add it as a new calendar in Google Calendar',
            'outlook': 'Use the calendar_feed_url to subscribe to this calendar in Outlook',
            'apple_calendar': 'Add the calendar_feed_url as a new subscription in Apple Calendar'
        }
    }), 200