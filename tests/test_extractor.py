import json
from types import SimpleNamespace

import pytest

from crm_extractor import extractor
from crm_extractor.prompts import MODEL_NAME, SYSTEM_PROMPT, TEMPERATURE


class FakeClient:
    """Minimal stand-in for openai.OpenAI (no network)."""

    def __init__(self, content=None, exc=None):
        self.calls = []
        self._content, self._exc = content, exc
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.calls.append(kwargs)
        if self._exc:
            raise self._exc
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=self._content))],
            usage=SimpleNamespace(prompt_tokens=100, completion_tokens=20, total_tokens=120),
        )


GOOD = {"会社名": "株式会社フロントライン", "相手": "高橋", "次アクション": "API仕様書の送付",
        "期限": "今月末", "リスク": "先方エンジニアリソース不足"}


def test_success_uses_shared_settings():
    client = FakeClient(json.dumps(GOOD, ensure_ascii=False))
    result = extractor.extract_crm_data(client, "メモ")
    assert result["success"] and result["data"] == GOOD
    assert result["total_tokens"] == 120 and result["latency"] >= 0
    call = client.calls[0]
    assert call["model"] == MODEL_NAME and call["temperature"] == TEMPERATURE
    assert call["response_format"] == {"type": "json_object"}
    assert call["messages"][0] == {"role": "system", "content": SYSTEM_PROMPT}
    assert call["messages"][1]["content"].endswith("メモ")


@pytest.mark.parametrize("content", ["not json", "[1, 2]", None])
def test_bad_json_is_reported_not_raised(content):
    result = extractor.extract_crm_data(FakeClient(content), "メモ")
    assert not result["success"] and "JSON" in result["error"]


def test_api_error_is_reported_not_raised():
    result = extractor.extract_crm_data(FakeClient(exc=RuntimeError("boom")), "メモ")
    assert not result["success"] and "boom" in result["error"]


def test_parse_json_object():
    assert extractor.parse_json_object('{"a": 1}') == {"a": 1}
    with pytest.raises(ValueError):
        extractor.parse_json_object('"text"')


def test_normalize_fields_marks_missing_as_not_found():
    from crm_extractor.prompts import CRM_FIELDS, NOT_FOUND
    raw = {"会社名": "株式会社ABC", "相手": None, "期限": "  ", "リスク": ["予算", "競合"], "extra": "x"}
    out = extractor.normalize_fields(raw)
    assert list(out) == CRM_FIELDS
    assert out == {"会社名": "株式会社ABC", "相手": NOT_FOUND, "次アクション": NOT_FOUND,
                   "期限": NOT_FOUND, "リスク": "予算、競合"}


def test_not_found_value_is_kept_as_is():
    content = json.dumps({**GOOD, "期限": "未検出", "リスク": "未検出"}, ensure_ascii=False)
    result = extractor.extract_crm_data(FakeClient(content), "メモ")
    assert result["success"]
    assert result["data"]["期限"] == "未検出" and result["data"]["リスク"] == "未検出"
    assert result["raw_data"]["期限"] == "未検出"


def test_missing_keys_from_model_become_not_found():
    content = json.dumps({"会社名": "株式会社ABC"}, ensure_ascii=False)
    result = extractor.extract_crm_data(FakeClient(content), "メモ")
    assert result["success"] and result["data"]["相手"] == "未検出"
    assert result["raw_data"] == {"会社名": "株式会社ABC"}


def test_postprocess_preserves_company_order_and_deadline_chuu():
    note = "アーバンライフデザイン（株）の山田さん。明日中に回答する。"
    content = json.dumps({**GOOD, "会社名": "株式会社アーバンライフデザイン", "期限": "明日"}, ensure_ascii=False)
    result = extractor.extract_crm_data(FakeClient(content), note, defenses=True)
    assert result["success"]
    assert result["data"]["会社名"] == "アーバンライフデザイン株式会社"
    assert result["data"]["期限"] == "明日中"


def test_postprocess_strips_trailing_made_on_deadline():
    note = "次回定例（10/5）までに資料を作成する。"
    content = json.dumps({**GOOD, "期限": "10/5まで"}, ensure_ascii=False)
    result = extractor.extract_crm_data(FakeClient(content), note, defenses=True)
    assert result["success"] and result["data"]["期限"] == "10/5"
