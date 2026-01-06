"""
AI Brain - Fully Offline using Ollama only
No external dependencies, 100% private and local
"""
import requests
from typing import Optional
from ..utils.logger import get_logger

logger = get_logger(__name__)


class ReadyDriver1Brain:
    """AI brain for ReadyDriver1 - Fully offline with Ollama"""
    
    def __init__(self, api_key: str = "", model: str = "phi3:mini",
                 max_tokens: int = 1024, conversation_limit: int = 10,
                 use_offline: bool = True):
        """
        Initialize AI brain (Ollama only - fully offline)
        
        Args:
            api_key: Not used (kept for compatibility)
            model: Ollama model to use (from config)
            max_tokens: Max tokens per response
            conversation_limit: Max conversation history
            use_offline: Not used (always offline)
        """
        self.max_tokens = max_tokens
        self.conversation_limit = conversation_limit
        self.conversation_history = []
        self.context = {}
        self.configured_model = model  # Store the model from config
        
        logger.info(f"🔒 Initializing OFFLINE AI brain with Ollama")
        logger.info(f"   Requested model: {model}")
        
        # Detect and verify the model
        self.ollama_model = self._detect_and_verify_model(model)
        
        if self.ollama_model:
            logger.info(f"✅ Ollama is running and ready (Model: {self.ollama_model})")
            # Keep model loaded in memory for faster responses
            self._warmup_model()
        else:
            logger.error("❌ Model not available!")
            logger.error(f"Run: ollama pull {model}")
            raise RuntimeError(f"Model '{model}' not available. Install with: ollama pull {model}")
    
    def _detect_and_verify_model(self, requested_model: str) -> Optional[str]:
        """
        Verify if requested model is available, or find best alternative
        
        Args:
            requested_model: Model name from config
            
        Returns:
            Model name to use or None if no models available
        """
        try:
            # Check if Ollama is running
            response = requests.get("http://localhost:11434/api/tags", timeout=2)
            
            if response.status_code != 200:
                logger.error("Ollama service not responding")
                return None
            
            data = response.json()
            models = data.get('models', [])
            
            if not models:
                logger.error("No Ollama models installed")
                return None
            
            # Get list of available model names
            available_models = [m.get('name', '') for m in models]
            logger.info(f"Available Ollama models: {', '.join(available_models)}")
            
            # First, try to find exact match or close match for requested model
            for available in available_models:
                if requested_model == available:
                    logger.info(f"✅ Found exact match: {available}")
                    return available
                elif requested_model in available or available.startswith(requested_model):
                    logger.info(f"✅ Found close match: {available}")
                    return available
            
            # If requested model not found, warn and try fallback
            logger.warning(f"⚠️  Requested model '{requested_model}' not found!")
            logger.warning(f"    Available models: {', '.join(available_models)}")
            logger.warning(f"    Run: ollama pull {requested_model}")
            
            # Fallback priority order
            fallback_models = [
                'phi3:mini',
                'phi3:latest',
                'llama3.2:1b',
                'llama3.2:3b',
                'llama3.2:latest',
                'llama3.2',
                'mistral:latest',
                'mistral'
            ]
            
            for fallback in fallback_models:
                for available in available_models:
                    if fallback in available or available in fallback:
                        logger.warning(f"    Using fallback model: {available}")
                        return available
            
            # Last resort: use first available
            logger.warning(f"    Using first available: {available_models[0]}")
            return available_models[0]
            
        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to Ollama - is it running?")
            logger.error("Try: ollama serve")
            return None
        except Exception as e:
            logger.error(f"Error detecting Ollama models: {e}")
            return None
    
    def _warmup_model(self):
        """Warm up the model by making a quick initial request to keep it loaded"""
        try:
            logger.info("Warming up model (first load may take 5-15s)...")
            response = requests.post(
                'http://localhost:11434/api/chat',
                json={
                    'model': self.ollama_model,
                    'messages': [
                        {'role': 'user', 'content': 'Hi'}
                    ],
                    'stream': False,
                    'options': {
                        'num_predict': 5  # Very short response
                    }
                },
                timeout=20
            )
            if response.status_code == 200:
                logger.info("✅ Model warmed up and ready")
            else:
                logger.warning("Model warmup had issues, but continuing...")
        except Exception as e:
            logger.warning(f"Model warmup failed: {e}, but continuing...")
    
    def update_context(self, **kwargs):
        """Update context information"""
        self.context.update(kwargs)
        logger.debug(f"Context updated: {self.context}")
    
    def _build_system_prompt(self) -> str:
        """Build system prompt with context"""
        base_prompt = """You are ReadyDriver1, a driving assistant. Give VERY short responses (10-15 words max).

Rules:
- Maximum 1-2 sentences
- Be conversational and helpful
- No long explanations"""
        
        if self.context:
            context_info = "\n\nContext:\n"
            for key, value in self.context.items():
                if value:
                    context_info += f"- {key}: {value}\n"
            base_prompt += context_info
        
        return base_prompt
    
    def process_message(self, user_message: str, intent_value: str = None,
                       params: dict = None) -> str:
        """
        Process user message and get AI response
        
        Args:
            user_message: User's message
            intent_value: Classified intent (optional)
            params: Intent parameters (optional)
            
        Returns:
            AI response
        """
        # Quick responses for common queries (skip AI for speed)
        quick_responses = self._get_quick_response(user_message.lower())
        if quick_responses:
            logger.info(f"Using quick response: {quick_responses}")
            return quick_responses
        
        # Add to conversation history
        self.conversation_history.append({
            'role': 'user',
            'content': user_message
        })
        
        # Trim history if too long
        if len(self.conversation_history) > self.conversation_limit * 2:
            self.conversation_history = self.conversation_history[-self.conversation_limit * 2:]
        
        return self._ask_ollama(user_message)
    
    def _get_quick_response(self, message: str) -> Optional[str]:
        """
        Get instant responses for common queries without AI
        
        Args:
            message: User message (lowercase)
            
        Returns:
            Quick response or None if AI needed
        """
        # Greetings
        if any(word in message for word in ['hello', 'hi ', 'hey']):
            return "Hey there! How can I help?"
        
        # Thank you
        if 'thank' in message:
            return "You're welcome!"
        
        # Yes/No confirmations
        if message.strip() in ['yes', 'yeah', 'yep', 'sure', 'ok', 'okay']:
            return "Got it!"
        
        if message.strip() in ['no', 'nope', 'nah']:
            return "Okay, no problem."
        
        # Help requests
        if 'help' in message and len(message.split()) < 5:
            return "Sure! What do you need help with?"
        
        return None
    
    def _ask_ollama(self, message: str) -> str:
        """
        Get response from Ollama
        
        Args:
            message: User message
            
        Returns:
            AI response
        """
        logger.info(f"Asking Ollama: '{message}'")
        
        try:
            # Prepare messages with system prompt
            messages = [
                {
                    'role': 'system',
                    'content': self._build_system_prompt()
                }
            ]
            
            # Add conversation history (last few messages)
            recent_history = self.conversation_history[-4:]  # Last 2 exchanges only
            messages.extend(recent_history)
            
            # Make request to Ollama with optimized settings for speed
            response = requests.post(
                'http://localhost:11434/api/chat',
                json={
                    'model': self.ollama_model,
                    'messages': messages,
                    'stream': False,
                    'options': {
                        'temperature': 0.8,      # Slightly higher for faster sampling
                        'num_predict': 50,       # MUCH shorter - 2-3 sentences max
                        'num_ctx': 1024,         # Smaller context = faster
                        'top_p': 0.95,           # Higher = faster decisions
                        'top_k': 15,             # Lower = faster (less options to consider)
                        'repeat_penalty': 1.15,  # Discourage repetition
                        'num_thread': 2,         # Use 4 CPU threads
                        'num_gpu': 1,            # CPU only (set to 1 if you have GPU)
                        'num_batch': 4           # Smaller batches = faster
                    }
                },
                timeout=30  # Shorter timeout - fail fast
            )
            
            if response.status_code == 200:
                data = response.json()
                assistant_message = data.get('message', {}).get('content', '').strip()
                
                if assistant_message:
                    # Add to history
                    self.conversation_history.append({
                        'role': 'assistant',
                        'content': assistant_message
                    })
                    
                    logger.info(f"Ollama responded: '{assistant_message[:100]}...'")
                    return assistant_message
                else:
                    logger.error("Empty response from Ollama")
                    return "Sorry, I didn't get that. Can you repeat?"
            
            elif response.status_code == 404:
                logger.error(f"Ollama model '{self.ollama_model}' not found")
                return "Sorry, my AI model isn't available right now."
            
            else:
                logger.error(f"Ollama error: {response.status_code}")
                logger.error(f"Response: {response.text}")
                return "Sorry, I'm having trouble thinking right now."
                
        except requests.exceptions.Timeout:
            logger.error("Ollama request timed out")
            return "Sorry, I'm thinking too slowly. Try again?"
        
        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to Ollama")
            return "Sorry, I can't connect to my brain right now."
        
        except Exception as e:
            logger.error(f"Ollama error: {e}")
            import traceback
            traceback.print_exc()
            return "Sorry, something went wrong."
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        logger.info("Conversation history cleared")