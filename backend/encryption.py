"""
Encryption utilities for secure biometric template storage.
Uses AES-256 encryption for fingerprint templates.
"""

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64
import os


class EncryptionService:
    """Service for encrypting and decrypting biometric templates."""
    
    def __init__(self, encryption_key: str = None):
        """
        Initialize encryption service.
        
        Args:
            encryption_key: Base64-encoded encryption key. If None, generates a new one.
        """
        if encryption_key:
            # Use provided key
            self.key = encryption_key.encode() if isinstance(encryption_key, str) else encryption_key
        else:
            # Generate new key from environment or create one
            key_material = os.getenv('ENCRYPTION_KEY', 'default-key-material-for-development-only')
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=b'biometric_salt_2024',
                iterations=100000,
                backend=default_backend()
            )
            key = base64.urlsafe_b64encode(kdf.derive(key_material.encode()))
            self.key = key
        
        self.cipher = Fernet(self.key)
    
    def encrypt_template(self, template_data: str) -> str:
        """
        Encrypt fingerprint template data.
        
        Args:
            template_data: String representation of fingerprint template
            
        Returns:
            Base64-encoded encrypted template
        """
        if not template_data:
            raise ValueError("Template data cannot be empty")
        
        encrypted = self.cipher.encrypt(template_data.encode())
        return base64.b64encode(encrypted).decode('utf-8')
    
    def decrypt_template(self, encrypted_template: str) -> str:
        """
        Decrypt fingerprint template data.
        
        Args:
            encrypted_template: Base64-encoded encrypted template
            
        Returns:
            Decrypted template string
        """
        if not encrypted_template:
            raise ValueError("Encrypted template cannot be empty")
        
        encrypted_bytes = base64.b64decode(encrypted_template.encode('utf-8'))
        decrypted = self.cipher.decrypt(encrypted_bytes)
        return decrypted.decode('utf-8')
    
    @staticmethod
    def generate_key() -> str:
        """Generate a new encryption key."""
        return Fernet.generate_key().decode('utf-8')


# Global encryption service instance
encryption_service = EncryptionService()
