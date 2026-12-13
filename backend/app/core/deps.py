import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.user import Role, User

bearer_scheme = HTTPBearer(auto_error=False)  # adds the "Authorize" button in Swagger


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Reads the JWT, loads the user. Any logged-in user passes (any role)."""
    unauthorized = HTTPException(
        status_code=401, detail="Not authenticated or token expired.", headers={"WWW-Authenticate": "Bearer"}
    )
    if creds is None:
        raise unauthorized
    try:
        payload = decode_access_token(creds.credentials)
    except jwt.PyJWTError:
        raise unauthorized

    user_id = payload.get("sub")
    user = db.get(User, user_id) if isinstance(user_id, str) else None
    if user is None:
        raise unauthorized
    # Checked on EVERY request, so blocking a customer cuts off their existing token immediately
    if not user.is_active:
        raise HTTPException(403, "Your account is blocked or deactivated.")
    return user


def require_roles(*allowed: Role):
    """Dependency factory, the equivalent of @PreAuthorize("hasRole(...)")."""

    def checker(user: User = Depends(get_current_user)) -> User:
        if user.must_change_password:
            raise HTTPException(403, "You must change your temporary password first.")
        if user.role not in allowed:  # role comes from the DB, not from the token
            raise HTTPException(403, "You do not have permission to access this resource.")
        return user

    return checker


require_customer = require_roles(Role.CUSTOMER)
require_seller = require_roles(Role.SELLER)
require_admin = require_roles(Role.ADMIN)