from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, jwk
from jose.utils import base64url_decode
import os
import httpx
from dotenv import load_dotenv
from pathlib import Path

# Load env variables
env_path = Path(__file__).resolve().parent.parent.parent / '.env'
load_dotenv(env_path)

CLERK_ISSUER = os.getenv("CLERK_ISSUER")
CLERK_JWKS_URL = os.getenv("CLERK_JWKS_URL")

security = HTTPBearer()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        print("Verifying token...") # Debug log
        
        # 1. Get Key ID (kid) from Header
        headers = jwt.get_unverified_headers(token)
        kid = headers.get("kid")
        if not kid:
            raise HTTPException(status_code=401, detail="Invalid token header (missing kid)")

        # 2. Fetch JWKS (Cache this in production!)
        print(f"Fetching JWKS from {CLERK_JWKS_URL}...")
        async with httpx.AsyncClient() as client:
            response = await client.get(CLERK_JWKS_URL)
            jwks = response.json()
        
        # 3. Find matching key
        key = next((k for k in jwks["keys"] if k["kid"] == kid), None)
        if not key:
            raise HTTPException(status_code=401, detail="Invalid token (key not found)")

        # 4. Verify Signature
        payload = jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            audience=None, # Clerk doesn't set aud by default for frontend tokens? Check config.
            issuer=CLERK_ISSUER,
            options={"verify_aud": False} # Relax check for now
        )
        
        print(f"Token verified for user: {payload.get('sub')}")
        return payload.get("sub")

    except jwt.ExpiredSignatureError:
        print("Token expired")
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.JWTError as e:
        print(f"JWT Error: {e}")
        raise HTTPException(status_code=401, detail=f"Could not validate credentials: {e}")
    except Exception as e:
        print(f"Auth Error: {e}")
        raise HTTPException(status_code=500, detail="Authentication failed")
