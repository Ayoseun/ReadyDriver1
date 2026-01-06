"""
Wake word detection with human-like conversation mode
After wake word, uses VAD to detect natural speech patterns
"""
import pvporcupine
import pyaudio
import struct
import time
from typing import Callable
from ..utils.logger import get_logger

logger = get_logger(__name__)


class WakeWordDetector:
    """Detects wake word and manages conversation mode"""
    
    def __init__(self, access_key: str, keyword: str = 'jarvis', sensitivity: float = 0.5):
        """
        Initialize wake word detector
        
        Args:
            access_key: Picovoice access key
            keyword: Wake word to detect
            sensitivity: Detection sensitivity (0.0 to 1.0)
        """
        logger.info(f"Initializing wake word detector with keyword: {keyword}")
        
        try:
            self.porcupine = pvporcupine.create(
                access_key=access_key,
                keywords=[keyword],
                sensitivities=[sensitivity]
            )
            self.pa = None
            self.audio_stream = None
            self.is_running = False
            
            # Conversational mode settings
            self.conversation_mode = False
            self.last_interaction_time = 0
            self.conversation_timeout = 600  # 10 minutes in seconds
            
            logger.info("✅ Wake word detector initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize wake word detector: {e}")
            raise
    
    def start(self, callback: Callable, input_device_index=None):
        """
        Start listening for wake word
        
        Args:
            callback: Function to call when wake word detected
            input_device_index: Specific audio input device (None for default)
        """
        try:
            self.pa = pyaudio.PyAudio()
            self.audio_stream = self.pa.open(
                rate=self.porcupine.sample_rate,
                channels=1,
                format=pyaudio.paInt16,
                input=True,
                input_device_index=input_device_index,
                frames_per_buffer=self.porcupine.frame_length
            )
            
            self.is_running = True
            logger.info("🎤 Listening for wake word...")
            
            while self.is_running:
                current_time = time.time()
                
                # Check if conversation mode has expired
                if self.conversation_mode:
                    time_since_last = current_time - self.last_interaction_time
                    if time_since_last > self.conversation_timeout:
                        logger.info("⏰ Conversation mode expired (10 min timeout)")
                        self.conversation_mode = False
                        logger.info("🎤 Back to wake word detection mode")
                
                # Read audio
                pcm = self.audio_stream.read(
                    self.porcupine.frame_length,
                    exception_on_overflow=False
                )
                pcm_unpacked = struct.unpack_from(
                    "h" * self.porcupine.frame_length,
                    pcm
                )
                
                # Check for wake word
                keyword_index = self.porcupine.process(pcm_unpacked)
                
                if keyword_index >= 0:
                    logger.info("👂 Wake word detected!")
                    self._handle_detection(callback, input_device_index)
                    
        except Exception as e:
            logger.error(f"Error in wake word detection: {e}")
            raise
        finally:
            self._stop_audio_stream()
    
    def _handle_detection(self, callback: Callable, input_device_index):
        """
        Handle wake word detection
        
        Args:
            callback: Callback function to call
            input_device_index: Audio device index
        """
        # Update conversation mode
        if not self.conversation_mode:
            logger.info("🔓 Entering conversation mode (10 min active)")
        
        self.conversation_mode = True
        self.last_interaction_time = time.time()
        
        # Stop audio stream before callback
        self._stop_audio_stream()
        
        # Call the callback
        callback()
        
        # Restart audio stream
        self._restart_audio_stream(input_device_index)
    
    def _stop_audio_stream(self):
        """Stop and close audio stream to release the device"""
        try:
            if self.audio_stream:
                self.audio_stream.stop_stream()
                self.audio_stream.close()
                self.audio_stream = None
            if self.pa:
                self.pa.terminate()
                self.pa = None
            logger.debug("Audio stream released")
        except Exception as e:
            logger.error(f"Error stopping audio stream: {e}")
    
    def _restart_audio_stream(self, input_device_index=None):
        """Restart audio stream after callback"""
        try:
            if not self.is_running:
                return
            
            # Small delay to ensure audio device is free
            time.sleep(0.3)
            
            # Reinitialize PyAudio
            self.pa = pyaudio.PyAudio()
            
            # Reopen audio stream
            self.audio_stream = self.pa.open(
                rate=self.porcupine.sample_rate,
                channels=1,
                format=pyaudio.paInt16,
                input=True,
                input_device_index=input_device_index,
                frames_per_buffer=self.porcupine.frame_length
            )
            
            mode = "conversation mode" if self.conversation_mode else "wake word"
            logger.info(f"🎤 Listening in {mode}...")
            
        except Exception as e:
            logger.error(f"Error restarting audio stream: {e}")
    
    def reset_conversation_timer(self):
        """Reset the conversation mode timer (called after each interaction)"""
        self.last_interaction_time = time.time()
        logger.debug("Conversation timer reset")
    
    def exit_conversation_mode(self):
        """Manually exit conversation mode"""
        self.conversation_mode = False
        logger.info("👋 Exiting conversation mode")
    
    def stop(self):
        """Stop listening"""
        self.is_running = False
        self._stop_audio_stream()
        logger.info("Stopping wake word detection")
    
    def cleanup(self):
        """Clean up resources"""
        self.stop()
        if self.porcupine:
            self.porcupine.delete()
        logger.info("Wake word detector cleaned up")