# -*- coding: utf-8 -*-
"""R8-F 回归：前后端路由契约 / 命令权限 / 成长 scope 契约 / 参数校验 / 可观测性。

本文件钉住 R8-F（v4.3.8 后）实际实施的优化，防止回退：

- F1 路由对账：前端 `webui/src` 里所有 apiGet/apiPost/upload/download 的字面量
  路径 vs `web_api.ROUTE_SPECS`（23 条），孤儿集合必须**恰好**是
  `styles/build` 与 `models`（两者都是前端零调用的兼容入口）。
- F2 同代校验现状：`pages/humanizer-console/.vite/manifest.json` 缺失 ⇒
  `package_plugin._current_console_assets()` 返回 None（跨代检测短路）。用例
  在当前状态下断言「确实短路」并向调用方暴露这一事实；一旦构建开始产出
  manifest，自动升级为「index.html 引用的资源必须全在 manifest 里」的强校验。
- F3/F5 成长 scope 契约：三条 growth 路由共用同一套 scope 校验与错误文案，
  `growth/state` 的两语义用响应里的 `view` 字段显式区分。
- F6 参数校验一致性：四条会写盘的风格路由统一 1-32 字名校验（此前
  `styles/generate`/`styles/correct` 缺校验，超长名能落盘却永远读不回来）。
- F4/O3 可观测性：`web_status` 降级必须留下 warning；成长适配器失败要计数
  并随 snapshot 暴露。

约定：不触真实数据目录（tempfile 隔离）；Web 行为测试注入假 `astrbot.api.web`。
"""

from __future__ import annotations

import ast
import asyncio
import importlib.util
import json
import re
import sys
import tempfile
import types
import unittest
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import web_api  # noqa: E402


# ----------------------------------------------------------------------
# Web 测试基建：假 astrbot.api.web
# ----------------------------------------------------------------------
class _FakeResponse:
    def __init__(self, data, status_code=200):
        self.data = data
        self.status_code = status_code


def _fake_web_module(payload=None, query=None):
    module = types.ModuleType('astrbot.api.web')

    def json_response(data=None, *, status_code=200, headers=None):
        return _FakeResponse({} if data is None else data, status_code)

    async def _json():
        return payload

    module.json_response = json_response
    module.request = SimpleNamespace(json=_json, query=dict(query or {}))
    return module


@contextmanager
def _web(query=None, payload=None):
    with mock.patch.dict(
        sys.modules, {'astrbot.api.web': _fake_web_module(payload, query)}
    ):
        yield


class _Missing(Exception):
    """占位异常：用于断言某条路径没有被走到。"""


# ----------------------------------------------------------------------
# F1：前端调用 vs ROUTE_SPECS 对账
# ----------------------------------------------------------------------
_CALL_RE = re.compile(r"\b(apiGet|apiPost|upload|download)\(\s*'([^']+)'")


def _frontend_routes() -> dict[str, list[str]]:
    """抽取 webui/src 下所有 API 调用的**字面量**路径（附 file:line）。"""
    hits: dict[str, list[str]] = {}
    src_root = ROOT / 'webui' / 'src'
    for path in sorted(src_root.rglob('*')):
        if path.suffix not in {'.ts', '.vue', '.js'}:
            continue
        text = path.read_text(encoding='utf-8')
        for match in _CALL_RE.finditer(text):
            route = match.group(2)
            line = text.count('\n', 0, match.start()) + 1
            hits.setdefault(route, []).append(
                f'{path.relative_to(ROOT).as_posix()}:{line}'
            )
    return hits


