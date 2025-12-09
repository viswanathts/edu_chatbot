from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
import uvicorn
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import logging
from typing import Optional

from document_processor import DocumentProcessor
from qa_chain import QASystem

# Initialize logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Educational QA Chatbot")

# Mount static files directory
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="src/templates")

# Dictionary to store QA systems for different customers
qa_systems = {}

class QuestionRequest(BaseModel):
    question: str
    customer_id: str
    sop_name: str | None = None  # Add this field



@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    # Get list of available customers
    customers = [d for d in os.listdir("customers") 
                 if os.path.isdir(os.path.join("customers", d))]
    
    return templates.TemplateResponse(
        "index.html", 
        {"request": request, "customers": customers}
    )

@app.post("/ask")
async def ask_question(request: QuestionRequest):
    customer_id = request.customer_id
    question = request.question
    sop_name = request.sop_name

    # Check if customer exists
    if not os.path.exists(f"customers/{customer_id}"):
        return JSONResponse(
            status_code=404,
            content={"error": f"Customer '{customer_id}' not found"}
        )
    
    # Initialize QA system for this customer if not already loaded
    if customer_id not in qa_systems:
        logger.info(f"Initializing QA system for customer: {customer_id}")
        qa_system = QASystem(customer_id)
        
        # Check if vector database exists, if not process documents
        if not os.path.exists(f"customers/{customer_id}/vectordb"):
            logger.info(f"No vector database found for {customer_id}. Processing documents...")
            processor = DocumentProcessor(customer_id)
            if not processor.process_documents():
                return JSONResponse(
                    status_code=500,
                    content={"error": "Failed to process documents. Check logs for details."}
                )
        
        # Load QA system
        if not qa_system.load():
            return JSONResponse(
                status_code=500,
                content={"error": "Failed to load QA system. Check logs for details."}
            )
        
        qa_systems[customer_id] = qa_system
        response = qa_system.ask(question, sop_name=sop_name)
        return JSONResponse(content=response)
    
    # Process question
    result = qa_systems[customer_id].ask(question)
    return result

@app.post("/process-documents/{customer_id}")
async def process_customer_documents(customer_id: str):
    # Check if customer directory exists
    if not os.path.exists(f"customers/{customer_id}"):
        return JSONResponse(
            status_code=404,
            content={"error": f"Customer '{customer_id}' not found"}
        )
    
    # Process documents
    processor = DocumentProcessor(customer_id)
    if processor.process_documents():
        # Reload QA system if it was already loaded
        if customer_id in qa_systems:
            del qa_systems[customer_id]
        
        return {"status": "success", "message": f"Documents processed for customer {customer_id}"}
    else:
        return JSONResponse(
            status_code=500,
            content={"error": "Failed to process documents. Check logs for details."}
        )

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)