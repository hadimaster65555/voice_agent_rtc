"""
Call Center AI Application

A real-time voice AI application using FastRTC and OpenAI's Realtime API.
Users can talk to the AI through the web interface and receive immediate responses.
"""

import asyncio
import base64
from pathlib import Path

import gradio as gr
import numpy as np
import openai
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, RedirectResponse

from fastrtc import (
    AdditionalOutputs,
    AsyncStreamHandler,
    Stream,
    wait_for_item,
)
from gradio.utils import get_space

from config import (
    OPENAI_API_KEY,
    MODE,
    PORT,
    HOST,
    INPUT_SAMPLE_RATE,
    OUTPUT_SAMPLE_RATE,
    OPENAI_MODEL,
    WHISPER_MODEL,
)


class CallCenterHandler(AsyncStreamHandler):
    """
    Handler for real-time voice conversations with OpenAI's Realtime API.
    
    This handler manages:
    - Connection to OpenAI Realtime API
    - Audio streaming to/from the API
    - Queue management for audio chunks
    - Handling interruptions when user speaks during AI response
    """

    def __init__(self) -> None:
        super().__init__(
            expected_layout="mono",
            output_sample_rate=OUTPUT_SAMPLE_RATE,
            input_sample_rate=INPUT_SAMPLE_RATE,
        )
        self.connection = None
        self.output_queue = asyncio.Queue()
        self.client = None

    def copy(self):
        """Create a copy of the handler for each new connection."""
        return CallCenterHandler()

    async def start_up(self):
        """
        Initialize connection to OpenAI Realtime API.
        
        This runs in a separate task and maintains the connection,
        processing events from the API continuously.
        """
        self.client = openai.AsyncOpenAI(api_key=OPENAI_API_KEY)
        
        async with self.client.beta.realtime.connect(
            model=OPENAI_MODEL
        ) as conn:
            # Configure the session
            await conn.session.update(
                session={
                    "turn_detection": {"type": "server_vad"},
                    "input_audio_transcription": {
                        "model": WHISPER_MODEL,
                        "language": "en",
                    },
                }
            )
            
            self.connection = conn
            
            # Process events from the connection
            async for event in self.connection:
                await self._handle_event(event)

    async def _handle_event(self, event):
        """Handle events from the OpenAI Realtime API."""
        # Handle interruptions - clear queue when user starts speaking
        if event.type == "input_audio_buffer.speech_started":
            self.clear_queue()
        
        # Handle completed user transcription
        elif event.type == "conversation.item.input_audio_transcription.completed":
            await self.output_queue.put(
                AdditionalOutputs(
                    {"role": "user", "content": event.transcript}
                )
            )
        
        # Handle completed assistant response
        elif event.type == "response.audio_transcript.done":
            await self.output_queue.put(
                AdditionalOutputs(
                    {"role": "assistant", "content": event.transcript}
                )
            )
        
        # Handle audio deltas - convert and queue for playback
        elif event.type == "response.audio.delta":
            audio_data = np.frombuffer(
                base64.b64decode(event.delta), dtype=np.int16
            ).reshape(1, -1)
            await self.output_queue.put(
                (OUTPUT_SAMPLE_RATE, audio_data)
            )

    def clear_queue(self):
        """Clear the output queue, used when user interrupts."""
        while not self.output_queue.empty():
            try:
                self.output_queue.get_nowait()
            except asyncio.QueueEmpty:
                break

    async def receive(self, frame: tuple[int, np.ndarray]) -> None:
        """
        Receive audio frame from the client and send to OpenAI.
        
        Args:
            frame: Tuple of (sample_rate, audio_array)
        """
        if not self.connection:
            return
        
        _, array = frame
        array = array.squeeze()
        
        # Convert audio to base64 for OpenAI
        audio_message = base64.b64encode(array.tobytes()).decode("utf-8")
        
        await self.connection.input_audio_buffer.append(
            audio=audio_message
        )

    async def emit(self) -> tuple[int, np.ndarray] | AdditionalOutputs | None:
        """
        Emit the next audio frame or text output.
        
        Returns:
            Audio frame, AdditionalOutputs, or None if no data available
        """
        return await wait_for_item(self.output_queue)

    async def shutdown(self) -> None:
        """Clean up resources when connection closes."""
        if self.connection:
            await self.connection.close()
            self.connection = None


def update_chatbot(chatbot: list[dict], response: dict) -> list[dict]:
    """Update chatbot history with new message."""
    chatbot.append(response)
    return chatbot


# Create Gradio chatbot component
chatbot = gr.Chatbot(type="messages", label="Conversation History")

# Create the Stream with the handler
stream = Stream(
    CallCenterHandler(),
    mode="send-receive",
    modality="audio",
    additional_inputs=[chatbot],
    additional_outputs=[chatbot],
    additional_outputs_handler=update_chatbot,
    rtc_configuration=get_twilio_turn_credentials() if get_space() else None,
    concurrency_limit=5 if get_space() else None,
    time_limit=90 if get_space() else None,
)

# Create FastAPI app
app = FastAPI(title="Call Center AI")

# Mount the stream to FastAPI (this mounts the WebRTC endpoints)
stream.mount(app)

# Mount the Gradio UI at /ui path (mounting at / would override FastAPI routes)
app = gr.mount_gradio_app(app, stream.ui, path="/ui")


@app.get("/")
async def root():
    """Root endpoint - redirect to Gradio UI."""
    return RedirectResponse(url="/ui")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    
    print(f"🚀 Starting Call Center AI on {HOST}:{PORT}")
    print(f"📱 Open your browser and navigate to: http://localhost:{PORT}")
    print(f"   The Gradio UI will be available at: http://localhost:{PORT}/ui")
    print("\n⚠️  Make sure to set your OPENAI_API_KEY in the .env file")
    
    uvicorn.run(app, host=HOST, port=PORT)
