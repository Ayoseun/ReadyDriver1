"""
Intent classification for voice commands
"""
import re
from enum import Enum
from typing import Tuple, Dict
from ..utils.logger import get_logger

logger = get_logger(__name__)


class Intent(Enum):
    """Supported intents"""
    RECORD_START = "record_start"
    RECORD_STOP = "record_stop"
    SAVE_CLIP = "save_clip"
    STATUS = "status"
    NAVIGATION = "navigation"
    MUSIC = "music"
    WEATHER = "weather"
    GREETING = "greeting"
    UNKNOWN = "unknown"


class IntentRouter:
    """Classify user intent from text"""
    
    def __init__(self):
        """Initialize intent patterns"""
        self.patterns = {
            Intent.RECORD_START: [
                r"start recording",
                r"record (the )?next",
                r"begin recording",
                r"capture this",
                r"start (the )?camera"
            ],
            Intent.RECORD_STOP: [
                r"stop recording",
                r"end recording",
                r"that'?s? enough",
                r"stop (the )?camera"
            ],
            Intent.SAVE_CLIP: [
                r"save (that|this|the clip)",
                r"keep (that|this)",
                r"lock (that|this)",
                r"remember (that|this)"
            ],
            Intent.STATUS: [
                r"what'?s? my speed",
                r"how fast am i",
                r"status",
                r"what'?s? happening"
            ],
            Intent.NAVIGATION: [
                r"where'?s?( the)? (nearest|closest)",
                r"find( me)?( a)?",
                r"navigate to",
                r"directions to",
                r"how do i get to"
            ],
            Intent.MUSIC: [
                r"play (some )?music",
                r"play (.*?) by",
                r"put on",
                r"start (the )?music"
            ],
            Intent.WEATHER: [
                r"what'?s? the weather",
                r"how'?s? the weather",
                r"is it going to rain",
                r"temperature"
            ],
            Intent.GREETING: [
                r"\b(hi|hello|hey)\b",
                r"good (morning|afternoon|evening)",
                r"what'?s? up"
            ]
        }
        
        logger.info("Intent router initialized")
    
    def classify(self, text: str) -> Tuple[Intent, Dict]:
        """
        Classify user intent from text
        
        Args:
            text: User's spoken text
            
        Returns:
            Tuple of (Intent, parameters dict)
        """
        text = text.lower().strip()
        logger.debug(f"Classifying intent for: '{text}'")
        
        for intent, patterns in self.patterns.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    params = self._extract_params(text, intent)
                    logger.info(f"🎯 Intent: {intent.value}, Params: {params}")
                    return intent, params
        
        logger.info(f"🎯 Intent: unknown")
        return Intent.UNKNOWN, {}
    
    def _extract_params(self, text: str, intent: Intent) -> Dict:
        """
        Extract parameters from text based on intent
        
        Args:
            text: User's text
            intent: Classified intent
            
        Returns:
            Dictionary of parameters
        """
        params = {}
        
        if intent == Intent.RECORD_START:
            # Extract duration: "record the next 5 minutes"
            duration_match = re.search(r'(\d+)\s*(minute|min|second|sec|hour)', text)
            if duration_match:
                value = int(duration_match.group(1))
                unit = duration_match.group(2)
                
                if 'hour' in unit:
                    params['duration'] = value * 3600
                elif 'min' in unit:
                    params['duration'] = value * 60
                else:
                    params['duration'] = value
        
        elif intent == Intent.NAVIGATION:
            # Extract location type: "where's the nearest gas station"
            location_match = re.search(r'(nearest|closest)\s+(.+)', text)
            if location_match:
                params['location_type'] = location_match.group(2).strip()
            else:
                # Try "find a restaurant"
                find_match = re.search(r'find( me)?( a)?\s+(.+)', text)
                if find_match:
                    params['location_type'] = find_match.group(3).strip()
        
        elif intent == Intent.MUSIC:
            # Extract song/artist: "play Bohemian Rhapsody by Queen"
            music_match = re.search(r'play\s+(.+?)\s+by\s+(.+)', text)
            if music_match:
                params['song'] = music_match.group(1).strip()
                params['artist'] = music_match.group(2).strip()
        
        return params