class TestRouteReconciliation(unittest.TestCase):
    def setUp(self):
        self.specs = {suffix for suffix, _attr, _methods, _desc in web_api.ROUTE_SPECS}
        self.frontend = _frontend_routes()

    def test_backend_route_count_is_pinned(self):
        # 成长档案三条路由已移除，总计 20 条路由。
        self.assertEqual(len(web_api.ROUTE_SPECS), 20)

    def test_no_frontend_call_targets_a_missing_route(self):
        missing = sorted(set(self.frontend) - self.specs)
        self.assertEqual(
            missing, [], f'前端调用了后端不存在的路由: {missing}'
        )

    def test_orphan_backend_routes_are_exactly_the_two_compat_entries(self):
        orphans = sorted(self.specs - set(self.frontend))
        self.assertEqual(
            orphans,
            ['models', 'styles/build'],
            '后端孤儿路由集合变了：新增孤儿请同步前端，或在此处登记为兼容入口',
        )

    def test_frontend_route_count_matches_documented_reconciliation(self):
        # 成长档案 3 条路由移除后：前端 18 条 / 后端 20 条（2 条兼容入口）。
        self.assertEqual(len(self.frontend), 18)
        self.assertEqual(len(self.specs & set(self.frontend)), 18)

    def test_every_route_method_exists_on_the_class(self):
        api = web_api.HumanizerWebAPI(SimpleNamespace())
        for suffix, attr, _methods, _desc in web_api.ROUTE_SPECS:
            self.assertTrue(
                callable(getattr(api, attr, None)),
                f'路由 {suffix} 引用的方法 {attr} 不存在',
            )

    def test_compat_orphans_carry_a_comment_in_route_specs(self):
        source = (ROOT / 'web_api.py').read_text(encoding='utf-8')
        # 两个孤儿必须在路由表里被注明「前端零调用/兼容入口」，
        # 否则下一个人会花时间重新判断它们是不是僵尸端点。
        self.assertIn('styles/build 前端零调用', source)
        self.assertIn('models 是**前端零调用**的兼容端点', source)


