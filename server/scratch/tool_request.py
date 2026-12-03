# server/scratch/tool_request.py
# Run from the server folder: python -m scratch.tool_request "your question"
import asyncio
import json
import sys

from dotenv import load_dotenv

from llm import send_message

load_dotenv()  # llm.py reads the LLM_* settings when a call is made, so this is in time

# A description of a function. The model only ever sees this - never code.
GET_OPENING_HOURS_DEFINITION = {
    "type": "function",
    "function": {
        "name": "get_opening_hours",
        "description": "Get the community centre's opening hours for one day of the week.",
        "parameters": {
            "type": "object",
            "properties": {
                "day": {"type": "string", "description": "A day of the week, e.g. Saturday"},
            },
            "required": ["day"],
        },
    },
}


async def main():
    question = sys.argv[1] if len(sys.argv) > 1 else "What time does the community centre open on Saturday?"

    reply = await send_message(
        system="You answer questions about a community centre. Use get_opening_hours for anything about opening times.",
        messages=[{"role": "user", "content": question}],
        tools=[GET_OPENING_HOURS_DEFINITION],
        temperature=0,
    )

    print(json.dumps(reply, indent=2))


try:
    asyncio.run(main())
except Exception as err:
    print(err)
    sys.exit(1)