import asyncio
import json

from dotenv import load_dotenv
from typing import Literal
from pydantic import BaseModel, ConfigDict

from llm import send_message
from llm_errors import MalformedReplyError

load_dotenv()

class Classification(BaseModel):
    model_config = ConfigDict(strict=True)

    category: Literal["borrow_request", "return_notice", "damage_report", "membership_question", "other"]
    urgency: Literal["low", "medium", "high"]
    next_action: Literal["approve_loan", "schedule_pickup", "escalate_to_staff", "send_info_packet", "no_action_needed"]


def validate_response(response):
    print(", ----->>>> Hello from print!")
    response_json = json.loads(response)
    Classification.model_validate(response_json)
    return response_json


SCHEMA_PROMPT ="""You are the Tool Lending Library automated assistant. Your job is to read customers requests and classify them into set categories.
    Do not respond to customers directly. Respond only with a correctly formatted JSON. Do not include markdown code fences.
    The JSON response must have the following format:
    {
    "category":"borrow_request|return_notice|damage_report|membership_question|other",
    "urgency":"low|medium|high",
    "next_action":"approve_loan|schedule_pickup|escalate_to_staff|send_info_packet|no_action_needed"
    }
    """


async def classify_request(request):
    messages = [{'role':'user','content':request}]
    first = await asyncio.wait_for(send_message(
        system=SCHEMA_PROMPT,
        messages=messages,
        temperature=0,
        top_p=0.1
    ),timeout=5)
    try:
        response_content = first['content'].strip()
        validated_response = validate_response(response_content)
        return validated_response
    except json.JSONDecodeError:
        # One retry, showing the model what went wrong.
        second = await asyncio.wait_for(send_message(
            system=SCHEMA_PROMPT,
            messages=[
                *messages,
                {"role": "assistant", "content": first["content"]},
                {"role": "user", "content": "That was not valid JSON. Reply again with ONLY the JSON object."},
            ],
            temperature=0,
            top_p=0.1,
        ),timeout=5)
        response_content = second['content'].strip()
        validated_response = validate_response(response_content)
        return validated_response
    except Exception as err:
        raise MalformedReplyError(err)

        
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
    for request in requests:
        try:
            print(await classify_request(request), "<-", request)
        except Exception as err:
            print(f"FAILED ({type(err).__name__}): {err} <- {request}")


asyncio.run(main())