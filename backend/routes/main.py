from flask import Blueprint, render_template

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def landing():
    return render_template('landing.html')

@main_bp.route('/login')
def login():
    return render_template('login.html')

@main_bp.route('/signup')
def signup():
    return render_template('signup.html')

@main_bp.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@main_bp.route('/chat/<group_id>')
def chat(group_id):
    return render_template('chat.html', group_id=group_id)

@main_bp.route('/profile')
def profile():
    return render_template('profile.html')
