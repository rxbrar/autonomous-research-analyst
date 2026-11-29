import os
from openai import OpenAI
class ModelError(RuntimeError): pass
def client():
    key=os.getenv("OPENAI_API_KEY")
    if not key: raise ModelError("OPENAI_API_KEY is not set.")
    return OpenAI(api_key=key,base_url=os.getenv("OPENAI_BASE_URL") or None,timeout=30,max_retries=1)
def model_name(): return os.getenv("OPENAI_MODEL","gpt-4o-mini")
