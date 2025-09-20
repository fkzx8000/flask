from flask import Blueprint
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, UserRole, Appointment, Notification
from datetime import datetime

realtime_bp = Blueprint('realtime', __name__)

class RealTimeEventEmitter:
    """
    This class defines the structure for real-time events that should be implemented
    with Socket.IO or WebSockets in a production environment.

    For now, this serves as a blueprint for real-time functionality.
    """

    @staticmethod
    def emit_appointment_created(appointment):
        """Emit when a new appointment is created"""
        event_data = {
            'event': 'appointment_created',
            'data': {
                'appointment': appointment.to_dict(),
                'timestamp': datetime.utcnow().isoformat()
            },
            'recipients': [
                f"user_{appointment.customer_id}",
                f"user_{appointment.employee_id}",
                "bookkeepers"
            ]
        }
        return event_data

    @staticmethod
    def emit_appointment_updated(appointment, updated_by_user_id):
        """Emit when an appointment is updated"""
        event_data = {
            'event': 'appointment_updated',
            'data': {
                'appointment': appointment.to_dict(),
                'updated_by': updated_by_user_id,
                'timestamp': datetime.utcnow().isoformat()
            },
            'recipients': [
                f"user_{appointment.customer_id}",
                f"user_{appointment.employee_id}",
                "bookkeepers"
            ]
        }
        return event_data

    @staticmethod
    def emit_appointment_cancelled(appointment, cancelled_by_user_id):
        """Emit when an appointment is cancelled"""
        event_data = {
            'event': 'appointment_cancelled',
            'data': {
                'appointment': appointment.to_dict(),
                'cancelled_by': cancelled_by_user_id,
                'timestamp': datetime.utcnow().isoformat()
            },
            'recipients': [
                f"user_{appointment.customer_id}",
                f"user_{appointment.employee_id}",
                "bookkeepers"
            ]
        }
        return event_data

    @staticmethod
    def emit_appointment_confirmed(appointment, confirmed_by_user_id):
        """Emit when an appointment is confirmed"""
        event_data = {
            'event': 'appointment_confirmed',
            'data': {
                'appointment': appointment.to_dict(),
                'confirmed_by': confirmed_by_user_id,
                'timestamp': datetime.utcnow().isoformat()
            },
            'recipients': [
                f"user_{appointment.customer_id}",
                f"user_{appointment.employee_id}"
            ]
        }
        return event_data

    @staticmethod
    def emit_schedule_updated(employee_id, schedule_date):
        """Emit when employee schedule is updated"""
        event_data = {
            'event': 'schedule_updated',
            'data': {
                'employee_id': employee_id,
                'date': schedule_date.isoformat() if hasattr(schedule_date, 'isoformat') else str(schedule_date),
                'timestamp': datetime.utcnow().isoformat()
            },
            'recipients': [
                f"user_{employee_id}",
                "bookkeepers",
                "customers"
            ]
        }
        return event_data

    @staticmethod
    def emit_notification_sent(notification):
        """Emit when a notification is sent"""
        event_data = {
            'event': 'notification_received',
            'data': {
                'notification': notification.to_dict(),
                'timestamp': datetime.utcnow().isoformat()
            },
            'recipients': [
                f"user_{notification.user_id}"
            ]
        }
        return event_data

    @staticmethod
    def emit_availability_changed(employee_ids, date, available_slots):
        """Emit when availability changes for appointment booking"""
        event_data = {
            'event': 'availability_changed',
            'data': {
                'employee_ids': employee_ids,
                'date': date.isoformat() if hasattr(date, 'isoformat') else str(date),
                'available_slots': available_slots,
                'timestamp': datetime.utcnow().isoformat()
            },
            'recipients': [
                "customers",
                "bookkeepers"
            ]
        }
        return event_data

    @staticmethod
    def emit_new_customer_registered(customer):
        """Emit when a new customer registers"""
        event_data = {
            'event': 'new_customer_registered',
            'data': {
                'customer': customer.to_dict(),
                'timestamp': datetime.utcnow().isoformat()
            },
            'recipients': [
                "bookkeepers"
            ]
        }
        return event_data

    @staticmethod
    def emit_appointment_reminder(appointment, reminder_type='24h'):
        """Emit appointment reminders"""
        event_data = {
            'event': 'appointment_reminder',
            'data': {
                'appointment': appointment.to_dict(),
                'reminder_type': reminder_type,
                'timestamp': datetime.utcnow().isoformat()
            },
            'recipients': [
                f"user_{appointment.customer_id}",
                f"user_{appointment.employee_id}"
            ]
        }
        return event_data

# Event types for mobile app real-time updates
REAL_TIME_EVENTS = {
    'APPOINTMENT_CREATED': 'appointment_created',
    'APPOINTMENT_UPDATED': 'appointment_updated',
    'APPOINTMENT_CANCELLED': 'appointment_cancelled',
    'APPOINTMENT_CONFIRMED': 'appointment_confirmed',
    'APPOINTMENT_COMPLETED': 'appointment_completed',
    'SCHEDULE_UPDATED': 'schedule_updated',
    'NOTIFICATION_RECEIVED': 'notification_received',
    'AVAILABILITY_CHANGED': 'availability_changed',
    'NEW_CUSTOMER_REGISTERED': 'new_customer_registered',
    'APPOINTMENT_REMINDER': 'appointment_reminder',
    'EMPLOYEE_STATUS_CHANGED': 'employee_status_changed',
    'APPOINTMENT_TYPE_UPDATED': 'appointment_type_updated'
}

