import unittest

from llm_lab.provider import OpenCodeZenProvider, ProviderError


class FakeOpenCodeProvider(OpenCodeZenProvider):
    def __init__(self, responses):
        super().__init__(
            base_url="https://opencode.ai/zen/v1",
            default_model="qwen3.6-plus-free",
            api_key="test-key",
        )
        self.responses = list(responses)
        self.calls = []

    def _request_json(self, method, path, payload=None, api_key=None, timeout=30):
        self.calls.append({"method": method, "path": path, "payload": payload, "api_key": api_key, "timeout": timeout})
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


class ProviderTests(unittest.TestCase):
    def test_status_reports_missing_key(self) -> None:
        provider = OpenCodeZenProvider(api_key="")
        status = provider.status()
        self.assertFalse(status["available"])
        self.assertIn("No OpenCode Zen API key", status["error"])

    def test_status_selects_preferred_free_model_when_available(self) -> None:
        provider = FakeOpenCodeProvider(
            [
                {
                    "data": [
                        {"id": "gpt-5.4-mini", "owned_by": "opencode"},
                        {"id": "qwen3.6-plus-free", "owned_by": "opencode"},
                    ]
                }
            ]
        )
        status = provider.status()
        self.assertTrue(status["available"])
        self.assertEqual(status["selected_model"], "qwen3.6-plus-free")
        self.assertEqual(len(status["models"]), 1)

    def test_chat_returns_usage_and_message(self) -> None:
        provider = FakeOpenCodeProvider(
            [
                {"data": [{"id": "qwen3.6-plus-free", "owned_by": "opencode"}]},
                {
                    "model": "qwen3.6-plus-free",
                    "choices": [
                        {
                            "message": {
                                "content": "Rayleigh scattering makes shorter blue wavelengths scatter more."
                            }
                        }
                    ],
                    "usage": {"prompt_tokens": 21, "completion_tokens": 10, "total_tokens": 31},
                    "cost": "0",
                },
            ]
        )
        result = provider.chat("Why is the sky blue?", history=[{"role": "user", "content": "Hi"}])
        self.assertEqual(result["model"], "qwen3.6-plus-free")
        self.assertIn("Rayleigh scattering", result["assistant_message"])
        self.assertEqual(result["usage"]["total_tokens"], 31)
        self.assertEqual(provider.calls[1]["path"], "/chat/completions")

    def test_chat_falls_back_to_reasoning_when_no_content_is_returned(self) -> None:
        provider = FakeOpenCodeProvider(
            [
                {"data": [{"id": "deepseek-v4-flash-free", "owned_by": "opencode"}]},
                {
                    "model": "deepseek-v4-flash",
                    "choices": [
                        {
                            "message": {
                                "content": "",
                                "reasoning_content": "API test OK",
                            }
                        }
                    ],
                    "usage": {"prompt_tokens": 20, "completion_tokens": 8, "total_tokens": 28},
                    "cost": "0",
                },
            ]
        )
        result = provider.chat("Reply with exactly API test OK")
        self.assertIn("API test OK", result["assistant_message"])
        self.assertIn("reasoning_fallback", result["notes"])


if __name__ == "__main__":
    unittest.main()
