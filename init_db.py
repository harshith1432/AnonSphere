from backend.app import app
from backend.models import db

with app.app_context():
    print("Dropping existing tables...")
    db.drop_all()
    print("Creating new database tables...")
    db.create_all()
    print("Tables created successfully!")
