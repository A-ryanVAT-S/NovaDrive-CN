# Location: /coordinator/auth.py
"""
Authentication Module using Firebase
Handles user authentication and token validation
"""

import logging
from typing import Optional, Dict
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# Firebase Admin SDK (will be installed via requirements.txt)
try:
    import firebase_admin
    from firebase_admin import credentials, auth
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    logging.warning("Firebase Admin SDK not installed. Authentication will be disabled.")

from . import config

logger = logging.getLogger(__name__)

# Security scheme for bearer token
security = HTTPBearer()

# Firebase app instance
_firebase_app = None


def initialize_firebase():
    """
    Initialize Firebase Admin SDK
    Call this once during application startup
    """
    global _firebase_app
    
    if not FIREBASE_AVAILABLE:
        logger.warning("Firebase not available. Authentication disabled.")
        return
    
    try:
        # Check if already initialized
        if _firebase_app is not None:
            logger.info("Firebase already initialized")
            return
        
        # Initialize with service account credentials
        cred = credentials.Certificate(config.FIREBASE_CREDENTIALS_PATH)
        _firebase_app = firebase_admin.initialize_app(cred)
        logger.info("Firebase Admin SDK initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize Firebase: {str(e)}")
        logger.warning("Authentication will be disabled")


def verify_firebase_token(id_token: str) -> Dict:
    """
    Verify Firebase ID token and return user information
    
    Args:
        id_token: Firebase ID token from client
        
    Returns:
        Dictionary with user information (uid, email, etc.)
        
    Raises:
        HTTPException: If token is invalid
    """
    if not FIREBASE_AVAILABLE or _firebase_app is None:
        # For development without Firebase
        logger.warning("Firebase not configured. Bypassing authentication.")
        return {
            "uid": "dev_user",
            "email": "dev@novadrive.local",
            "email_verified": True
        }
    
    try:
        # Verify the ID token
        decoded_token = auth.verify_id_token(id_token)
        
        logger.info(f"Token verified for user: {decoded_token.get('uid')}")
        return decoded_token
        
    except auth.InvalidIdTokenError:
        logger.warning("Invalid Firebase token provided")
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except auth.ExpiredIdTokenError:
        logger.warning("Expired Firebase token provided")
        raise HTTPException(status_code=401, detail="Authentication token has expired")
    except Exception as e:
        logger.error(f"Error verifying token: {str(e)}")
        raise HTTPException(status_code=401, detail="Authentication failed")


async def get_current_user(credentials: HTTPAuthorizationCredentials = Security(security)) -> Dict:
    """
    Dependency to get current authenticated user
    Use this in FastAPI endpoints to require authentication
    
    Usage:
        @app.get("/protected")
        async def protected_route(user: dict = Depends(get_current_user)):
            # user contains uid, email, etc.
            pass
    
    Args:
        credentials: HTTP Authorization header with Bearer token
        
    Returns:
        User information dictionary
        
    Raises:
        HTTPException: If authentication fails
    """
    token = credentials.credentials
    user_info = verify_firebase_token(token)
    return user_info


def require_auth(user: Dict = Security(get_current_user)) -> Dict:
    """
    Simplified dependency for requiring authentication
    """
    return user
