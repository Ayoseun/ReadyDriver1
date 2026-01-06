"""
Display manager - coordinates all display operations
"""
import time
import threading
from typing import Optional
from .base_display import BaseDisplay
from .terminal_display import TerminalDisplay
from .animations import FaceAnimations, FaceState
from ..utils.logger import get_logger

logger = get_logger(__name__)


class DisplayManager:
    """Manages display and animations"""
    
    def __init__(self, display_type: str = 'terminal', 
                 width: int = 128, height: int = 64, auto_refresh: bool = True):
        """
        Initialize display manager
        
        Args:
            display_type: 'terminal' or 'oled'
            width: Display width
            height: Display height
            auto_refresh: Whether to auto-refresh display
        """
        self.display_type = display_type
        self.display: Optional[BaseDisplay] = None
        self.animations = FaceAnimations(width, height)
        
        self.auto_refresh = auto_refresh
        self.refresh_rate = 10  # Hz
        self.is_running = False
        self.refresh_thread: Optional[threading.Thread] = None
        
        logger.info(f"Display manager created (type: {display_type})")
    
    def initialize(self):
        """Initialize display"""
        try:
            if self.display_type == 'terminal':
                from .terminal_display import TerminalDisplay
                self.display = TerminalDisplay(
                    width=self.animations.width // 2,  # Terminal uses characters
                    height=self.animations.height // 2
                )
            
            elif self.display_type == 'oled':
                from .oled_display import OLEDDisplay
                self.display = OLEDDisplay(
                    width=self.animations.width,
                    height=self.animations.height
                )
            
            else:
                raise ValueError(f"Unknown display type: {self.display_type}")
            
            self.display.initialize()
            logger.info("Display initialized")
            
            # Start auto-refresh if enabled
            if self.auto_refresh:
                self.start_auto_refresh()
            
        except Exception as e:
            logger.error(f"Failed to initialize display: {e}")
            raise
    
    def start_auto_refresh(self):
        """Start auto-refresh thread"""
        if self.is_running:
            return
        
        self.is_running = True
        self.refresh_thread = threading.Thread(target=self._refresh_loop, daemon=True)
        self.refresh_thread.start()
        logger.info(f"Auto-refresh started at {self.refresh_rate} Hz")
    
    def stop_auto_refresh(self):
        """Stop auto-refresh thread"""
        self.is_running = False
        if self.refresh_thread:
            self.refresh_thread.join(timeout=1.0)
        logger.info("Auto-refresh stopped")
    
    def _refresh_loop(self):
        """Auto-refresh loop"""
        interval = 1.0 / self.refresh_rate
        
        while self.is_running:
            try:
                self.draw_face()
                time.sleep(interval)
            except Exception as e:
                logger.error(f"Error in refresh loop: {e}")
                time.sleep(1.0)
    
    def set_state(self, state: FaceState):
        """
        Change face state
        
        Args:
            state: New face state
        """
        logger.info(f"Display state: {state.value}")
        self.animations.set_state(state)
        
        if not self.auto_refresh:
            self.draw_face()
    
    def draw_face(self, state: FaceState = None):
        """
        Draw the face on display
        
        Args:
            state: Face state (uses current if None)
        """
        if not self.display or not self.display.is_initialized:
            return
        
        # Clear display
        self.display.clear()
        
        # Get animation parameters
        left_eye, right_eye, eye_style = self.animations.get_eye_params(state)
        mouth_x, mouth_y, mouth_w, mouth_style = self.animations.get_mouth_params(state)
        
        # Draw eyes
        self.display.draw_eyes(left_eye, right_eye, eye_style)
        
        # Draw mouth
        self.display.draw_mouth(mouth_x, mouth_y, mouth_w, mouth_style)
        
        # Draw status text (terminal only, too small for OLED)
        if self.display_type == 'terminal':
            status_text = self.animations.get_status_text(state)
            if status_text:
                text_y = self.display.height - 2
                text_x = (self.display.width - len(status_text)) // 2
                self.display.draw_text(status_text, text_x, text_y)
        
        # Update display
        self.display.show()
    
    def show_message(self, message: str, duration: float = 2.0):
        """
        Show a text message
        
        Args:
            message: Message to display
            duration: How long to show (seconds)
        """
        if not self.display or not self.display.is_initialized:
            return
        
        # Temporarily stop auto-refresh
        was_running = self.is_running
        if was_running:
            self.stop_auto_refresh()
        
        # Show message
        self.display.clear()
        
        # Word wrap for long messages
        if self.display_type == 'terminal':
            max_width = self.display.width - 4
            words = message.split()
            lines = []
            current_line = ""
            
            for word in words:
                if len(current_line) + len(word) + 1 <= max_width:
                    current_line += (" " if current_line else "") + word
                else:
                    lines.append(current_line)
                    current_line = word
            
            if current_line:
                lines.append(current_line)
            
            # Center and draw lines
            start_y = (self.display.height - len(lines)) // 2
            for i, line in enumerate(lines):
                x = (self.display.width - len(line)) // 2
                y = start_y + i
                self.display.draw_text(line, x, y)
        
        else:  # OLED
            # Simple centered text
            self.display.draw_text(message, 10, self.display.height // 2, size=1)
        
        self.display.show()
        
        # Wait
        time.sleep(duration)
        
        # Resume auto-refresh
        if was_running:
            self.start_auto_refresh()
    
    def cleanup(self):
        """Clean up display resources"""
        self.stop_auto_refresh()
        
        if self.display:
            self.display.cleanup()
        
        logger.info("Display manager cleaned up")