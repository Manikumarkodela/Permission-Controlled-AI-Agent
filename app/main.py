"""Interactive entry point. This intentionally uses JSON instead of an LLM."""

import argparse
import json
from typing import Any

from .agent import PermissionControlledAgent, ROLE_PERMISSIONS
from .database import TaskDatabase


def console_approval(tool: str, parameters: dict[str, Any]) -> bool:
    print(f"\nApproval required: {tool} with {json.dumps(parameters)}")
    return input("Allow this database change? Type 'yes': ").strip().lower() == "yes"


def main() -> None:
    parser = argparse.ArgumentParser(description="Permission-controlled learning agent")
    parser.add_argument("--role", choices=ROLE_PERMISSIONS.keys(), default="viewer")
    parser.add_argument("--db", default="data/agent.db", help="SQLite database path")
    args = parser.parse_args()

    db = TaskDatabase(args.db)
    agent = PermissionControlledAgent(db, args.role, console_approval)
    print(f"Agent ready as '{args.role}'. Paste JSON, or type 'exit'.")
    try:
        while True:
            line = input("> ").strip()
            if line.lower() in {"exit", "quit"}:
                break
            try:
                raw_request = json.loads(line)
                if not isinstance(raw_request, dict):
                    raise ValueError("JSON must be an object")
            except (json.JSONDecodeError, ValueError) as error:
                print(json.dumps({"ok": False, "message": f"Invalid JSON: {error}"}))
                continue
            print(agent.handle(raw_request).model_dump_json())
    finally:
        db.close()


if __name__ == "__main__":
    main()
