from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, UserRole, Notification
from datetime import datetime

notifications_bp = Blueprint('notifications', __name__)

def check_bookkeeper_permission():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    return user and user.role == UserRole.BOOKKEEPER

@notifications_bp.route('/', methods=['GET'])
@jwt_required()
def get_user_notifications():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    is_read_filter = request.args.get('is_read')
    notification_type_filter = request.args.get('type')
    limit = request.args.get('limit', 50, type=int)

    query = Notification.query.filter_by(user_id=user_id)

    if is_read_filter is not None:
        is_read = is_read_filter.lower() == 'true'
        query = query.filter_by(is_read=is_read)

    if notification_type_filter:
        query = query.filter_by(notification_type=notification_type_filter)

    notifications = query.order_by(Notification.created_at.desc()).limit(limit).all()

    return jsonify({
        'notifications': [notification.to_dict() for notification in notifications],
        'unread_count': Notification.query.filter_by(user_id=user_id, is_read=False).count()
    }), 200

@notifications_bp.route('/<int:notification_id>/read', methods=['PATCH'])
@jwt_required()
def mark_notification_read(notification_id):
    user_id = get_jwt_identity()

    notification = Notification.query.filter_by(id=notification_id, user_id=user_id).first()

    if not notification:
        return jsonify({'error': 'Notification not found'}), 404

    notification.is_read = True
    db.session.commit()

    return jsonify({
        'message': 'Notification marked as read',
        'notification': notification.to_dict()
    }), 200

@notifications_bp.route('/mark-all-read', methods=['PATCH'])
@jwt_required()
def mark_all_notifications_read():
    user_id = get_jwt_identity()

    notifications = Notification.query.filter_by(user_id=user_id, is_read=False).all()

    for notification in notifications:
        notification.is_read = True

    db.session.commit()

    return jsonify({
        'message': f'Marked {len(notifications)} notifications as read'
    }), 200

@notifications_bp.route('/<int:notification_id>', methods=['DELETE'])
@jwt_required()
def delete_notification(notification_id):
    user_id = get_jwt_identity()

    notification = Notification.query.filter_by(id=notification_id, user_id=user_id).first()

    if not notification:
        return jsonify({'error': 'Notification not found'}), 404

    db.session.delete(notification)
    db.session.commit()

    return jsonify({'message': 'Notification deleted successfully'}), 200

@notifications_bp.route('/send', methods=['POST'])
@jwt_required()
def send_notification():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()

    required_fields = ['title', 'message']
    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields: title, message'}), 400

    recipient_type = data.get('recipient_type', 'specific')
    notification_type = data.get('notification_type', 'announcement')

    if recipient_type == 'specific':
        if 'user_ids' not in data or not data['user_ids']:
            return jsonify({'error': 'user_ids required for specific recipients'}), 400

        recipients = User.query.filter(User.id.in_(data['user_ids'])).all()
        if len(recipients) != len(data['user_ids']):
            return jsonify({'error': 'Some user IDs not found'}), 404

    elif recipient_type == 'all_customers':
        recipients = User.query.filter_by(role=UserRole.CUSTOMER, is_active=True).all()

    elif recipient_type == 'all_employees':
        recipients = User.query.filter_by(role=UserRole.EMPLOYEE, is_active=True).all()

    elif recipient_type == 'all_users':
        recipients = User.query.filter_by(is_active=True).all()

    else:
        return jsonify({'error': 'Invalid recipient_type'}), 400

    notifications_created = []

    for recipient in recipients:
        notification = Notification(
            user_id=recipient.id,
            title=data['title'],
            message=data['message'],
            notification_type=notification_type
        )
        db.session.add(notification)
        notifications_created.append(recipient.id)

    db.session.commit()

    return jsonify({
        'message': f'Notification sent to {len(notifications_created)} recipients',
        'recipient_count': len(notifications_created),
        'recipient_ids': notifications_created
    }), 201

@notifications_bp.route('/send-custom', methods=['POST'])
@jwt_required()
def send_custom_notification():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()

    required_fields = ['user_id', 'title', 'message']
    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields: user_id, title, message'}), 400

    recipient = User.query.get(data['user_id'])
    if not recipient:
        return jsonify({'error': 'User not found'}), 404

    notification = Notification(
        user_id=data['user_id'],
        title=data['title'],
        message=data['message'],
        notification_type=data.get('notification_type', 'custom')
    )

    db.session.add(notification)
    db.session.commit()

    return jsonify({
        'message': 'Custom notification sent successfully',
        'notification': notification.to_dict()
    }), 201

@notifications_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_notification_stats():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    total_notifications = Notification.query.filter_by(user_id=user_id).count()
    unread_notifications = Notification.query.filter_by(user_id=user_id, is_read=False).count()

    notification_types = db.session.query(
        Notification.notification_type,
        db.func.count(Notification.id).label('count')
    ).filter_by(user_id=user_id).group_by(Notification.notification_type).all()

    return jsonify({
        'total_notifications': total_notifications,
        'unread_notifications': unread_notifications,
        'read_notifications': total_notifications - unread_notifications,
        'notification_types': {ntype: count for ntype, count in notification_types}
    }), 200

@notifications_bp.route('/broadcast', methods=['POST'])
@jwt_required()
def broadcast_notification():
    if not check_bookkeeper_permission():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()

    required_fields = ['title', 'message']
    if not data or not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields: title, message'}), 400

    all_active_users = User.query.filter_by(is_active=True).all()

    notifications_created = []

    for user in all_active_users:
        notification = Notification(
            user_id=user.id,
            title=data['title'],
            message=data['message'],
            notification_type='broadcast'
        )
        db.session.add(notification)
        notifications_created.append(user.id)

    db.session.commit()

    return jsonify({
        'message': f'Broadcast notification sent to all {len(notifications_created)} active users',
        'recipient_count': len(notifications_created)
    }), 201