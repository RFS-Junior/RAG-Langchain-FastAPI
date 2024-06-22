import os
from typing import List
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from models.models import InputService, QuestionRequest
from services.langachain_service import LangChainService
from services.qdrant_manager import QdrantManager
from langchain_community.chat_models import ChatOllama

app = FastAPI()

llm = ChatOllama(model="phi3", verbose=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

qdrant_manager = QdrantManager()

langchain_service = LangChainService(qdrant_manager=qdrant_manager, llm=llm)

@app.get("/")
async def root():
    """
    API root to check if it is running.
    """
    return {"message": "Hello World"}

@app.post("/search_service")
async def search_service(question_request: QuestionRequest):
    """
    Endpoint to search for a service based on a question.
    """
    try:
        question = question_request.query
        response =  langchain_service.generate_response(question)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/add_examples")
async def add_examples(input_services: List[InputService]):
    """
    Endpoint to add input services examples.
    """
    try:
        langchain_service.add_input_services(input_services)
        return {"message": "Examples added successfully!"}
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.errors())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, timeout_keep_alive=300,  timeout=300)
