"""Unit tests for skills/local-llm/scripts/local-llm (no live Ollama required)."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import io
import json
import os
import sys
import types
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "skills" / "local-llm" / "scripts" / "local-llm"


def _load_local_llm():
    stubs: dict[str, types.ModuleType] = {}
    try:
        import httpx  # noqa: F401
    except ImportError:
        httpx_mod = types.ModuleType("httpx")

        class _DummyClient:
            def __init__(self, **kwargs):
                self.kwargs = kwargs

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        httpx_mod.Client = _DummyClient
        stubs["httpx"] = httpx_mod

    try:
        import openai  # noqa: F401
    except ImportError:
        openai_mod = types.ModuleType("openai")

        class _APIStatusError(Exception):
            def __init__(self, message="status error", *, status_code=500):
                super().__init__(message)
                self.status_code = status_code

        class _DummyOpenAI:
            def __init__(self, **kwargs):
                self.kwargs = kwargs

        openai_mod.APIStatusError = _APIStatusError
        openai_mod.OpenAI = _DummyOpenAI
        stubs["openai"] = openai_mod

    with mock.patch.dict(sys.modules, stubs):
        loader = importlib.machinery.SourceFileLoader("local_llm_mod", str(SCRIPT_PATH))
        spec = importlib.util.spec_from_loader("local_llm_mod", loader)
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)
    return mod


MOD = _load_local_llm()


class LocalLlmTests(unittest.TestCase):
    def setUp(self):
        self._env_patch = mock.patch.dict(os.environ, {}, clear=False)
        self._env_patch.start()
        os.environ.pop("LOCAL_LLM_MODEL", None)
        os.environ.pop("OLLAMA_HOST", None)
        self._host_patch = mock.patch.object(MOD, "DEFAULT_HOST", "http://127.0.0.1:11434")
        self._host_patch.start()

    def tearDown(self):
        self._host_patch.stop()
        self._env_patch.stop()

    def test_normalize_host(self):
        self.assertEqual(MOD.normalize_host(""), "http://127.0.0.1:11434")
        self.assertEqual(MOD.normalize_host("0.0.0.0"), "http://127.0.0.1:11434")
        self.assertEqual(MOD.normalize_host("127.0.0.1:1234/"), "http://127.0.0.1:1234")
        self.assertEqual(MOD.normalize_host("http://localhost"), "http://localhost:11434")
        self.assertEqual(MOD.normalize_host("https://example.com/v1/"), "https://example.com/v1")

    def test_loopback_guardrail(self):
        self.assertTrue(MOD.is_loopback_host("http://127.0.0.1:11434"))
        self.assertTrue(MOD.is_loopback_host("http://localhost:11434"))
        self.assertTrue(MOD.is_loopback_host("http://[::1]:11434"))
        self.assertFalse(MOD.is_loopback_host("http://10.0.0.5:11434"))
        with self.assertRaises(RuntimeError):
            MOD.ensure_host_allowed("http://10.0.0.5:11434", allow_remote=False)
        MOD.ensure_host_allowed("http://10.0.0.5:11434", allow_remote=True)

    def test_resolve_model_skips_embed_and_cloud(self):
        class FakeClient:
            class models:
                @staticmethod
                def list():
                    return types.SimpleNamespace(
                        data=[
                            types.SimpleNamespace(id="nomic-embed-text:latest"),
                            types.SimpleNamespace(id="qwen3-cloud"),
                            types.SimpleNamespace(id="qwen2.5:7b"),
                        ]
                    )

        self.assertEqual(MOD.resolve_model(FakeClient(), None), "qwen2.5:7b")
        with self.assertRaises(RuntimeError):
            MOD.resolve_model(FakeClient(), "llama3:cloud", allow_cloud=False)
        self.assertEqual(MOD.resolve_model(FakeClient(), "llama3:cloud", allow_cloud=True), "llama3:cloud")

    def test_parse_json_output_and_schema(self):
        schema = {
            "type": "object",
            "required": ["vendor", "total"],
            "properties": {
                "vendor": {"type": "string"},
                "total": {"type": "number"},
                "tags": {"type": "array", "items": {"type": "string"}},
                "status": {"type": "string", "enum": ["ok", "warn"]},
            },
        }
        fenced = '```json\n{"vendor": "Acme", "total": 12.5, "tags": ["a"], "status": "ok"}\n```'
        parsed = MOD.parse_json_output(fenced, schema_obj=schema)
        self.assertEqual(parsed["vendor"], "Acme")

        with self.assertRaises(ValueError):
            MOD.parse_json_output('{"vendor": "Acme"}', schema_obj=schema)
        with self.assertRaises(ValueError):
            MOD.parse_json_output('{"vendor": "Acme", "total": true}', schema_obj=schema)
        with self.assertRaises(ValueError):
            MOD.parse_json_output('{"vendor": "Acme", "total": NaN}', schema_obj=schema)
        with self.assertRaises(ValueError):
            MOD.parse_json_output('{"vendor": "Acme", "total": 1, "status": "bad"}', schema_obj=schema)

    def test_native_ollama_404_and_501_fallback(self):
        class FakeResp:
            def __init__(self, status_code, body):
                self.status_code = status_code
                self._body = body

            def raise_for_status(self):
                if self.status_code >= 400:
                    raise RuntimeError(f"HTTP {self.status_code}")

            def json(self):
                return self._body

        calls = []

        class FakeHTTP:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def post(self, url, json):
                calls.append((url, dict(json)))
                if len(calls) == 1:
                    return FakeResp(501, {})
                return FakeResp(200, {"message": {"content": '{"a": 1}'}})

        with mock.patch.object(MOD, "make_http_client", return_value=FakeHTTP()):
            content, _ = MOD.call_ollama_native_chat(
                "http://127.0.0.1:11434",
                model="qwen",
                system="sys",
                user_text="hi",
                images=[],
                temperature=0.0,
                think=False,
                num_ctx=8192,
                want_json=True,
                schema_obj={"type": "object"},
                timeout=10.0,
            )
            self.assertEqual(content, '{"a": 1}')
            self.assertEqual(len(calls), 2)
            self.assertIn("format", calls[0][1])
            self.assertNotIn("format", calls[1][1])

        class FakeHTTP404(FakeHTTP):
            def post(self, url, json):
                return FakeResp(404, {})

        with mock.patch.object(MOD, "make_http_client", return_value=FakeHTTP404()):
            with self.assertRaisesRegex(RuntimeError, "native /api/chat"):
                MOD.call_ollama_native_chat(
                    "http://127.0.0.1:1234/v1",
                    model="qwen",
                    system=None,
                    user_text="hi",
                    images=[],
                    temperature=None,
                    think=None,
                    num_ctx=8192,
                    want_json=False,
                    schema_obj=None,
                    timeout=10.0,
                )

    def test_v1_501_response_format_and_reasoning_effort_fallback(self):
        class FakeAPIError(MOD.APIStatusError):
            def __init__(self, status_code: int):
                Exception.__init__(self, f"HTTP {status_code}")
                self.status_code = status_code

        calls = []

        def fake_create(**kwargs):
            calls.append(dict(kwargs))
            if "response_format" in kwargs:
                raise FakeAPIError(501)
            if "reasoning_effort" in kwargs:
                raise FakeAPIError(501)
            return types.SimpleNamespace(
                choices=[types.SimpleNamespace(message=types.SimpleNamespace(content='{"ok": true}'))]
            )

        fake_client = types.SimpleNamespace(
            chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=fake_create)),
            models=types.SimpleNamespace(
                list=lambda: types.SimpleNamespace(data=[types.SimpleNamespace(id="qwen2.5:7b")])
            ),
        )
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(MOD, "make_client", return_value=fake_client), redirect_stdout(out), redirect_stderr(err):
            rc = MOD.main(["--model", "qwen2.5:7b", "--no-think", "--json", "ping"])
        self.assertEqual(rc, 0, err.getvalue())
        self.assertEqual(json.loads(out.getvalue()), {"ok": True})
        self.assertEqual(len(calls), 3)
        self.assertIn("response_format", calls[0])
        self.assertNotIn("response_format", calls[1])
        self.assertNotIn("reasoning_effort", calls[2])

    def test_main_rejects_remote_host(self):
        err = io.StringIO()
        with redirect_stderr(err):
            rc = MOD.main(["--host", "http://10.1.2.3:11434", "hello"])
        self.assertEqual(rc, 1)
        self.assertIn("Refusing non-loopback", err.getvalue())

    def test_main_non_raw_does_not_call_model_dump_json(self):
        class MinimalResp:
            choices = [types.SimpleNamespace(message=types.SimpleNamespace(content='{"ok": true}'))]

        fake_client = types.SimpleNamespace(
            chat=types.SimpleNamespace(
                completions=types.SimpleNamespace(create=lambda **kw: MinimalResp())
            ),
            models=types.SimpleNamespace(
                list=lambda: types.SimpleNamespace(data=[types.SimpleNamespace(id="qwen2.5:7b")])
            ),
        )
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(MOD, "make_client", return_value=fake_client), redirect_stdout(out), redirect_stderr(err):
            rc = MOD.main(["--model", "qwen2.5:7b", "--json", "ping"])
        self.assertEqual(rc, 0, err.getvalue())
        self.assertEqual(json.loads(out.getvalue()), {"ok": True})


if __name__ == "__main__":
    unittest.main()
