from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Meeting
from datetime import datetime
from dateutil import parser

meetings_bp = Blueprint('meetings', __name__)

@meetings_bp.route('/schedule', methods=['POST'])
@jwt_required()
def schedule_meeting():
    organizer_id = get_jwt_identity()
    data = request.get_json()

    if not data or 'attendee_username' not in data or 'title' not in data or 'start_time' not in data or 'end_time' not in data:
        return jsonify({'error': 'Missing required fields'}), 400

    attendee = User.query.filter_by(username=data['attendee_username']).first()
    if not attendee:
        return jsonify({'error': 'Attendee not found'}), 404

    if attendee.id == organizer_id:
        return jsonify({'error': 'Cannot schedule meeting with yourself'}), 400

    try:
        start_time = parser.parse(data['start_time'])
        end_time = parser.parse(data['end_time'])
    except ValueError:
        return jsonify({'error': 'Invalid date format'}), 400

    if start_time >= end_time:
        return jsonify({'error': 'Start time must be before end time'}), 400

    if start_time < datetime.now():
        return jsonify({'error': 'Cannot schedule meeting in the past'}), 400

    conflicting_meetings = Meeting.query.filter(
        db.and_(
            db.or_(
                db.and_(Meeting.organizer_id == organizer_id),
                db.and_(Meeting.attendee_id == organizer_id),
                db.and_(Meeting.organizer_id == attendee.id),
                db.and_(Meeting.attendee_id == attendee.id)
            ),
            db.or_(
                db.and_(Meeting.start_time <= start_time, Meeting.end_time > start_time),
                db.and_(Meeting.start_time < end_time, Meeting.end_time >= end_time),
                db.and_(Meeting.start_time >= start_time, Meeting.end_time <= end_time)
            ),
            Meeting.status != 'cancelled'
        )
    ).first()

    if conflicting_meetings:
        return jsonify({'error': 'Time slot conflicts with existing meeting'}), 409

    meeting = Meeting(
        title=data['title'],
        description=data.get('description', ''),
        start_time=start_time,
        end_time=end_time,
        organizer_id=organizer_id,
        attendee_id=attendee.id
    )

    db.session.add(meeting)
    db.session.commit()

    return jsonify({
        'message': 'Meeting scheduled successfully',
        'meeting': meeting.to_dict()
    }), 201

@meetings_bp.route('/my-meetings', methods=['GET'])
@jwt_required()
def get_my_meetings():
    user_id = get_jwt_identity()

    meetings = Meeting.query.filter(
        db.or_(
            Meeting.organizer_id == user_id,
            Meeting.attendee_id == user_id
        )
    ).order_by(Meeting.start_time).all()

    return jsonify({
        'meetings': [meeting.to_dict() for meeting in meetings]
    }), 200

@meetings_bp.route('/<int:meeting_id>/respond', methods=['PATCH'])
@jwt_required()
def respond_to_meeting(meeting_id):
    user_id = get_jwt_identity()
    data = request.get_json()

    if not data or 'response' not in data:
        return jsonify({'error': 'Missing response field'}), 400

    if data['response'] not in ['accepted', 'declined']:
        return jsonify({'error': 'Response must be "accepted" or "declined"'}), 400

    meeting = Meeting.query.get(meeting_id)
    if not meeting:
        return jsonify({'error': 'Meeting not found'}), 404

    if meeting.attendee_id != user_id:
        return jsonify({'error': 'Only the attendee can respond to this meeting'}), 403

    meeting.status = data['response']
    db.session.commit()

    return jsonify({
        'message': f'Meeting {data["response"]}',
        'meeting': meeting.to_dict()
    }), 200

@meetings_bp.route('/<int:meeting_id>/cancel', methods=['DELETE'])
@jwt_required()
def cancel_meeting(meeting_id):
    user_id = get_jwt_identity()

    meeting = Meeting.query.get(meeting_id)
    if not meeting:
        return jsonify({'error': 'Meeting not found'}), 404

    if meeting.organizer_id != user_id:
        return jsonify({'error': 'Only the organizer can cancel this meeting'}), 403

    meeting.status = 'cancelled'
    db.session.commit()

    return jsonify({
        'message': 'Meeting cancelled successfully',
        'meeting': meeting.to_dict()
    }), 200

@meetings_bp.route('/available-users', methods=['GET'])
@jwt_required()
def get_available_users():
    current_user_id = get_jwt_identity()

    users = User.query.filter(User.id != current_user_id).all()

    return jsonify({
        'users': [{'id': user.id, 'username': user.username} for user in users]
    }), 200