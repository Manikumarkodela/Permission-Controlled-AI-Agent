from app.agent import PermissionControlledAgent
from app.database import TaskDatabase


def make_agent(role: str, approval: bool = True) -> PermissionControlledAgent:
    db = TaskDatabase(":memory:")
    return PermissionControlledAgent(db, role, lambda _tool, _params: approval)


def test_viewer_can_read_but_cannot_write() -> None:
    agent = make_agent("viewer")
    assert agent.handle({"tool": "list_tasks"}).ok is True
    result = agent.handle({"tool": "add_task", "title": "blocked"})
    assert result.ok is False
    assert "cannot use" in result.message


def test_write_needs_approval() -> None:
    agent = make_agent("editor", approval=False)
    result = agent.handle({"tool": "add_task", "title": "needs approval"})
    assert result.ok is False
    assert agent.handle({"tool": "list_tasks"}).data == []


def test_validated_write_and_strict_schema() -> None:
    agent = make_agent("editor")
    created = agent.handle({"tool": "add_task", "title": "learn", "priority": 2})
    assert created.ok is True
    assert agent.handle({"tool": "add_task", "title": "   ", "unexpected": True}).ok is False
    assert agent.handle({"tool": "list_tasks"}).data == [
        {"id": 1, "title": "learn", "priority": 2, "completed": 0}
    ]
