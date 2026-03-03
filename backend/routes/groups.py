from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models import db, Group, GroupMember, User, Message, Report, Poll, PollOption
import random
import string

groups_bp = Blueprint('groups', __name__)

def generate_room_code():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

@groups_bp.route('/create', methods=['POST'])
@jwt_required()
def create_group():
    data = request.get_json()
    current_user_id = get_jwt_identity()
    
    room_code = generate_room_code()
    while Group.query.filter_by(room_code=room_code).first():
        room_code = generate_room_code()
        
    new_group = Group(
        name=data['name'],
        description=data.get('description', ''),
        category=data.get('category', 'Fun'),
        room_code=room_code,
        group_type=data.get('group_type', 'public'),
        max_members=data.get('max_members', 100),
        is_confession=data.get('is_confession', False),
        creator_id=current_user_id
    )
    
    db.session.add(new_group)
    db.session.flush()
    
    # Add creator as member
    alias = f"Ghost_{random.randint(1000, 9999)}"
    member = GroupMember(user_id=current_user_id, group_id=new_group.id, anonymous_alias=alias)
    db.session.add(member)
    db.session.commit()
    
    return jsonify({"msg": "Group created", "room_code": room_code}), 201

@groups_bp.route('/join', methods=['POST'])
@jwt_required()
def join_group():
    data = request.get_json()
    room_code = data.get('room_code')
    current_user_id = get_jwt_identity()
    
    group = Group.query.filter_by(room_code=room_code).first()
    if not group:
        return jsonify({"msg": "Group not found"}), 404
        
    if GroupMember.query.filter_by(user_id=current_user_id, group_id=group.id).first():
        return jsonify({"msg": "Already a member"}), 400
        
    alias = f"Shadow_{random.randint(1000, 9999)}"
    member = GroupMember(user_id=current_user_id, group_id=group.id, anonymous_alias=alias)
    db.session.add(member)
    db.session.commit()
    
    return jsonify({"msg": "Joined group", "group_id": group.id, "alias": alias}), 200

@groups_bp.route('/my-groups', methods=['GET'])
@jwt_required()
def get_my_groups():
    current_user_id = get_jwt_identity()
    memberships = GroupMember.query.filter_by(user_id=current_user_id).all()
    
    groups_data = []
    for member in memberships:
        group = Group.query.get(member.group_id)
        groups_data.append({
            "id": group.id,
            "name": group.name,
            "room_code": group.room_code,
            "category": group.category,
            "alias": member.anonymous_alias,
            "member_count": len(group.members),
            "is_creator": group.creator_id == current_user_id
        })
    return jsonify(groups_data), 200
    
@groups_bp.route('/search', methods=['GET'])
@jwt_required()
def search_groups():
    query = request.args.get('q', '')
    groups = Group.query.filter(Group.name.ilike(f'%{query}%'), Group.group_type == 'public').all()
    
    return jsonify([{
        "id": g.id,
        "name": g.name,
        "description": g.description,
        "category": g.category,
        "room_code": g.room_code,
        "member_count": len(g.members)
    } for g in groups]), 200

@groups_bp.route('/trending', methods=['GET'])
def get_trending():
    # Simple trending: most recent public groups
    groups = Group.query.filter_by(group_type='public').order_by(Group.created_at.desc()).limit(5).all()
    return jsonify([{
        "id": g.id,
        "name": g.name,
        "category": g.category,
        "room_code": g.room_code,
        "member_count": len(g.members)
    } for g in groups]), 200

@groups_bp.route('/admin/stats', methods=['GET'])
@jwt_required()
def get_admin_stats():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    if not user or not user.is_admin:
        return jsonify({"msg": "Admin access required"}), 403
        
    stats = {
        "total_users": User.query.count(),
        "total_groups": Group.query.count(),
        "total_messages": Message.query.count(),
        "total_reports": Report.query.count()
    }
    return jsonify(stats), 200
@groups_bp.route('/polls/create', methods=['POST'])
@jwt_required()
def create_poll():
    data = request.get_json()
    current_user_id = get_jwt_identity()
    
    new_poll = Poll(
        group_id=data['group_id'],
        creator_id=current_user_id,
        question=data['question']
    )
    db.session.add(new_poll)
    db.session.flush()
    
    for opt_text in data['options']:
        option = PollOption(poll_id=new_poll.id, option_text=opt_text)
        db.session.add(option)
    
    db.session.commit()
    return jsonify({"msg": "Poll created", "poll_id": new_poll.id}), 201
    