# ----------------------------------------------------------------------
# F2 / 打包：真实构建产物自洽性 + 同代校验现状
# ----------------------------------------------------------------------
def _load_package_module(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'package_plugin.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestConsoleArtifacts(unittest.TestCase):
    console = ROOT / 'pages' / 'humanizer-console'

    def test_index_referenced_assets_all_exist(self):
        index = self.console / 'index.html'
        self.assertTrue(index.is_file(), '缺少 pages/humanizer-console/index.html')
        html = index.read_text(encoding='utf-8')
        refs = re.findall(r'(?:src|href)="(\./assets/[^"]+)"', html)
        self.assertTrue(refs, 'index.html 没有引用任何 assets/ 资源')
        missing = [ref for ref in refs if not (self.console / ref[2:]).is_file()]
        self.assertEqual(missing, [], f'index.html 引用了不存在的资源: {missing}')
        # 只允许引用 assets/ 内部（打包后 iframe 以相对路径加载）。
        outside = re.findall(r'(?:src|href)="(?!\./assets/)(?!#|data:)[^"]+"', html)
        self.assertEqual(outside, [], f'index.html 引用了 assets/ 之外的资源: {outside}')

    def test_manifest_status_is_explicit_and_upgrades_when_present(self):
        """F2 现状钉住：无 manifest ⇒ 同代校验短路；有 manifest ⇒ 强校验。

        当前工作副本没有 `pages/humanizer-console/.vite/manifest.json`
        （`webui/vite.config.ts` 的 build 段没有 `manifest: true`），
        `_current_console_assets()` 因此返回 None——`collect_files()` 的旧资源
        剪枝与跨代 index 拒绝都不会触发。这条用例把「确实短路」变成可执行事实，
        并在将来构建产出 manifest 后自动切换为强断言（index ⊂ manifest）。
        """
        package = _load_package_module('r8f_package_plugin')
        with mock.patch.object(package, 'PLUGIN_DIR', ROOT):
            assets = package._current_console_assets()
        manifest = self.console / '.vite' / 'manifest.json'
        if not manifest.is_file():
            self.assertIsNone(
                assets,
                '没有 manifest 却拿到了资源清单——_current_console_assets 语义变了',
            )
            return
        # 有 manifest：清单必须非空且全部指向真实文件（否则应抛 PackageError）。
        self.assertIsNotNone(assets)
        for rel in assets:
            self.assertTrue((ROOT / rel).is_file(), f'清单里的资源不存在: {rel}')


# ----------------------------------------------------------------------
# F7：15 条命令的 ADMIN 装饰器 1:1
# ----------------------------------------------------------------------
class TestCommandPermissions(unittest.TestCase):
    """AST 级断言：每个 @filter.command 的函数必须同时挂 ADMIN 装饰器。

    R7-E 建议 5-1 的落地。当前人工核对是 15/15 通过，但命令层只有这一道防线，
    本项目历史上出过「装饰器/方法错位导致整批功能失效」的事故。
    """

    @classmethod
    def setUpClass(cls):
        cls.tree = ast.parse((ROOT / 'main.py').read_text(encoding='utf-8'))

    @staticmethod
    def _decorator_src(node) -> list[str]:
        return [ast.unparse(d) for d in node.decorator_list]

    def _commands(self):
        rows = []
        for node in ast.walk(self.tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            decorators = self._decorator_src(node)
            if not any('command(' in d for d in decorators):
                continue
            rows.append((node.name, node.lineno, decorators))
        return rows

    def test_every_command_is_admin_only(self):
        commands = self._commands()
        self.assertEqual(len(commands), 15, f'命令数量变了: {len(commands)}')
        missing = [
            (name, line)
            for name, line, decorators in commands
            if not any('PermissionType.ADMIN' in d for d in decorators)
        ]
        self.assertEqual(missing, [], f'缺少 ADMIN 权限装饰器的命令: {missing}')

    def test_command_names_are_the_documented_fifteen(self):
        names = {name for name, _line, _decos in self._commands()}
        self.assertEqual(
            names,
            {
                'style_list', 'style_use', 'style_import_colleague',
                'style_correct', 'style_import', 'style_learn', 'style_build',
                'style_refine', 'style_index',
                'rules_list', 'rules_add', 'rules_del', 'rules_on', 'rules_off',
                'rules_reload',
            },
        )

    def test_admin_decorator_count_matches_command_count(self):
        source = (ROOT / 'main.py').read_text(encoding='utf-8')
        self.assertEqual(
            source.count('PermissionType.ADMIN'),
            15,
            'PermissionType.ADMIN 出现次数与命令数不一致（可能有装饰器挂错函数）',
        )


# ----------------------------------------------------------------------
# F6：四条风格写路由统一 1-32 字名校验
# ----------------------------------------------------------------------
class _StylePlugin:
    def __init__(self, styles_dir: str):
        self._styles_dir = styles_dir
        self.active_style = ''
        self.calls: list[str] = []

    # —— 只读/写出口（web_api 只经由这些公开方法访问）——
    def web_styles_dir(self):
        return self._styles_dir

    def web_active_style(self):
        return self.active_style

    def web_building(self):
        return False

    def web_set_active_style(self, name):
        self.calls.append(f'set:{name}')
        self.active_style = name

    def web_bump_stat(self, key, delta=1):
        self.calls.append(f'stat:{key}')

    def web_refresh_schema_options(self):
        self.calls.append('refresh')

    def web_corpora_dir(self):
        return self._styles_dir

    def web_user_corpus_path(self):
        return str(Path(self._styles_dir) / 'user_corpus.jsonl')

    def web_effective_corpus_rows(self):
        return []

    async def _load_colleague_input(self, body):
        return '', ''

    async def _call_llm_for_profile(self, prompt, reply_to=None):
        raise AssertionError('LLM 不应被调用')


class TestStyleNameValidation(unittest.IsolatedAsyncioTestCase):
    TOO_LONG = 'A' * 33

    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.plugin = _StylePlugin(self.temp.name)
        self.api = web_api.HumanizerWebAPI(self.plugin)

    async def _call(self, method, payload):
        with _web(payload=payload):
            return await getattr(self.api, method)()

    def _seed(self):
        from style_core import profiles

        return profiles.save_profile_file(
            self.plugin.web_styles_dir(),
            {'name': '测试风', 'persona': '人设'},
        )

    async def test_generate_style_rejects_bad_name_before_any_write(self):
        for name in ('', '   ', self.TOO_LONG):
            response = await self._call(
                'generate_style', {'name': name, 'source': 'corpus'}
            )
            self.assertEqual(response.status_code, 400, name)
            self.assertIn('1-32', response.data['error'])
        # 没有档案被写盘（这类超长名会被 validate_profile 判死、对界面隐身）。
        self.assertEqual(sorted(p for p in Path(self.temp.name).glob('*.json')), [])

    async def test_correct_style_rejects_bad_name(self):
        self._seed()
        for name in ('', self.TOO_LONG):
            response = await self._call(
                'correct_style', {'name': name, 'body': '场景：错 → 对'}
            )
            self.assertEqual(response.status_code, 400, name)
            self.assertIn('1-32', response.data['error'])

    async def test_use_and_build_style_keep_the_same_bound(self):
        self._seed()
        for method in ('use_style', 'build_style'):
            for name in ('', self.TOO_LONG):
                response = await self._call(method, {'name': name})
                self.assertEqual(response.status_code, 400, (method, name))
                self.assertIn('1-32', response.data['error'])
        self.assertEqual(self.plugin.calls, [])

    async def test_thirty_two_chars_is_still_accepted(self):
        name = 'A' * 32
        response = await self._call('use_style', {'name': name})
        # 32 字合法但档案不存在 → 404（证明通过了长度校验、走到了存在性检查）
        self.assertEqual(response.status_code, 404)


# ----------------------------------------------------------------------
# F4：web_status 降级必须留 warning
# ----------------------------------------------------------------------
class TestStatusDegradedObservability(unittest.IsolatedAsyncioTestCase):
    async def test_internal_degrade_logs_a_warning(self):
        plugin = SimpleNamespace(
            web_status=lambda: {'styles': [], 'degraded': True, 'error': '快照构建失败'}
        )
        api = web_api.HumanizerWebAPI(plugin)
        recorded = []
        with mock.patch.object(web_api, '_log_warn', recorded.append):
            with _web():
                response = await api.get_status()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['status']['degraded'])
        self.assertTrue(recorded, '降级发生但 web 层没有留下任何 warning 日志')
        self.assertIn('降级', recorded[0])

    async def test_healthy_status_does_not_log(self):
        plugin = SimpleNamespace(web_status=lambda: {'styles': ['a']})
        api = web_api.HumanizerWebAPI(plugin)
        recorded = []
        with mock.patch.object(web_api, '_log_warn', recorded.append):
            with _web():
                await api.get_status()
        self.assertEqual(recorded, [])

    async def test_status_exception_still_degrades_with_400_style_text(self):
        def boom():
            raise RuntimeError('private detail')

        api = web_api.HumanizerWebAPI(SimpleNamespace(web_status=boom))
        with _web():
            response = await api.get_status()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['status']['degraded'])
        self.assertNotIn('private', json.dumps(response.data, ensure_ascii=False))


