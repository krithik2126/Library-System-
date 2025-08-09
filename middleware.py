from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, HTTPException, status
from jose import jwt, JWTError
from backend.models import User
from backend.database import SessionLocal
from backend.auth import SECRET_KEY, ALGORITHM

# -------------------------------
# Public paths (skip auth check)
# -------------------------------
EXCLUDE_PATHS = {
    "/", "/login", "/register", "/users",
    "/docs", "/openapi.json", "/redoc",
}

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path

        # Allow unauthenticated access to EXCLUDE_PATHS and static files
        if path in EXCLUDE_PATHS or path.startswith("/static") or (path.startswith("/books") and request.method == "GET"):
            return await call_next(request)

        # Check for Authorization header
        auth_header: str = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing or invalid Authorization header"
            )

        token = auth_header.split(" ")[1]

        try:
            # Decode JWT token
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id = payload.get("user_id")
            name = payload.get("name")
            role = payload.get("role")

            if not user_id or not role:
                raise HTTPException(status_code=401, detail="Invalid token payload")

            # Verify user exists in DB (sync OK here)
            db = SessionLocal()
            try:
                user = db.query(User).filter(User.id == user_id).first()
                if not user:
                    raise HTTPException(status_code=401, detail="User not found")

                # Attach simplified user dict to request state
                request.state.user = {
                    "user_id": user.id,
                    "name": user.name,
                    "role": user.role
                }
            finally:
                db.close()

        except JWTError:
            raise HTTPException(status_code=401, detail="Invalid or expired token")

        return await call_next(request)
