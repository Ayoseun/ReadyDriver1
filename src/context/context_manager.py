"""
Context management for driving state
"""
from datetime import datetime
from typing import Optional
from ..utils.logger import get_logger

logger = get_logger(__name__)


class ContextManager:
    """Manage driving context and state"""
    
    def __init__(self):
        """Initialize context manager"""
        self.speed = 0  # km/h
        self.location = None  # GPS coordinates
        self.driving = False
        self.user_name = "Driver"
        self.last_interaction = None
        
        logger.info("Context manager initialized")
    
    def update_speed(self, speed: float):
        """Update current speed"""
        self.speed = speed
        self.driving = speed > 5  # Consider driving if moving >5 km/h
        logger.debug(f"Speed updated: {speed} km/h, Driving: {self.driving}")
    
    def update_location(self, latitude: float, longitude: float):
        """Update GPS location"""
        self.location = (latitude, longitude)
        logger.debug(f"Location updated: {latitude}, {longitude}")
    
    def set_user_name(self, name: str):
        """Set driver's name"""
        self.user_name = name
        logger.info(f"User name set: {name}")
    
    def record_interaction(self):
        """Record timestamp of last interaction"""
        self.last_interaction = datetime.now()
    
    def get_context_dict(self) -> dict:
        """Get context as dictionary"""
        return {
            'speed': self.speed,
            'location': self.location,
            'driving': self.driving,
            'user_name': self.user_name,
            'last_interaction': self.last_interaction
        }
    
    def is_safe_for_interaction(self) -> bool:
        """Check if it's safe to have extended interaction"""
        # Don't allow long interactions at high speeds
        if self.speed > 100:
            logger.warning("Speed too high for extended interaction")
        return False
        return True

    
    def get_response_length_limit(self) -> int:
        """Get appropriate response length based on context"""
        if self.speed > 80:
            return 15  # Very brief
        elif self.speed > 50:
            return 25  # Brief
        else:
            return 100  # Normal conversation