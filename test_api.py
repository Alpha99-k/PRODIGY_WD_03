import requests
import json

BASE_URL = 'http://localhost:5000'

def test_api():
    # Create user
    response = requests.post(f'{BASE_URL}/users', json={
        'name': 'Bob Wilson',
        'email': 'bob@example.com',
        'age': 25
    })
    print('Create User:', response.status_code, response.json())
    user_id = response.json()['user']['id']
    
    # Get all users
    response = requests.get(f'{BASE_URL}/users')
    print('\nAll Users:', response.json())
    
    # Get single user
    response = requests.get(f'{BASE_URL}/users/{user_id}')
    print('\nSingle User:', response.json())
    
    # Update user
    response = requests.put(f'{BASE_URL}/users/{user_id}', json={
        'name': 'Robert Wilson',
        'email': 'robert@example.com',
        'age': 26
    })
    print('\nUpdate User:', response.json())
    
    # Delete user
    response = requests.delete(f'{BASE_URL}/users/{user_id}')
    print('\nDelete User:', response.json())

if __name__ == '__main__':
    test_api()