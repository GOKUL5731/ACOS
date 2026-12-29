# 🧠 Deep Learning Setup Guide for ACOS

This guide explains how to set up the enhanced deep learning capabilities of ACOS, including local LLM integration, real sentence transformers, and advanced vision/speech models.

## 📋 Prerequisites

### System Requirements
- **RAM**: 8GB minimum, 16GB recommended for deep learning models
- **GPU**: NVIDIA GPU with CUDA support (optional but recommended)
- **Storage**: 10GB+ free space for models
- **Python**: 3.8+
- **Node.js**: 16+

### Software Installation

#### 1. Install Ollama (for Local LLM)
```bash
# Download and install Ollama from https://ollama.ai/
# For Windows: Download the installer
# For Mac: brew install ollama
# For Linux: curl -fsSL https://ollama.ai/install.sh | sh

# Pull a model (e.g., Llama 2)
ollama pull llama2

# Pull other useful models
ollama pull mistral
ollama pull codellama
```

#### 2. Install System Dependencies
```bash
# Windows (using chocolatey)
choco install ffmpeg

# Mac
brew install ffmpeg portaudio

# Linux
sudo apt-get install ffmpeg portaudio19-dev python3-dev
```

## 🔧 Deep Learning Components

### 1. Local LLM Integration (Ollama)

**What it does:**
- Runs Llama 2, Mistral, and other models locally
- Provides reasoning, planning, and text generation
- Works offline without API calls
- Privacy-focused (data stays on your machine)

**Setup:**
1. Install Ollama from https://ollama.ai/
2. Pull your preferred model:
   ```bash
   ollama pull llama2  # General purpose
   ollama pull mistral  # Faster, smaller
   ollama pull codellama  # Code generation
   ```
3. Start Ollama service (usually starts automatically)
4. ACOS will auto-detect and connect to Ollama

**API Endpoints:**
- `GET /api/llm/health` - Check LLM status
- `POST /api/llm/generate` - Generate text
- `POST /api/llm/chat` - Chat with conversation history
- `POST /api/llm/reason` - Use LLM for reasoning

**Usage Example:**
```python
# ACOS will automatically use LLM for complex reasoning
# When you ask: "How do I learn Python effectively?"
# The system will use Llama 2 to create a structured learning plan
```

### 2. Real Sentence Transformers

**What it does:**
- High-quality text embeddings using `all-MiniLM-L6-v2`
- Semantic search and similarity calculations
- Text classification and clustering
- Duplicate detection

**Models Used:**
- `all-MiniLM-L6-v2` (384 dimensions, fast, accurate)
- GPU acceleration when available
- Caching for performance

**Setup:**
```bash
# The model downloads automatically on first use
# Requires: sentence-transformers==2.2.2
# Requires: torch==2.1.1
```

**API Endpoints:**
- `GET /api/embedding/health` - Check embedding engine status
- `POST /api/embedding/generate` - Generate text embedding
- `POST /api/embedding/search` - Semantic search over documents

**Usage Example:**
```python
# When you search: "machine learning tutorials"
# The system finds semantically similar content even if exact words don't match
# Results might include "deep learning guides" or "AI courses"
```

### 3. Advanced Vision Models

**What it does:**
- Object detection using DETR (Facebook)
- Image classification using ViT (Google)
- OCR text extraction using EasyOCR
- Face detection using MediaPipe
- Hand tracking for gesture recognition
- Scene analysis and composition detection

**Models Used:**
- `facebook/detr-resnet-50` - Object detection
- `google/vit-base-patch16-224` - Image classification
- EasyOCR - Text extraction
- MediaPipe - Face and hand tracking

**Setup:**
```bash
# Models download automatically on first use
# Requires: transformers, opencv-python, easyocr, mediapipe
# For GPU: Install CUDA-compatible PyTorch
```

**API Endpoints:**
- `GET /api/vision/health` - Check vision engine status
- Vision is integrated into the cognitive pipeline

**Usage Example:**
```python
# When you show an image: "What's in this picture?"
# The system detects objects, extracts text, analyzes scene
# Response: "I see a laptop on a desk with a coffee cup nearby"
```

### 4. Enhanced Speech Models

**What it does:**
- Neural TTS using VITS (Facebook)
- Traditional TTS fallback (pyttsx3)
- Speech recognition using Whisper (OpenAI)
- Voice activity detection
- Multiple voice options

**Models Used:**
- `facebook/mms-tts-eng` - Neural text-to-speech
- `openai/whisper-small` - Speech recognition
- pyttsx3 - Traditional TTS fallback
- Google Speech API - Online STT fallback

**Setup:**
```bash
# Models download automatically on first use
# Requires: transformers, speechrecognition, pyttsx3, soundfile
# For microphone access: Install portaudio
```

**API Endpoints:**
- `GET /api/speech/health` - Check speech engine status
- Speech is integrated into voice interaction

