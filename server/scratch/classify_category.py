# server/scratch/classify_category.py
# Run from the server/ folder with:  python -m scratch.classify_category
import asyncio
import sys

from dotenv import load_dotenv

from llm import send_message

load_dotenv()

SYSTEM_PROMPT = """Classify this Tool Library member message into exactly one category:
    borrow_request, return_notice, or damage_report.Reply with only the category name."""


async def classify(message):
    reply = await send_message(
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": message}],
        temperature=1,
        top_p=1,
    )
    return reply["content"].strip()


async def suggest_name():
    reply = await send_message(
        system="You help run the Neighbourhood Tool Library.",
        messages=[{"role": "user", "content": "Suggest one name for the Tool Library's newsletter. Reply with only the name."}],
        temperature=0.1,
        top_p=0.1,
    )
    return reply["content"].strip()


test_messages = [
    "Hi, could I borrow the extendable ladder this weekend? I want to clean the gutters.",
    "Bringing the hedge trimmer back early. Could I swap it for the leaf blower?",
]


async def main():
    for message in test_messages:
        print(f"\n{message}")
        for run in range(1, 11):
            print(f"  run {run}: {await classify(message)}")

    print("\nNewsletter name:")
    for run in range(1, 4):
        print(f"  run {run}: {await suggest_name()}")


try:
    asyncio.run(main())
except Exception as err:
    print(err)
    sys.exit(1)