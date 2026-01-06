"""
Speech-to-text using Vosk with WebRTC VAD (Fully Offline!)
"""
import json
import pyaudio
import vosk
import webrtcvad
import collections
import time
from ..utils.logger import get_logger

logger = get_logger(__name__)


class SpeechToText:
    """Convert speech to text using Vosk with WebRTC VAD (offline)"""
    
    def __init__(self, model_size: str = 'tiny', language: str = 'en', vad_sensitivity: int = 3):
        """
        Initialize speech recognition with VAD
        
        Args:
            model_size: Ignored (for compatibility)
            language: Language code (e.g., 'en', 'es', 'fr')
            vad_sensitivity: VAD sensitivity (0=least, 3=most sensitive)
        """
        logger.info("Initializing offline speech recognition (Vosk + WebRTC VAD)...")
        
        # Map language to model path
        model_paths = {
            'en': 'models/vosk-model-small-en-us-0.15',
            'es': 'models/vosk-model-small-es-0.42',
            'fr': 'models/vosk-model-small-fr-0.22'
        }
        
        model_path = model_paths.get(language, model_paths['en'])
        
        try:
            # Load Vosk model
            self.model = vosk.Model(model_path)
            self.language = language
            
            # Initialize WebRTC VAD (100% offline)
            self.vad = webrtcvad.Vad(vad_sensitivity)
            
            # Audio settings (must match WebRTC VAD requirements)
            self.sample_rate = 16000  # VAD supports 8000, 16000, 32000, 48000
            self.frame_duration = 30  # Frame duration in ms (10, 20, or 30)
            self.frame_size = int(self.sample_rate * self.frame_duration / 1000)
            
            # Speech detection parameters
            self.pre_speech_frames = 10   # Frames before speech to include
            self.post_speech_frames = 20  # Frames of silence to confirm end (600ms)
            self.min_speech_frames = 10   # Minimum frames to consider real speech
            
            logger.info(f"✅ Offline speech recognition initialized ({language})")
            logger.info(f"   Model: {model_path}")
            logger.info(f"   VAD: WebRTC (sensitivity={vad_sensitivity}, 100% offline)")
            logger.info(f"   Silence threshold: {self.post_speech_frames * self.frame_duration}ms")
            
        except Exception as e:
            logger.error(f"Failed to load Vosk model from {model_path}")
            logger.error(f"Error: {e}")
            logger.error("\nPlease download a model:")
            logger.error("  1. Visit: https://alphacephei.com/vosk/models")
            logger.error(f"  2. Download: vosk-model-small-en-us-0.15.zip")
            logger.error("  3. Extract to: ./models/")
            raise
    
    def listen_for_speech(self, input_device_index=None, timeout: float = 30.0):
        """
        Listen continuously until speech is detected and completed
        Uses VAD to detect natural speech start/end (like a human listener)
        
        Args:
            input_device_index: Audio input device
            timeout: Maximum time to wait for speech to start (seconds)
            
        Returns:
            List of audio frames containing the complete speech, or None
        """
        logger.info("👂 Listening for speech...")
        
        pa = None
        stream = None
        
        try:
            pa = pyaudio.PyAudio()
            stream = pa.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=self.sample_rate,
                input=True,
                input_device_index=input_device_index,
                frames_per_buffer=self.frame_size
            )
            
            # State tracking
            triggered = False  # Has speech started?
            speech_frames = []  # Collected speech audio
            silence_frames = 0  # Count of silent frames since last speech
            start_time = time.time()
            ring_buffer = collections.deque(maxlen=self.pre_speech_frames)
            
            logger.debug("Waiting for speech to start...")
            
            while True:
                # Check timeout
                if not triggered and (time.time() - start_time) > timeout:
                    logger.warning(f"No speech detected within {timeout}s timeout")
                    return None
                
                # Read audio frame
                frame = stream.read(self.frame_size, exception_on_overflow=False)
                
                # Check if frame contains speech using WebRTC VAD
                is_speech = self.vad.is_speech(frame, self.sample_rate)
                
                if not triggered:
                    # Still waiting for speech to start
                    ring_buffer.append((frame, is_speech))
                    
                    # Count recent speech frames
                    num_voiced = len([f for f, speech in ring_buffer if speech])
                    
                    # Speech started if majority of recent frames are speech
                    if num_voiced > 0.8 * ring_buffer.maxlen:
                        triggered = True
                        logger.info("🗣️  Speech detected! Recording...")
                        
                        # Add buffered frames (includes pre-speech context)
                        for f, _ in ring_buffer:
                            speech_frames.append(f)
                        ring_buffer.clear()
                else:
                    # Currently recording speech
                    speech_frames.append(frame)
                    
                    if is_speech:
                        # Reset silence counter when speech detected
                        silence_frames = 0
                    else:
                        # Increment silence counter
                        silence_frames += 1
                        
                        # Check if speaker has finished (enough silence)
                        if silence_frames > self.post_speech_frames:
                            # Verify we captured enough speech
                            if len(speech_frames) > self.min_speech_frames:
                                duration = len(speech_frames) * self.frame_duration / 1000
                                logger.info(f"✅ Speech ended (captured {duration:.1f}s)")
                                return speech_frames
                            else:
                                # Too short, probably just noise - reset and keep listening
                                logger.debug("False positive (too short), continuing...")
                                triggered = False
                                speech_frames.clear()
                                silence_frames = 0
            
        except Exception as e:
            logger.error(f"Error listening for speech: {e}")
            return None
        finally:
            if stream:
                stream.stop_stream()
                stream.close()
            if pa:
                pa.terminate()
    
    def transcribe_frames(self, audio_frames: list) -> str:
        """
        Convert audio frames to text
        
        Args:
            audio_frames: List of audio data frames
            
        Returns:
            Transcribed text
        """
        if not audio_frames:
            return ""
        
        try:
            logger.info("🔄 Transcribing...")
            
            # Create recognizer for this audio
            recognizer = vosk.KaldiRecognizer(self.model, self.sample_rate)
            recognizer.SetWords(True)
            
            # Process audio frames
            for frame in audio_frames:
                recognizer.AcceptWaveform(frame)
            
            # Get final result
            result = json.loads(recognizer.FinalResult())
            text = result.get('text', '').strip()
            
            if text:
                logger.info(f"📝 Transcribed: '{text}'")
            else:
                logger.warning("No speech detected in audio")
            
            return text
            
        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            return ""
    
    def listen_and_transcribe(self, duration: int = None, input_device_index=None, timeout: float = 30.0) -> str:
        """
        Listen for natural speech and transcribe (human-like flow)
        
        Args:
            duration: Ignored (kept for compatibility) - uses VAD instead
            input_device_index: Specific audio device
            timeout: Maximum time to wait for speech to start
            
        Returns:
            Transcribed text
        """
        # Use VAD-based listening (waits for natural speech end)
        speech_frames = self.listen_for_speech(input_device_index, timeout)
        
        if not speech_frames:
            return ""
        
        return self.transcribe_frames(speech_frames)
    
    # Legacy methods (for backward compatibility)
    def listen(self, duration: int = 5, input_device_index=None):
        """
        LEGACY: Record audio for specified duration
        Kept for backward compatibility, but VAD method is preferred
        """
        RATE = 16000
        CHUNK = 4000
        
        logger.info(f"🎙️  Recording for {duration} seconds (legacy mode)...")
        
        try:
            pa = pyaudio.PyAudio()
            stream = pa.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=RATE,
                input=True,
                input_device_index=input_device_index,
                frames_per_buffer=CHUNK
            )
            
            frames = []
            for _ in range(0, int(RATE / CHUNK * duration)):
                data = stream.read(CHUNK, exception_on_overflow=False)
                frames.append(data)
            
            stream.stop_stream()
            stream.close()
            pa.terminate()
            
            return frames
            
        except Exception as e:
            logger.error(f"Error recording audio: {e}")
            raise
    
    def transcribe(self, audio_frames: list) -> str:
        """
        LEGACY: Convert audio to text
        Kept for backward compatibility
        """
        return self.transcribe_frames(audio_frames)
    
    def cleanup(self):
        """Clean up resources"""
        logger.info("Speech recognition cleaned up")