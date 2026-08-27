from pydantic import BaseModel
from typing import List, Optional


class ProfileResponse(BaseModel):
    name: str
    headline: Optional[str] = None
    location: Optional[str] = None
    about: Optional[str] = None
    experience: List[dict] = []
    education: List[dict] = []
    skills: List[str] = []
    certifications: List[dict] = []
    languages: List[str] = []
