import unittest
import os
from unittest.mock import patch
from main import EmbeddingEngine, app


class OfflineTests(unittest.IsolatedAsyncioTestCase):
    async def test_inference_failure_and_cpu_selection(self):
        from deep_learning.llm_engine import LLMEngine
        from main import llm_chat, llm_generate, HTTPException
        with patch.dict(os.environ, ACOS_OLLAMA_CPU="1"):
            options = LLMEngine._options({"options": {"num_predict": 8}})
            self.assertEqual(options["options"], {"num_predict": 8, "num_gpu": 0})
        with patch("main.llm_engine") as engine:
            engine.generate.return_value = ""
            with self.assertRaises(HTTPException) as error:
                await llm_generate({"prompt": "test"})
            self.assertEqual(error.exception.status_code, 503)
            with self.assertRaises(HTTPException) as error:
                await llm_chat({"messages": [None]})
            self.assertEqual(error.exception.status_code, 422)
            engine.chat.assert_not_called()

    def test_ollama_disconnect_and_recovery(self):
        from deep_learning.llm_engine import LLMEngine
        with patch("requests.get") as get:
            get.return_value.status_code = 200
            get.return_value.json.return_value = {"models": [{"name": "local"}]}
            engine = LLMEngine()
            self.assertEqual(engine.current_model, "local")
            self.assertIn("timeout", get.call_args.kwargs)
            get.side_effect = TimeoutError()
            self.assertFalse(engine.health_check()["available"])
            self.assertIsNone(engine.current_model)
            get.side_effect = None
            self.assertTrue(engine.health_check()["available"])

    @unittest.skipUnless(os.getenv("ACOS_TEST_MODELS") == "1", "Requires cached MiniLM weights")
    async def test_neural_search(self):
        engine = EmbeddingEngine()
        self.assertIsNotNone(engine.model)
        results = await engine.semantic_search(
            "car repair", ["cooking vegetables", "fix an automobile"], 2)
        self.assertEqual(results[0]["document"], "fix an automobile")
        self.assertGreater(results[0]["similarity"], results[1]["similarity"])

    async def test_rank_and_batch(self):
        with patch.object(EmbeddingEngine, "_load_model"):
            engine = EmbeddingEngine()
        items = ["invoice receipt", "train timetable"]
        batch = await engine.generate_batch_embeddings(items)
        self.assertEqual(batch[0], await engine.generate_embedding("INVOICE receipt"))
        self.assertEqual((await engine.health_check())["mode"], "lexical")
        query = await engine.generate_embedding("invoice")
        self.assertGreater(await engine.calculate_similarity(query, batch[0]),
                           await engine.calculate_similarity(query, batch[1]))

    def test_audio_body(self):
        voice = app.openapi()["paths"]["/api/input/voice"]["post"]
        self.assertIn("application/octet-stream", voice["requestBody"]["content"])
