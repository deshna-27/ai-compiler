import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_schema(intent: dict, design: dict) -> dict:
    """Stage 3: Generate UI, API, DB, and Auth schemas"""

    system_prompt = """You are a schema generation engine for an app builder.
Given app intent and system design, generate complete schemas.

You MUST respond with ONLY valid JSON, no explanation, no markdown, no backticks.

Return this exact structure:
{
  "database": {
    "tables": [
      {
        "name": "table_name",
        "fields": [
          {"name": "id", "type": "uuid", "primary_key": true},
          {"name": "field_name", "type": "string/int/bool/datetime", "required": true, "unique": false}
        ],
        "relations": [{"field": "user_id", "references": "users.id"}]
      }
    ]
  },
  "api": {
    "endpoints": [
      {
        "path": "/api/contacts",
        "method": "GET/POST/PUT/DELETE",
        "auth_required": true,
        "allowed_roles": ["admin", "user"],
        "input_fields": ["name", "email"],
        "output_fields": ["id", "name", "email"]
      }
    ]
  },
  "ui": {
    "pages": [
      {
        "name": "PageName",
        "route": "/route",
        "auth_required": true,
        "allowed_roles": ["admin"],
        "components": [
          {"type": "table/form/chart/card", "data_source": "api_endpoint", "fields": ["field1"]}
        ]
      }
    ]
  },
  "auth": {
    "method": "JWT",
    "roles": ["admin", "user"],
    "permissions": {
      "admin": ["read", "write", "delete", "view_analytics"],
      "user": ["read", "write"]
    }
  }
}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Generate schemas for:\nIntent: {json.dumps(intent)}\nDesign: {json.dumps(design)}"}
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
        "core_features": ["login", "contacts", "dashboard"],
        "user_roles": ["admin", "user"],
        "has_auth": True,
        "has_payments": True,
        "has_analytics": True,
        "data_entities": ["contacts", "users", "payments"],
        "assumptions": []
    }
    sample_design = {
        "entities": [{"name": "contacts", "fields": [{"name": "id", "type": "uuid"}, {"name": "name", "type": "string"}], "relations": []}],
        "roles": [{"name": "admin", "permissions": ["all"]}, {"name": "user", "permissions": ["read"]}],
        "flows": [],
        "pages": ["Dashboard", "Contacts", "Login"],
        "premium_features": ["advanced_analytics"]
    }
    result = generate_schema(sample_intent, sample_design)
    print(json.dumps(result, indent=2))