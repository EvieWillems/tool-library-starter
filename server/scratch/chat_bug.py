# server/scratch/chat_bug.py
# Run from the server/ folder with:  python -m scratch.chat_bug
import asyncio
import json
import math
import sys

from dotenv import load_dotenv

from data.tools import tools
from llm import send_message

load_dotenv()

# Real context windows are far bigger than this, but they fill up in exactly
# the same way. A small pretend budget lets you watch it happen in a handful
# of turns instead of hundreds, without spending much on API calls.
CONTEXT_BUDGET_TOKENS = 4000

CATALOGUE_JSON = json.dumps(tools)

SYSTEM_PROMPT = """You help Neighbourhood Tool Library members. Use the catalogue you are given to answer. Keep answers to one or two sentences.
The current available tools are: """ + CATALOGUE_JSON


# llm.py gives back only the reply message, not the provider's token counts,
# so we estimate: roughly 4 characters per token for English text. Not exact,
# but plenty to show a trend.
def estimate_tokens(system, messages):
    characters = len(system) + sum(len(m["content"] or "") for m in messages)
    return math.ceil(characters / 4)


def build_messages(history, new_question):
    # Re-attach the full catalogue every turn so the assistant always has
    # current inventory info.
    catalogue_message = {"role": "user", "content": f"[CURRENT CATALOGUE]\n{CATALOGUE_JSON}"}
    return [*history, {"role": "user", "content": new_question}]


async def chat(history, new_question, turn):
    messages = build_messages(history, new_question)
    estimated_tokens = estimate_tokens(SYSTEM_PROMPT, messages)
    print(f"turn {turn} | messages: {len(messages)} | estimated input tokens: {estimated_tokens}")

    # Stands in for the provider rejecting a request that's too big.
    if estimated_tokens > CONTEXT_BUDGET_TOKENS:
        raise RuntimeError(
            f"Context budget exceeded: about {estimated_tokens} tokens (budget {CONTEXT_BUDGET_TOKENS})"
        )

    reply = await send_message(system=SYSTEM_PROMPT, messages=messages, temperature=0.3)
    print(f"  assistant: {reply['content']}\n")
    return [*messages, {"role": "assistant", "content": reply["content"]}]


questions = [
    "What's the loan period on power tools?",
    "And hand tools?",
    "Do you have anything in the garden category?",
    "How many tools are in the catalogue in total?",
    "Is the angle grinder available right now?",
    "What about the rototiller?",
]


async def main():
    history = []
    for turn, question in enumerate(questions, start=1):
        history = await chat(history, question, turn)
    print("Conversation finished.")


try:
    asyncio.run(main())
except Exception as err:
    print(f"\nStopped: {err}")
    sys.exit(1)