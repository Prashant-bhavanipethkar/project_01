from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class GalleryImageOut(ORMModel):
    id: int
    title: str
    url: str
    alt: str
    author: str
    license: str
    source_url: str
    category: str


class TeachingOut(ORMModel):
    id: int
    title: str
    description: str


class WisdomOut(ORMModel):
    id: int
    text: str


class ReflectionIn(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    message: str = Field(min_length=1, max_length=500)

    @field_validator("name", "message")
    @classmethod
    def strip_and_require(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("must not be blank")
        return v


class ReflectionOut(ORMModel):
    id: int
    name: str
    message: str
    created_at: datetime
