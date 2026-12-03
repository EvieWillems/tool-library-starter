# server/scratch/stream_playground.py
# Run from the server folder: uvicorn scratch.stream_playground:app --port 4000
import asyncio

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

pieces = ["Streaming ", "sends ", "an ", "answer ", "in ", "pieces, ", "so ", "the ", "first ", "words ", "show ", "up ", "straight ", "away.","Done! 🎉"]

app = FastAPI()


# A tiny server that sends one piece every 300ms, like an LLM stream.
@app.get("/")
async def stream():
    async def generate():
        for piece in pieces:
            yield piece  # one chunk, sent now
            await asyncio.sleep(0.3)
        # The generator finishing ends the response.

    return StreamingResponse(generate(), media_type="text/plain")