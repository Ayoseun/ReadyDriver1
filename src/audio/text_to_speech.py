"""
Text-to-speech with macOS 'say' command (simplest offline option)
"""
import subprocess
import platform
from ..utils.logger import get_logger

logger = get_logger(__name__)


class TextToSpeech:
    """Convert text to speech using macOS built-in 'say' command (offline)"""
    
    def __init__(self, engine: str = "pyttsx3", language: str = 'en', 
                 rate: int = 175, speed: float = 1.0):
        """
        Initialize text-to-speech
        
        Args:
            engine: TTS engine (ignored, always uses 'say' on macOS)
            language: Language code (e.g., 'en', 'es')
            rate: Speech rate (words per minute, default 175)
            speed: Speed multiplier (kept for compatibility)
        """
        logger.info("Initializing text-to-speech (macOS 'say' command)...")
        
        # Check if we're on macOS
        if platform.system() != 'Darwin':
            logger.error("This TTS implementation only works on macOS")
            raise RuntimeError("macOS required for built-in TTS")
        
        self.language = language
        self.rate = rate
        
        # Map language to macOS voice
        self.voice_map = {
            'en': 'Samantha',  # Clear female voice
            'es': 'Monica',    # Spanish
            'fr': 'Amelie',    # French
            'de': 'Anna',      # German
            'it': 'Alice',     # Italian
        }
        
        self.voice = self.voice_map.get(language, 'Samantha')
        
        # Test the voice
        try:
            result = subprocess.run(
                ['say', '-v', '?'],
                capture_output=True,
                text=True,
                timeout=2
            )
            
            if self.voice not in result.stdout:
                logger.warning(f"Voice '{self.voice}' not found, using default")
                self.voice = None
            
            logger.info(f"✅ Text-to-speech initialized (voice: {self.voice or 'default'})")
            logger.info("   Using macOS built-in 'say' command (100% offline)")
            
        except Exception as e:
            logger.error(f"Failed to initialize TTS: {e}")
            raise
    
    def speak(self, text: str):
        """
        Speak the given text
        
        Args:
            text: Text to speak
        """
        if not text:
            return
        
        try:
            logger.info(f"🔊 Speaking: '{text}'")
            
            # Build command
            cmd = ['say']
            
            # Add voice if specified
            if self.voice:
                cmd.extend(['-v', self.voice])
            
            # Add rate (words per minute)
            cmd.extend(['-r', str(self.rate)])
            
            # Add text
            cmd.append(text)
            
            # Execute (blocking)
            subprocess.run(cmd, check=True)
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Error speaking: {e}")
        except Exception as e:
            logger.error(f"Error speaking: {e}")
    
    def set_rate(self, rate: int):
        """
        Change speaking rate
        
        Args:
            rate: Words per minute (100-300 typical)
        """
        self.rate = rate
        logger.info(f"Speech rate changed to {rate} WPM")
    
    def cleanup(self):
        """Clean up resources (nothing to clean up for 'say' command)"""
        logger.info("Text-to-speech cleaned up")
