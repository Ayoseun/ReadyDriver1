#!/usr/bin/env python3
"""
Ollama Diagnostic Tool
Tests Ollama installation, models, and API connectivity
"""
import requests
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from src.utils.logger import get_logger

logger = get_logger(__name__)


class OllamaDiagnostic:
    """Diagnose Ollama issues"""
    
    def __init__(self):
        self.base_url = "http://localhost:11434"
    
    def print_section(self, title):
        print("\n" + "=" * 70)
        print(f"  {title}")
        print("=" * 70 + "\n")
    
    # Test 1: Check if Ollama service is running
    def test_service_running(self):
        """Check if Ollama service is running"""
        self.print_section("TEST 1: Ollama Service Status")
        
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            if response.status_code == 200:
                print("✅ Ollama service is running")
                print(f"   API endpoint: {self.base_url}")
                return True
            else:
                print(f"❌ Ollama service responded with status {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to Ollama service")
            print("\n💡 Try:")
            print("   brew services start ollama")
            print("   OR")
            print("   ollama serve")
            return False
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
    
    # Test 2: List available models
    def test_list_models(self):
        """List all installed Ollama models"""
        self.print_section("TEST 2: Installed Models")
        
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                models = data.get('models', [])
                
                if not models:
                    print("❌ No models installed")
                    print("\n💡 Install a model:")
                    print("   ollama pull llama3.2")
                    print("   OR")
                    print("   ollama pull llama2")
                    print("   OR")
                    print("   ollama pull mistral")
                    return False, []
                
                print(f"✅ Found {len(models)} installed model(s):\n")
                
                model_names = []
                for model in models:
                    name = model.get('name', 'unknown')
                    size = model.get('size', 0)
                    size_gb = size / (1024**3)
                    modified = model.get('modified_at', 'unknown')
                    
                    model_names.append(name)
                    print(f"  • {name}")
                    print(f"    Size: {size_gb:.2f} GB")
                    print(f"    Modified: {modified}")
                    print()
                
                return True, model_names
            else:
                print(f"❌ Failed to list models: {response.status_code}")
                return False, []
                
        except Exception as e:
            print(f"❌ Error listing models: {e}")
            return False, []
    
    # Test 3: Test model inference
    def test_model_inference(self, model_name):
        """Test if a specific model can generate responses"""
        self.print_section(f"TEST 3: Model Inference ({model_name})")
        
        print(f"Testing model: {model_name}\n")
        
        test_prompt = "Say 'hello' in one word."
        
        try:
            print(f"Prompt: '{test_prompt}'")
            print("Generating response...\n")
            
            payload = {
                "model": model_name,
                "prompt": test_prompt,
                "stream": False
            }
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                response_text = data.get('response', '').strip()
                
                if response_text:
                    print(f"✅ Model response: '{response_text}'")
                    print(f"   Model is working correctly")
                    return True
                else:
                    print("❌ Empty response from model")
                    return False
            elif response.status_code == 404:
                print(f"❌ Model '{model_name}' not found")
                print("\n💡 The model might not be fully downloaded or has a different name.")
                return False
            else:
                print(f"❌ API error: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
        except requests.exceptions.Timeout:
            print("❌ Request timed out (model may be loading)")
            print("\n💡 First request can be slow. Try again in 10-20 seconds.")
            return False
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
    
    # Test 4: Test chat endpoint
    def test_chat_endpoint(self, model_name):
        """Test the chat API endpoint"""
        self.print_section(f"TEST 4: Chat API ({model_name})")
        
        print(f"Testing chat endpoint with model: {model_name}\n")
        
        try:
            payload = {
                "model": model_name,
                "messages": [
                    {"role": "user", "content": "What is 2+2? Reply with just the number."}
                ],
                "stream": False
            }
            
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                message = data.get('message', {})
                response_text = message.get('content', '').strip()
                
                if response_text:
                    print(f"✅ Chat response: '{response_text}'")
                    print(f"   Chat API is working correctly")
                    return True
                else:
                    print("❌ Empty response from chat API")
                    return False
            elif response.status_code == 404:
                print(f"❌ Model '{model_name}' not found in chat endpoint")
                return False
            else:
                print(f"❌ Chat API error: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
    
    # Test 5: Check ReadyDriver1 AI brain configuration
    def test_readydriver_config(self, available_models):
        """Check if ReadyDriver1 is configured correctly"""
        self.print_section("TEST 5: ReadyDriver1 Configuration")
        
        try:
            import yaml
            with open('config.yaml', 'r') as f:
                config = yaml.safe_load(f)
            
            ai_config = config.get('ai', {})
            use_offline = ai_config.get('use_offline', False)
            model = ai_config.get('model', 'claude-sonnet-4-20250514')
            
            print(f"use_offline: {use_offline}")
            print(f"model: {model}")
            print()
            
            if not use_offline:
                print("⚠️  Offline mode is disabled in config.yaml")
                print("\n💡 To use Ollama, set in config.yaml:")
                print("   ai:")
                print("     use_offline: true")
                return False
            
            print("✅ Offline mode is enabled")
            
            # Check if the configured model exists in available models
            if available_models:
                print(f"\nAvailable models: {', '.join(available_models)}")
                print("\n💡 ReadyDriver1 will use one of these models automatically")
            
            return True
            
        except FileNotFoundError:
            print("❌ config.yaml not found")
            return False
        except Exception as e:
            print(f"❌ Error reading config: {e}")
            return False
    
    # Test 6: Test ReadyDriver1 AI brain directly
    def test_readydriver_brain(self):
        """Test ReadyDriver1Brain class directly"""
        self.print_section("TEST 6: ReadyDriver1Brain Direct Test")
        
        try:
            from src.intelligence.ai_brain import ReadyDriver1Brain
            
            print("Initializing ReadyDriver1Brain in offline mode...\n")
            
            brain = ReadyDriver1Brain(
                api_key='',  # Empty for offline
                model='qwen2.5:0.5b',
                max_tokens=1024,
                conversation_limit=5,
                use_offline=True
            )
            
            test_queries = [
                "Hello",
                "What is 5 times 7?",
                "Tell me a joke in one sentence"
            ]
            
            all_passed = True
            
            for query in test_queries:
                print(f"Query: '{query}'")
                
                try:
                    response = brain.process_message(query)
                    
                    if response and "trouble thinking" not in response.lower():
                        print(f"✅ Response: '{response[:100]}{'...' if len(response) > 100 else ''}'")
                    else:
                        print(f"❌ Error response: '{response}'")
                        all_passed = False
                    
                except Exception as e:
                    print(f"❌ Exception: {e}")
                    all_passed = False
                
                print()
            
            if all_passed:
                print("✅ ReadyDriver1Brain is working with Ollama")
                return True
            else:
                print("❌ ReadyDriver1Brain has issues")
                return False
                
        except Exception as e:
            print(f"❌ Error testing ReadyDriver1Brain: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def run_full_diagnostic(self):
        """Run complete diagnostic"""
        print("\n" + "=" * 70)
        print("  OLLAMA DIAGNOSTIC TOOL")
        print("=" * 70)
        print("\nThis will diagnose Ollama installation and configuration.")
        print()
        
        results = {}
        
        # Test 1: Service
        results['service'] = self.test_service_running()
        
        if not results['service']:
            print("\n⛔ Ollama service is not running. Start it first:")
            print("   brew services start ollama")
            return
        
        # Test 2: Models
        results['models'], available_models = self.test_list_models()
        
        if not results['models']:
            print("\n⛔ No models installed. Install one first:")
            print("   ollama pull llama3.2")
            return
        
        # Test 3: Inference
        primary_model = available_models[0] if available_models else None
        
        if primary_model:
            results['inference'] = self.test_model_inference(primary_model)
            
            # Test 4: Chat
            if results['inference']:
                results['chat'] = self.test_chat_endpoint(primary_model)
        
        # Test 5: Config
        results['config'] = self.test_readydriver_config(available_models)
        
        # Test 6: ReadyDriver1Brain
        if results.get('inference') and results.get('chat'):
            results['brain'] = self.test_readydriver_brain()
        
        # Summary
        self.print_section("DIAGNOSTIC SUMMARY")
        
        total = len(results)
        passed = sum(1 for v in results.values() if v)
        
        print(f"Tests Passed: {passed}/{total}\n")
        
        for test, result in results.items():
            status = "✅" if result else "❌"
            print(f"{status} {test.replace('_', ' ').title()}")
        
        print("\n" + "=" * 70 + "\n")
        
        if passed == total:
            print("🎉 ALL TESTS PASSED! Ollama is ready to use.")
        elif passed >= 3:
            print("⚠️  MOST TESTS PASSED - Ollama should work.")
        else:
            print("❌ MULTIPLE FAILURES - Review errors above.")
        
        print("\n" + "=" * 70 + "\n")


def main():
    diagnostic = OllamaDiagnostic()
    diagnostic.run_full_diagnostic()


if __name__ == "__main__":
    main()