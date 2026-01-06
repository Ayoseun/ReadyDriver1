"""
Real OLED display driver (SSD1306)
"""
try:
    from board import SCL, SDA
    import busio
    from PIL import Image, ImageDraw, ImageFont
    import adafruit_ssd1306
    OLED_AVAILABLE = True
except ImportError:
    OLED_AVAILABLE = False

from .base_display import BaseDisplay
from ..utils.logger import get_logger

logger = get_logger(__name__)


class OLEDDisplay(BaseDisplay):
    """Real OLED display (128x64 or 128x32)"""
    
    def __init__(self, width: int = 128, height: int = 64, address: int = 0x3C):
        """
        Initialize OLED display
        
        Args:
            width: Display width (usually 128)
            height: Display height (64 or 32)
            address: I2C address (usually 0x3C or 0x3D)
        """
        if not OLED_AVAILABLE:
            raise ImportError(
                "OLED libraries not available. Install with:\n"
                "pip install adafruit-circuitpython-ssd1306 pillow"
            )
        
        super().__init__(width, height)
        self.address = address
        self.oled = None
        self.image = None
        self.draw = None
    
    def initialize(self):
        """Initialize OLED hardware"""
        try:
            # Create I2C interface
            i2c = busio.I2C(SCL, SDA)
            
            # Create display object
            if self.height == 64:
                self.oled = adafruit_ssd1306.SSD1306_I2C(
                    self.width, self.height, i2c, addr=self.address
                )
            elif self.height == 32:
                self.oled = adafruit_ssd1306.SSD1306_I2C(
                    self.width, self.height, i2c, addr=self.address
                )
            else:
                raise ValueError(f"Unsupported height: {self.height}")
            
            # Create image buffer
            self.image = Image.new('1', (self.width, self.height))
            self.draw = ImageDraw.Draw(self.image)
            
            # Clear display
            self.clear()
            self.show()
            
            self.is_initialized = True
            logger.info(f"OLED display initialized ({self.width}x{self.height})")
            
        except Exception as e:
            logger.error(f"Failed to initialize OLED: {e}")
            raise
    
    def clear(self):
        """Clear the display buffer"""
        if self.draw:
            self.draw.rectangle((0, 0, self.width, self.height), outline=0, fill=0)
    
    def draw_pixel(self, x: int, y: int, color: int = 1):
        """Draw a single pixel"""
        if self.draw and 0 <= x < self.width and 0 <= y < self.height:
            self.draw.point((x, y), fill=color)
    
    def draw_line(self, x0: int, y0: int, x1: int, y1: int, color: int = 1):
        """Draw a line"""
        if self.draw:
            self.draw.line((x0, y0, x1, y1), fill=color)
    
    def draw_circle(self, x: int, y: int, radius: int, fill: bool = False, color: int = 1):
        """Draw a circle"""
        if self.draw:
            bbox = (x - radius, y - radius, x + radius, y + radius)
            if fill:
                self.draw.ellipse(bbox, outline=color, fill=color)
            else:
                self.draw.ellipse(bbox, outline=color)
    
    def draw_text(self, text: str, x: int, y: int, size: int = 1):
        """Draw text"""
        if self.draw:
            # Default font or load custom font
            try:
                font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', size * 8)
            except:
                font = ImageFont.load_default()
            
            self.draw.text((x, y), text, font=font, fill=1)
    
    def show(self):
        """Update the physical display"""
        if self.oled and self.image:
            self.oled.image(self.image)
            self.oled.show()
    
    def cleanup(self):
        """Clean up resources"""
        if self.oled:
            self.clear()
            self.show()
        logger.info("OLED display cleaned up")