import json

def validate_schema(schema: dict) -> dict:
    """Validate schema and return list of errors found"""
    errors = []

    # Check top level keys exist
    for key in ["database", "api", "ui", "auth"]:
        if key not in schema:
            errors.append(f"Missing top-level key: {key}")

    # Check database tables
    if "database" in schema:
        tables = schema["database"].get("tables", [])
        if not tables:
            errors.append("Database has no tables")
        table_names = [t["name"] for t in tables]
        for table in tables:
            if "name" not in table:
                errors.append("A database table is missing 'name'")
            if "fields" not in table or not table["fields"]:
                errors.append(f"Table '{table.get('name')}' has no fields")

    # Check API endpoints
    if "api" in schema:
        endpoints = schema["api"].get("endpoints", [])
        if not endpoints:
            errors.append("API has no endpoints")
        for ep in endpoints:
            if "path" not in ep:
                errors.append("An endpoint is missing 'path'")
            if "method" not in ep:
                errors.append("An endpoint is missing 'method'")

    # Check UI pages
    if "ui" in schema:
        pages = schema["ui"].get("pages", [])
        if not pages:
            errors.append("UI has no pages")

    # Check auth roles match API roles
    if "auth" in schema and "api" in schema:
        auth_roles = set(schema["auth"].get("roles", []))
        for ep in schema["api"].get("endpoints", []):
            for role in ep.get("allowed_roles", []):
                if role not in auth_roles:
                    errors.append(f"Role '{role}' in API not found in auth roles")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "error_count": len(errors)
    }


if __name__ == "__main__":
    # Test with a broken schema
    broken_schema = {
        "database": {"tables": []},
        "api": {"endpoints": [{"path": "/test", "method": "GET", "allowed_roles": ["superadmin"]}]},
        "ui": {"pages": []},
        "auth": {"roles": ["admin", "user"], "permissions": {}}
    }
    result = validate_schema(broken_schema)
    print(json.dumps(result, indent=2))