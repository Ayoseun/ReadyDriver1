#!/usr/bin/env python3
"""
Test display system
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.display.display_manager import DisplayManager
from src.display.animations import FaceState
from src.utils.logger import get_logger

logger = get_logger(__name__)


def test_terminal_display():
    """Test terminal display with all states"""
    print("\n" + "=" * 60)
    print("TERMINAL DISPLAY TEST")
    print("=" * 60 + "\n")
    
    print("Initializing terminal display...")
    display = DisplayManager(display_type='terminal', width=128, height=64)
    display.initialize()
    
    print("\nTesting face states...\n")
    
    states = [
        (FaceState.IDLE, "Idle state - normal blinking"),
        (FaceState.LISTENING, "Listening state - wide eyes"),
        (FaceState.THINKING, "Thinking state - eyes looking up"),
        (FaceState.SPEAKING, "Speaking state - animated mouth"),
        (FaceState.HAPPY, "Happy state - smile"),
        (FaceState.ERROR, "Error state - sad face"),
    ]
    
    for state, description in states:
        print(f"\n{description}")
        display.set_state(state)
        time.sleep(3)
    
    print("\n\nTesting messages...")
    display.show_message("Hello World!", duration=2)
    display.show_message("Recording started", duration=2)
    display.show_message("Clip saved successfully", duration=2)
    
    print("\n\nReturning to idle...")
    display.set_state(FaceState.IDLE)
    time.sleep(2)
    
    print("\nCleaning up...")
    display.cleanup()
    
    print("\n✅ Terminal display test complete!")


def test_oled_display():
    """Test OLED display (if hardware available)"""
    print("\n" + "=" * 60)
    print("OLED DISPLAY TEST")
    print("=" * 60 + "\n")
    
    try:
        print("Initializing OLED display...")
        display = DisplayManager(display_type='oled', width=128, height=64)
        display.initialize()
        
        print("✅ OLED hardware detected!")
        print("\nTesting face states (watch the OLED)...\n")
        
        states = [
            (FaceState.IDLE, "Idle"),
            (FaceState.LISTENING, "Listening"),
            (FaceState.THINKING, "Thinking"),
            (FaceState.SPEAKING, "Speaking"),
            (FaceState.HAPPY, "Happy"),
            (FaceState.ERROR, "Error"),
        ]
        
        for state, name in states:
            print(f"State: {name}")
            display.set_state(state)
            time.sleep(3)
        
        print("\nReturning to idle...")
        display.set_state(FaceState.IDLE)
        time.sleep(2)
        
        print("Cleaning up...")
        display.cleanup()
        
        print("\n✅ OLED display test complete!")
        
    except ImportError:
        print("\n❌ OLED libraries not installed")
        print("\nTo use OLED display, install:")
        print("pip install adafruit-circuitpython-ssd1306 pillow")
    except Exception as e:
        print(f"\n❌ OLED test failed: {e}")
        print("\nPossible issues:")
        print("1. OLED not connected")
        print("2. Wrong I2C address (try 0x3C or 0x3D)")
        print("3. I2C not enabled (run: sudo raspi-config)")


def test_animation_timing():
    """Test animation timing and smoothness"""
    print("\n" + "=" * 60)
    print("ANIMATION TIMING TEST")
    print("=" * 60 + "\n")
    
    print("Testing blink animation (watch for 15 seconds)...")
    display = DisplayManager(display_type='terminal', width=128, height=64)
    display.initialize()
    display.set_state(FaceState.IDLE)
    
    print("You should see natural blinking every 3-5 seconds")
    time.sleep(15)
    
    print("\nTesting speaking animation...")
    display.set_state(FaceState.SPEAKING)
    print("Mouth should open and close rhythmically")
    time.sleep(5)
    
    display.cleanup()
    print("\n✅ Animation timing test complete!")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Test display system')
    parser.add_argument('--test', choices=['terminal', 'oled', 'timing', 'all'],
                       default='terminal', help='Which test to run')
    args = parser.parse_args()
    
    print("\n🎨 COPILOT DISPLAY SYSTEM TEST")
    
    if args.test == 'terminal' or args.test == 'all':
        test_terminal_display()
    
    if args.test == 'oled' or args.test == 'all':
        test_oled_display()
    
    if args.test == 'timing':
        test_animation_timing()
    
    print("\n" + "=" * 60)
    print("TESTS COMPLETE")
    print("=" * 60 + "\n")