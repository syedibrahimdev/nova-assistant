"""Static checks on nova_workflow.json — catches wiring drift without an n8n instance."""
import json
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = json.loads((ROOT / "nova_workflow.json").read_text(encoding="utf-8"))
NODES = {n["name"]: n for n in WORKFLOW["nodes"]}
TOOL_NODES = {
    name for name, n in NODES.items()
    if n["type"].endswith("Tool") or "serpApiTool" in n["type"] or "toolCalculator" in n["type"]
}
SYSTEM_MESSAGE = NODES["AI Agent"]["parameters"]["options"]["systemMessage"]
# Tool names the prompt tells the model to call, e.g. "- Create_Tasks: ..." or "Tool: Google_Search"
PROMPT_TOOLS = set(re.findall(r"(?:^- |Tool: )([A-Z][A-Za-z]+(?:_[A-Za-z]+)+)\b", SYSTEM_MESSAGE, re.M))


def _connected_tools() -> set[str]:
    return {
        src for src, outs in WORKFLOW["connections"].items()
        for conn in outs.get("ai_tool", []) for edge in conn if edge["node"] == "AI Agent"
    }


def test_prompt_lists_tools() -> None:
    assert len(PROMPT_TOOLS) >= 15, PROMPT_TOOLS


@pytest.mark.parametrize("tool", sorted(PROMPT_TOOLS))
def test_every_prompt_tool_exists_and_is_connected(tool: str) -> None:
    assert tool in NODES, f"prompt mentions {tool}, but no node has that name"
    assert tool in _connected_tools(), f"{tool} exists but is not connected to the agent"


def test_every_tool_node_is_connected() -> None:
    assert TOOL_NODES - _connected_tools() == set()


def test_system_message_has_no_unevaluated_expressions() -> None:
    # The system message is a plain string (no leading '='), so {{ }} is sent literally.
    assert "{{" not in SYSTEM_MESSAGE


def test_memory_is_keyed_per_session() -> None:
    key = NODES["Simple Memory"]["parameters"]["sessionKey"]
    assert key.startswith("=") and "session_id" in key


def test_webhook_requires_auth() -> None:
    assert NODES["Webhook"]["parameters"].get("authentication") == "headerAuth"


def test_expense_id_not_generated_by_llm() -> None:
    expense_id = NODES["Add_Expense"]["parameters"]["columns"]["value"]["ID"]
    assert "$fromAI" not in expense_id


def test_no_real_webhook_urls_committed() -> None:
    tracked = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.split()
    pattern = re.compile(r"webhook/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
    for name in tracked:
        path = ROOT / name
        if path.suffix in {".py", ".json", ".md", ".example", ""} and path.is_file():
            assert not pattern.search(path.read_text(encoding="utf-8", errors="ignore")), name
