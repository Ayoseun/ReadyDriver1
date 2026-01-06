"""
Base display interface
"""
from abc import ABC, abstractmethod
from typing import Tuple


class BaseDisplay(ABC):
    """Abstract base class for all display implementations"""
    
    def __init__(self, width: int, height: int):
        """
        Initialize display
        
        Args:
            width: Display width in pixels
            height: Display height in pixels
        """
        self.width = width
        self.height = height
        self.is_initialized = False
    
    @abstractmethod
    def initialize(self):
        """Initialize the display hardware/interface"""
        pass
    
    @abstractmethod
    def clear(self):
        """Clear the display"""
        pass
    
    @abstractmethod
    def draw_pixel(self, x: int, y: int, color: int = 1):
        """Draw a single pixel"""
        pass
    
    @abstractmethod
    def draw_line(self, x0: int, y0: int, x1: int, y1: int, color: int = 1):
        """Draw a line"""
        pass
    
    @abstractmethod
    def draw_circle(self, x: int, y: int, radius: int, fill: bool = False, color: int = 1):
        """Draw a circle"""
        pass
    
    @abstractmethod
    def draw_text(self, text: str, x: int, y: int, size: int = 1):
        """Draw text"""
        pass
    
    @abstractmethod
    def show(self):
        """Update the display with current buffer"""
        pass
    
    @abstractmethod
    def cleanup(self):
        """Clean up resources"""
        pass
    
    def draw_eyes(self, left_eye: Tuple[int, int, int], right_eye: Tuple[int, int, int], 
                  style: str = 'normal'):
        """
        Draw eyes on display
        
        Args:
            left_eye: (x, y, radius) for left eye
            right_eye: (x, y, radius) for right eye
            style: Eye style ('normal', 'wide', 'closed', 'happy', 'sad')
        """
        left_x, left_y, left_r = left_eye
        right_x, right_y, right_r = right_eye
        
        if style == 'normal':
            self.draw_circle(left_x, left_y, left_r, fill=True)
            self.draw_circle(right_x, right_y, right_r, fill=True)
        
        elif style == 'wide':
            # Larger circles
            self.draw_circle(left_x, left_y, left_r + 2, fill=True)
            self.draw_circle(right_x, right_y, right_r + 2, fill=True)
        
        elif style == 'closed':
            # Horizontal lines
            self.draw_line(left_x - left_r, left_y, left_x + left_r, left_y)
            self.draw_line(right_x - right_r, right_y, right_x + right_r, right_y)
        
        elif style == 'happy':
            # Circles with highlights
            self.draw_circle(left_x, left_y, left_r, fill=True)
            self.draw_circle(right_x, right_y, right_r, fill=True)
            # Add sparkle
            self.draw_pixel(left_x - 2, left_y - 2, 0)
            self.draw_pixel(right_x - 2, right_y - 2, 0)
    
    def draw_mouth(self, center_x: int, center_y: int, width: int, style: str = 'neutral'):
        """
        Draw mouth on display
        
        Args:
            center_x: Center X position
            center_y: Center Y position
            width: Mouth width
            style: Mouth style ('neutral', 'smile', 'talking', 'sad')
        """
        half_width = width // 2
        
        if style == 'neutral':
            # Straight line
            self.draw_line(center_x - half_width, center_y, 
                          center_x + half_width, center_y)
        
        elif style == 'smile':
            # Curved up (approximate with lines)
            points = [
                (center_x - half_width, center_y),
                (center_x - half_width // 2, center_y + 3),
                (center_x, center_y + 4),
                (center_x + half_width // 2, center_y + 3),
                (center_x + half_width, center_y)
            ]
            for i in range(len(points) - 1):
                self.draw_line(points[i][0], points[i][1], 
                             points[i+1][0], points[i+1][1])
        
        elif style == 'talking':
            # Small oval
            self.draw_circle(center_x, center_y, 3, fill=False)
        
        elif style == 'sad':
            # Curved down
            points = [
                (center_x - half_width, center_y),
                (center_x - half_width // 2, center_y - 3),
                (center_x, center_y - 4),
                (center_x + half_width // 2, center_y - 3),
                (center_x + half_width, center_y)
            ]
            for i in range(len(points) - 1):
                self.draw_line(points[i][0], points[i][1], 
                             points[i+1][0], points[i+1][1])