from flask import request, current_app
from flask_socketio import emit, join_room, leave_room
from backend.extensions import socketio
from backend.models import db, Message, GroupMember, User
from flask_jwt_extended import decode_token

@socketio.on('connect')
def handle_connect():
    print(f"Client connected: {request.sid}")

@socketio.on('join')
def handle_join(data):
    print(f"DEBUG: join event received with data: {data}")
    token = data.get('token')
    group_id = data.get('group_id')
    
    if not token or not group_id:
        print("Missing token or group_id in join event")
        return

    try:
        identity = decode_token(token)['sub']
        member = GroupMember.query.filter_by(user_id=identity, group_id=group_id).first()
        
        if member:
            join_room(group_id)
            print(f"User {identity} (Alias: {member.anonymous_alias}) joined room {group_id}")
            # Emit status to specific client
            emit('status', {'msg': f'Joined room: {group_id}', 'alias': member.anonymous_alias}, to=request.sid)
        else:
            print(f"User {identity} attempted to join room {group_id} without membership")
            emit('error', {'msg': 'Not a member of this group'}, to=request.sid)
    except Exception as e:
        print(f"Join error: {e}")
        emit('error', {'msg': 'Invalid token or session'}, to=request.sid)

from backend.utils.filters import is_toxic

@socketio.on('message')
def handle_message(data):
    print(f"DEBUG: message event received: {data}")
    token = data.get('token')
    group_id = data.get('group_id')
    content = data.get('content')
    
    if not token or not group_id or not content:
        return

    if is_toxic(content):
        emit('error', {'msg': 'Message flagged for toxicity'}, to=request.sid)
        return

    try:
        identity = decode_token(token)['sub']
        member = GroupMember.query.filter_by(user_id=identity, group_id=group_id).first()
        
        if member:
            new_msg = Message(
                group_id=group_id,
                sender_id=identity,
                sender_alias=member.anonymous_alias,
                content=content
            )
            db.session.add(new_msg)
            db.session.commit()
            
            print(f"New message in {group_id} from {member.anonymous_alias}")
            
            emit('new_message', {
                'id': new_msg.id,
                'sender_alias': member.anonymous_alias,
                'content': content,
                'timestamp': str(new_msg.timestamp),
                'upvotes': 0,
                'downvotes': 0
            }, to=group_id)
        else:
            emit('error', {'msg': 'Permission denied'}, to=request.sid)
    except Exception as e:
        print(f"Message processing error: {e}")
        emit('error', {'msg': 'Session error'}, to=request.sid)
