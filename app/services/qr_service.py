import json
import base64
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Dict, Optional
from io import BytesIO
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding
import qrcode
from app.config import settings


class QRService:
    """Service for QR code generation, encryption, and validation"""
    
    @staticmethod
    def _get_encryption_key() -> bytes:
        """Get encryption key as bytes (must be 32 bytes for AES-256)"""
        key = settings.QR_ENCRYPTION_KEY.encode('utf-8')
        # Ensure key is exactly 32 bytes
        return hashlib.sha256(key).digest()
    
    @staticmethod
    def _encrypt_payload(payload: Dict) -> str:
        """
        Encrypt payload using AES-256-CBC
        Returns base64 encoded ciphertext with IV prepended
        """
        # Convert payload to JSON
        json_data = json.dumps(payload).encode('utf-8')
        
        # Generate random IV (Initialization Vector)
        iv = secrets.token_bytes(16)
        
        # Create cipher
        key = QRService._get_encryption_key()
        cipher = Cipher(
            algorithms.AES(key),
            modes.CBC(iv),
            backend=default_backend()
        )
        
        # Pad data to block size (16 bytes for AES)
        padder = padding.PKCS7(128).padder()
        padded_data = padder.update(json_data) + padder.finalize()
        
        # Encrypt
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(padded_data) + encryptor.finalize()
        
        # Prepend IV to ciphertext and encode as base64
        encrypted_data = iv + ciphertext
        encoded_data = base64.b64encode(encrypted_data).decode('utf-8')
        
        return encoded_data
    
    @staticmethod
    def _decrypt_payload(encrypted_data: str) -> Dict:
        """
        Decrypt payload using AES-256-CBC
        Returns decrypted dictionary
        """
        try:
            # Decode from base64
            encrypted_bytes = base64.b64decode(encrypted_data)
            
            # Extract IV (first 16 bytes) and ciphertext
            iv = encrypted_bytes[:16]
            ciphertext = encrypted_bytes[16:]
            
            # Create cipher
            key = QRService._get_encryption_key()
            cipher = Cipher(
                algorithms.AES(key),
                modes.CBC(iv),
                backend=default_backend()
            )
            
            # Decrypt
            decryptor = cipher.decryptor()
            padded_data = decryptor.update(ciphertext) + decryptor.finalize()
            
            # Unpad data
            unpadder = padding.PKCS7(128).unpadder()
            json_data = unpadder.update(padded_data) + unpadder.finalize()
            
            # Parse JSON
            payload = json.loads(json_data.decode('utf-8'))
            
            return payload
        except Exception as e:
            raise ValueError(f"Failed to decrypt QR code: {str(e)}")
    
    @staticmethod
    def generate_qr_code_data(location_id: int) -> Dict:
        """
        Generate QR code payload for a location
        Returns dict with encrypted data and metadata
        """
        # Create expiration time
        issued_at = datetime.utcnow()
        expires_at = issued_at + timedelta(minutes=settings.QR_CODE_EXPIRY_MINUTES)
        
        # Create payload
        payload = {
            "location_id": location_id,
            "issued_at": issued_at.isoformat(),
            "expires_at": expires_at.isoformat(),
            "nonce": secrets.token_urlsafe(16)
        }
        
        # Encrypt payload
        encrypted_data = QRService._encrypt_payload(payload)
        
        # Create hash for database storage
        code_hash = hashlib.sha256(encrypted_data.encode('utf-8')).hexdigest()
        
        return {
            "encrypted_data": encrypted_data,
            "code_hash": code_hash,
            "expires_at": expires_at,
            "location_id": location_id
        }
    
    @staticmethod
    def validate_qr_code_data(encrypted_data: str) -> Dict:
        """
        Validate and decrypt QR code data
        Raises ValueError if invalid or expired
        """
        # Decrypt payload
        payload = QRService._decrypt_payload(encrypted_data)
        
        # Validate structure
        required_fields = ["location_id", "issued_at", "expires_at", "nonce"]
        for field in required_fields:
            if field not in payload:
                raise ValueError(f"Invalid QR code: missing {field}")
        
        # Check expiration
        expires_at = datetime.fromisoformat(payload["expires_at"])
        if datetime.utcnow() > expires_at:
            raise ValueError("QR code has expired")
        
        return payload
    
    @staticmethod
    def generate_qr_image(data: str) -> str:
        """
        Generate QR code image from data
        Returns base64 encoded PNG image
        """
        # Create QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        # Create image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to base64
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        return f"data:image/png;base64,{img_base64}"
    
    @staticmethod
    def calculate_code_hash(encrypted_data: str) -> str:
        """Calculate SHA-256 hash of encrypted QR code data"""
        return hashlib.sha256(encrypted_data.encode('utf-8')).hexdigest()
