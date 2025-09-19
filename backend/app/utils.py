import os
import openai
import requests

provider = os.getenv("MODEL_PROVIDER", "ollama")

def call_llm(prompt: str) -> str:
    if provider == "azure":
        # Azure OpenAI
        openai.api_type = "azure"
        openai.api_base = os.getenv("AZURE_OPENAI_ENDPOINT")
        openai.api_key = os.getenv("AZURE_OPENAI_API_KEY")
        deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")

        try:
            response = openai.ChatCompletion.create(
                engine=deployment,   # Azure uses 'engine' instead of 'model'
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2
            )
            return response.choices[0].message["content"]
        except Exception as e:
            return f"Azure error: {str(e)}"

    elif provider == "ollama":
        # Local Ollama
        try:
            resp = requests.post(
                "http://localhost:11434/api/generate",
                json={"model": os.getenv("OLLAMA_MODEL", "llama3.2"), "prompt": prompt},
                timeout=30,
            )
            data = resp.json()
            return data.get("response", "No response")
        except Exception as e:
            return f"Ollama error: {str(e)}"

    else:
        return "Provider not supported. Check MODEL_PROVIDER in .env"
