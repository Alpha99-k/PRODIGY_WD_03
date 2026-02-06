from flask import Flask, request
from flask_restful import Resource, Api, reqparse, abort
from uuid import uuid4
import re

app = Flask(__name__)
api = Api(app)

users = {}

# Request parser for user data
user_parser = reqparse.RequestParser()
user_parser.add_argument('name', type=str, required=True, help='Name is required')
user_parser.add_argument('email', type=str, required=True, help='Email is required')
user_parser.add_argument('age', type=int, required=True, help='Age is required')

def validate_email(email):
    """Validate email format"""
    regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(regex, email):
        abort(400, error='Invalid email format')
    
    # Check for duplicate
    for user in users.values():
        if user['email'] == email:
            abort(400, error='Email already exists')

def get_user_or_404(user_id):
    """Get user or return 404"""
    user = users.get(user_id)
    if not user:
        abort(404, error='User not found')
    return user

class UserListResource(Resource):
    """Resource for user collection"""
    
    def get(self):
        """Get all users"""
        return {
            'count': len(users),
            'users': list(users.values())
        }
    
    def post(self):
        """Create a new user"""
        args = user_parser.parse_args()
        
        # Additional validation
        if args['age'] < 0 or args['age'] > 150:
            abort(400, error='Age must be between 0 and 150')
        
        validate_email(args['email'])
        
        # Create user
        user_id = str(uuid4())
        user = {
            'id': user_id,
            'name': args['name'],
            'email': args['email'],
            'age': args['age']
        }
        
        users[user_id] = user
        
        return {
            'message': 'User created successfully',
            'user': user
        }, 201

class UserResource(Resource):
    """Resource for individual user"""
    
    def get(self, user_id):
        """Get a specific user"""
        return get_user_or_404(user_id)
    
    def put(self, user_id):
        """Update entire user"""
        user = get_user_or_404(user_id)
        args = user_parser.parse_args()
        
        # Validate email (except for current user)
        if args['email'] != user['email']:
            validate_email(args['email'])
        
        # Update user
        user.update({
            'name': args['name'],
            'email': args['email'],
            'age': args['age']
        })
        
        return {
            'message': 'User updated successfully',
            'user': user
        }
    
    def delete(self, user_id):
        """Delete a user"""
        user = get_user_or_404(user_id)
        del users[user_id]
        
        return {
            'message': 'User deleted successfully',
            'user': user
        }

# Register resources
api.add_resource(UserListResource, '/users')
api.add_resource(UserResource, '/users/<string:user_id>')

if __name__ == '__main__':
    app.run(debug=True, port=5000)