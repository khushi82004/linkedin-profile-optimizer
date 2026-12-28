"""Profile data structure used by the optimizer."""
from typing import TypedDict


class Experience(TypedDict, total=False):
    title: str
    description: str


class Profile(TypedDict, total=False):
    name: str
    headline: str
    summary: str
    skills: list[str]
    experience: list[Experience]
    education: list[str]
    certifications: list[str]


TEXT_FIELDS = ("name", "headline", "summary")
LIST_FIELDS = ("skills", "education", "certifications")
