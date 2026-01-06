#!/usr/bin/env python3
"""
Integration test for voice pipeline
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.audio.speech_to_text import SpeechToText
from src.audio.text_to_speech import TextToSpeech
from src.intelligence.intent_router import IntentRouter
from src.utils.logger import get_logger

logger = get_logger(__name__)


def test_stt_pipeline():
    """Test speech-to-text pipeline"""
    print("\n" + "=" * 60)
    print("SPEECH-TO-TEXT TEST")
    print("=" * 60 + "\n")
    
    try:
        stt = SpeechToText(model_size='tiny')
        
        print("When prompted, say: 'Record the next 5 minutes'")
        input("Press Enter when ready...")
        
        text = stt.listen_and_transcribe(duration=5)
        
        print(f"\n✅ Transcription: '{text}'")
        
        stt.cleanup()
        return text
        
    except Exception as e:
        print(f"\n❌ STT test failed: {e}")
        return None


def test_intent_classification(text: str):
    """Test intent classification"""
    print("\n" + "=" * 60)
    print("INTENT CLASSIFICATION TEST")
    print("=" * 60 + "\n")
    
    try:
        router = IntentRouter()
        intent, params = router.classify(text)
        
        print(f"Input: '{text}'")
        print(f"Intent: {intent.value}")
        print(f"Parameters: {params}")
        
        print("\n✅ Intent classification successful!")
        return intent, params
        
    except Exception as e:
        print(f"\n❌ Intent test failed: {e}")
        return None, None


def test_tts_pipeline(response: str):
    """Test text-to-speech pipeline"""
    print("\n" + "=" * 60)
    print("TEXT-TO-SPEECH TEST")
    print("=" * 60 + "\n")
    
    try:
        tts = TextToSpeech()
        
        print(f"Speaking: '{response}'")
        tts.speak(response)
        
        print("\n✅ TTS successful!")
        
        tts.cleanup()
        
    except Exception as e:
        print(f"\n❌ TTS test failed: {e}")


def test_full_pipeline():
    """Test complete voice pipeline"""
    print("\n" + "=" * 60)
    print("FULL PIPELINE TEST")
    print("=" * 60 + "\n")
    
    start_time = time.time()
    
    # 1. Speech-to-text
    text = test_stt_pipeline()
    if not text:
        return
    
    # 2. Intent classification
    intent, params = test_intent_classification(text)
    if not intent:
        return
    
    # 3. Generate response
    response = f"I heard you say: {text}. Intent classified as {intent.value}."
    
    # 4. Text-to-speech
    test_tts_pipeline(response)
    
    # Calculate latency
    total_time = time.time() - start_time
    print("\n" + "=" * 60)
    print(f"⏱️  Total pipeline time: {total_time:.2f} seconds")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    print("\n🧪 COPILOT INTEGRATION TEST\n")
    
    test_full_pipeline()
    
    print("Test complete!")