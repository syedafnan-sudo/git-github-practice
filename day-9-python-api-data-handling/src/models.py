"""Pydantic models used for API responses."""

from pydantic import BaseModel, ConfigDict, Field


class User(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": {
        "id": 1, "name": "Afnan", "username": "afnan",
        "email": "afnan@example.com", "city": "Bengaluru",
    }})

    id: int = Field(description="Unique user id")
    name: str
    username: str
    email: str
    city: str


class UsersResponse(BaseModel):
    count: int = Field(description="Number of users returned")
    users: list[User]


class CitySummary(BaseModel):
    total: int
    by_city: dict[str, int]


class Message(BaseModel):
    message: str


class Health(BaseModel):
    status: str


class ViewerUser(BaseModel):
    """Compact record for viewers: no contact details."""
    id: int
    name: str
    city: str


class WhoAmI(BaseModel):
    role: str
    can_access: list[str]


class ActivitySnapshot(BaseModel):
    since: str = Field(description="When counting started (server start), ISO time")
    total: int
    denied: int = Field(description="Requests rejected with 401 or 403")
    by_interface: dict[str, int]
    by_status: dict[str, int]


class CacheRefresh(BaseModel):
    refreshed: bool
    users_loaded: int
