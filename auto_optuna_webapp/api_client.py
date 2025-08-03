import os
from openai import OpenAI

try:
    import google.generativeai as genai
except ImportError:
    genai = None

class APIConnectionError(Exception):
    pass

class APIStatusError(Exception):
    pass

def get_client(model_provider="deepseek", api_key_override=None):
    api_key = api_key_override or os.environ.get("DEEPSEEK_API_KEY")

    if model_provider == "deepseek":
        return OpenAI(api_key=api_key, base_url="https://api.deepseek.com/v1")

    elif model_provider == "openai":
        return OpenAI(api_key=api_key, base_url="https://api.openai.com/v1")

    elif model_provider == "gemini":
        if genai is None:
            raise ImportError("google.generativeai 未安装。请执行 pip install google-generativeai")
        genai.configure(api_key=api_key)
        return genai.GenerativeModel("gemini-pro")

    else:
        raise ValueError(f"未知模型提供商: {model_provider}")

def get_response_from_model(client, prompt, model_provider="deepseek"):
    if model_provider in ["deepseek", "openai"]:
        response = client.chat.completions.create(
            model="gpt-4" if model_provider == "openai" else "deepseek-coder",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
        )
        return response.choices[0].message.content

    elif model_provider == "gemini":
        response = client.generate_content([prompt])
        return response.text

    else:
        raise ValueError(f"未知模型提供商: {model_provider}")
