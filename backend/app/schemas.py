from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, StringConstraints, field_validator

Tag = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=24)]
Status = Literal["pending", "accepted", "rejected"]


class Schema(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, from_attributes=True)


class ProjectInput(Schema):
    title: str = Field(min_length=1, max_length=80)
    description: str = Field(min_length=1, max_length=1000)
    role: str = Field(min_length=1, max_length=60)
    tags: list[Tag] = Field(min_length=1, max_length=6)

    @field_validator("tags")
    @classmethod
    def unique_tags(cls, tags: list[str]) -> list[str]:
        return list(dict.fromkeys(tags))


class ProjectView(ProjectInput):
    id: int


class ApplicationInput(Schema):
    project_id: PositiveInt
    applicant: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_.-]+$")

    @field_validator("applicant")
    @classmethod
    def normalize_login(cls, login: str) -> str:
        return login.lower()


class StatusChange(Schema):
    status: Status


class ApplicationView(ApplicationInput):
    id: int
    status: Status

