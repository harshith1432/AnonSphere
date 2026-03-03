from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from backend.models import db, User
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    
    required_fields = ['full_name', 'username', 'email', 'phone_number', 'college_company', 'role', 'password']
    if not all(field in data for field in required_fields):
        return jsonify({"msg": "Missing required fields"}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({"msg": "Username already exists"}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({"msg": "Email already exists"}), 400

    new_user = User(
        full_name=data['full_name'],
        username=data['username'],
        email=data['email'],
        phone_number=data['phone_number'],
        college_company=data['college_company'],
        role=data['role']
    )
    new_user.set_password(data['password'])
    
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({"msg": "User created successfully"}), 201

from backend.extensions import limiter

@auth_bp.route('/login', methods=['POST'])
@limiter.limit("5 per minute")
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({"msg": "Invalid username or password"}), 401

    access_token = create_access_token(identity=user.id)
    return jsonify(access_token=access_token, user_id=user.id, username=user.username), 200

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    return jsonify({
        "full_name": user.full_name,
        "username": user.username,
        "email": user.email,
        "college_company": user.college_company,
        "role": user.role
    }), 200

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    # Placeholder for email service
    return jsonify({"msg": "Password reset link sent to registered email"}), 200

@auth_bp.route('/verify-email/<token>', methods=['GET'])
def verify_email(token):
    # Placeholder for token verification logic
    return jsonify({"msg": "Email verified successfully"}), 200
