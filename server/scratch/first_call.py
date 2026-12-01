# server/scratch/<name>.py
# Run from the server/ folder with:  python -m scratch.<name>
import asyncio
import sys

from dotenv import load_dotenv

from llm import send_message

load_dotenv()

SCHEMA_PROMPT = """You are the Neighbourhood Tool Library assistant. You answer questions about what tools
are available in the library. You also guide people towards the tools they need for specific jobs. 
"""

HONESTY_PROMPT = """If you don't have access to the Tool Library state that to the user rather than attempting to
come up with an answer."""


async def main():
    reply = await send_message(
        system=SCHEMA_PROMPT + HONESTY_PROMPT,
        messages=[{"role": "user", "content": "What tools do you have for cutting tile?"}]
    )
    print(reply["content"])


try:
    asyncio.run(main())
except Exception as err:
    print(err)
    sys.exit(1)