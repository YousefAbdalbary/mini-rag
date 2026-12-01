from bson import ObjectId

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    field_validator
)


class Project(BaseModel):

    model_config = ConfigDict(
        arbitrary_types_allowed= True )
    id: ObjectId | None = Field(
        default=None,
        alias="_id"
    )

    project_id: str = Field(
        ...,
        min_length=1
    )

    @field_validator("project_id")
    @classmethod
    def validate_project_id(cls, value: str):

        if not value.isalnum():
            raise ValueError(
                "Project ID must be alphanumeric"
            )

        return value