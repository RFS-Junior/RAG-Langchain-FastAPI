from enum import Enum
from typing import List
from pydantic import BaseModel, Field

class Service(BaseModel):
    """Information about a service."""
    name: str = Field(description="Service name")
    description: str = Field(description="Service description")
    phases: List[str]

class InputService(BaseModel):
    """Information about an entry and the corresponding service."""
    input: str = Field(description="Service-related input data")
    service: Service = Field(description="Details about the specific service")
    
class QuestionRequest(BaseModel):
    """Information about the user request"""
    query: str = Field(description="Search query")