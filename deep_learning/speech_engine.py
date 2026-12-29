"""
Speech Engine - Text-to-speech and speech recognition using deep learning models
"""

import logging
from typing import Dict, Any, List, Optional
import asyncio
import numpy as np
from datetime import datetime

# Deep learning models for speech
try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False
    logging.warning("Speech recognition not available")

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    logging.warning("Text-to-speech not available")

try:
    from transformers import (
        AutoProcessor,
        AutoModelForSpeechSeq2Seq,
        VitsModel,
        VitsTokenizer
    )
    TRANSFORMERS_SPEECH_AVAILABLE = True
except (ImportError, AttributeError, RuntimeError) as exc:
    logging.warning("Speech model import failed: %s", exc)
    TRANSFORMERS_SPEECH_AVAILABLE = False
    logging.warning("Transformers speech models not available")

try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    logging.warning("PyTorch not available")

logger = logging.getLogger(__name__)

class SpeechEngine:
    """
    Speech engine for text-to-speech and speech recognition using deep learning models
    """
    
    def __init__(self):
        self.device = "cuda" if TORCH_AVAILABLE and torch.cuda.is_available() else "cpu"
        self.is_speaking = False
        self.voice_queue = []
        
        # TTS models
        self.tts_engine = None
        self.neural_tts_model = None
        self.tts_processor = None
        
        # STT models
        self.stt_model = None
        self.stt_processor = None
        self.recognizer = None
        
        # Voice settings
        self.current_voice = "default"
        self.speech_rate = 1.0
        self.volume = 1.0
        
        # Initialize models
        self._initialize_models()
        
        logger.info("Speech Engine initialized")
    
    def _initialize_models(self):
        """Initialize speech models"""
        logger.info("Initializing speech models...")
        
        # Initialize traditional TTS (pyttsx3)
        if TTS_AVAILABLE:
            try:
                logger.info("Loading traditional TTS engine...")
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty('rate', 150)  # Default speech rate
                logger.info("Traditional TTS engine loaded")
            except Exception as e:
                logger.error(f"Failed to load traditional TTS: {e}")
        
        # Initialize neural TTS (VITS)
        if TRANSFORMERS_SPEECH_AVAILABLE and TORCH_AVAILABLE:
            try:
                logger.info("Loading neural TTS model...")
                self.neural_tts_model = VitsModel.from_pretrained("facebook/mms-tts-eng")
                self.neural_tts_model.to(self.device)
                self.tts_processor = VitsTokenizer.from_pretrained("facebook/mms-tts-eng")
                logger.info("Neural TTS model loaded")
            except Exception as e:
                logger.error(f"Failed to load neural TTS: {e}")
        
        # Initialize speech recognition
        if SPEECH_RECOGNITION_AVAILABLE:
            try:
                logger.info("Loading speech recognition...")
                self.recognizer = sr.Recognizer()
                logger.info("Speech recognition loaded")
            except Exception as e:
                logger.error(f"Failed to load speech recognition: {e}")
        
        # Initialize neural STT (Whisper)
        if TRANSFORMERS_SPEECH_AVAILABLE and TORCH_AVAILABLE:
            try:
                logger.info("Loading neural STT model (Whisper)...")
                self.stt_processor = AutoProcessor.from_pretrained("openai/whisper-small")
                self.stt_model = AutoModelForSpeechSeq2Seq.from_pretrained("openai/whisper-small")
                self.stt_model.to(self.device)
                logger.info("Neural STT model loaded")
            except Exception as e:
                logger.error(f"Failed to load neural STT: {e}")
    
    async def speak(self, text: str, voice: str = None, use_neural: bool = True) -> bytes:
        """
        Convert text to speech audio
        """
        logger.info(f"Speaking: {text[:50]}...")
        
        voice_to_use = voice or self.current_voice
        
        # Try neural TTS first
        if use_neural and self.neural_tts_model and self.tts_processor:
            return await self._neural_speak(text)
        
        # Fall back to traditional TTS
        if self.tts_engine:
            return await self._traditional_speak(text)
        
        # Final fallback
        logger.warning("No TTS engine available")
        return b""
    
    async def _neural_speak(self, text: str) -> bytes:
        """
        Generate speech using neural TTS (VITS)
        """
        try:
            # Process text
            inputs = self.tts_processor(text, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Generate speech
            with torch.no_grad():
                output = self.neural_tts_model(**inputs)
            
            # Convert to bytes
            audio_array = output.waveform.squeeze().cpu().numpy()
            
            # Convert to 16-bit PCM
            audio_int16 = (audio_array * 32767).astype(np.int16)
            
            # Create WAV bytes
            import io
            import wave
            
            wav_buffer = io.BytesIO()
            with wave.open(wav_buffer, 'wb') as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(16000)
                wav_file.writeframes(audio_int16.tobytes())
            
            return wav_buffer.getvalue()
            
        except Exception as e:
            logger.error(f"Neural TTS error: {e}")
            return b""
    
    async def _traditional_speak(self, text: str) -> bytes:
        """
        Generate speech using traditional TTS (pyttsx3)
        """
        try:
            # Save to file
            import tempfile
            import os
            
            temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            temp_path = temp_file.name
            temp_file.close()
            
            # Configure engine
            self.tts_engine.setProperty('voice', self._get_voice_id(self.current_voice))
            self.tts_engine.setProperty('rate', 150 * self.speech_rate)
            self.tts_engine.setProperty('volume', self.volume)
            
            # Save to file
            self.tts_engine.save_to_file(text, temp_path)
            self.tts_engine.runAndWait()
            
            # Read file
            with open(temp_path, 'rb') as f:
                audio_data = f.read()
            
            # Cleanup
            os.unlink(temp_path)
            
            return audio_data
            
        except Exception as e:
            logger.error(f"Traditional TTS error: {e}")
            return b""
    
    def _get_voice_id(self, voice_name: str) -> str:
        """Get voice ID for pyttsx3"""
        voices = self.tts_engine.getProperty('voices')
        for voice in voices:
            if voice_name.lower() in voice.name.lower():
                return voice.id
        return voices[0].id if voices else None
    
    async def speak_async(self, text: str, voice: str = None, use_neural: bool = True):
        """
        Speak text asynchronously
        """
        self.is_speaking = True
        audio_data = await self.speak(text, voice, use_neural)
        self.is_speaking = False
        return audio_data
    
    async def queue_speech(self, text: str, priority: int = 0, voice: str = None):
        """
        Queue speech for later playback
        """
        self.voice_queue.append({
            "text": text,
            "priority": priority,
            "voice": voice,
            "timestamp": datetime.now().isoformat()
        })
        
        # Sort by priority
        self.voice_queue.sort(key=lambda x: x["priority"], reverse=True)
    
    async def process_queue(self):
        """
        Process the speech queue
        """
        while self.voice_queue:
            item = self.voice_queue.pop(0)
            await self.speak_async(item["text"], item["voice"])
    
    async def stop_speech(self):
        """
        Stop current speech
        """
        self.is_speaking = False
        self.voice_queue.clear()
        
        if self.tts_engine:
            self.tts_engine.stop()
        
        logger.info("Speech stopped")
    
    async def transcribe(self, audio_data: bytes, use_neural: bool = True) -> str:
        """
        Transcribe audio data to text
        """
        logger.info("Transcribing audio data")
        
        # Try neural STT first
        if use_neural and self.stt_model and self.stt_processor:
            return await self._neural_transcribe(audio_data)
        
        # Fall back to traditional STT
        if self.recognizer:
            return await self._traditional_transcribe(audio_data)
        
        # Final fallback
        logger.warning("No STT engine available")
        return ""
    
    async def _neural_transcribe(self, audio_data: bytes) -> str:
        """
        Transcribe using neural STT (Whisper)
        """
        try:
            import io
            import soundfile as sf
            
            # Load audio
            audio_file = io.BytesIO(audio_data)
            audio, sr = sf.read(audio_file)
            
            # Process audio
            inputs = self.stt_processor(audio, sampling_rate=sr, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Generate transcription
            with torch.no_grad():
                generated_ids = self.stt_model.generate(**inputs)
            
            # Decode
            transcription = self.stt_processor.batch_decode(
                generated_ids, skip_special_tokens=True
            )[0]
            
            return transcription
            
        except Exception as e:
            logger.error(f"Neural STT error: {e}")
            return ""
    
    async def _traditional_transcribe(self, audio_data: bytes) -> str:
        """
        Transcribe using traditional STT (Google Speech Recognition)
        """
        try:
            import io
            import tempfile
            import os
            
            # Save to temp file
            temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            temp_path = temp_file.name
            temp_file.write(audio_data)
            temp_file.close()
            
            # Transcribe
            with sr.AudioFile(temp_path) as source:
                audio = self.recognizer.record(source)
                text = self.recognizer.recognize_google(audio)
            
            # Cleanup
            os.unlink(temp_path)
            
            return text
            
        except Exception as e:
            logger.error(f"Traditional STT error: {e}")
            return ""
    
    async def detect_speech_activity(self, audio_data: bytes) -> bool:
        """
        Detect if audio contains speech activity
        """
        try:
            import io
            import soundfile as sf
            
            # Load audio
            audio_file = io.BytesIO(audio_data)
            audio, sr = sf.read(audio_file)
            
            # Calculate energy
            energy = np.mean(audio ** 2)
            
            # Simple threshold
            threshold = 0.001  # Adjust based on your environment
            
            return energy > threshold
            
        except Exception as e:
            logger.error(f"Speech activity detection error: {e}")
            return False
    
    async def get_audio_level(self, audio_data: bytes) -> float:
        """
        Get audio level for visualization
        """
        try:
            import io
            import soundfile as sf
            
            # Load audio
            audio_file = io.BytesIO(audio_data)
            audio, sr = sf.read(audio_file)
            
            # Calculate RMS level
            rms = np.sqrt(np.mean(audio ** 2))
            
            # Normalize to 0-1 range
            return min(rms * 10, 1.0)
            
        except Exception as e:
            logger.error(f"Audio level calculation error: {e}")
            return 0.0
    
    async def get_available_voices(self) -> List[Dict[str, str]]:
        """
        Get available voices
        """
        voices = []
        
        if self.tts_engine:
            try:
                available_voices = self.tts_engine.getProperty('voices')
                for voice in available_voices:
                    voices.append({
                        "id": voice.id,
                        "name": voice.name,
                        "language": getattr(voice, 'languages', ['en-US'])[0] if hasattr(voice, 'languages') else 'en-US'
                    })
            except Exception as e:
                logger.error(f"Error getting voices: {e}")
        
        # Add neural voice option
        if self.neural_tts_model:
            voices.append({
                "id": "neural",
                "name": "Neural TTS (VITS)",
                "language": "en-US"
            })
        
        return voices if voices else [
            {"id": "default", "name": "Default Voice", "language": "en-US"}
        ]
    
    async def set_voice(self, voice_id: str):
        """
        Set the active voice
        """
        self.current_voice = voice_id
        logger.info(f"Voice set to: {voice_id}")
    
    async def set_speech_rate(self, rate: float):
        """
        Set speech rate (0.5 to 2.0)
        """
        self.speech_rate = max(0.5, min(2.0, rate))
        
        if self.tts_engine:
            self.tts_engine.setProperty('rate', 150 * self.speech_rate)
        
        logger.info(f"Speech rate set to: {self.speech_rate}")
    
    async def set_volume(self, volume: float):
        """
        Set volume (0.0 to 1.0)
        """
        self.volume = max(0.0, min(1.0, volume))
        
        if self.tts_engine:
            self.tts_engine.setProperty('volume', self.volume)
        
        logger.info(f"Volume set to: {self.volume}")
    
    async def is_supported(self, text: str) -> bool:
        """
        Check if text can be spoken
        """
        return len(text) > 0 and len(text) < 10000
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Perform health check on the speech engine
        """
        return {
            "traditional_tts_available": self.tts_engine is not None,
            "neural_tts_available": self.neural_tts_model is not None,
            "traditional_stt_available": self.recognizer is not None,
            "neural_stt_available": self.stt_model is not None,
            "current_voice": self.current_voice,
            "speech_rate": self.speech_rate,
            "volume": self.volume,
            "device": self.device,
            "available_voices": len(await self.get_available_voices()),
            "speech_recognition_available": SPEECH_RECOGNITION_AVAILABLE,
            "tts_available": TTS_AVAILABLE,
            "transformers_speech_available": TRANSFORMERS_SPEECH_AVAILABLE,
            "torch_available": TORCH_AVAILABLE,
            "timestamp": datetime.now().isoformat()
        }
