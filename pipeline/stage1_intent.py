import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def extract_intent(user_prompt: str) -> dict:
    """Stage 1: Extract structured intent from user's natural language input"""
    
    system_prompt = """You are an intent extraction engine for an app generation system.
Your job is to analyze a user's app description and extract structured intent.

You MUST respond with ONLY valid JSON, no explanation, no markdown, no backticks.

Return this exact structure:
{
  "app_name": "name of the app",
  "app_type": "type such as CRM, ecommerce, blog, etc",
  "core_features": ["feature1", "feature2"],
  "user_roles": ["role1", "role2"],
  "has_auth": true or false,
  "has_payments": true or false,
  "has_analytics": true or false,
  "data_entities": ["entity1", "entity2"],
  "assumptions": ["any assumption you made"]
}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Extract intent from this app description: {user_prompt}"}
        ],
        temperature=0.1
    )
    
    raw = response.choices[0].message.content.strip()
    
    # Clean up if model added backticks
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    
    result = json.loads(raw)
    return result


if __name__ == "__main__":
    test = "Build a CRM with login, contacts, dashboard, role-based access, and premium plan with payments. Admins can see analytics."
    result = extract_intent(test)
    print(json.dumps(result, indent=2))