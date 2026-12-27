# -*- coding: utf-8 -*-
"""补足式打字延迟与防抖末条时间戳起点测试。"""

import unittest

from humanizer_core.debounce import DebounceEngine
from humanizer_core.typing import compute_delay, settle_delay


class TestSettleAndDebounceStart(unittest.TestCase):
    def test_settle_zero_when_natural_latency_exceeds_target(self):
        target = compute_delay("回复二十个字左右的内容", delay_min=1.5, delay_max=12.0)
        self.assertEqual(settle_delay(target, 35.0), 0.0)

    def test_debounce_records_last_message_timestamp(self):
        import asyncio

        async def scenario():
            eng = DebounceEngine(debounce_time=0.05, enable_adaptive_debounce=False)
            eng.submit("u1", text="第一条", arrived_ts=1000.0)
            eng.submit("u1", text="第二条", arrived_ts=1006.5)
            eng.absorb_activity("u1", arrived_ts=1009.2)
            sess = eng.pop_session("u1")
            self.assertEqual(sess["last_message_ts"], 1009.2)
            eng.shutdown()

        asyncio.run(scenario())

    def test_delay_hook_stops_presence_on_early_returns(self):
        """早退分支（关闭打字延迟 / 非 LLM 回复 / 缺时间戳）也必须停止输入状态。"""
        import asyncio
        import sys
        from pathlib import Path
        from types import SimpleNamespace

        root = Path(__file__).resolve().parent.parent
        if str(root) not in sys.path:
            sys.path.insert(0, str(root))
        import main as plugin_main

        async def scenario():
            stopped = []

            async def stop_for(umo):
                stopped.append(umo)

            stub = SimpleNamespace(
                _t=lambda k, d=None: False if k == "enable" else d,
                _t_num=lambda k, d=0.0: float(d),
                _typing_presence=SimpleNamespace(stop_for=stop_for),
                _is_llm_reply=lambda ev: False,
                _collect_result_text=lambda ev: "",
            )
            ev = SimpleNamespace(
                unified_msg_origin="qq_main:FriendMessage:10001",
                get_platform_name=lambda: "aiocqhttp",
                get_extra=lambda k, d=None: d,
                get_result=lambda: None,
                message_obj=SimpleNamespace(timestamp=None),
            )
            await plugin_main.HumanizerPlugin._typing_delay_before_send(stub, ev)
            self.assertEqual(stopped, ["qq_main:FriendMessage:10001"])

        asyncio.run(scenario())


if __name__ == "__main__":
    unittest.main()
