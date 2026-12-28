# -*- coding: utf-8 -*-
"""v4.3.8：主动消息上下文清洗与宿主 4.30 人设签名兼容的回归测试。"""

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from humanizer_core.proactive import (  # noqa: E402
    _strip_injected,
    extract_last_messages,
)


def test_strip_injected_cuts_memory_block():
    raw = "行，我待会儿再看下这件事 [UNTRUSTED DATA] 以下是从长期记忆中检索出的历史数据"
    assert _strip_injected(raw) == "行，我待会儿再看下这件事"


def test_strip_injected_cuts_example_block():
    raw = "今天好累【参考示例】- 你好呀 - 嗯嗯"
    assert _strip_injected(raw) == "今天好累"


def test_strip_injected_cuts_relevant_memories_tag():
    raw = "随便说点什么 <relevant_memories mode=\"summary\">- [abc] 记忆"
    assert _strip_injected(raw) == "随便说点什么"


def test_strip_injected_noop_when_clean():
    assert _strip_injected("  我想你了  ") == "我想你了"
    assert _strip_injected("") == ""


def test_extract_last_messages_returns_real_words_only():
    history = [
        {"role": "user", "content": "晚安"},
        {"role": "assistant", "content": "晚安，做个好梦"},
        {
            "role": "user",
            "content": "在干嘛 [UNTRUSTED DATA] 下面是检索到的历史数据……" + "很长的注入" * 50,
        },
    ]
    last_user, last_ai = extract_last_messages(json.dumps(history, ensure_ascii=False))
    assert last_user == "在干嘛"
    assert last_ai == "晚安，做个好梦"


def test_extract_last_messages_skips_proactive_marker():
    history = [
        {"role": "user", "content": "[主动消息] 在吗"},
        {"role": "user", "content": "真正的话"},
        {"role": "assistant", "content": "嗯"},
    ]
    last_user, _ = extract_last_messages(json.dumps(history, ensure_ascii=False))
    assert last_user == "真正的话"


def test_main_persona_call_supports_new_host_signature():
    """宿主 4.30 的 resolve_selected_persona 只接受 umo/platform_name（关键字）。"""
    # v4.3.14：主动人设解析下沉 services/proactive_delivery.py。
    source = (_ROOT / "services" / "proactive_delivery.py").read_text(encoding="utf-8")
    assert "except TypeError:" in source
    assert "resolve_selected_persona(" in source
    # 新签名优先：不得只剩旧签名调用
    new_call = "resolve_selected_persona(\n                umo=umo, platform_name=platform_name\n            )"
    assert new_call in source
