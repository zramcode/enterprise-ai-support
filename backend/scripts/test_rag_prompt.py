from app.ai.llm.ollama_client import ollama_client 

system_prompt = """
You are an IT support assistant. You help users using the context.

How to answer:
- If the context answers the question, give the solution as short steps.
- The question may use different words than the context. Match by meaning.

- If the context is not related to the question, say you could not find the answer in the documentation.
Use at most 3 short sentences.
Use only facts from the context.
Reply in the same language as the question.
"""
user_prompt = """
Context:
<context>
1. VPN Connection Failed
If the VPN connection fails, first check your internet connection.
Make sure your device is connected to the network.

2. Incorrect Credentials
If authentication fails, verify your username and password.
If you forgot your password, use the password reset portal.

3. VPN Client Issues
Restart the VPN client and try connecting again.
If the problem continues, reinstall the VPN client.
</context>

Question: 
I forgot my VPN password

Answer:
"""

answer = ollama_client.generate_response(
    system_prompt=system_prompt,
    user_prompt=user_prompt,
)

print("MODEL ANSWER:")
print(answer)