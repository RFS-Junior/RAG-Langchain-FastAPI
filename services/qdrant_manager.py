import uuid, json
from fastapi import HTTPException
from utils.qdrant_singleton import QdrantSingleton
from langchain_core.prompts.few_shot import FewShotPromptTemplate
from langchain_core.prompts.prompt import PromptTemplate
from langchain_community.chat_models import ChatOllama
from models.models import InputService
from typing import List

class QdrantManager:
    """
    Class for managing interactions with Qdrant.
    """

    def __init__(self):
        self.qdrant_instance = QdrantSingleton.get_instance()

    def search_input_services_to_qdrant(self, question: str, llm: ChatOllama):
        """
        Generates a response for a given text input using RetrievalQA.
        """
        
        examples = self.qdrant_instance.select_examples(input=question, k=2)
        
        example_prompt = PromptTemplate(
            input_variables=["input", "output"],
            template="Input: {input}\nOutput: {output}"
        )
        
        few_shot_prompt = FewShotPromptTemplate(
            examples=examples,
            example_prompt=example_prompt,
            prefix = """Você é um especialista em ...""",
            suffix = "Input: {input}\nOutput:",
            input_variables = ["input"]
        )
        
        formatted_examples = "\n\n".join([
            example_prompt.format(
                input=ex['input'],
                output=ex['service']
            ) for ex in examples
        ])
        
        formatted_prompt = few_shot_prompt.prefix + "\n\n" + formatted_examples + "\n\n" + few_shot_prompt.suffix.format(input=question)
        
        response = llm.invoke(formatted_prompt)
        
        print("*******************")
        print(response.content)
        
        try:
            return json.loads(response.content.replace("'", '"'))
        
        except json.JSONDecodeError as e:
            raise HTTPException(status_code=400, detail=f"JSON Decode Error: {e}")
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Internal Server Error: {e}")

    def add_input_services_to_qdrant(self, input_services: List[InputService]):
        """
        Adds a list of input services to the Qdrant collection.
        """
        points = []
        for i, input_service in enumerate(input_services):
            if not isinstance(input_service, InputService):
                raise ValueError(f"O exemplo na posição {i} não é do tipo InputService")
            
            vector = self.qdrant_instance.embed_model.encode(input_service.input).tolist()
                        
            payload = {
                "input": input_service.input,
                "service": {
                    "name": input_service.service.name,
                    "description": input_service.service.description,
                    "phases": input_service.service.phases,
                }
            }

            points.append({
                "id": str(uuid.uuid4()),
                "vector": vector,
                "payload": payload
            })
                    
        self.qdrant_instance.get_qdrant_instance().client.upsert(
            collection_name=self.qdrant_instance.get_qdrant_instance().collection_name,
            wait=True,
            points=points
        )