@groups_bp.route('/polls/list/<group_id>', methods=['GET'])
@jwt_required()
def list_polls(group_id):
    polls = Poll.query.filter_by(group_id=group_id).all()
    return jsonify([{
        "id": p.id,
        "question": p.question,
        "options": [{"id": o.id, "text": o.option_text, "votes": o.votes} for o in p.options]
    } for p in polls]), 200

@groups_bp.route('/polls/vote', methods=['POST'])
@jwt_required()
def vote_poll():
    data = request.get_json()
    option_id = data.get('option_id')
    
    option = PollOption.query.get(option_id)
    if option:
        option.votes += 1
        db.session.commit()
        return jsonify({"msg": "Vote cast"}), 200
    return jsonify({"msg": "Option not found"}), 404

@groups_bp.route('/report-message', methods=['POST'])
@jwt_required()
def report_message():
    data = request.get_json()
    current_user_id = get_jwt_identity()
    
    new_report = Report(
        message_id=data['message_id'],
        reporter_id=current_user_id,
        reason=data.get('reason', 'Abusive content')
    )
    db.session.add(new_report)
    db.session.commit()
    return jsonify({"msg": "Message reported"}), 201

@groups_bp.route('/admin/reports', methods=['GET'])
@jwt_required()
def list_reports():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    if not user or not user.is_admin:
        return jsonify({"msg": "Admin access required"}), 403
        
    reports = Report.query.all()
    return jsonify([{
        "id": r.id,
        "message_id": r.message_id,
        "reporter_id": r.reporter_id,
        "reason": r.reason,
        "status": r.status,
        "created_at": str(r.created_at)
    } for r in reports]), 200
@groups_bp.route('/message/react', methods=['POST'])
@jwt_required()
def react_message():
    data = request.get_json()
    message_id = data.get('message_id')
    reaction_type = data.get('type') # 'upvote' or 'downvote'
    
    msg = Message.query.get(message_id)
    if not msg:
        return jsonify({"msg": "Message not found"}), 404
        
    if reaction_type == 'upvote':
        msg.upvotes += 1
    elif reaction_type == 'downvote':
        msg.downvotes += 1
        
    db.session.commit()
    return jsonify({"upvotes": msg.upvotes, "downvotes": msg.downvotes}), 200

@groups_bp.route('/delete/<group_id>', methods=['DELETE'])
@jwt_required()
def delete_group(group_id):
    current_user_id = get_jwt_identity()
    group = Group.query.get(group_id)
    if not group:
        return jsonify({"msg": "Group not found"}), 404
    if group.creator_id != current_user_id:
        return jsonify({"msg": "Only creator can delete this group"}), 403
    
    db.session.delete(group)
    db.session.commit()
    return jsonify({"msg": "Group deleted"}), 200

@groups_bp.route('/exit/<group_id>', methods=['POST'])
@jwt_required()
def exit_group(group_id):
    current_user_id = get_jwt_identity()
    member = GroupMember.query.filter_by(user_id=current_user_id, group_id=group_id).first()
    if not member:
        return jsonify({"msg": "You are not a member"}), 404
    
    db.session.delete(member)
    db.session.commit()
    return jsonify({"msg": "Exited group"}), 200

@groups_bp.route('/message/delete/<message_id>', methods=['DELETE'])
@jwt_required()
def delete_message(message_id):
    current_user_id = get_jwt_identity()
    msg = Message.query.get(message_id)
    if not msg:
        return jsonify({"msg": "Message not found"}), 404
    if msg.sender_id != current_user_id:
        return jsonify({"msg": "Only sender can delete this message"}), 403
    
    db.session.delete(msg)
    db.session.commit()
    return jsonify({"msg": "Message deleted"}), 200

@groups_bp.route('/<group_id>/messages', methods=['GET'])
@jwt_required()
def get_messages(group_id):
    current_user_id = get_jwt_identity()
    member = GroupMember.query.filter_by(user_id=current_user_id, group_id=group_id).first()
    if not member:
        return jsonify({"msg": "Not a member"}), 403
    
    messages = Message.query.filter_by(group_id=group_id).order_by(Message.timestamp.asc()).all()
    return jsonify([{
        "id": m.id,
        "sender_alias": m.sender_alias,
        "content": m.content,
        "timestamp": str(m.timestamp),
        "upvotes": m.upvotes,
        "downvotes": m.downvotes
    } for m in messages]), 200
