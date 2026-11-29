import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from agent.agent import ResearchAgent
from agent.llm import ModelError


def response(content=None, calls=None):
    return SimpleNamespace(choices=[SimpleNamespace(
        message=SimpleNamespace(content=content, tool_calls=calls)
    )])


class ToolCall:
    def __init__(self, identifier, name, arguments):
        self.id = identifier
        self.function = SimpleNamespace(name=name, arguments=arguments)

    def model_dump(self):
        return {"id": self.id, "type": "function", "function": vars(self.function)}


class AgentFlowTests(unittest.TestCase):
    def test_research_run_recovers_and_writes_escaped_monitor(self):
        goal = "Find a source and calculate the number of days in two weeks."
        source = "https://example.test/calendar"
        tool_name = "<script>fixture</script>"
        calls = [
            ToolCall("malformed", tool_name, "[]"),
            ToolCall("arithmetic", "calculator", '{"expression":"7 * 2"}'),
            ToolCall("source", "web_search", '{"query":"calendar"}'),
        ]
        replies = [
            response(json.dumps({"plan": ["Find a source", "Calculate the duration"]})),
            response(calls=calls),
            response('{"summary":"Evidence gathered."}'),
            response(json.dumps({"summary": "Evidence gathered.", "findings": [
                {"claim": "A week has seven days.", "source_urls": [source, "https://example.test/invented"]}
            ]})),
        ]
        from agent.tools import execute_tool as actual_tool

        def tool(name, args):
            if name == "web_search":
                return {"results": [{"url": source, "title": "Calendar", "snippet": "Seven days per week."}]}
            return actual_tool(name, args)

        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            agent = ResearchAgent(folder, inject_failure=True)
            with patch.object(agent, "_chat", side_effect=replies), patch("agent.agent.execute_tool", side_effect=tool):
                result = agent.run(goal)

            self.assertEqual(result["tool_calls"], 3)
            self.assertEqual(result["recovery_count"], 1)
            self.assertEqual(result["report"]["completion_status"], "model_finished")
            self.assertEqual(result["report"]["findings"][0]["source_urls"], [source])
            self.assertTrue(any(item["details"].endswith("14") for item in result["report"]["findings"]))
            self.assertEqual({p.name for p in Path(folder).iterdir()}, {
                "report.md", "report.json", "trace.jsonl", "monitoring.json", "monitoring.html"
            })
            monitor = (Path(folder) / "monitoring.html").read_text(encoding="utf-8")
            self.assertIn("&lt;script&gt;fixture&lt;/script&gt;", monitor)
            self.assertNotIn(tool_name, monitor)

    def test_planner_rejects_non_object_response(self):
        with tempfile.TemporaryDirectory() as folder:
            agent = ResearchAgent(folder)
            with patch.object(agent, "_chat", return_value=response("[]")):
                with self.assertRaisesRegex(ModelError, "invalid plan"):
                    agent._plan("Fixture")
