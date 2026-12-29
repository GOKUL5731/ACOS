# ACOS · Local AI workspace

A retrieval service ranks text by embedding similarity. The chat layer talks to Ollama over HTTP. When model files are unavailable the retrieval engine exposes a lexical fallback, and generation failures return a service error.

[Embedding engine](deep_learning/embedding_engine.py) · [Inference client](deep_learning/llm_engine.py) · [Offline tests](backend/test_offline.py)

## Run locally

From the root, use Python 3.10 in a virtual environment. Install Ollama separately. The CPU settings below match the tested laptop configuration. Run the frontend in another terminal with `cd frontend`, `npm ci` and `npm start`.

```powershell
python -m pip install -r backend/requirements.txt
ollama pull qwen2.5:0.5b
$env:ACOS_OLLAMA_MODEL="qwen2.5:0.5b"
$env:ACOS_OLLAMA_CPU="1"
cd backend
python -m unittest test_offline
python main.py
```

## Evaluation and limits

Set ACOS_TEST_MODELS=1 to include the MiniLM test. It checks whether “car repair” ranks “fix an automobile” above an unrelated sentence. This is a regression example. GPU inference timed out in a previous run.
