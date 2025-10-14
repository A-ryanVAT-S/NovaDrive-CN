# coordinator/auth.py
# Firebase authentication

import logging
from typing import Optional, Dict
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

try:
    import firebase_admin
    from firebase_admin import credentials, auth
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    logging.warning("Firebase not installed. Auth disabled.")

from . import config

logger = logging.getLogger(__name__)

security = HTTPBearer()
_firebase_app = None


def initialize_firebase():
    # Set up Firebase on startup
    global _firebase_app
    
    if not FIREBASE_AVAILABLE:
        logger.warning("Firebase not available. Auth disabled.")
        return
    
    try:
        if _firebase_app is not None:
            logger.info("Firebase already initialized")
            return
        
        cred = credentials.Certificate(config.FIREBASE_CREDENTIALS_PATH)
        _firebase_app = firebase_admin.initialize_app(cred)
        logger.info("Firebase initialized")
        
    except Exception as e:
        logger.error(f"Failed to initialize Firebase: {str(e)}")
        logger.warning("Auth will be disabled")


def verify_firebase_token(id_token: str) -> Dict:
    # Check if token is valid and return user info
    if not FIREBASE_AVAILABLE or _firebase_app is None:
        # Dev mode without Firebase
        logger.warning("Firebase not configured. Bypassing auth.")
        return {
            "uid": "dev_user",
            "email": "dev@novadrive.local",
            "email_verified": True
        }
    
    try:
        decoded_token = auth.verify_id_token(id_token)
        logger.info(f"Token verified for user: {decoded_token.get('uid')}")
        return decoded_token
        
    except auth.InvalidIdTokenError:
        logger.warning("Invalid Firebase token")
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except auth.ExpiredIdTokenError:
        logger.warning("Expired Firebase token")
        raise HTTPException(status_code=401, detail="Authentication token has expired")
    except Exception as e:
        logger.error(f"Error verifying token: {str(e)}")
        raise HTTPException(status_code=401, detail="Authentication failed")


async def get_current_user(credentials: HTTPAuthorizationCredentials = Security(security)) -> Dict:
    # Get user from token in request header
    token = credentials.credentials
    user_info = verify_firebase_token(token)
    return user_info


def require_auth(user: Dict = Security(get_current_user)) -> Dict:
    # Simple dependency for protected routes
    return user
