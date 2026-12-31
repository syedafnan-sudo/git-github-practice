"""Authentication helper endpoint."""

from fastapi import APIRouter, Depends

from ..config import ROLE_LEVEL
from ..models import WhoAmI
from ..security import get_role
from ..service import AUTH_ERRORS

router = APIRouter(tags=["Auth"])


@router.get("/whoami", response_model=WhoAmI, responses=AUTH_ERRORS,
            summary="Show the role of your API key")
def whoami(role: str = Depends(get_role)):
    level = ROLE_LEVEL[role]
    return {
        "role": role,
        "can_access": [name for name, lvl in ROLE_LEVEL.items() if lvl <= level],
    }
