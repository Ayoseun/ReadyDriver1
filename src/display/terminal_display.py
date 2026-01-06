"""
Terminal-based display simulation using ASCII art
"""
import os
import sys
from typing import List
from .base_display import BaseDisplay
from ..utils.logger import get_logger

logger = get_logger(__name__)


class TerminalDisplay(BaseDisplay):
    """ASCII art display in terminal"""
    
    def __init__(self, width: int = 64, height: int = 32):
        """
        Initialize terminal display
        
        Args:
            width: Display width in characters
            height: Display height in characters
        """
        super().__init__(width, height)
        self.buffer: List[List[str]] = []
        self.clear_screen = 'cls' if os.name == 'nt' else 'clear'
    
    def initialize(self):
        """Initialize terminal display"""
        # Clear screen
        os.system(self.clear_screen)
        
        # Hide cursor
        if os.name != 'nt':
            sys.stdout.write("\033[?25l")
            sys.stdout.flush()
        
        self.is_initialized = True
        logger.info("Terminal display initialized")
    
    def clear(self):
        """Clear the display buffer"""
        self.buffer = [[' ' for _ in range(self.width)] for _ in range(self.height)]
    
    def draw_pixel(self, x: int, y: int, color: int = 1):
        """Draw a single pixel"""
        if 0 <= x < self.width and 0 <= y < self.height:
            self.buffer[y][x] = '█' if color else ' '
    
    def draw_line(self, x0: int, y0: int, x1: int, y1: int, color: int = 1):
        """Draw a line using Bresenham's algorithm"""
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        
        while True:
            self.draw_pixel(x0, y0, color)
            
            if x0 == x1 and y0 == y1:
                break
            
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy
    
    def draw_circle(self, x: int, y: int, radius: int, fill: bool = False, color: int = 1):
        """Draw a circle using midpoint algorithm"""
        if fill:
            # Draw filled circle
            for dy in range(-radius, radius + 1):
                dx = int((radius * radius - dy * dy) ** 0.5)
                self.draw_line(x - dx, y + dy, x + dx, y + dy, color)
        else:
            # Draw circle outline
            f = 1 - radius
            ddf_x = 1
            ddf_y = -2 * radius
            px = 0
            py = radius
            
            self.draw_pixel(x, y + radius, color)
            self.draw_pixel(x, y - radius, color)
            self.draw_pixel(x + radius, y, color)
            self.draw_pixel(x - radius, y, color)
            
            while px < py:
                if f >= 0:
                    py -= 1
                    ddf_y += 2
                    f += ddf_y
                px += 1
                ddf_x += 2
                f += ddf_x
                
                self.draw_pixel(x + px, y + py, color)
                self.draw_pixel(x - px, y + py, color)
                self.draw_pixel(x + px, y - py, color)
                self.draw_pixel(x - px, y - py, color)
                self.draw_pixel(x + py, y + px, color)
                self.draw_pixel(x - py, y + px, color)
                self.draw_pixel(x + py, y - px, color)
                self.draw_pixel(x - py, y - px, color)
    
    def draw_text(self, text: str, x: int, y: int, size: int = 1):
        """Draw text on display"""
        for i, char in enumerate(text):
            char_x = x + (i * (6 * size))  # Approximate character width
            if 0 <= char_x < self.width and 0 <= y < self.height:
                self.buffer[y][char_x] = char
    
    def show(self):
        """Render the buffer to terminal"""
        if not self.is_initialized:
            return
        
        # Move cursor to top-left
        sys.stdout.write('\033[H')
        
        # Draw border
        print('╔' + '═' * self.width + '╗')
        
        # Draw buffer
        for row in self.buffer:
            print('║' + ''.join(row) + '║')
        
        # Draw bottom border
        print('╚' + '═' * self.width + '╝')
        
        sys.stdout.flush()
    
    def cleanup(self):
        """Clean up terminal"""
        # Show cursor
        if os.name != 'nt':
            sys.stdout.write("\033[?25h")
            sys.stdout.flush()
        
        # Clear screen
        os.system(self.clear_screen)
        
        logger.info("Terminal display cleaned up")