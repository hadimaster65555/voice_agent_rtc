import asyncio
import base64

import gradio as gr
import numpy as np

from fastrtc import (
    AdditionalOutputs,
    AsyncStreamHandler,
    Stream,
    wait_for_item,
)
from fastapi import FastAPI
import uvicorn

class TestHandler(AsyncStreamHandler):
    def __init__(self):
        super().__init__()
    def copy(self):
        return TestHandler()
    async def receive(self, frame):
        pass
    async def emit(self):
        return None
    async def start_up(self):
        pass
    async def shutdown(self):
        pass

stream = Stream(TestHandler(), mode='send-receive', modality='audio')

app = FastAPI()
stream.mount(app)

# Mount Gradio UI
app = gr.mount_gradio_app(app, stream.ui, path="/")

@app.get("/routes")
def list_routes():
    routes = []
    for route in app.routes:
        if hasattr(route, 'methods'):
            routes.append(f"{list(route.methods)} {route.path}")
        else:
            routes.append(f"{route.path}")
    return {"routes": routes}

if __name__ == "__main__":
    print("Starting server...")
    uvicorn.run(app, host="0.0.0.0", port=7861)
