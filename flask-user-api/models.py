from flask_sqlalchemy import SQLAlchemy
from uuid import uuid4
import re
import bcrypt
from enum import Enum

db = SQLAlchemy()

def generate_uuid():
    """Generate a UUID for primary keys."""
    return str(uuid4())

class UserRole(Enum):
    """User role enumeration."""
    USER = 'user'
    ADMIN = 'admin'
    OWNER = 'owner'

class User(db.Model):
    """User model for database."""
    __tablename__ = 'users'
    
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    age = db.Column(db.Integer, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default=UserRole.USER.value, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(
        db.DateTime, 
        default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp()
    )
    
    def __repr__(self):
        return f'<User {self.name} ({self.email})>'
    
    def to_dict(self):
        """Convert user object to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'age': self.age,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def set_password(self, password):
        """Hash and set the user's password."""
        self.password_hash = bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')
    
    def check_password(self, password):
        """Verify the user's password."""
        return bcrypt.checkpw(
            password.encode('utf-8'),
            self.password_hash.encode('utf-8')
        )
    
    def has_role(self, *roles):
        """Check if user has any of the specified roles."""
        return self.role in roles
    
    @staticmethod
    def validate_email(email):
        """Validate email format."""
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(email_regex, email) is not None
    
    @classmethod
    def create_from_dict(cls, data):
        """Create a user from dictionary data."""
        user = cls(
            name=data['name'].strip(),
            email=data['email'].strip().lower(),
            age=int(data['age']),
            role=data.get('role', UserRole.USER.value)
        )
        if 'password' in data:
            user.set_password(data['password'])
        return user