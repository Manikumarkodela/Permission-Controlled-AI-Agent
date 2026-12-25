"""Strict schemas for requests crossing the agent/tool boundary."""

from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ToolRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: str


class ListTasksRequest(ToolRequest):
    tool: Literal["list_tasks"]


class AddTaskRequest(ToolRequest):
    tool: Literal["add_task"]
    title: Annotated[str, Field(min_length=1, max_length=120)]
    priority: Annotated[int, Field(ge=1, le=5)] = 3

    @field_validator("title")
    @classmethod
    def title_must_contain_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("title must contain non-whitespace text")
        return value


class CompleteTaskRequest(ToolRequest):
    tool: Literal["complete_task"]
    task_id: Annotated[int, Field(gt=0)]


class DeleteTaskRequest(ToolRequest):
    tool: Literal["delete_task"]
    task_id: Annotated[int, Field(gt=0)]


ValidatedRequest = Annotated[
    Union[ListTasksRequest, AddTaskRequest, CompleteTaskRequest, DeleteTaskRequest],
    Field(discriminator="tool"),
]


class ToolResult(BaseModel):
    ok: bool
    message: str
    data: dict | list[dict] | None = None
