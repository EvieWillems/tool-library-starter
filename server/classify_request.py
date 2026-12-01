import asyncio
import json

from dotenv import load_dotenv
from typing import Literal
from pydantic import BaseModel, ConfigDict

from llm import send_message

load_dotenv()

class Classification(BaseModel):
    model_config = ConfigDict(strict=True)

    category: Literal["borrow_request", "return_notice", "damage_report", "membership_question", "other"]
    urgency: Literal["low", "medium", "high"]
    next_action: Literal["approve_loan", "schedule_pickup", "escalate_to_staff", "send_info_packet", "no_action_needed"]


def validate_response(response):
    print(", ----->>>> Hello from print!")
    response_json = json.loads(response)
    Classification.model_validate(response)
    return response_json


SCHEMA_PROMPT ="""You are the Tool Lending Library automated assistant. Your job is to read customers requests and classify them into set categories.
    Do not respond to customers directly. Respond only with a correctly formatted JSON. Do not include markdown code fences.
    The JSON response must have the following format:
    {
    "category":"borrow_request|return_notice|damage_report|membership_question|other",
    "urgency":"low|medium|high",
    "next_action":"approve_loan|schedule_pickup|escalate_to_staff|send_info_packet|no_action_needed"
    }
    The return JSON MUST NOT contain escape characters, i.e.: backslashes
    """


async def classify_request(request):
    response = await asyncio.wait_for(send_message(
        system=SCHEMA_PROMPT,
        messages=[{'role':'user','content':request}],
        temperature=0.1,
        top_p=0.1
    ),timeout=10)
    try:
        print("========got here============")
        response_content = response['content'].strip()
        validated_response = validate_response(response_content)
        return validated_response
    except Exception as err:
        print(err)

        
requests = [
    "Do I need to renew my membership before I can borrow anything else?",
    "The pressure washer I borrowed is leaking petrol and smells like it might be a fire hazard. What should I do?",
    "I'll be returning the circular saw tomorrow morning when the library opens.",
    "Are you open on bank holidays?",
    "I noticed the tile saw blade is cracked. I don't think I caused it, but wanted to flag it before returning.",
    "Can I reserve the rototiller for next month? No rush, just planning ahead.",
    "How much does an annual membership cost, and is there a discount for students?",
    "I need a ladder urgently. A tree branch fell on my roof and I need to inspect the damage today.",
]


async def main():
    print('========== MAIN has been invoked ==========')
    for request in requests:
        try:
            print('========== first try block ==========')
            print(await classify_request(request), "<-", request)
        except Exception as err:
            print(f"FAILED ({type(err).__name__}): {err} <- {request}")


asyncio.run(main())