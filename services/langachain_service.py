from typing import List
from models.models import InputService
from services.qdrant_manager import QdrantManager
from langchain_community.chat_models import ChatOllama

class LangChainService:
    """
    Classe para lidar com operações de processamento de linguagem natural usando langchain.
    """
    
    def __init__(self, qdrant_manager: QdrantManager, llm: ChatOllama):
        self.qdrant_manager = qdrant_manager
        self.llm = llm
    
    def generate_response(self, question: str):
        return self.qdrant_manager.search_input_services_to_qdrant(question, llm=self.llm)
    
    def add_input_services(self, input_services: List[InputService]):
        return self.qdrant_manager.add_input_services_to_qdrant(input_services)