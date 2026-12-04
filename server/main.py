from datetime import date

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response, PlainTextResponse, StreamingResponse
from pydantic import BaseModel
from llm_errors import MalformedReplyError, to_http_error

from data.loans import loans
from data.members import members
from data.tools import tools

import asyncio
import json
import os

from contextlib import asynccontextmanager
from retrieval import build_store, retrieve
from tool_request import LOOKUP_TOOL_DEFINITION,lookup_tool

load_dotenv()

store = []

@asynccontextmanager
async def lifespan(app):
    global store
    store = build_store()
    print(len(store))
    yield

app = FastAPI(lifespan=lifespan)


class Tool(BaseModel):
    id: int
    name: str
    category: str
    description: str
    loan_period_days: int
    available: bool


class ToolsResponse(BaseModel):
    tools: list[Tool]


class ToolResponse(BaseModel):
    tool: Tool


class Member(BaseModel):
    id: int
    name: str
    email: str
    joined_date: str


class MembersResponse(BaseModel):
    members: list[Member]


class MemberResponse(BaseModel):
    member: Member


class Loan(BaseModel):
    id: int
    tool_id: int
    member_id: int
    borrowed_date: str
    due_date: str
    returned_date: str | None


class LoansResponse(BaseModel):
    loans: list[Loan]


# FastAPI responds 422 to an invalid request (e.g. a non-integer id) by
# default; this API uses 400 Bad Request instead.
@app.exception_handler(RequestValidationError)
def handle_validation_error(request, exc):
    return JSONResponse(status_code=400, content={"detail": "Bad request"})


@app.get("/api/tools")
def get_tools() -> ToolsResponse:
    return {"tools": tools}


@app.get("/api/tools/{id}")
def get_tool_by_id(id: int) -> ToolResponse:
    tool = next((t for t in tools if t["id"] == id), None)
    if tool is None:
        raise HTTPException(status_code=404, detail="Tool not found")
    return {"tool": tool}


@app.get("/api/members")
def get_members() -> MembersResponse:
    return {"members": members}


@app.get("/api/members/{id}")
def get_member_by_id(id: int) -> MemberResponse:
    member = next((m for m in members if m["id"] == id), None)
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    return {"member": member}


@app.get("/api/loans")
def get_loans() -> LoansResponse:
    return {"loans": loans}


@app.get("/api/loans/overdue")
def get_overdue_loans() -> LoansResponse:
    today = date.today().isoformat()
    overdue = [loan for loan in loans if loan["returned_date"] is None and loan["due_date"] < today]
    return {"loans": overdue}


# The week's running feature - POST /api/ask - should be added here
# then extended in place as we work through the tasks up to Day 5
# server/main.py: add to the imports at the top
from llm import send_message, stream_message


# ...and below the existing models
class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    answer: str

SCHEMA_PROMPT = """You are the Neighbourhood Tool Library assistant. You answer questions about what tools
are available in the library. You also guide people towards the tools they need for specific jobs.
Do not return information directly from the tool database. Reply in a conversational tone, but be succinct.
Make a tool call ONLY if the user requires information about loan periods or due dates.
Tool IDs are for internal use only and should NEVER appear in answers to members.
Let the user know about the following items if their function or availability is relevant:"""

SETTINGS = {"temperature": 0, "top_p": 0.1}


def build_system_prompt(request):
    system_prompt = SCHEMA_PROMPT+'\n'+'\n'.join([r[0]['text'] for r in retrieve(request)])
    print(system_prompt)
    return system_prompt


# ...and replace the "POST /api/ask - should be added here" comment at the bottom with


# @app.post("/api/ask")
# async def ask(body: AskRequest) -> AskResponse:
#     if not (body.question.strip() and len(body.question.strip()) < 500):
#         raise HTTPException(status_code=400, detail="Invalid request length")
    
#     try:
#         request = body.question.strip()
#         system_prompt = build_system_prompt(request)

#         first_attempt = await asyncio.wait_for(send_message(
#             messages=[{"role": "user", "content": body.question.strip()}],
#             system=system_prompt,
#             **SETTINGS
#         ), timeout=5)

#         if first_attempt["content"] == "":
#             raise MalformedReplyError("The model returned an empty reply.")
            

#         return {"answer": first_attempt["content"]}
#     except Exception as err:
#         print("POST /api/ask failed:", type(err).__name__, err)
#         status, message = to_http_error(err)
#         raise HTTPException(status_code=status, detail=message)


@app.post("/api/ask")
async def ask(body: AskRequest) -> Response:
    if not (body.question.strip() and len(body.question.strip()) < 500):
        raise HTTPException(status_code=400, detail="Invalid request length")

    try:
        request = body.question.strip()
        system_prompt = build_system_prompt(request)

        messages=[{"role": "user", "content": body.question.strip()}]

        first_attempt = await asyncio.wait_for(send_message(
            messages=messages,
            system=system_prompt,
            tools=[LOOKUP_TOOL_DEFINITION],
            **SETTINGS
            ), timeout=5)

        print(first_attempt)
        # print(type(first_attempt))

        if first_attempt.get('tool_calls'):
            messages.append(first_attempt)
            args = str(json.loads(first_attempt['tool_calls'][0]['function']['arguments'])['tool_id'])
            print(type(args))
            messages.append({'role':'tool','tool_call_id':'call_123','content':'{"tool_id":"'+args+'"}'})
            messages.append(lookup_tool(args))


        tokens = stream_message(system=system_prompt, messages=messages, temperature=0.2, top_p=0.9)
        try:
            first = await anext(tokens)
        except StopAsyncIteration:
            raise MalformedReplyError("The model returned an empty reply.")

    except Exception as err:
        print("POST /api/ask failed:", type(err).__name__, err)
        status, message = to_http_error(err)
        raise HTTPException(status_code=status, detail=message)

    # From here on the 200 has gone out with the first piece.
    async def rest():
        try:
            yield first

            BREAK_STREAM_AFTER = int(os.getenv("BREAK_STREAM_AFTER") or 0)
            stream_count = 0
            async for token in tokens:
                # TODO 3: the BREAK_STREAM_AFTER test hook
                stream_count += 1
                if stream_count == BREAK_STREAM_AFTER:
                    raise HTTPException
                yield token
        except asyncio.CancelledError:
            # TODO 4: log that the browser went away
            raise
        except Exception as err:
            print("POST /api/ask failed:", type(err).__name__, err)
            yield "Error"
        finally:
            await tokens.aclose()

    return StreamingResponse(rest(), media_type="text/plain")