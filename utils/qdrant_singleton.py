from typing import List
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from langchain_community.vectorstores import Qdrant
from sentence_transformers import SentenceTransformer

class QdrantConfig:
    """Configuration for Qdrant connection and collection."""
    URL = "localhost"
    PORT = 6333
    COLLECTION_NAME = "my_collection"


class QdrantSingleton:
    """Singleton for managing a single instance of Qdrant."""
    _instance = None

    @staticmethod
    def get_instance():
        if QdrantSingleton._instance is None:
            QdrantSingleton._instance = QdrantSingleton()
        return QdrantSingleton._instance

    def __init__(self):
        if QdrantSingleton._instance is not None:
            raise Exception("This class is a singleton!")
        
        self._initialize()

    def _initialize(self):
        self.qdrant_client = QdrantClient(url=QdrantConfig.URL, port=QdrantConfig.PORT)
        self.collection_name = QdrantConfig.COLLECTION_NAME
        self.embed_model = SentenceTransformer("all-MiniLM-L6-v2")

        if not self.qdrant_client.collection_exists(self.collection_name):
            self.qdrant_client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=self.embed_model.get_sentence_embedding_dimension(), distance=Distance.COSINE)
            )

        self.qdrant_instance = Qdrant(
            client=self.qdrant_client,
            collection_name=self.collection_name,
            embeddings=self.embed_model
        )

    def get_qdrant_instance(self):
        return self.qdrant_instance
    
    def select_examples(self, input: str, k: int) -> List[dict]:
        """
        Selects examples from Qdrant based on semantic similarity to the input query.
        """
        query_embedding = self.embed_model.encode(input).tolist()
        search_result = self.qdrant_client.search(
            collection_name=self.qdrant_instance.collection_name,
            query_vector=query_embedding,
            limit=k
        )
        return [hit.payload for hit in search_result]

