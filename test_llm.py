import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("MISTRAL_API_KEY"), base_url="https://api.mistral.ai/v1")

reponse = client.chat.completions.create(
    model="mistral-small-latest",
    messages=[{"role": "user", "content": "En une phrase : a quoi sert un jalon dans un projet industriel ?"}],
)
print(reponse.choices[0].message.content)
print("Tokens utilises :", reponse.usage.total_tokens)
