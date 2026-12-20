import json

import pytest

from api import MemoryRespondAPI, make_respond_api
from interface import OpenAIChatAgent, parse_summary, prompt_template


def test_parse_summary_reads_valid_json():
    raw = json.dumps({"summary": "Adds two numbers", "title": "add()"})
    result = parse_summary(raw, OpenAIChatAgent.Summary)
    assert result.title == "add()"
    assert result.summary == "Adds two numbers"


def test_parse_summary_repairs_truncated_json():
    raw = '{"summary": "Sorts a list", "title": "sort"'
    assert parse_summary(raw, OpenAIChatAgent.Summary).title == "sort"


def test_parse_summary_never_evaluates_code():
    with pytest.raises(json.JSONDecodeError):
        parse_summary("__import__('os').system('echo pwned')", OpenAIChatAgent.Summary)


def test_prompt_template_includes_input_and_context():
    prompt = prompt_template("what does foo do?", ["def foo(): ...", "foo()"])
    assert "what does foo do?" in prompt
    assert "def foo(): ..., foo()" in prompt


def test_agent_uses_custom_endpoint_and_backup_model():
    agent = OpenAIChatAgent("my-code-model", base_url="http://localhost:11434/v1", backup_model="gpt-4o-mini")
    agent.ANYSCALE_API_KEY = agent.OPENAI_API_KEY = "test"
    with agent() as a:
        assert str(a._client.base_url).startswith("http://localhost:11434/v1")
        assert a.model == "my-code-model"
    with agent(use_backup=True) as a:
        assert a.model == "gpt-4o-mini"
    assert agent.model == "my-code-model"


def test_memory_store_round_trip():
    api = MemoryRespondAPI()
    doc_id = api.log("print(1)", "It prints 1.", "what does it do?", "Ask the Code App")
    [doc] = api.get_responds()
    assert doc.id == doc_id
    assert doc.get("respond_text") == "It prints 1."
    assert isinstance(doc.get("timestamp"), int)
    doc.reference.delete()
    assert api.get_responds() == []
    assert not api.get_respond(doc_id).exists


def test_make_respond_api_falls_back_to_memory_without_firebase():
    assert isinstance(make_respond_api({"OPENAI_API_KEY": "x"}), MemoryRespondAPI)
