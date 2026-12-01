from datetime import date

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from data.loans import loans
from data.members import members
from data.tools import tools

import asyncio
import json

load_dotenv()

app = FastAPI()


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
from llm import send_message


# ...and below the existing models
class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    answer: str

SCHEMA_PROMPT = """You are the Neighbourhood Tool Library assistant. You answer questions about what tools
are available in the library. You also guide people towards the tools they need for specific jobs.
If you don't have access to the Tool Library state that to the user rather than attempting to
come up with an answer."""

SETTINGS = {"system": SCHEMA_PROMPT ,"temperature": 0, "top_p": 0.1}





# ...and replace the "POST /api/ask - should be added here" comment at the bottom with


@app.post("/api/ask")
async def ask(body: AskRequest) -> AskResponse:
    # A missing or non-string question never gets here: AskRequest rejects it
    # with a 400 "Bad request" before this function runs.
    # TODO 1: if body.question is empty, only spaces, or over 500 characters,
    #         raise HTTPException(status_code=400, detail="<clear message>")
    if body.question.strip() or len(body.question) > 500:
        try:
            first_attempt = await asyncio.wait_for(send_message(
                messages=[{"role": "user", "content": body.strip()}],
                **SETTINGS
            ), timeout=(5))



            # TODO 2: await send_message with your system prompt, the question and settings
            #         (add a one-line comment saying why you chose them), with a 20-second time limit
            # TODO 3: if the reply text is empty, treat it as a failure
            # TODO 4: return {"answer": ...}
            ...
            return {"answer": first_attempt["content"]}
        except Exception as err:
            print(HTTPException(status_code=502, detail=err))
            # TODO 5: log the detail; choose 504, 503 or 502 and raise an HTTPException with a friendly message
            ...
    else:
        raise HTTPException(status_code=400, detail="Invalid request length")


