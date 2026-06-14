import os
import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from pipeline.stage1_intent import extract_intent
from pipeline.stage2_design import generate_system_design
from pipeline.stage3_schema import generate_schema
from pipeline.stage4_refine import refine_schema
from validator.validator import validate_schema

load_dotenv()

app = FastAPI(title="AI Compiler")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class PromptRequest(BaseModel):
    prompt: str

@app.get("/")
def root():
    return {"message": "AI Compiler is running!"}

@app.get("/ui")
def ui():
    return FileResponse("index.html")

@app.post("/generate")
def generate(request: PromptRequest):
    try:
        prompt = request.prompt
        intent = extract_intent(prompt)
        design = generate_system_design(intent)
        schema = generate_schema(intent, design)
        refined = refine_schema(intent, design, schema)
        validation = validate_schema(refined)
        return {
            "prompt": prompt,
            "stage1_intent": intent,
            "stage2_design": design,
            "stage3_schema": schema,
            "stage4_refined": refined,
            "validation": validation
        }
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e), "message": "Pipeline failed. Please try again."}
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)