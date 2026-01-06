#!/usr/bin/env python3
"""
Comprehensive Audio & Conversation System Test
Tests audio devices, wake word, STT, TTS, and AI conversation flow
"""
import pyaudio
import sys
import time
import yaml
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.logger import get_logger
from src.audio.wake_word import WakeWordDetector
from src.audio.speech_to_text import SpeechToText
from src.audio.text_to_speech import TextToSpeech
from src.intelligence.ai_brain import ReadyDriver1Brain
from src.context.context_manager import ContextManager

logger = get_logger(__name__)


class AudioSystemTester:
    """Comprehensive audio and conversation system tester"""
    
    def __init__(self):
        """Initialize tester"""
        self.config = self._load_config()
        self.test_results = {
            'device_list': False,
            'microphone': False,
            'speaker': False,
            'wake_word': False,
            'stt': False,
            'tts': False,
            'ai_brain': False,
            'full_conversation': False
        }
    
    def _load_config(self):
        """Load configuration"""
        try:
            with open('config.yaml', 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.warning(f"Could not load config: {e}")
            return {}
    
    def print_section(self, title: str):
        """Print section header"""
        print("\n" + "=" * 70)
        print(f"  {title}")
        print("=" * 70 + "\n")
    
    def print_result(self, test_name: str, passed: bool, details: str = ""):
        """Print test result"""
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
        if details:
            print(f"       {details}")
    
    # ========================================================================
    # TEST 1: Audio Device Detection
    # ========================================================================
    def test_audio_devices(self):
        """Test 1: List all available audio devices"""
        self.print_section("TEST 1: Audio Device Detection")
        
        try:
            pa = pyaudio.PyAudio()
            
            info = pa.get_host_api_info_by_index(0)
            num_devices = info.get('deviceCount')
            
            print(f"Found {num_devices} audio devices:\n")
            
            input_devices = []
            output_devices = []
            
            for i in range(num_devices):
                device_info = pa.get_device_info_by_host_api_device_index(0, i)
                name = device_info.get('name')
                max_input = device_info.get('maxInputChannels')
                max_output = device_info.get('maxOutputChannels')
                sample_rate = device_info.get('defaultSampleRate')
                
                device_type = []
                if max_input > 0:
                    device_type.append("INPUT")
                    input_devices.append(i)
                if max_output > 0:
                    device_type.append("OUTPUT")
                    output_devices.append(i)
                
                print(f"[{i}] {name}")
                print(f"    Type: {'/'.join(device_type)}")
                print(f"    Input Channels: {max_input} | Output Channels: {max_output}")
                print(f"    Sample Rate: {sample_rate} Hz")
                print()
            
            pa.terminate()
            
            self.test_results['device_list'] = True
            self.print_result("Audio Device Detection", True, 
                            f"{len(input_devices)} input, {len(output_devices)} output")
            
            return input_devices, output_devices
            
        except Exception as e:
            self.print_result("Audio Device Detection", False, str(e))
            return [], []
    
    # ========================================================================
    # TEST 2: Microphone Input
    # ========================================================================
    def test_microphone(self, duration: int = 3, device_index=None):
        """Test 2: Microphone recording with audio level monitoring"""
        self.print_section("TEST 2: Microphone Input Test")
        
        print(f"Recording for {duration} seconds...")
        print("🎤 Speak into your microphone NOW!\n")
        
        try:
            pa = pyaudio.PyAudio()
            
            stream = pa.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=1024
            )
            
            frames = []
            max_amplitude = 0
            avg_amplitude = 0
            total_samples = 0
            
            chunks_to_read = int(16000 / 1024 * duration)
            
            for i in range(chunks_to_read):
                data = stream.read(1024, exception_on_overflow=False)
                frames.append(data)
                
                # Calculate amplitude
                import struct
                shorts = struct.unpack('h' * 1024, data)
                amplitude = max(abs(s) for s in shorts)
                max_amplitude = max(max_amplitude, amplitude)
                avg_amplitude += amplitude
                total_samples += 1
                
                # Visual feedback
                if i % 8 == 0:
                    level = int((amplitude / 32768.0) * 20)
                    bar = "█" * level + "░" * (20 - level)
                    print(f"\r  Volume: [{bar}] {amplitude:5d}", end="", flush=True)
            
            print("\n")
            
            stream.stop_stream()
            stream.close()
            pa.terminate()
            
            avg_amplitude = avg_amplitude / total_samples if total_samples > 0 else 0
            
            # Analyze results
            if max_amplitude < 100:
                self.print_result("Microphone Input", False, 
                                "No audio detected - check microphone connection")
            elif max_amplitude < 1000:
                self.print_result("Microphone Input", True, 
                                "Low volume - speak louder or adjust settings")
            else:
                self.print_result("Microphone Input", True, 
                                f"Good levels (max: {max_amplitude}, avg: {int(avg_amplitude)})")
                self.test_results['microphone'] = True
            
            return frames, max_amplitude > 100
            
        except Exception as e:
            self.print_result("Microphone Input", False, str(e))
            return None, False
    
    # ========================================================================
    # TEST 3: Speaker Output
    # ========================================================================
    def test_speaker(self):
        """Test 3: Speaker/TTS output"""
        self.print_section("TEST 3: Speaker Output Test")
        
        try:
            print("Testing macOS 'say' command...\n")
            
            import subprocess
            result = subprocess.run(
                ['say', '-v', 'Samantha', 'Testing speakers. Can you hear me?'],
                timeout=5,
                capture_output=True
            )
            
            if result.returncode == 0:
                self.print_result("Speaker Output", True, "Audio played successfully")
                self.test_results['speaker'] = True
                
                response = input("\n👂 Did you hear the audio? (yes/no): ").strip().lower()
                if response != 'yes':
                    print("⚠️  If you didn't hear audio, check:")
                    print("   - System volume is turned up")
                    print("   - Correct output device is selected")
                    print("   - Headphones/speakers are connected")
                return True
            else:
                self.print_result("Speaker Output", False, "Failed to play audio")
                return False
                
        except Exception as e:
            self.print_result("Speaker Output", False, str(e))
            return False
    
    # ========================================================================
    # TEST 4: Wake Word Detection
    # ========================================================================
    def test_wake_word(self, timeout: int = 10):
        """Test 4: Wake word detection"""
        self.print_section("TEST 4: Wake Word Detection")
        
        try:
            access_key = self.config.get('api_keys', {}).get('picovoice')
            keyword = self.config.get('wake_word', {}).get('keyword', 'jarvis')
            
            if not access_key:
                self.print_result("Wake Word Detection", False, 
                                "No Picovoice API key in config.yaml")
                return False
            
            print(f"Initializing wake word detector (keyword: '{keyword}')...\n")
            
            detector = WakeWordDetector(
                access_key=access_key,
                keyword=keyword,
                sensitivity=0.5
            )
            
            detected = {'value': False}
            
            def on_detect():
                detected['value'] = True
                detector.stop()
            
            print(f"🎤 Say '{keyword.upper()}' within {timeout} seconds...\n")
            
            import threading
            
            def run_detector():
                try:
                    input_device = self.config.get('audio', {}).get('input_device_index')
                    detector.start(callback=on_detect, input_device_index=input_device)
                except:
                    pass
            
            thread = threading.Thread(target=run_detector)
            thread.daemon = True
            thread.start()
            
            # Wait for detection or timeout
            start_time = time.time()
            while time.time() - start_time < timeout and not detected['value']:
                time.sleep(0.1)
            
            detector.stop()
            detector.cleanup()
            
            if detected['value']:
                self.print_result("Wake Word Detection", True, "Wake word detected!")
                self.test_results['wake_word'] = True
                return True
            else:
                self.print_result("Wake Word Detection", False, 
                                f"No wake word detected in {timeout}s")
                print("⚠️  Try speaking louder or closer to the microphone")
                return False
                
        except Exception as e:
            self.print_result("Wake Word Detection", False, str(e))
            return False
    
    # ========================================================================
    # TEST 5: Speech-to-Text
    # ========================================================================
    def test_speech_to_text(self, duration: int = 5):
        """Test 5: Speech recognition"""
        self.print_section("TEST 5: Speech-to-Text (STT)")
        
        try:
            print("Initializing speech recognition...\n")
            
            stt = SpeechToText(
                model_size=self.config.get('speech_recognition', {}).get('model', 'tiny'),
                language=self.config.get('speech_recognition', {}).get('language', 'en')
            )
            
            input("\n🎤 Press Enter, then say a test phrase (e.g., 'Hello, testing one two three')...")
            print(f"\nRecording for {duration} seconds... SPEAK NOW!\n")
            
            input_device = self.config.get('audio', {}).get('input_device_index')
            text = stt.listen_and_transcribe(
                duration=duration,
                input_device_index=input_device
            )
            
            if text:
                print(f"\n📝 Transcribed: '{text}'\n")
                self.print_result("Speech-to-Text", True, f"Recognized: {text}")
                self.test_results['stt'] = True
                
                # Check accuracy
                response = input("\n❓ Was this transcription accurate? (yes/no): ").strip().lower()
                if response != 'yes':
                    print("⚠️  Try:")
                    print("   - Speaking more clearly")
                    print("   - Reducing background noise")
                    print("   - Moving closer to microphone")
                
                return True, text
            else:
                self.print_result("Speech-to-Text", False, "No speech detected")
                return False, ""
                
            stt.cleanup()
            
        except Exception as e:
            self.print_result("Speech-to-Text", False, str(e))
            return False, ""
    
    # ========================================================================
    # TEST 6: Text-to-Speech
    # ========================================================================
    def test_text_to_speech(self):
        """Test 6: Text-to-speech quality"""
        self.print_section("TEST 6: Text-to-Speech (TTS)")
        
        try:
            print("Initializing text-to-speech...\n")
            
            tts = TextToSpeech(
                engine=self.config.get('text_to_speech', {}).get('engine', 'pyttsx3'),
                language=self.config.get('text_to_speech', {}).get('language', 'en'),
                rate=self.config.get('text_to_speech', {}).get('rate', 175)
            )
            
            test_phrases = [
                "Hello! I am your driving assistant.",
                "The quick brown fox jumps over the lazy dog.",
                "Testing speech quality and clarity."
            ]
            
            for i, phrase in enumerate(test_phrases, 1):
                print(f"🔊 Speaking phrase {i}/{len(test_phrases)}: '{phrase}'")
                tts.speak(phrase)
                time.sleep(0.5)
            
            print()
            response = input("❓ Was the speech clear and natural? (yes/no): ").strip().lower()
            
            if response == 'yes':
                self.print_result("Text-to-Speech", True, "TTS quality good")
                self.test_results['tts'] = True
                success = True
            else:
                self.print_result("Text-to-Speech", True, "TTS working but quality issues noted")
                success = False
            
            tts.cleanup()
            return success
            
        except Exception as e:
            self.print_result("Text-to-Speech", False, str(e))
            return False
    
    # ========================================================================
    # TEST 7: AI Brain Intelligence
    # ========================================================================
    def test_ai_brain(self):
        """Test 7: AI conversation intelligence"""
        self.print_section("TEST 7: AI Brain Intelligence")
        
        try:
            print("Initializing AI brain...\n")
            
            api_key = self.config.get('api_keys', {}).get('anthropic', '')
            
            if not api_key:
                print("⚠️  No Anthropic API key found - testing with offline mode\n")
                use_offline = True
            else:
                use_offline = False
            
            brain = ReadyDriver1Brain(
                api_key=api_key,
                model=self.config.get('ai', {}).get('model', 'claude-sonnet-4-20250514'),
                max_tokens=self.config.get('ai', {}).get('max_tokens', 1024),
                conversation_limit=5,
                use_offline=use_offline
            )
            
            # Set up context
            context = ContextManager()
            context.set_user_name("Test User")
            brain.update_context(**context.get_context_dict())
            
            # Test conversation
            test_queries = [
                ("Hello, who are you?", "greeting/introduction"),
                ("What's 25 multiplied by 4?", "math/calculation"),
                ("Tell me a very short joke", "entertainment/humor")
            ]
            
            all_passed = True
            
            for query, test_type in test_queries:
                print(f"\n💬 Query: '{query}'")
                print(f"   Type: {test_type}")
                
                try:
                    response = brain.process_message(query)
                    
                    if response and len(response) > 0:
                        print(f"   Response: '{response[:100]}{'...' if len(response) > 100 else ''}'")
                        print(f"   ✅ Response received ({len(response)} chars)")
                    else:
                        print(f"   ❌ Empty or invalid response")
                        all_passed = False
                    
                    time.sleep(0.5)
                    
                except Exception as e:
                    print(f"   ❌ Error: {e}")
                    all_passed = False
            
            print()
            
            if all_passed:
                self.print_result("AI Brain Intelligence", True, "All queries processed")
                self.test_results['ai_brain'] = True
            else:
                self.print_result("AI Brain Intelligence", False, "Some queries failed")
            
            return all_passed
            
        except Exception as e:
            self.print_result("AI Brain Intelligence", False, str(e))
            return False
    
    # ========================================================================
    # TEST 8: Full Conversation Flow
    # ========================================================================
    def test_full_conversation_flow(self):
        """Test 8: Complete conversation cycle (STT → AI → TTS)"""
        self.print_section("TEST 8: Full Conversation Flow")
        
        try:
            print("Testing complete conversation cycle...\n")
            
            # Initialize all components
            stt = SpeechToText(
                model_size=self.config.get('speech_recognition', {}).get('model', 'tiny'),
                language='en'
            )
            
            tts = TextToSpeech(
                language='en',
                rate=175
            )
            
            api_key = self.config.get('api_keys', {}).get('anthropic', '')
            brain = ReadyDriver1Brain(
                api_key=api_key,
                model='claude-sonnet-4-20250514',
                max_tokens=1024,
                conversation_limit=5,
                use_offline=not api_key
            )
            
            context = ContextManager()
            brain.update_context(**context.get_context_dict())
            
            input("\n🎤 Press Enter, then ask a question (e.g., 'What's the weather like?')...")
            print("\nRecording for 5 seconds... SPEAK NOW!\n")
            
            # Step 1: Speech to Text
            start_time = time.time()
            input_device = self.config.get('audio', {}).get('input_device_index')
            user_text = stt.listen_and_transcribe(duration=5, input_device_index=input_device)
            stt_time = time.time() - start_time
            
            if not user_text:
                self.print_result("Full Conversation Flow", False, "No speech detected")
                return False
            
            print(f"📝 You said: '{user_text}'")
            print(f"   STT latency: {stt_time:.2f}s\n")
            
            # Step 2: AI Processing
            print("🧠 AI is thinking...\n")
            start_time = time.time()
            response = brain.process_message(user_text)
            ai_time = time.time() - start_time
            
            if not response:
                self.print_result("Full Conversation Flow", False, "No AI response")
                return False
            
            print(f"💡 AI response: '{response}'")
            print(f"   AI latency: {ai_time:.2f}s\n")
            
            # Step 3: Text to Speech
            print("🔊 Speaking response...\n")
            start_time = time.time()
            tts.speak(response)
            tts_time = time.time() - start_time
            
            total_time = stt_time + ai_time + tts_time
            
            print(f"\n⏱️  Timing breakdown:")
            print(f"   Speech-to-Text: {stt_time:.2f}s")
            print(f"   AI Processing:  {ai_time:.2f}s")
            print(f"   Text-to-Speech: {tts_time:.2f}s")
            print(f"   Total:          {total_time:.2f}s\n")
            
            response = input("❓ Did the conversation flow smoothly? (yes/no): ").strip().lower()
            
            if response == 'yes':
                self.print_result("Full Conversation Flow", True, 
                                f"Complete cycle in {total_time:.2f}s")
                self.test_results['full_conversation'] = True
                success = True
            else:
                self.print_result("Full Conversation Flow", False, "Flow issues reported")
                success = False
            
            # Cleanup
            stt.cleanup()
            tts.cleanup()
            
            return success
            
        except Exception as e:
            self.print_result("Full Conversation Flow", False, str(e))
            return False
    
    # ========================================================================
    # Test Summary
    # ========================================================================
    def print_summary(self):
        """Print final test summary"""
        self.print_section("TEST SUMMARY")
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for v in self.test_results.values() if v)
        
        print(f"Tests Passed: {passed_tests}/{total_tests}\n")
        
        for test_name, passed in self.test_results.items():
            status = "✅" if passed else "❌"
            print(f"{status} {test_name.replace('_', ' ').title()}")
        
        print("\n" + "=" * 70 + "\n")
        
        if passed_tests == total_tests:
            print("🎉 ALL TESTS PASSED! Your system is ready.")
        elif passed_tests >= total_tests * 0.7:
            print("⚠️  MOST TESTS PASSED - System should work with minor issues.")
        else:
            print("❌ MULTIPLE FAILURES - Review errors above and fix issues.")
        
        print("\n" + "=" * 70 + "\n")
    
    # ========================================================================
    # Run All Tests
    # ========================================================================
    def run_all_tests(self):
        """Run complete test suite"""
        print("\n" + "=" * 70)
        print("  COPILOT AUDIO & CONVERSATION SYSTEM TEST SUITE")
        print("=" * 70)
        print("\nThis will test all audio and AI components.")
        print("Follow the prompts and speak when instructed.\n")
        
        input("Press Enter to begin testing...")
        
        # Test 1: Device Detection
        input_devices, output_devices = self.test_audio_devices()
        
        # Test 2: Microphone
        input("Press Enter to test microphone...")
        self.test_microphone(duration=3)
        
        # Test 3: Speaker
        input("Press Enter to test speaker...")
        self.test_speaker()
        
        # Test 4: Wake Word (optional)
        response = input("\nTest wake word detection? (yes/no): ").strip().lower()
        if response == 'yes':
            self.test_wake_word(timeout=10)
        
        # Test 5: Speech-to-Text
        self.test_speech_to_text(duration=5)
        
        # Test 6: Text-to-Speech
        self.test_text_to_speech()
        
        # Test 7: AI Brain
        response = input("\nTest AI brain intelligence? (yes/no): ").strip().lower()
        if response == 'yes':
            self.test_ai_brain()
        
        # Test 8: Full Flow
        response = input("\nTest full conversation flow? (yes/no): ").strip().lower()
        if response == 'yes':
            self.test_full_conversation_flow()
        
        # Summary
        self.print_summary()


def main():
    """Main entry point"""
    tester = AudioSystemTester()
    tester.run_all_tests()


if __name__ == "__main__":
    main()