from typing import List

from fastapi import HTTPException
from fastapi import status

from .user import current_user_dep


def role_checker(allowed_roles: List[str]):
    def checker(current_user: current_user_dep):
        user_roles = current_user.roles
        if any(role in user_roles for role in allowed_roles):
            return True
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions. You are not allowed to perform this action",
            )

    return checker
