from core import process_pipeline
import os

api_key = os.getenv("MISTRAL_API_KEY")
if not api_key:
    print("Please set MISTRAL_API_KEY in the environment for testing.")
    exit(1)

print("Testing Project Titan (RAG)...")
res = process_pipeline("What is Project Titan?", api_key)
print(res.get("response", res))

print("\nTesting Web Search (London weather)...")
res2 = process_pipeline("What is the capital of France?", api_key)
print(res2.get("response", res2))
