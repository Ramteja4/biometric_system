"""
Authentication utilities including JWT token generation and password hashing.
"""

import jwt
import bcrypt
from datetime import datetime, timedelta
from typing import Optional
import os
from functools import wraps
from flask import request, jsonify


class AuthService:
    """Service for authentication operations."""
    
    def __init__(self):
        self.secret_key = os.getenv('JWT_SECRET_KEY', 'default-secret-key-change-in-production')
        self.algorithm = 'HS256'
        self.token_expiry = timedelta(hours=24)
    
    def hash_password(self, password: str) -> str:
        """
        Hash a password using bcrypt.
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password string
        """
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """
        Verify a password against its hash.
        
        Args:
            password: Plain text password
            password_hash: Hashed password
            
        Returns:
            True if password matches
        """
        return bcrypt.checkpw(
            password.encode('utf-8'),
            password_hash.encode('utf-8')
        )
    
    def generate_token(self, user_id: str, email: str) -> str:
        """
        Generate JWT token for authenticated user.
        
        Args:
            user_id: User ID
            email: User email
            
        Returns:
            JWT token string
        """
        payload = {
            'user_id': user_id,
            'email': email,
            'exp': datetime.utcnow() + self.token_expiry,
            'iat': datetime.utcnow()
        }
        
        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return token
    
    def verify_token(self, token: str) -> dict:
        """
        Verify and decode JWT token.
        
        Args:
            token: JWT token string
            
        Returns:
            Decoded token payload or None if invalid
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    def get_token_from_request(self) -> Optional[str]:
        """Extract JWT token from request headers."""
        auth_header = request.headers.get('Authorization')
        if auth_header:
            try:
                return auth_header.split(' ')[1]  # Bearer <token>
            except:
                return None
        return None


# Global auth service instance
auth_service = AuthService()


def require_auth(f):
    """
    Decorator to require authentication for API endpoints.
    
    Usage:
        @app.route('/api/protected')
        @require_auth
        def protected_route():
            user_id = request.user_id
            ...
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = auth_service.get_token_from_request()
        
        if not token:
            return jsonify({'error': 'Authentication required'}), 401
        
        payload = auth_service.verify_token(token)
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Attach user info to request
        request.user_id = payload['user_id']
        request.user_email = payload['email']
        
        return f(*args, **kwargs)
    
    return decorated_function
