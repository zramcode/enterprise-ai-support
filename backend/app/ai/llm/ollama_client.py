import ollama
from app.config import settings

class OllamaClient:
    def __init__(self):
        self.client = ollama.Client(
            host= settings.OLLAMA_BASE_URL,
            timeout = settings.LLM_TIMEOUT
        )

    def generate_response(self, system_prompt : str , user_prompt : str) -> str:
        response = self.client.chat(

            model = settings.LLM_MODEL,
            messages = [{
                        "role" : "system" ,
                        "content": system_prompt},
                        {
                        "role" : "user" ,
                        "content": user_prompt},
                        ],
            options={ 
                "temperature" : settings.LLM_TEMPERATURE ,
                "num_predict": settings.LLM_NUM_PREDICT, 
                },
        )

        return response.message.content.strip()

    
ollama_client = OllamaClient()