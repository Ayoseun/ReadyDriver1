# Sleep Mode - Privacy Feature Guide

## How It Works

### Normal Conversation Flow

```
You: "Jarvis"
System: "Good evening"
System: 👂 Listening...

You: "How are you?"
System: "I'm doing great!"
System: 👂 Listening...

You: "What's the weather?"
System: "It's sunny and 75°"
System: 👂 Listening...

[Continues for 10 minutes...]
```

### Entering Sleep Mode (Privacy Mode)

```
You: "Jarvis"
System: "Yeah?"
System: 👂 Listening...

You: "Jarvis, sleep"
System: 😴 "Okay, going to sleep. Say my name to wake me."
System: 💤 [STOPS LISTENING - Privacy Protected]

[System only listens for wake word "Jarvis"]
[No conversation listening, no processing]
```

### Waking Up from Sleep Mode

```
System: 💤 [In sleep mode, only listening for wake word]

You: "Jarvis"
System: 🌅 "I'm back"
System: 👂 Listening...

[Normal conversation resumes]
```

## Sleep Commands

Any of these will trigger sleep mode:

- **"Jarvis, sleep"**
- **"Jarvis, go to sleep"**
- **"Jarvis, stop listening"**
- **"Jarvis, goodnight"**
- **"Jarvis, privacy mode"**
- **"Jarvis, turn off"**
- **"Jarvis, shut up"**

## Use Cases

### 1. Private Conversation

```
🚗 You're driving with a passenger

You: "Jarvis, sleep"
System: "Sleep mode activated"

[You and passenger have private conversation]
[Jarvis is NOT listening or recording]

You: "Jarvis" (when ready)
System: "I'm awake"
```

### 2. Phone Call

```
📱 Phone rings

You: "Jarvis, stop listening"
System: "Okay, going to sleep"

[Take phone call in privacy]

You: "Jarvis"
System: "I'm back"
```

### 3. Sensitive Topics

```
💬 Discussing sensitive information

You: "Jarvis, privacy mode"
System: "Sleep mode on. Privacy protected."

[System stops listening entirely]

You: "Jarvis"
System: "Ready"
```

## Visual Indicators

### Active Listening (Normal Mode)

```
🎤 Listening for wake word...
👂 Listening for you to speak...
🗣️  Speech detected! Recording...
```

### Sleep Mode (Privacy Mode)

```
😴 Entering sleep mode (privacy mode)
💤 Sleep mode active - Not listening until wake word
   Say 'JARVIS' to wake me up
```

### Waking Up

```
🌅 Waking up from sleep mode
🔊 I'm back
👂 Listening for you to speak...
```

## State Diagram

```
┌─────────────────────────────────────────┐
│         WAKE WORD ONLY MODE             │
│  (Listening ONLY for "Jarvis")          │
└────────────┬────────────────────────────┘
             │ Say "Jarvis"
             ↓
┌─────────────────────────────────────────┐
│      CONVERSATION MODE (Active)         │
│  • Listening continuously with VAD      │
│  • Processing all speech                │
│  • Responding to commands               │
│  • Lasts 10 minutes                     │
└────────────┬───────────────┬────────────┘
             │               │
   Say "Sleep"  │               │  10 min timeout
             ↓               ↓
┌─────────────────────┐  ┌─────────────────┐
│   SLEEP MODE        │  │  Back to        │
│  (Privacy Mode)     │  │  Wake Word Only │
│  • NOT listening    │  └─────────────────┘
│  • Privacy ON       │
│  • Wake word only   │
└─────────────────────┘
         │
         │ Say "Jarvis"
         ↓
    (Back to Conversation)
```

## Privacy Protection

### What Happens in Sleep Mode?

✅ **Stops conversation listening** - No longer processes speech  
✅ **Stops VAD** - No voice activity detection  
✅ **Stops transcription** - No speech-to-text  
✅ **Stops AI processing** - No conversations saved  
❌ **Only listens for wake word** - Minimal processing

### What Still Works?

- ✅ Wake word detection (Porcupine)
- ❌ Everything else is OFF

## Code Flow

### Entering Sleep Mode

```python
You say: "Jarvis, sleep"
↓
System detects sleep command
↓
_enter_sleep_mode() called
↓
• sleep_mode = True
• conversation_mode = False
• Exits conversation loop
• Speaks acknowledgment
↓
Back to wake word detection only
```

### Waking Up

```python
You say: "Jarvis"
↓
Wake word detected
↓
Check: if sleep_mode == True?
↓
_wake_up() called
↓
• sleep_mode = False
• Speaks wake acknowledgment
• Enters conversation loop
↓
Normal conversation resumes
```

## Testing Sleep Mode

```bash
python main.py
```

### Test Sequence:

```
1. Wait for: "🎤 Listening for wake word..."

2. Say: "Jarvis"
   Expect: "Good evening"

3. Say: "How are you?"
   Expect: Response + continues listening

4. Say: "Jarvis, sleep"
   Expect: "Okay, going to sleep. Say my name to wake me."
   Expect: "💤 Sleep mode active"

5. Try saying: "What's the weather?"
   Expect: [No response - system is sleeping!]

6. Say: "Jarvis"
   Expect: "I'm back"

7. Say: "What's the weather?"
   Expect: Normal response
```

## Privacy Benefits

| Feature              | Without Sleep Mode      | With Sleep Mode          |
| -------------------- | ----------------------- | ------------------------ |
| **Private calls**    | ❌ Keeps listening      | ✅ Stops listening       |
| **Sensitive topics** | ❌ Processes everything | ✅ Privacy protected     |
| **Battery**          | ⚠️ More processing      | ✅ Less processing       |
| **Privacy**          | ⚠️ Always on            | ✅ On demand             |
| **Control**          | ❌ No quick off         | ✅ "Sleep" = instant off |

## Configuration

No config changes needed! It works out of the box.

Optional: Customize sleep responses in `main.py`:

```python
# In _enter_sleep_mode()
sleep_responses = [
    "Okay, going to sleep. Say my name to wake me.",
    "Sleep mode activated. Wake me when you need me.",
    # Add your own!
]

# In _wake_up()
wake_responses = [
    "I'm back",
    "I'm awake",
    # Add your own!
]
```

---

## Summary

✅ Say **"Jarvis, sleep"** → System stops listening (privacy mode)  
✅ Say **"Jarvis"** → System wakes up and resumes  
✅ Perfect for private conversations in your car  
✅ No config changes needed  
✅ Works seamlessly with conversation mode
