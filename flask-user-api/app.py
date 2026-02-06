from flask import Flask, request, jsonify, render_template
from flask_migrate import Migrate
from datetime import datetime
import os
from typing import Dict, List, Optional

from config import config
from models import db, User, UserRole
from auth import generate_token, verify_token, require_auth, require_auth_and_role

def create_app(config_name=None):
    """Application factory."""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'default')
    
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    Migrate(app, db)
    
    # Register error handlers
    register_error_handlers(app)
    
    return app

def register_error_handlers(app):
    """Register error handlers."""
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'error': 'Resource not found',
            'message': str(error)
        }), 404
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'error': 'Bad request',
            'message': str(error)
        }), 400
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'error': 'Internal server error',
            'message': 'An unexpected error occurred'
        }), 500

# Create app instance
app = create_app()

# Validation functions
def validate_user_data(data: dict, user_id: Optional[str] = None) -> List[str]:
    """Validate user data and return list of errors."""
    errors = []
    
    # Name validation
    name = data.get('name', '').strip()
    if not name:
        errors.append('Name is required')
    elif len(name) < 2:
        errors.append('Name must be at least 2 characters long')
    
    # Email validation
    email = data.get('email', '').strip().lower()
    if not email:
        errors.append('Email is required')
    elif not User.validate_email(email):
        errors.append('Email is invalid')
    else:
        # Check for duplicate email (excluding current user for updates)
        query = User.query.filter_by(email=email)
        if user_id:
            query = query.filter(User.id != user_id)
        if query.first():
            errors.append('Email already exists')
    
    # Age validation
    age = data.get('age')
    if age is None:
        errors.append('Age is required')
    else:
        try:
            age_int = int(age)
            if age_int < 0 or age_int > 150:
                errors.append('Age must be between 0 and 150')
        except (ValueError, TypeError):
            errors.append('Age must be a valid number')
    
    return errors

def validate_registration_data(data: dict) -> List[str]:
    """Validate registration data and return list of errors."""
    errors = validate_user_data(data)
    
    # Password validation
    password = data.get('password', '').strip()
    if not password:
        errors.append('Password is required')
    elif len(password) < 6:
        errors.append('Password must be at least 6 characters long')
    
    return errors

# API Routes
@app.route('/')
def home():
    """Serve the UI homepage."""
    return render_template('index.html')

# Authentication Routes
@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register a new user."""
    if not request.is_json:
        return jsonify({'error': 'Content-Type must be application/json'}), 415
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    errors = validate_registration_data(data)
    if errors:
        return jsonify({'errors': errors}), 400
    
    try:
        # Check if email already exists
        if User.query.filter_by(email=data['email'].strip().lower()).first():
            return jsonify({'error': 'Email already registered'}), 409
        
        # Create new user
        user = User(
            name=data['name'].strip(),
            email=data['email'].strip().lower(),
            age=int(data['age']),
            role=UserRole.USER.value
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        # Generate token for immediate login
        token = generate_token(user.id, user.role)
        
        return jsonify({
            'message': 'User registered successfully',
            'token': token,
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f'Error registering user: {str(e)}')
        return jsonify({'error': 'Failed to register user'}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user and return JWT token."""
    if not request.is_json:
        return jsonify({'error': 'Content-Type must be application/json'}), 415
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400
    
    try:
        user = User.query.filter_by(email=email).first()
        
        if not user or not user.check_password(password):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Generate JWT token
        token = generate_token(user.id, user.role)
        
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role
            }
        }), 200
        
    except Exception as e:
        app.logger.error(f'Error during login: {str(e)}')
        return jsonify({'error': 'Login failed'}), 500

@app.route('/api/auth/verify', methods=['POST'])
def verify():
    """Verify if a token is valid."""
    data = request.get_json()
    if not data or 'token' not in data:
        return jsonify({'error': 'Token is required'}), 400
    
    token = data['token']
    payload = verify_token(token)
    
    if not payload:
        return jsonify({'error': 'Invalid or expired token'}), 401
    
    try:
        user = User.query.get(payload['user_id'])
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'valid': True,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role
            }
        }), 200
        
    except Exception as e:
        app.logger.error(f'Error verifying token: {str(e)}')
        return jsonify({'error': 'Failed to verify token'}), 500

@app.route('/api')
def api_home():
    """API documentation endpoint."""
    return jsonify({
        'message': 'User CRUD API with Database',
        'endpoints': {
            'POST /api/users': 'Create a new user',
            'GET /api/users': 'Get all users (with pagination)',
            'GET /api/users/<id>': 'Get a specific user',
            'PUT /api/users/<id>': 'Update entire user',
            'PATCH /api/users/<id>': 'Partially update user',
            'DELETE /api/users/<id>': 'Delete a user',
            'GET /api/health': 'Health check',
            'GET /api/stats': 'Database statistics'
        },
        'database': app.config['SQLALCHEMY_DATABASE_URI'].split('://')[0],
        'environment': os.getenv('FLASK_ENV', 'development')
    })

