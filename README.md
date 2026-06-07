# Call Center AI 🤖

A real-time voice AI application built with **Python**, **FastRTC**, and **OpenAI's Realtime API**. 

Talk to the AI through your browser and receive immediate responses with ultra-low latency (~200-300ms).

## Features ✨

- 🎙️ Real-time voice conversations
- ⚡ Ultra-low latency responses
- 🔄 Automatic interruption handling
- 💬 Chat history display
- 🌐 WebRTC-based audio streaming
- 📞 Ready for telephone integration

## Tech Stack

- **FastRTC**: Real-time WebRTC audio streaming
- **OpenAI Realtime API**: GPT-4o-mini for voice conversations
- **Gradio**: Web UI
- **FastAPI**: Backend API
- **uv**: Python package management

## Quick Start

### 1. Setup Environment

```bash
# The virtual environment is already set up in .venv
# Make sure you have uv installed
```

### 2. Configure API Key

Copy `.env.example` to `.env` and add your OpenAI API key:

```bash
cp .env.example .env
```

Edit `.env`:
```env
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 3. Install Dependencies

```bash
source .venv/bin/activate
uv pip install -r requirements.txt
```

Or directly:
```bash
source .venv/bin/activate
uv pip install fastrtc gradio openai numpy python-dotenv
```

### 4. Run the Application

```bash
# Option 1: Using uv run (recommended)
uv run python app.py

# Option 2: With activated virtual environment
source .venv/bin/activate
python app.py
```

The application will start on `http://0.0.0.0:7860`

### 5. Access the UI

Open your browser and navigate to: **http://localhost:7860** (redirects to `/ui`)

Click the microphone button to start talking to the AI!

## Project Structure

```
.
├── .venv/                  # Virtual environment
├── .env                    # Environment variables (gitignored)
├── .env.example            # Example environment file
├── .gitignore             # Git ignore rules
├── app.py                 # Main application
├── config.py              # Configuration settings
├── README.md              # This file
├── pyproject.toml         # Project metadata
└── main.py                # Old entry point (can be removed)
```

## Configuration

Environment variables in `.env`:

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key | **Required** |
| `MODE` | Set to `UI` for Gradio-only mode | (empty) |
| `PORT` | Server port | 7860 |
| `HOST` | Server host | 0.0.0.0 |

## How It Works

1. **Audio Capture**: FastRTC captures your voice through the browser
2. **Streaming to OpenAI**: Audio is streamed to OpenAI's Realtime API
3. **AI Processing**: GPT-4o-mini processes your speech in real-time
4. **Response Streaming**: AI's audio response is streamed back immediately
5. **Playback**: You hear the AI's response with minimal latency

### Interruption Handling

If you start speaking while the AI is responding:
- The AI's current response is interrupted
- The queue is cleared
- The AI listens to your new input
- A fresh response is generated

## API Endpoints

- `GET /` - Gradio WebRTC audio interface
- `GET /ui` - Gradio interface
- `GET /health` - Health check
- `/telephone/incoming` - Twilio webhook endpoint (for phone integration)

## Development

### Adding Dependencies

```bash
# Add to requirements.txt or install directly
uv pip install <package>
```

### Code Style

The project uses standard Python formatting. Follow existing patterns in `app.py`.

### Testing

```bash
# Run the application
python app.py

# Test in browser
# 1. Open http://localhost:7860
# 2. Allow microphone access
# 3. Click the microphone button
# 4. Start talking!
```

## Troubleshooting

### OpenAI API Key Error
```
ValueError: OPENAI_API_KEY environment variable is required
```
**Solution**: Add your API key to `.env` file

### Microphone Not Working
- Ensure you've granted microphone permissions in your browser
- Check that your microphone is not being used by another application
- Try refreshing the page

### Connection Issues
- Check that you're using HTTPS or localhost (WebRTC requires secure context)
- Ensure your firewall is not blocking port 7860

## Next Steps / Roadmap

- [ ] Add telephone integration with Twilio
- [ ] Support for multiple languages
- [ ] Conversation history persistence
- [ ] Custom AI personas/instructions
- [ ] Call analytics and logging
- [ ] Queue management for multiple callers

## License

MIT License - Feel free to use this for your own projects!

## Credits

Built with:
- [FastRTC](https://fastrtc.org/) - Real-time WebRTC streaming
- [OpenAI](https://openai.com/) - Realtime API
- [Gradio](https://gradio.app/) - Web UI framework