**Usage Example:**
```python
# When you speak: "What are you working on?"
# The system transcribes your speech using Whisper
# Processes it through the cognitive pipeline
# Responds using neural TTS
```

## 🚀 Quick Start with Deep Learning

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Install Ollama
```bash
# Download from https://ollama.ai/
ollama pull llama2
```

### 3. Start ACOS
```bash
# From project root
npm start
```

### 4. Verify Deep Learning Components
```bash
# Check LLM status
curl http://localhost:8000/api/llm/health

# Check embedding engine
curl http://localhost:8000/api/embedding/health

# Check vision engine
curl http://localhost:8000/api/vision/health

# Check speech engine
curl http://localhost:8000/api/speech/health
```

## 🎯 Configuration

### Model Selection

**For LLM:**
```python
# In cognitive-core/orchestrator.py
llm_engine.set_model("llama2")  # or "mistral", "codellama"
```

**For Embeddings:**
```python
# In deep-learning/embedding_engine.py
EmbeddingEngine(model_name="all-MiniLM-L6-v2")
# Other options: "all-mpnet-base-v2", "paraphrase-MiniLM-L6-v2"
```

**GPU Acceleration:**
```python
# Models automatically use GPU if available
# Check with:
import torch
print(torch.cuda.is_available())  # Should be True
```

## 🔍 Troubleshooting

### Ollama Issues
**Problem:** "Ollama not available"
**Solution:** 
- Make sure Ollama is installed and running
- Check: `ollama list`
- Restart Ollama service

### Model Download Issues
**Problem:** Models fail to download
**Solution:**
- Check internet connection
- Increase timeout in Hugging Face config
- Use mirror if needed

### GPU Not Detected
**Problem:** Models using CPU instead of GPU
**Solution:**
- Install CUDA toolkit
- Install GPU version of PyTorch
- Check: `torch.cuda.is_available()`

### Memory Issues
**Problem:** Out of memory errors
**Solution:**
- Use smaller models (mistral instead of llama2)
- Reduce batch sizes
- Close other applications
- Add more RAM

### Import Errors
**Problem:** "Module not found" errors
**Solution:**
```bash
pip install -r requirements.txt
# Or install specific missing packages
pip install transformers sentence-transformers easyocr mediapipe
```

## 📊 Performance Tips

### For Best Performance:
1. **Use GPU** - Install CUDA-compatible PyTorch
2. **Use Smaller Models** - mistral instead of llama2
3. **Enable Caching** - Embeddings are cached automatically
4. **Batch Processing** - Process multiple items together
5. **Warm Up Models** - First run loads models into memory

### For Low-Resource Systems:
1. Use CPU-only models
2. Use smaller embeddings (MiniLM instead of MPNet)
3. Disable vision features if not needed
4. Use traditional TTS instead of neural
5. Limit concurrent operations

## 🧪 Testing Deep Learning Features

### Test LLM:
```bash
curl -X POST http://localhost:8000/api/llm/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Explain quantum computing in simple terms"}'
```

### Test Embeddings:
```bash
curl -X POST http://localhost:8000/api/embedding/generate \
  -H "Content-Type: application/json" \
  -d '{"text": "artificial intelligence"}'
```

### Test Semantic Search:
```bash
curl -X POST http://localhost:8000/api/embedding/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "machine learning",
    "documents": ["deep learning tutorial", "cooking recipe", "AI course"],
    "top_k": 2
  }'
```

## 📈 Model Comparison

### LLM Models:
| Model | Size | Speed | Quality | Best For |
|-------|------|-------|---------|----------|
| llama2 | 3.8GB | Medium | High | General purpose |
| mistral | 4.1GB | Fast | High | Quick responses |
| codellama | 3.8GB | Medium | High | Code generation |

### Embedding Models:
| Model | Dimensions | Speed | Quality | Best For |
|-------|------------|-------|---------|----------|
| MiniLM | 384 | Fast | Good | Real-time search |
| MPNet | 768 | Medium | High | Accuracy-critical |
| Paraphrase | 384 | Fast | High | Semantic similarity |

## 🎓 Learning Resources

- **Ollama Docs**: https://ollama.ai/docs
- **Sentence Transformers**: https://www.sbert.net/
- **Transformers**: https://huggingface.co/docs/transformers
- **MediaPipe**: https://google.github.io/mediapipe/
- **EasyOCR**: https://github.com/JaidedAI/EasyOCR

## 🔒 Privacy & Security

- **Local LLM**: All processing happens on your machine
- **No API Calls**: Ollama runs entirely offline
- **Data Privacy**: Your data never leaves your system
- **Model Control**: You choose which models to run

## 🚀 Next Steps

1. Install Ollama and pull your preferred model
2. Run the health checks to verify all components
3. Test each deep learning feature individually
4. Integrate into your ACOS workflow
5. Customize model selection for your use case

---

**Enjoy your enhanced ACOS with real deep learning capabilities! 🧠✨**