# WebSocket room definitions for Socket.IO implementation
SOCKET_ROOMS = {
    'BOOKKEEPERS': 'bookkeepers',
    'CUSTOMERS': 'customers',
    'EMPLOYEES': 'employees',
    'USER_PREFIX': 'user_',
    'EMPLOYEE_PREFIX': 'employee_'
}

def get_user_room(user_id):
    """Get the room name for a specific user"""
    return f"{SOCKET_ROOMS['USER_PREFIX']}{user_id}"

def get_employee_room(employee_id):
    """Get the room name for a specific employee"""
    return f"{SOCKET_ROOMS['EMPLOYEE_PREFIX']}{employee_id}"

def get_role_room(user_role):
    """Get the room name for a user role"""
    if user_role == UserRole.BOOKKEEPER:
        return SOCKET_ROOMS['BOOKKEEPERS']
    elif user_role == UserRole.CUSTOMER:
        return SOCKET_ROOMS['CUSTOMERS']
    elif user_role == UserRole.EMPLOYEE:
        return SOCKET_ROOMS['EMPLOYEES']
    return None

# Sample Socket.IO event handlers structure (for implementation reference)
"""
@socketio.on('connect')
@jwt_required()
def handle_connect():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if user:
        # Join user-specific room
        join_room(get_user_room(user_id))

        # Join role-specific room
        role_room = get_role_room(user.role)
        if role_room:
            join_room(role_room)

        # Send connection confirmation
        emit('connected', {
            'message': 'Connected successfully',
            'user_id': user_id,
            'rooms': [get_user_room(user_id), role_room]
        })

@socketio.on('disconnect')
@jwt_required()
def handle_disconnect():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if user:
        leave_room(get_user_room(user_id))
        role_room = get_role_room(user.role)
        if role_room:
            leave_room(role_room)

@socketio.on('join_appointment_updates')
@jwt_required()
def handle_join_appointment_updates(data):
    appointment_id = data.get('appointment_id')
    user_id = get_jwt_identity()

    appointment = Appointment.query.get(appointment_id)
    if appointment and (appointment.customer_id == user_id or appointment.employee_id == user_id):
        join_room(f"appointment_{appointment_id}")
        emit('joined_appointment_updates', {
            'appointment_id': appointment_id,
            'message': 'Joined appointment updates'
        })
"""

# Push notification payload structures
class PushNotificationTemplates:
    """Templates for push notifications to mobile devices"""

    @staticmethod
    def appointment_confirmed(appointment):
        return {
            'title': 'Appointment Confirmed',
            'body': f'Your {appointment.appointment_type.name} appointment on {appointment.start_time.strftime("%B %d at %I:%M %p")} has been confirmed.',
            'data': {
                'type': 'appointment_confirmed',
                'appointment_id': appointment.id,
                'appointment': appointment.to_dict()
            },
            'click_action': f'appointment_details_{appointment.id}'
        }

    @staticmethod
    def appointment_reminder_24h(appointment):
        return {
            'title': 'Appointment Reminder',
            'body': f'You have an appointment tomorrow at {appointment.start_time.strftime("%I:%M %p")} for {appointment.appointment_type.name}.',
            'data': {
                'type': 'appointment_reminder',
                'appointment_id': appointment.id,
                'reminder_type': '24h'
            },
            'click_action': f'appointment_details_{appointment.id}'
        }

    @staticmethod
    def appointment_reminder_1h(appointment):
        return {
            'title': 'Appointment Starting Soon',
            'body': f'Your {appointment.appointment_type.name} appointment starts in 1 hour.',
            'data': {
                'type': 'appointment_reminder',
                'appointment_id': appointment.id,
                'reminder_type': '1h'
            },
            'click_action': f'appointment_details_{appointment.id}'
        }

    @staticmethod
    def new_appointment_request(appointment):
        return {
            'title': 'New Appointment Request',
            'body': f'New {appointment.appointment_type.name} appointment request from {appointment.customer.username}.',
            'data': {
                'type': 'new_appointment',
                'appointment_id': appointment.id
            },
            'click_action': f'appointment_details_{appointment.id}'
        }

    @staticmethod
    def appointment_cancelled(appointment):
        return {
            'title': 'Appointment Cancelled',
            'body': f'Your {appointment.appointment_type.name} appointment on {appointment.start_time.strftime("%B %d")} has been cancelled.',
            'data': {
                'type': 'appointment_cancelled',
                'appointment_id': appointment.id
            },
            'click_action': 'appointments_list'
        }

    @staticmethod
    def schedule_updated(employee_name, date):
        return {
            'title': 'Schedule Updated',
            'body': f'New appointment slots available with {employee_name} on {date}.',
            'data': {
                'type': 'schedule_updated',
                'date': date
            },
            'click_action': 'book_appointment'
        }

    @staticmethod
    def custom_notification(title, message, notification_type='general'):
        return {
            'title': title,
            'body': message,
            'data': {
                'type': notification_type
            },
            'click_action': 'notifications_list'
        }

# WebSocket endpoint for real-time connection status (if implementing Socket.IO)
@realtime_bp.route('/ws/status', methods=['GET'])
@jwt_required()
def websocket_status():
    """Get WebSocket connection status and available events"""
    return {
        'websocket_enabled': False,  # Set to True when Socket.IO is implemented
        'available_events': list(REAL_TIME_EVENTS.values()),
        'socket_rooms': SOCKET_ROOMS,
        'push_notifications_enabled': True,
        'implementation_notes': {
            'websocket_library': 'flask-socketio',
            'push_notifications': 'firebase-admin or similar',
            'real_time_features': [
                'Live appointment updates',
                'Instant notifications',
                'Schedule change alerts',
                'Booking confirmations',
                'Real-time dashboard updates'
            ]
        }
    }, 200