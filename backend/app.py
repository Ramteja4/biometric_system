"""
Main Flask application for the biometric authentication system.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from typing import Tuple
import os
import re

from models import db
from auth import auth_service, require_auth
from encryption import encryption_service
from fingerprint import fingerprint_processor

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app, origins=['http://localhost:3000', 'http://localhost:3001'])

# Initialize database
try:
    user_model = db.connect().get_user_model()
except Exception as e:
    print(f"Database connection error: {e}")
    user_model = None


def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_password(password: str) -> Tuple[bool, str]:
    """
    Validate password strength.
    Returns (is_valid, error_message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    return True, ""


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'database': 'connected' if user_model else 'disconnected'
    }), 200


@app.route('/api/register', methods=['POST'])
def register():
    """User registration endpoint."""
    try:
        # Ensure database is connected
        if user_model is None:
            return jsonify({'error': 'Database not connected. Check MONGODB_URI configuration on the server.'}), 500

        data = request.get_json()
        
        # Validate input
        email = data.get('email', '').strip()
        password = data.get('password', '')
        fingerprint_data = data.get('fingerprint_data', {})
        profile = data.get('profile', {})
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        is_valid, error_msg = validate_password(password)
        if not is_valid:
            return jsonify({'error': error_msg}), 400
        
        # Check if user already exists
        existing_user = user_model.find_by_email(email)
        if existing_user:
            return jsonify({'error': 'User with this email already exists'}), 409
        
        # Hash password
        password_hash = auth_service.hash_password(password)
        
        # Process fingerprint data
        if fingerprint_data:
            # Generate template from fingerprint data
            template_dict = fingerprint_processor.generate_template_from_webauthn(fingerprint_data)
            template_json = fingerprint_processor.create_template(template_dict)
            
            # Encrypt template
            encrypted_template = encryption_service.encrypt_template(template_json)
        else:
            encrypted_template = None
        
        # Create user
        user = user_model.create_user(email, password_hash, profile)
        
        # Update fingerprint template if provided
        if encrypted_template:
            user_model.update_fingerprint_template(str(user['_id']), encrypted_template)
        
        # Generate JWT token
        token = auth_service.generate_token(str(user['_id']), email)
        
        return jsonify({
            'message': 'User registered successfully',
            'token': token,
            'user': {
                'id': str(user['_id']),
                'email': user['email'],
                'fingerprint_enrolled': encrypted_template is not None
            }
        }), 201
        
    except Exception as e:
        return jsonify({'error': f'Registration failed: {str(e)}'}), 500


@app.route('/api/login', methods=['POST'])
def login():
    """User login endpoint (email/password)."""
    try:
        # Ensure database is connected
        if user_model is None:
            return jsonify({'error': 'Database not connected. Check MONGODB_URI configuration on the server.'}), 500

        data = request.get_json()
        
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Find user
        user = user_model.find_by_email(email)
        if not user:
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Verify password
        if not auth_service.verify_password(password, user['password_hash']):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Update last login
        user_model.update_last_login(str(user['_id']))
        
        # Generate token (first factor passed)
        token = auth_service.generate_token(str(user['_id']), email)
        
        return jsonify({
            'message': 'Login successful, fingerprint verification required',
            'token': token,
            'requires_fingerprint': user.get('fingerprint_enrolled', False),
            'user': {
                'id': str(user['_id']),
                'email': user['email']
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Login failed: {str(e)}'}), 500


@app.route('/api/verify-fingerprint', methods=['POST'])
@require_auth
def verify_fingerprint():
    """Fingerprint verification endpoint (second factor)."""
    try:
        user_id = request.user_id
        data = request.get_json()
        
        fingerprint_data = data.get('fingerprint_data', {})
        
        if not fingerprint_data:
            return jsonify({'error': 'Fingerprint data is required'}), 400
        
        # Get user
        user = user_model.find_by_id(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Check if fingerprint is enrolled
        if not user.get('fingerprint_enrolled', False):
            return jsonify({'error': 'Fingerprint not enrolled for this user'}), 400
        
        # Get stored encrypted template
        encrypted_template = user.get('fingerprint_template')
        if not encrypted_template:
            return jsonify({'error': 'No fingerprint template found'}), 400
        
        # Decrypt stored template
        stored_template = encryption_service.decrypt_template(encrypted_template)
        
        # Process new fingerprint data
        new_template_dict = fingerprint_processor.generate_template_from_webauthn(fingerprint_data)
        new_template = fingerprint_processor.create_template(new_template_dict)
        
        # Calculate similarity
        similarity_score = fingerprint_processor.calculate_similarity(stored_template, new_template)
        
        # Threshold for matching (0.75 = 75% similarity)
        MATCH_THRESHOLD = 0.75
        
        if similarity_score >= MATCH_THRESHOLD:
            # Generate new token with full authentication
            token = auth_service.generate_token(user_id, user['email'])
            
            return jsonify({
                'message': 'Fingerprint verified successfully',
                'authenticated': True,
                'similarity_score': similarity_score,
                'token': token
            }), 200
        else:
            return jsonify({
                'message': 'Fingerprint verification failed',
                'authenticated': False,
                'similarity_score': similarity_score
            }), 401
        
    except Exception as e:
        return jsonify({'error': f'Fingerprint verification failed: {str(e)}'}), 500


@app.route('/api/profile', methods=['GET'])
@require_auth
def get_profile():
    """Get user profile endpoint."""
    try:
        user_id = request.user_id
        profile = user_model.get_profile(user_id)
        
        if not profile:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify(profile), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get profile: {str(e)}'}), 500


@app.route('/api/home', methods=['GET'])
@require_auth
def home():
    """Protected home endpoint."""
    try:
        user_id = request.user_id
        user = user_model.find_by_id(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'message': 'Welcome to the secure dashboard',
            'user': {
                'id': str(user['_id']),
                'email': user['email'],
                'fingerprint_enrolled': user.get('fingerprint_enrolled', False)
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to access home: {str(e)}'}), 500


@app.route('/api/enroll-fingerprint', methods=['POST'])
@require_auth
def enroll_fingerprint():
    """Enroll or update fingerprint template."""
    try:
        user_id = request.user_id
        data = request.get_json()
        
        fingerprint_data = data.get('fingerprint_data', {})
        
        if not fingerprint_data:
            return jsonify({'error': 'Fingerprint data is required'}), 400
        
        # Process fingerprint data
        template_dict = fingerprint_processor.generate_template_from_webauthn(fingerprint_data)
        template_json = fingerprint_processor.create_template(template_dict)
        
        # Encrypt template
        encrypted_template = encryption_service.encrypt_template(template_json)
        
        # Update user
        success = user_model.update_fingerprint_template(user_id, encrypted_template)
        
        if success:
            return jsonify({
                'message': 'Fingerprint enrolled successfully'
            }), 200
        else:
            return jsonify({'error': 'Failed to enroll fingerprint'}), 500
        
    except Exception as e:
        return jsonify({'error': f'Fingerprint enrollment failed: {str(e)}'}), 500


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)
