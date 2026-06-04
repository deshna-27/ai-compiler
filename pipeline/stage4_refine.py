import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def refine_schema(intent: dict, design: dict, schema: dict) -> dict:
    """Stage 4: Check consistency and fix any mismatches across all layers"""

    system_prompt = """You are a schema refinement and consistency checker for an app generation engine.
Your job is to review all layers and fix any inconsistencies.

Check for:
1. UI pages that reference API endpoints that don't exist → add missing endpoints
2. API endpoints that use DB fields that don't exist → add missing fields
3. Roles in auth that don't match roles in API → fix them
4. Missing required fields like id, created_at in DB tables → add them

You MUST respond with ONLY valid JSON, no explanation, no markdown, no backticks.

Return the corrected full schema in this exact structure:
{
  "database": { "tables": [] },
  "api": { "endpoints": [] },
  "ui": { "pages": [] },
  "auth": { "method": "JWT", "roles": [], "permissions": {} },
  "consistency_fixes": ["list of what you fixed"],
  "assumptions": ["list of assumptions made"]
}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Review and fix this schema:\nIntent: {json.dumps(intent)}\nDesign: {json.dumps(design)}\nSchema: {json.dumps(schema)}"}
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
    sample_intent = {"app_name": "CRM App", "user_roles": ["admin", "user"], "has_auth": True}
    sample_design = {"pages": ["Dashboard", "Contacts"], "roles": [{"name": "admin"}, {"name": "user"}]}
    sample_schema = {
        "database": {"tables": [{"name": "users", "fields": [{"name": "id", "type": "uuid"}]}]},
        "api": {"endpoints": [{"path": "/api/contacts", "method": "GET", "allowed_roles": ["admin"]}]},
        "ui": {"pages": [{"name": "Dashboard", "route": "/dashboard", "components": []}]},
        "auth": {"method": "JWT", "roles": ["admin", "user"], "permissions": {"admin": ["read", "write"], "user": ["read"]}}
    }
    result = refine_schema(sample_intent, sample_design, sample_schema)
    print(json.dumps(result, indent=2))