activate:
		source venv/bin/activate

start:
		python3 run.py

install-ai:
		brew install ollama

start-ai:
		brew services start ollama

test-audio:
		python tests/test_audio.py

test-ai:
		python tests/test_ollama.py