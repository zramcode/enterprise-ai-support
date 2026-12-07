from app.ai.llm.ollama_client import ollama_client

system_prompt = """
You are an IT support assistant.
Answer clearly and professionally.
"""

user_prompt = "What is a VPN and why do companies use it?"


response = ollama_client.generate_response( system_prompt=system_prompt,
    user_prompt=user_prompt)

print(response)