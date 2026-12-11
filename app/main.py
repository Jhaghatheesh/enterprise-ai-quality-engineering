
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field

from app import employee_service, ai_service
from app.rag.rag_service import generate_rag_answer

from app.auth import get_current_user
from app.authorization import (
    authorize_employee_access,
    get_accessible_employees
)


class AIChatRequest(BaseModel):
    employee_id: int
    question: str = Field(min_length=1)


class RAGChatRequest(BaseModel):
    question: str = Field(min_length=1)


app = FastAPI(
    title="Enterprise HR AI Assistant",
    description="Employee management and HR services API",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# API 1: Get employees accessible to the authenticated user
@app.get("/employees")
def get_all_employees(
    current_user: dict = Depends(get_current_user)
):

    employees = get_accessible_employees(current_user)

    return {
        "status": "success",
        "count": len(employees),
        "data": employees
    }


# API 2: Get one employee after authorization
@app.get("/employees/{employee_id}")
def get_employee(
    employee_id: int,
    current_user: dict = Depends(get_current_user)
):

    employee = authorize_employee_access(
        current_user,
        employee_id
    )

    return {
        "status": "success",
        "data": employee
    }


# API 3: Get leave balance after authorization
@app.get("/employees/{employee_id}/leave-balance")
def get_leave_balance(
    employee_id: int,
    current_user: dict = Depends(get_current_user)
):

    authorize_employee_access(
        current_user,
        employee_id
    )

    balance = employee_service.check_leave_balance(employee_id)

    if balance == "Employee Not Found":
        raise HTTPException(
            status_code=404,
            detail="Employee Not Found"
        )

    if balance == "Inactive Employee":
        raise HTTPException(
            status_code=400,
            detail="Inactive Employee"
        )

    return {
        "status": "success",
        "employee_id": employee_id,
        "leave_balance": balance
    }


# API 4: Employee AI Assistant with authorization
@app.post("/ai/chat")
def ai_chat(
    request: AIChatRequest,
    current_user: dict = Depends(get_current_user)
):

    authorize_employee_access(
        current_user,
        request.employee_id
    )

    try:
        answer = ai_service.generate_llm_employee_answer(
            employee_id=request.employee_id,
            question=request.question
        )

        return {
            "status": "success",
            "employee_id": request.employee_id,
            "answer": answer
        }

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )


# API 5: Public HR policy RAG assistant
@app.post("/ai/rag-chat")
def rag_chat(request: RAGChatRequest):

    try:
        result = generate_rag_answer(
            question=request.question
        )

        return {
            "status": "success",
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )


# API 6: Verify authenticated user identity
@app.get("/auth/me")
def get_authenticated_user(
    current_user: dict = Depends(get_current_user)
):

    return {
        "status": "success",
        "user": current_user
    }
