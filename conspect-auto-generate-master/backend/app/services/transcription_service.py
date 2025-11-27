"""Audio transcription service using Vosk."""

import os
import json
import wave
import logging
from typing import Optional
from vosk import Model, KaldiRecognizer

logger = logging.getLogger(__name__)


class TranscriptionService:
    """Audio transcription service using Vosk."""

    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize transcription service.

        Args:
            model_path: Path to Vosk model directory
        """
        if model_path is None:
            # Default model path (Russian small model)
            model_path = os.path.join(
                os.path.dirname(__file__), 
                "..", 
                "..", 
                "vosk-models", 
                "vosk-model-small-ru-0.22"
            )
        
        self._model_path = model_path
        self._model: Optional[Model] = None

    def _load_model(self) -> Model:
        """
        Load Vosk model.

        Returns:
            Loaded Vosk model

        Raises:
            RuntimeError: If model loading fails
        """
        if self._model is None:
            if not os.path.exists(self._model_path):
                raise RuntimeError(
                    f"Vosk model not found at {self._model_path}. "
                    "Please download a model from https://alphacephei.com/vosk/models"
                )
            
            try:
                logger.info(f"Loading Vosk model from {self._model_path}...")
                self._model = Model(self._model_path)
                logger.info("Vosk model loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load Vosk model: {e}")
                raise RuntimeError(f"Failed to load Vosk model: {e}")
        
        return self._model

    def transcribe_audio(self, audio_path: str) -> str:
        """
        Transcribe audio file to text.

        Args:
            audio_path: Path to audio file (WAV format, 16kHz mono)

        Returns:
            Transcribed text

        Raises:
            RuntimeError: If transcription fails
            ValueError: If audio format is invalid
        """
        if not os.path.exists(audio_path):
            raise ValueError(f"Audio file not found: {audio_path}")

        try:
            # Open audio file
            wf = wave.open(audio_path, "rb")
            
            # Validate format
            if wf.getnchannels() != 1:
                wf.close()
                raise ValueError("Audio must be mono channel")
            
            if wf.getsampwidth() != 2:
                wf.close()
                raise ValueError("Audio must be 16-bit")
            
            if wf.getframerate() not in [8000, 16000, 32000, 48000]:
                wf.close()
                raise ValueError(
                    f"Sample rate {wf.getframerate()} not supported. "
                    "Use 8000, 16000, 32000, or 48000 Hz"
                )

            # Load model and create recognizer
            model = self._load_model()
            rec = KaldiRecognizer(model, wf.getframerate())
            rec.SetWords(True)

            # Process audio
            results = []
            while True:
                data = wf.readframes(4000)
                if len(data) == 0:
                    break
                
                if rec.AcceptWaveform(data):
                    result = json.loads(rec.Result())
                    if 'text' in result and result['text']:
                        results.append(result['text'])

            # Get final result
            final_result = json.loads(rec.FinalResult())
            if 'text' in final_result and final_result['text']:
                results.append(final_result['text'])

            wf.close()

            # Combine all results
            transcription = ' '.join(results)
            return transcription.strip()

        except Exception as e:
            if 'wf' in locals():
                wf.close()
            raise RuntimeError(f"Transcription failed: {e}")

    def transcribe_audio_stream(
        self, 
        audio_stream, 
        sample_rate: int = 16000
    ) -> str:
        """
        Transcribe audio from stream.

        Args:
            audio_stream: Audio data stream
            sample_rate: Sample rate in Hz

        Returns:
            Transcribed text

        Raises:
            RuntimeError: If transcription fails
        """
        try:
            model = self._load_model()
            rec = KaldiRecognizer(model, sample_rate)
            rec.SetWords(True)

            results = []
            
            # Process stream in chunks
            while True:
                data = audio_stream.read(4000)
                if not data:
                    break
                
                if rec.AcceptWaveform(data):
                    result = json.loads(rec.Result())
                    if 'text' in result and result['text']:
                        results.append(result['text'])

            # Get final result
            final_result = json.loads(rec.FinalResult())
            if 'text' in final_result and final_result['text']:
                results.append(final_result['text'])

            transcription = ' '.join(results)
            return transcription.strip()

        except Exception as e:
            raise RuntimeError(f"Stream transcription failed: {e}")