@app.route('/api/users', methods=['POST'])
def create_user():
    """Create a new user."""
    if not request.is_json:
        return jsonify({'error': 'Content-Type must be application/json'}), 415
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    errors = validate_user_data(data)
    if errors:
        return jsonify({'errors': errors}), 400
    
    try:
        # Create user using model method
        user = User.create_from_dict(data)
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'message': 'User created successfully',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f'Error creating user: {str(e)}')
        return jsonify({'error': 'Failed to create user'}), 500

@app.route('/api/users', methods=['GET'])
@require_auth
def get_all_users():
    """Get all users with pagination (requires authentication)."""
    try:
        # Pagination parameters
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # Filter parameters
        email_filter = request.args.get('email')
        min_age = request.args.get('min_age', type=int)
        max_age = request.args.get('max_age', type=int)
        
        # Build query
        query = User.query
        
        if email_filter:
            query = query.filter(User.email.contains(email_filter))
        
        if min_age is not None:
            query = query.filter(User.age >= min_age)
        
        if max_age is not None:
            query = query.filter(User.age <= max_age)
        
        # Execute paginated query
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        users = [user.to_dict() for user in pagination.items]
        
        return jsonify({
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total_pages': pagination.pages,
            'total_items': pagination.total,
            'has_next': pagination.has_next,
            'has_prev': pagination.has_prev,
            'users': users
        })
        
    except Exception as e:
        app.logger.error(f'Error fetching users: {str(e)}')
        return jsonify({'error': 'Failed to fetch users'}), 500

@app.route('/api/users/<string:user_id>', methods=['GET'])
@require_auth
def get_user(user_id):
    """Get a specific user by ID (requires authentication)."""
    try:
        user = User.query.get_or_404(user_id)
        return jsonify(user.to_dict())
        
    except Exception as e:
        app.logger.error(f'Error fetching user {user_id}: {str(e)}')
        return jsonify({'error': 'User not found'}), 404

