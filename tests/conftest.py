# -*- coding: utf-8 -*-
"""测试环境前置（防泄漏 + 防污染）：AstrBot 的根目录默认取「当前工作目录」。

pytest 从插件根目录启动时，框架会把 ``data/cmd_config.json``（含 dashboard
口令哈希）创建到插件目录里——这不是插件数据，而是框架按 cwd 生成的副本。

v4.3.1 起这里把 ``ASTRBOT_ROOT`` 指向从 PYTHONPATH/sys.path 探测到的
**真实 AstrBot 根目录**，避免框架数据落进插件目录。但该做法带来新问题
（v4.3.2 P2-3）：框架在 import 期即 configure_logger，live 根的
``data/logs/astrbot.log`` 会被测试日志持续追加，污染生产日志、干扰实机取证
（曾导致一轮审查把测试夹具串误判为实机失败）。

v4.3.2 改为**默认指向会话级临时沙箱目录**：框架数据与日志落在沙箱内，
既不落插件目录、也不污染 live 日志；框架本身仍经 PYTHONPATH/sys.path
正常导入，与 ``ASTRBOT_ROOT`` 无关（``tests/_env_paths.py`` 会回落到
sys.path 探测真实框架位置，框架补丁自检不受影响）。

已显式设置 ``ASTRBOT_ROOT`` 时一律不覆盖（保留手动指定真实根的逃生门）。
"""

import os
import sys
import tempfile
from pathlib import Path


def _find_astrbot_root() -> str | None:
    for entry in sys.path:
        try:
            candidate = Path(entry or ".").resolve()
        except Exception:  # noqa: BLE001
            continue
        if (candidate / "astrbot" / "__init__.py").is_file():
            return str(candidate)
    return None


def _configure_root() -> None:
    if os.environ.get("ASTRBOT_ROOT"):
        return
    try:
        # v4.3.3（R5-O2）：固定路径而非每次 mkdtemp，避免多次运行堆积临时目录；
        # 同一路径复用不影响隔离（各自的 data/ 目录内容互不读取）。
        sandbox = Path(tempfile.gettempdir()) / "humanizer_pytest_root"
        sandbox.mkdir(parents=True, exist_ok=True)
        os.environ["ASTRBOT_ROOT"] = str(sandbox)
        return
    except Exception:  # noqa: BLE001
        pass
    root = _find_astrbot_root()
    if root:
        os.environ["ASTRBOT_ROOT"] = root


_configure_root()
