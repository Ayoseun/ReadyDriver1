#!/usr/bin/env python3
"""
ReadyDriver1 Voice MVP - Complete Integration
Features: Voice, Sleep Mode, Offline Maps, P2P Network
"""
import yaml
import time
import sys
import uuid
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.audio.wake_word import WakeWordDetector
from src.audio.speech_to_text import SpeechToText
from src.audio.text_to_speech import TextToSpeech
from src.intelligence.intent_router import IntentRouter
from src.intelligence.ai_brain import ReadyDriver1Brain
from src.navigation.offline_maps import OfflineMapSystem
from src.p2p.p2p_network import BlockchainStyleP2PNetwork
from src.navigation.navigation_intelligence import NavigationIntelligence
from src.context.context_manager import ContextManager
from src.utils.logger import get_logger
from datetime import datetime
import random

logger = get_logger(__name__)


class Copilot:
    """Main Copilot with complete navigation and P2P features"""
    
    def __init__(self, config_path: str = "config.yaml"):
        logger.info("=" * 60)
        logger.info("🚀 Initializing ReadyDriver1 Copilot")
        logger.info("   Features: Voice, Maps, P2P Network")
        logger.info("=" * 60)
        
        # Load configuration
        self.config = self._load_config(config_path)
        
        # Generate unique copilot ID
        self.copilot_id = str(uuid.uuid4())[:8]
        
        # State
        self.is_listening = False
        self.is_running = False
        self.greeting_given = False
        self.sleep_mode = False
        
        # Mock GPS (in production, use real GPS)
        self.current_location = (6.5244, 3.3792)  # Lagos, Nigeria
        self.current_speed = 0.0
        self.current_heading = 0.0
        
        # Initialize components
        try:
            self._initialize_components()
            logger.info("=" * 60)
            logger.info("✅ Copilot ready!")
            logger.info("=" * 60)
        except Exception as e:
            logger.error(f"Failed to initialize: {e}")
            raise
    
    def _load_config(self, config_path: str) -> dict:
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            logger.info(f"Configuration loaded from {config_path}")
            return config
        except FileNotFoundError:
            logger.error(f"Config file not found: {config_path}")
            raise
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            raise

    def _initialize_components(self):
        """Initialize all components"""
        
        # Context manager
        logger.info("Initializing context manager...")
        self.context = ContextManager()
        self.context.set_user_name(
            self.config['context']['default_driver_name']
        )
        
        # Wake word detector
        logger.info("Initializing wake word detector...")
        self.wake_word = WakeWordDetector(
            access_key=self.config['api_keys']['picovoice'],
            keyword=self.config['wake_word']['keyword'],
            sensitivity=self.config['wake_word']['sensitivity']
        )
        
        # Speech recognition with VAD
        logger.info("Initializing speech recognition with VAD...")
        self.stt = SpeechToText(
            model_size=self.config['speech_recognition']['model'],
            language=self.config['speech_recognition']['language'],
            vad_sensitivity=3
        )
        
        # Text-to-speech
        logger.info("Initializing text-to-speech...")
        self.tts = TextToSpeech(
            engine=self.config['text_to_speech'].get('engine', 'pyttsx3'),
            language=self.config['text_to_speech']['language'],
            rate=self.config['text_to_speech'].get('rate', 175),
            speed=self.config['text_to_speech'].get('speed', 1.0)
        )
        
        # Intent router
        logger.info("Initializing intent router...")
        self.intent_router = IntentRouter()
        
        # AI brain
        logger.info("Initializing AI brain...")
        self.brain = ReadyDriver1Brain(
            api_key=self.config['api_keys'].get('anthropic', ''),
            model=self.config['ai']['model'],
            max_tokens=self.config['ai']['max_tokens'],
            conversation_limit=self.config['ai']['conversation_history_limit'],
            use_offline=self.config['ai'].get('use_offline', True)
        )
        
        # Offline maps
        logger.info("Initializing offline maps...")
        self.maps = OfflineMapSystem(cache_dir="maps/cache")
        self.maps.set_current_location(*self.current_location)
        
        # P2P network with blockchain-style consensus
        logger.info("Initializing blockchain P2P network...")
        self.p2p = BlockchainStyleP2PNetwork(
            copilot_id=self.copilot_id,
            port=5353
        )
        self.p2p.start()
        
        # Register merge callback
        self.p2p.register_merge_callback(self._on_network_merge)
        
        # Navigation intelligence (combines everything)
        logger.info("Initializing navigation intelligence...")
        self.nav_intel = NavigationIntelligence(
            map_system=self.maps,
            p2p_network=self.p2p,
            ai_brain=self.brain
        )
        
        # Sync context with brain
        self.brain.update_context(**self.context.get_context_dict())
        
        # Start periodic location broadcast
        import threading
        self.location_thread = threading.Thread(
            target=self._periodic_location_broadcast,
            daemon=True
        )
        self.location_thread.start()

    def _periodic_location_broadcast(self):
        """Broadcast location every 10 seconds"""
        while self.is_running:
            if not self.sleep_mode:
                self.nav_intel.broadcast_location_update(
                    self.current_location[0],
                    self.current_location[1],
                    self.current_speed,
                    self.current_heading
                )
            time.sleep(10)

    def _get_time_based_greeting(self) -> str:
        hour = datetime.now().hour
        if 5 <= hour < 12:
            return "Good morning"
        elif 12 <= hour < 17:
            return "Good afternoon"
        elif 17 <= hour < 21:
            return "Good evening"
        else:
            return "Hello"
    
    def _get_acknowledgment(self) -> str:
        return random.choice([
            "I'm here",
            "Yeah?",
            "Hmm?",
            "What's up?",
            "How can I help?",
            "Yes?",
            "Ready"
        ])
    
    def _check_for_sleep_command(self, text: str) -> bool:
        sleep_triggers = [
            "sleep", "go to sleep", "good night", "goodnight",
            "stop listening", "privacy mode", "turn off", "shut up"
        ]
        text_lower = text.lower().strip()
        return any(trigger in text_lower for trigger in sleep_triggers)
    
    def _check_for_report_command(self, text: str) -> tuple:
        """Check if user is reporting an incident"""
        text_lower = text.lower()
        
        report_patterns = {
            'traffic': ['traffic', 'jam', 'slow', 'congestion', 'stuck'],
            'hazard': ['hazard', 'pothole', 'debris', 'danger', 'accident'],
            'police': ['police', 'cop', 'checkpoint']
        }
        
        for incident_type, keywords in report_patterns.items():
            if any(keyword in text_lower for keyword in keywords):
                if 'report' in text_lower or 'alert' in text_lower:
                    return (True, incident_type, text)
        
        return (False, None, None)

    def on_wake_word(self):
        """Called when wake word is detected"""
        
        if self.sleep_mode:
            self._wake_up()
            return
        
        if self.is_listening:
            logger.debug("Already processing, skipping...")
            return
        
        self.is_listening = True
        
        try:
            logger.info("")
            logger.info("👂 Wake word detected!")
            time.sleep(0.2)
            
            if not self.greeting_given:
                response = self._get_time_based_greeting()
                self.greeting_given = True
            else:
                response = self._get_acknowledgment()
            
            self.tts.speak(response)
            logger.info(f"🔊 Acknowledged: '{response}'")
            time.sleep(0.2)
            
            self._conversation_loop()
            
        except KeyboardInterrupt:
            raise
        except Exception as e:
            logger.error(f"Error processing wake word: {e}")
            import traceback
            traceback.print_exc()
            self.tts.speak("Sorry, something went wrong.")
        finally:
            self.is_listening = False
            logger.info("")

    def _conversation_loop(self):
        """Human-like conversation loop"""
        input_device = self.config['audio'].get('input_device_index')
        
        while self.wake_word.conversation_mode and not self.sleep_mode:
            try:
                logger.info("👂 Listening for you to speak...")
                
                text = self.stt.listen_and_transcribe(
                    input_device_index=input_device,
                    timeout=30.0
                )
                
                if not text or len(text.strip()) < 2:
                    logger.info("No speech detected, continuing to listen...")
                    
                    current_time = time.time()
                    time_since_last = current_time - self.wake_word.last_interaction_time
                    if time_since_last > self.wake_word.conversation_timeout:
                        logger.info("⏰ Conversation mode expired (10 min timeout)")
                        self.wake_word.conversation_mode = False
                        break
                    
                    continue
                
                # Check for sleep command
                if self._check_for_sleep_command(text):
                    self._enter_sleep_mode()
                    break
                
                # Check for incident report
                is_report, incident_type, description = self._check_for_report_command(text)
                if is_report:
                    self._handle_incident_report(incident_type, description)
                    self.wake_word.reset_conversation_timer()
                    continue
                
                # Process command normally
                self.process_command(text)
                self.wake_word.reset_conversation_timer()
                
            except KeyboardInterrupt:
                raise
            except Exception as e:
                logger.error(f"Error in conversation loop: {e}")
                import traceback
                traceback.print_exc()
                time.sleep(1)
        
        if not self.sleep_mode:
            logger.info("🎤 Back to wake word detection mode")
    
    def _handle_incident_report(self, incident_type: str, description: str):
        """Handle user reporting an incident"""
        self.nav_intel.report_incident(
            incident_type,
            self.current_location,
            description
        )
        
        responses = [
            "Got it, I've alerted nearby drivers.",
            "Thanks for reporting, alert sent to the network.",
            "Reported to other copilots in the area."
        ]
        
        response = random.choice(responses)
        self.tts.speak(response)
        logger.info(f"🔊 {response}")
    
    def _enter_sleep_mode(self):
        """Enter sleep mode for privacy"""
        logger.info("")
        logger.info("😴 Entering sleep mode (privacy mode)")
        logger.info("")
        
        self.sleep_mode = True
        self.wake_word.conversation_mode = False
        self.wake_word.exit_conversation_mode()
        
        response = random.choice([
            "Okay, going to sleep. Say my name to wake me.",
            "Sleep mode activated. Wake me when you need me.",
            "Goodnight. I'll be here when you need me.",
            "Going quiet now. Just say my name to wake me.",
            "Sleep mode on. Privacy protected."
        ])
        
        self.tts.speak(response)
        logger.info(f"🔊 {response}")
        logger.info("💤 Sleep mode active - Not listening until wake word")
        logger.info(f"   Say '{self.config['wake_word']['keyword'].upper()}' to wake me up")
        logger.info("")
    
    def _wake_up(self):
        """Wake up from sleep mode"""
        logger.info("")
        logger.info("🌅 Waking up from sleep mode")
        logger.info("")
        
        self.sleep_mode = False
        self.is_listening = True
        
        try:
            time.sleep(0.2)
            response = random.choice([
                "I'm back",
                "I'm awake",
                "Ready",
                "I'm here",
                "What do you need?"
            ])
            
            self.tts.speak(response)
            logger.info(f"🔊 {response}")
            time.sleep(0.2)
            
            self._conversation_loop()
            
        except KeyboardInterrupt:
            raise
        except Exception as e:
            logger.error(f"Error waking up: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.is_listening = False
            logger.info("")

    def process_command(self, text: str):
        """Process transcribed command"""
        start_time = time.time()
        
        self.context.record_interaction()
        intent, params = self.intent_router.classify(text)
        
        # Check if it's a navigation query
        if intent.value == 'navigation' or any(word in text.lower() for word in ['where', 'nearest', 'find', 'route']):
            response = self.nav_intel.process_navigation_query(
                text,
                self.current_location
            )
        else:
            # Execute specific actions
            if intent.value == 'record_start':
                self.start_recording(params.get('duration', 300))
            elif intent.value == 'save_clip':
                self.save_current_clip()
            elif intent.value == 'status':
                self.report_status()
            
            # Get AI response
            response = self.brain.process_message(
                text,
                intent_value=intent.value,
                params=params
            )
        
        self.tts.speak(response)
        
        latency = time.time() - start_time
        logger.info(f"⏱️  Total interaction time: {latency:.2f}s")

    def start_recording(self, duration: int):
        logger.info(f"🎥 Recording for {duration} seconds")

    def save_current_clip(self):
        logger.info("💾 Saving clip...")

    def _on_network_merge(self, old_network, new_network, preserved_messages):
        """Callback when network merge happens"""
        logger.info(f"📢 Network merge notification:")
        logger.info(f"   Left: {old_network.network_id} ({old_network.peer_count} peers)")
        logger.info(f"   Joined: {new_network.network_id} ({new_network.peer_count} peers)")
        logger.info(f"   Preserved: {len(preserved_messages)} unique messages")
        
        # Optionally notify user via voice
        if len(preserved_messages) > 0:
            message = f"Joined larger network. Shared {len(preserved_messages)} local alerts."
            # self.tts.speak(message)  # Uncomment to enable voice notification

    def report_status(self):
        """Report current status including network stats"""
        context = self.context.get_context_dict()
        stats = self.p2p.get_network_stats()
        
        status_msg = (
            f"Speed: {context['speed']} km/h. "
            f"{stats['peer_count']} copilots in network. "
            f"Chain height: {stats['block_height']}."
        )
        
        logger.info(f"📊 {status_msg}")
        self.tts.speak(status_msg)

    def run(self):
        """Main application loop"""
        self.is_running = True
        
        print()
        print("=" * 60)
        print(f"🎤 Say '{self.config['wake_word']['keyword'].upper()}' to wake me up!")
        print("=" * 60)
        print()
        print("🗺️  Navigation Features:")
        print("   • 'Where's the nearest gas station?'")
        print("   • 'Find a restaurant'")
        print("   • 'Report traffic ahead'")
        print("   • 'Report hazard on road'")
        print()
        print("🌐 Blockchain P2P Network:")
        print(f"   • Network ID: {self.p2p.current_network.network_id}")
        print("   • Auto-merges with larger networks")
        print("   • Preserves unique local data during merge")
        print("   • 100% offline - no internet required!")
        print()
        print("😴 Privacy Sleep Mode:")
        print("   • Say: 'Jarvis, sleep' to stop listening")
        print("   • Say wake word to wake up")
        print()
        print("Press Ctrl+C to exit")
        print("=" * 60)
        print()
        
        try:
            input_device = self.config['audio'].get('input_device_index')
            self.wake_word.start(
                callback=self.on_wake_word,
                input_device_index=input_device
            )
        except KeyboardInterrupt:
            logger.info("")
            logger.info("Shutting down...")
        finally:
            self.cleanup()

    def cleanup(self):
        """Clean up all resources"""
        logger.info("Cleaning up resources...")
        
        try:
            if hasattr(self, 'wake_word'):
                self.wake_word.cleanup()
            if hasattr(self, 'stt'):
                self.stt.cleanup()
            if hasattr(self, 'tts'):
                self.tts.cleanup()
            if hasattr(self, 'p2p'):
                self.p2p.cleanup()
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
        
        logger.info("👋 Goodbye!")
        logger.info("=" * 60)


def main():
    try:
        copilot = Copilot()
        copilot.run()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()