@app.route('/api/users/<string:user_id>', methods=['PUT'])
@require_auth
def update_user(user_id):
    """Update entire user (requires authentication and ownership)."""
    if not request.is_json:
        return jsonify({'error': 'Content-Type must be application/json'}), 415
    
    try:
        user = User.query.get_or_404(user_id)
        
        # Check if user is updating their own data or is an admin
        if request.user_id != user_id and request.user_role != UserRole.ADMIN.value:
            return jsonify({'error': 'You can only update your own profile'}), 403
        
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        errors = validate_user_data(data, user_id)
        if errors:
            return jsonify({'errors': errors}), 400
        
        # Update user
        user.name = data['name'].strip()
        user.email = data['email'].strip().lower()
        user.age = int(data['age'])
        
        db.session.commit()
        
        return jsonify({
            'message': 'User updated successfully',
            'user': user.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f'Error updating user {user_id}: {str(e)}')
        return jsonify({'error': 'Failed to update user'}), 500

@app.route('/api/users/<string:user_id>', methods=['PATCH'])
@require_auth
def partial_update_user(user_id):
    """Partially update user (requires authentication and ownership)."""
    if not request.is_json:
        return jsonify({'error': 'Content-Type must be application/json'}), 415
    
    try:
        user = User.query.get_or_404(user_id)
        
        # Check if user is updating their own data or is an admin
        if request.user_id != user_id and request.user_role != UserRole.ADMIN.value:
            return jsonify({'error': 'You can only update your own profile'}), 403
        
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        errors = []
        updated = False
        
        # Update name if provided
        if 'name' in data:
            name = str(data['name']).strip()
            if len(name) < 2:
                errors.append('Name must be at least 2 characters long')
            else:
                user.name = name
                updated = True
        
        # Update email if provided
        if 'email' in data:
            email = str(data['email']).strip().lower()
            if not User.validate_email(email):
                errors.append('Email is invalid')
            else:
                # Check for duplicate email
                existing = User.query.filter_by(email=email).filter(User.id != user_id).first()
                if existing:
                    errors.append('Email already exists')
                else:
                    user.email = email
                    updated = True
        
        # Update age if provided
        if 'age' in data:
            try:
                age_int = int(data['age'])
                if age_int < 0 or age_int > 150:
                    errors.append('Age must be between 0 and 150')
                else:
                    user.age = age_int
                    updated = True
            except (ValueError, TypeError):
                errors.append('Age must be a valid number')
        
        if errors:
            return jsonify({'errors': errors}), 400
        
        if updated:
            db.session.commit()
        
        return jsonify({
            'message': 'User updated successfully',
            'user': user.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f'Error updating user {user_id}: {str(e)}')
        return jsonify({'error': 'Failed to update user'}), 500

@app.route('/api/users/<string:user_id>', methods=['DELETE'])
@require_auth
def delete_user(user_id):
    """Delete a user (requires authentication and ownership)."""
    try:
        user = User.query.get_or_404(user_id)
        
        # Check if user is deleting their own account or is an admin
        if request.user_id != user_id and request.user_role != UserRole.ADMIN.value:
            return jsonify({'error': 'You can only delete your own account'}), 403
        
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({
            'message': 'User deleted successfully',
            'user': user.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f'Error deleting user {user_id}: {str(e)}')
        return jsonify({'error': 'Failed to delete user'}), 500

# Admin-only routes
@app.route('/api/admin/users', methods=['GET'])
@require_auth_and_role(UserRole.ADMIN.value)
def admin_get_all_users():
    """Get all users (admin only)."""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        pagination = User.query.paginate(page=page, per_page=per_page, error_out=False)
        users = [user.to_dict() for user in pagination.items]
        
        return jsonify({
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total_pages': pagination.pages,
            'total_items': pagination.total,
            'users': users
        })
        
    except Exception as e:
        app.logger.error(f'Error fetching users: {str(e)}')
        return jsonify({'error': 'Failed to fetch users'}), 500

@app.route('/api/admin/users/<string:user_id>/role', methods=['PUT'])
@require_auth_and_role(UserRole.ADMIN.value)
def admin_update_user_role(user_id):
    """Update user role (admin only)."""
    if not request.is_json:
        return jsonify({'error': 'Content-Type must be application/json'}), 415
    
    try:
        user = User.query.get_or_404(user_id)
        data = request.get_json()
        
        new_role = data.get('role')
        if not new_role or new_role not in [role.value for role in UserRole]:
            return jsonify({'error': f'Invalid role. Must be one of: {[role.value for role in UserRole]}'}), 400
        
        user.role = new_role
        db.session.commit()
        
        return jsonify({
            'message': 'User role updated successfully',
            'user': user.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f'Error updating user role: {str(e)}')
        return jsonify({'error': 'Failed to update user role'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint with database connectivity."""
    try:
        # Test database connection
        db.session.execute('SELECT 1')
        db_status = 'connected'
        
        # Get database statistics
        total_users = User.query.count()
        
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'database': db_status,
            'total_users': total_users,
            'environment': os.getenv('FLASK_ENV', 'development')
        })
        
    except Exception as e:
        app.logger.error(f'Health check failed: {str(e)}')
        return jsonify({
            'status': 'unhealthy',
            'timestamp': datetime.now().isoformat(),
            'database': 'disconnected',
            'error': str(e)
        }), 503

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get database statistics."""
    try:
        # Age statistics
        from sqlalchemy import func
        stats = db.session.query(
            func.count(User.id).label('total'),
            func.avg(User.age).label('average_age'),
            func.min(User.age).label('min_age'),
            func.max(User.age).label('max_age')
        ).first()
        
        # Recent users
        recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
        
        return jsonify({
            'statistics': {
                'total_users': stats.total,
                'average_age': float(stats.average_age) if stats.average_age else 0,
                'min_age': stats.min_age,
                'max_age': stats.max_age
            },
            'recent_users': [user.to_dict() for user in recent_users]
        })
        
    except Exception as e:
        app.logger.error(f'Error fetching stats: {str(e)}')
        return jsonify({'error': 'Failed to fetch statistics'}), 500

# CLI Commands
@app.cli.command('init-db')
def init_db_command():
    """Initialize the database."""
    db.create_all()
    print('Database initialized.')

@app.cli.command('seed-db')
def seed_db_command():
    """Seed the database with sample data."""
    from faker import Faker
    import random
    
    fake = Faker()
    
    for _ in range(10):
        user = User(
            name=fake.name(),
            email=fake.email(),
            age=random.randint(18, 70)
        )
        db.session.add(user)
    
    db.session.commit()
    print('Database seeded with 10 users.')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    print("=" * 60)
    print("Flask User API with Web UI")
    print("=" * 60)
    print("\nStarting Flask server on http://localhost:5000")
    print(f"Database: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print("\n📱 USER INTERFACE:")
    print("  GET  /              - Web UI Dashboard")
    print("\n🔌 API ENDPOINTS:")
    print("  GET  /api           - API documentation")
    print("  POST /api/users     - Create user")
    print("  GET  /api/users     - Get all users (with pagination)")
    print("  GET  /api/users/<id>- Get specific user")
    print("  PUT  /api/users/<id>- Update user")
    print("  PATCH /api/users/<id>- Partially update user")
    print("  DELETE /api/users/<id>- Delete user")
    print("  GET  /api/health    - Health check with DB connectivity")
    print("  GET  /api/stats     - Database statistics")
    print("\n⚙️  CLI COMMANDS:")
    print("  flask init-db       - Initialize database")
    print("  flask seed-db       - Seed database with sample data")
    print("\n" + "=" * 60)
    
    app.run(debug=True, port=5000)