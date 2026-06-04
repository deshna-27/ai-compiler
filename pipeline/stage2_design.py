import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_system_design(intent: dict) -> dict:
    """Stage 2: Convert intent into full app architecture"""

    system_prompt = """You are a system architect for an app generation engine.
Given structured intent, generate a complete app architecture.

You MUST respond with ONLY valid JSON, no explanation, no markdown, no backticks.

Return this exact structure:
{
  "entities": [
    {
      "name": "entity name",
      "fields": [
        {"name": "field_name", "type": "string/int/bool/datetime", "required": true}
      ],
      "relations": ["related_entity"]
    }
  ],
  "roles": [
    {
      "name": "role name",
      "permissions": ["create_contact", "view_dashboard"]
    }
  ],
  "flows": [
    {
      "name": "flow name like login_flow",
      "steps": ["step1", "step2"]
    }
  ],
  "pages": ["Dashboard", "Contacts", "Login"],
  "premium_features": ["feature1"]
}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Generate system design for this intent: {json.dumps(intent)}"}
        ],
        temperature=0.1
    )

    raw = response.choices[0].message.content.strip()

    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    result = json.loads(raw)
    return result


if __name__ == "__main__":
    sample_intent = {
        "app_name": "CRM App",
        "app_type": "CRM",
        "core_features": ["login", "contacts", "dashboard", "role-based access", "payments"],
        "user_roles": ["admin", "user"],
        "has_auth": True,
        "has_payments": True,
        "has_analytics": True,
        "data_entities": ["contacts", "users", "payments"],
        "assumptions": ["admins have full access", "users have limited access"]
    }
    result = generate_system_design(sample_intent)
    print(json.dumps(result, indent=2))