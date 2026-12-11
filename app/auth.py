
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


security = HTTPBearer(auto_error=False)


# Demo identities and tokens.
# These are for local project demonstration only.
DEMO_USERS = {
    "employee-101-token": {
        "user_id": 101,
        "role": "employee"
    },
    "employee-102-token": {
        "user_id": 102,
        "role": "employee"
    },
    "employee-103-token": {
        "user_id": 103,
        "role": "employee"
    },
    "employee-104-token": {
        "user_id": 104,
        "role": "employee"
    },
    "manager-201-token": {
        "user_id": 201,
        "role": "manager"
    },
    "manager-202-token": {
        "user_id": 202,
        "role": "manager"
    },
    "hr-admin-301-token": {
        "user_id": 301,
        "role": "hr_admin"
    }
}


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    token = credentials.credentials

    user = DEMO_USERS.get(token)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token"
        )

    return user