# ----------------------------------------------------------------------
# 配置校验：file 类型（custom_corpus_files 默认是列表）
# ----------------------------------------------------------------------
class TestFileSchemaValue(unittest.TestCase):
    def setUp(self):
        # 原始 schema 才是「官方面板认为它是什么」的事实源；`_load_config_schema`
        # 会剥掉 default 只留 type/min/max，所以两处分别取。
        raw = json.loads((ROOT / '_conf_schema.json').read_text(encoding='utf-8'))
        self.raw_item = raw['style']['items']['custom_corpus_files']
        self.item = web_api._load_config_schema()['style']['items']['custom_corpus_files']
        self.assertEqual(self.raw_item.get('type'), 'file')
        self.assertEqual(self.raw_item.get('default'), [])
        self.assertEqual(self.item.get('type'), 'file')

    def test_file_type_accepts_path_list_and_single_path(self):
        self.assertIsNone(web_api._validate_config_value(self.item, []))
        self.assertIsNone(web_api._validate_config_value(self.item, ['/a', '/b']))
        self.assertIsNone(web_api._validate_config_value(self.item, '/a/b'))

    def test_file_type_rejects_non_string_items_and_other_shapes(self):
        self.assertIsNotNone(web_api._validate_config_value(self.item, ['/a', 1]))
        self.assertIsNotNone(web_api._validate_config_value(self.item, [None]))
        self.assertIsNotNone(web_api._validate_config_value(self.item, 123))
        self.assertIsNotNone(web_api._validate_config_value(self.item, {'a': 1}))
        self.assertIsNotNone(web_api._validate_config_value(self.item, None))


if __name__ == '__main__':
    unittest.main()
