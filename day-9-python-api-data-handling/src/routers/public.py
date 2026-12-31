"""Public endpoints: no API key required."""

from fastapi import APIRouter

from ..models import Health, Message

router = APIRouter(tags=["Public"])


@router.get("/", response_model=Message, summary="Service banner")
def home():
    return {"message": "Day 9 API is running successfully!"}


@router.get("/health", response_model=Health, summary="Health check")
def health():
    return {"status": "ok"}
