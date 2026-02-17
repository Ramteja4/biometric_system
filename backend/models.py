"""
Database models for the biometric authentication system.
"""

from datetime import datetime
from typing import Optional
from pymongo import MongoClient
from bson import ObjectId
import os


class User:
    """User model for authentication system."""
    
    def __init__(self, db_collection):
        self.collection = db_collection
    
    def create_user(self, email: str, password_hash: str, profile_data: dict) -> dict:
        """
        Create a new user in the database.
        
        Args:
            email: User email address
            password_hash: Hashed password
            profile_data: User profile information
            
        Returns:
            Created user document
        """
        user_doc = {
            'email': email.lower(),
            'password_hash': password_hash,
            'profile': {
                'first_name': profile_data.get('first_name', ''),
                'last_name': profile_data.get('last_name', ''),
                'phone': profile_data.get('phone', ''),
                'created_at': datetime.utcnow().isoformat()
            },
            'fingerprint_template': None,  # Encrypted template
            'fingerprint_enrolled': False,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow(),
            'last_login': None
        }
        
        result = self.collection.insert_one(user_doc)
        user_doc['_id'] = result.inserted_id
        return user_doc
    
    def find_by_email(self, email: str) -> Optional[dict]:
        """Find user by email address."""
        return self.collection.find_one({'email': email.lower()})
    
    def find_by_id(self, user_id: str) -> Optional[dict]:
        """Find user by ID."""
        try:
            return self.collection.find_one({'_id': ObjectId(user_id)})
        except:
            return None
    
    def update_fingerprint_template(self, user_id: str, encrypted_template: str) -> bool:
        """
        Update user's encrypted fingerprint template.
        
        Args:
            user_id: User ID
            encrypted_template: Encrypted template string
            
        Returns:
            True if update successful
        """
        try:
            result = self.collection.update_one(
                {'_id': ObjectId(user_id)},
                {
                    '$set': {
                        'fingerprint_template': encrypted_template,
                        'fingerprint_enrolled': True,
                        'updated_at': datetime.utcnow()
                    }
                }
            )
            return result.modified_count > 0
        except:
            return False
    
    def update_last_login(self, user_id: str) -> bool:
        """Update user's last login timestamp."""
        try:
            result = self.collection.update_one(
                {'_id': ObjectId(user_id)},
                {
                    '$set': {
                        'last_login': datetime.utcnow()
                    }
                }
            )
            return result.modified_count > 0
        except:
            return False
    
    def get_profile(self, user_id: str) -> Optional[dict]:
        """
        Get user profile (without sensitive data).
        
        Args:
            user_id: User ID
            
        Returns:
            User profile dictionary
        """
        user = self.find_by_id(user_id)
        if not user:
            return None
        
        return {
            'id': str(user['_id']),
            'email': user['email'],
            'profile': user.get('profile', {}),
            'fingerprint_enrolled': user.get('fingerprint_enrolled', False),
            'created_at': user.get('created_at').isoformat() if user.get('created_at') else None,
            'last_login': user['last_login'].isoformat() if user.get('last_login') else None
        }


class Database:
    """Database connection manager."""
    
    def __init__(self):
        self.client = None
        self.db = None
        self.users_collection = None
    
    def connect(self):
        """Connect to MongoDB Atlas."""
        mongodb_uri = os.getenv('MONGODB_URI')
        if not mongodb_uri:
            raise ValueError("mongodb uri not found")
        
        self.client = MongoClient(mongodb_uri)
        self.db = self.client.get_database()
        self.users_collection = self.db.users
        
        # Create indexes
        self.users_collection.create_index('email', unique=True)
        
        return self
    
    def get_user_model(self) -> User:
        """Get User model instance."""
        if not self.users_collection:
            self.connect()
        return User(self.users_collection)
    
    def close(self):
        """Close database connection."""
        if self.client:
            self.client.close()


# Global database instance
db = Database()
