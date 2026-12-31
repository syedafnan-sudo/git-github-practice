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
