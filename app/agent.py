"""Policy enforcement: validate -> authorize -> approve -> execute."""

import uuid
from collections.abc import Callable
from typing import Any

from pydantic import TypeAdapter, ValidationError

from .audit import audit
from .database import TaskDatabase
from .models import (
    AddTaskRequest,
    CompleteTaskRequest,
    DeleteTaskRequest,
    ListTasksRequest,
    ToolResult,
    ValidatedRequest,
)

REQUEST_ADAPTER = TypeAdapter(ValidatedRequest)
WRITE_TOOLS = frozenset({"add_task", "complete_task", "delete_task"})
ROLE_PERMISSIONS = {
    "viewer": frozenset({"list_tasks"}),
    "editor": frozenset({"list_tasks", *WRITE_TOOLS}),
}
Approval = Callable[[str, dict[str, Any]], bool]


class PermissionControlledAgent:
    def __init__(self, db: TaskDatabase, role: str, approve: Approval) -> None:
        if role not in ROLE_PERMISSIONS:
            raise ValueError(f"Unknown role: {role}")
        self.db = db
        self.role = role
        self.approve = approve

    def handle(self, raw_request: dict[str, Any]) -> ToolResult:
        request_id = str(uuid.uuid4())
        tool_name = raw_request.get("tool", "unknown")
        audit("tool_requested", request_id=request_id, role=self.role, tool=tool_name)

        try:
            request = REQUEST_ADAPTER.validate_python(raw_request)
        except ValidationError:
            audit("tool_rejected", request_id=request_id, reason="validation_failed", tool=tool_name)
            return ToolResult(ok=False, message="Invalid tool request.")

        if request.tool not in ROLE_PERMISSIONS[self.role]:
            audit("tool_rejected", request_id=request_id, reason="permission_denied", tool=request.tool)
            return ToolResult(ok=False, message=f"Role '{self.role}' cannot use '{request.tool}'.")

        if request.tool in WRITE_TOOLS:
            # model_dump provides the exact validated parameters shown to a human.
            if not self.approve(request.tool, request.model_dump()):
                audit("tool_rejected", request_id=request_id, reason="approval_denied", tool=request.tool)
                return ToolResult(ok=False, message="Database change was not approved.")
            audit("approval_granted", request_id=request_id, tool=request.tool)

        result = self._execute(request)
        audit("tool_completed", request_id=request_id, tool=request.tool, ok=result.ok)
        return result

    def _execute(self, request: ValidatedRequest) -> ToolResult:
        if isinstance(request, ListTasksRequest):
            return ToolResult(ok=True, message="Tasks retrieved.", data=self.db.list_tasks())
        if isinstance(request, AddTaskRequest):
            task_id = self.db.add_task(request.title, request.priority)
            return ToolResult(ok=True, message="Task added.", data={"task_id": task_id})
        if isinstance(request, CompleteTaskRequest):
            changed = self.db.complete_task(request.task_id)
            return ToolResult(ok=changed, message="Task completed." if changed else "Task not found.")
        if isinstance(request, DeleteTaskRequest):
            changed = self.db.delete_task(request.task_id)
            return ToolResult(ok=changed, message="Task deleted." if changed else "Task not found.")
        raise RuntimeError("Validated request type has no execution handler")
