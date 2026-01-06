"""
Face animations and states
"""
from enum import Enum
from typing import Dict, Tuple
import time
import random


class FaceState(Enum):
    """Possible face states"""
    IDLE = "idle"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"
    HAPPY = "happy"
    ERROR = "error"


class FaceAnimations:
    """Manages face animations and timing"""
    
    def __init__(self, display_width: int = 128, display_height: int = 64):
        """
        Initialize animations
        
        Args:
            display_width: Display width in pixels
            display_height: Display height in pixels
        """
        self.width = display_width
        self.height = display_height
        
        # Eye positions and sizes
        self.left_eye_x = display_width // 3
        self.right_eye_x = 2 * display_width // 3
        self.eye_y = display_height // 3
        self.eye_radius = min(display_width, display_height) // 12
        
        # Mouth position
        self.mouth_x = display_width // 2
        self.mouth_y = 2 * display_height // 3
        self.mouth_width = display_width // 3
        
        # Animation state
        self.current_state = FaceState.IDLE
        self.last_blink = time.time()
        self.blink_interval = random.uniform(3, 5)  # Random blink timing
        self.is_blinking = False
        self.blink_duration = 0.15  # seconds
        
        # Speaking animation
        self.mouth_open = False
        self.last_mouth_toggle = time.time()
        self.mouth_toggle_interval = 0.2  # seconds
    
    def get_eye_params(self, state: FaceState = None) -> Tuple[Tuple, Tuple, str]:
        """
        Get eye parameters for current state
        
        Args:
            state: Face state (uses current if None)
            
        Returns:
            Tuple of (left_eye, right_eye, style)
        """
        if state is None:
            state = self.current_state
        
        # Check for blink
        current_time = time.time()
        if current_time - self.last_blink > self.blink_interval:
            self.is_blinking = True
            self.last_blink = current_time
            self.blink_interval = random.uniform(3, 5)
        
        if self.is_blinking:
            if current_time - self.last_blink > self.blink_duration:
                self.is_blinking = False
            else:
                return (
                    (self.left_eye_x, self.eye_y, self.eye_radius),
                    (self.right_eye_x, self.eye_y, self.eye_radius),
                    'closed'
                )
        
        # State-specific eye styles
        if state == FaceState.IDLE:
            style = 'normal'
        elif state == FaceState.LISTENING:
            style = 'wide'
        elif state == FaceState.THINKING:
            # Eyes look up
            eye_y_offset = -3
            style = 'normal'
            return (
                (self.left_eye_x, self.eye_y + eye_y_offset, self.eye_radius),
                (self.right_eye_x, self.eye_y + eye_y_offset, self.eye_radius),
                style
            )
        elif state in [FaceState.SPEAKING, FaceState.HAPPY]:
            style = 'happy'
        else:  # ERROR
            style = 'normal'
        
        return (
            (self.left_eye_x, self.eye_y, self.eye_radius),
            (self.right_eye_x, self.eye_y, self.eye_radius),
            style
        )
    
    def get_mouth_params(self, state: FaceState = None) -> Tuple[int, int, int, str]:
        """
        Get mouth parameters for current state
        
        Args:
            state: Face state (uses current if None)
            
        Returns:
            Tuple of (center_x, center_y, width, style)
        """
        if state is None:
            state = self.current_state
        
        # Speaking animation
        if state == FaceState.SPEAKING:
            current_time = time.time()
            if current_time - self.last_mouth_toggle > self.mouth_toggle_interval:
                self.mouth_open = not self.mouth_open
                self.last_mouth_toggle = current_time
            
            style = 'talking' if self.mouth_open else 'neutral'
        
        elif state == FaceState.IDLE:
            style = 'neutral'
        elif state == FaceState.LISTENING:
            style = 'neutral'
        elif state == FaceState.THINKING:
            style = 'neutral'
        elif state == FaceState.HAPPY:
            style = 'smile'
        elif state == FaceState.ERROR:
            style = 'sad'
        else:
            style = 'neutral'
        
        return (self.mouth_x, self.mouth_y, self.mouth_width, style)
    
    def set_state(self, state: FaceState):
        """Change face state"""
        self.current_state = state
    
    def get_status_text(self, state: FaceState = None) -> str:
        """Get status text for display"""
        if state is None:
            state = self.current_state
        
        status_map = {
            FaceState.IDLE: "READY",
            FaceState.LISTENING: "LISTENING...",
            FaceState.THINKING: "THINKING...",
            FaceState.SPEAKING: "SPEAKING",
            FaceState.HAPPY: "HAPPY",
            FaceState.ERROR: "ERROR"
        }
        
        return status_map.get(state, "")