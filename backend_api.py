import os
import json
import asyncio
import pandas as pd
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from contextlib import asynccontextmanager

# Models
class Customer(BaseModel):
    customer_id: str
    customer_name: str
    email: str
    credit_score: int
    country: str
    gender: str
    age: int
    tenure: int
    balance: float
    products_number: int
    credit_card: int
    active_member: int
    estimated_salary: float
    churn: Optional[int] = None

class PredictionRequest(BaseModel):
    customer_id: str
    credit_score: int
    country: str
    gender: str
    age: int
    tenure: int
    balance: float
    num_products: int
    has_credit_card: int
    is_active: int
    salary: float

class MessageRequest(BaseModel):
    customer_id: str
    churn_probability: float
    customer_profile: Dict[str, Any]

class EmailRequest(BaseModel):
    customer_id: str
    recipient_email: str
    subject: str
    message: str

# -----------------------------------------------------------------------------
# MCP Worker Implementation
# -----------------------------------------------------------------------------

class MCPWorker:
    """
    Manages the MCP session in a dedicated background task.
    This ensures that the 'stdio_client' context manager is always entered and exited
    within the same task, avoiding 'RuntimeError: Attempted to exit cancel scope in a different task'.
    """
    def __init__(self):
        self.queue = asyncio.Queue()
        self.running = False
        self.task = None

    async def start(self):
        self.running = True
        self.task = asyncio.create_task(self._worker_loop())
        print("🟢 MCP Worker Started")

    async def stop(self):
        self.running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        print("🔴 MCP Worker Stopped")

    async def call_tool(self, name: str, args: dict) -> Dict[str, Any]:
        """Public API to call a tool. Returns the result or error dict."""
        future = asyncio.get_running_loop().create_future()
        await self.queue.put((name, args, future))
        try:
            return await future
        except Exception as e:
            return {"error": str(e)}

    async def _worker_loop(self):
        """Main loop that manages the connection and processes requests."""
        while self.running:
            try:
                print("🔵 Connecting to MCP Server...")
                # Initialize connection
                import sys
                python_path = sys.executable
                mcp_server_path = str(Path(__file__).parent / "mcp_server_simple.py")

                server_params = StdioServerParameters(
                    command=python_path,
                    args=[mcp_server_path],
                    env=None
                )

                # Use the context managers in this task scope
                async with stdio_client(server_params) as (read_stream, write_stream):
                    async with ClientSession(read_stream, write_stream) as session:
                        await session.initialize()
                        print("🟢 MCP Server Connected & Initialized!")

                        # Inner loop: process requests while connected
                        while self.running:
                            # Wait for a request
                            try:
                                name, args, future = await self.queue.get()
                            except asyncio.CancelledError:
                                raise # allow outer loop to handle cancellation

                            # Process request in background to allow concurrency
                            asyncio.create_task(self._handle_request(session, name, args, future))

            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"🔴 MCP Worker Connection Error: {e}")
                # Wait a bit before retrying connection
                await asyncio.sleep(1)

    async def _handle_request(self, session, name, args, future):
        try:
            # Execute tool call
            result = await session.call_tool(name, args)

            # Parse result
            if result.content and len(result.content) > 0:
                text_content = result.content[0].text
                try:
                    parsed = json.loads(text_content)
                    future.set_result(parsed)
                except json.JSONDecodeError as je:
                    print(f"🔴 JSON Decode Error: {je}. Content: {text_content}")
                    future.set_result({"error": f"Invalid JSON response: {text_content}"})
            else:
                future.set_result({"error": "No content returned from tool"})

        except Exception as e:
            print(f"🔴 MCP Tool Execution Error: {e}")
            if not future.done():
                future.set_result({"error": str(e)})
            # We don't break the loop here because one tool failure shouldn't kill the worker
            # The connection robustness is handled by the outer loop if read/write fails

mcp_worker = MCPWorker()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await mcp_worker.start()
    yield
    # Shutdown
    await mcp_worker.stop()

app = FastAPI(lifespan=lifespan)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Endpoints
@app.get("/api/customers", response_model=List[Customer])
async def get_customers():
    # Prefer the main dataset if available, fallback to test data
    csv_file = 'Bank Customer Churn Prediction.csv' if os.path.exists('Bank Customer Churn Prediction.csv') else 'test_data.csv'
    df = pd.read_csv(csv_file)
    customers = []
    for _, row in df.iterrows():
        customers.append(Customer(
            customer_id=str(row['customer_id']),
            customer_name=str(row['customer_name']) if 'customer_name' in row else f"Customer {row['customer_id']}",
            email=str(row['email']) if 'email' in row else f"customer{row['customer_id']}@example.com",
            credit_score=int(row['credit_score']),
            country=str(row['country']),
            gender=str(row['gender']),
            age=int(row['age']),
            tenure=int(row['tenure']),
            balance=float(row['balance']),
            products_number=int(row['products_number']),
            credit_card=int(row['credit_card']),
            active_member=int(row['active_member']),
            estimated_salary=float(row['estimated_salary']),
            churn=int(row['churn']) if 'churn' in row and pd.notna(row['churn']) else None
        ))
    return customers

@app.post("/api/predict")
async def predict_churn(request: PredictionRequest):
    return await mcp_worker.call_tool("predict_churn", request.model_dump())

@app.post("/api/generate-message")
async def generate_message(request: MessageRequest):
    return await mcp_worker.call_tool("generate_retention_message", request.model_dump())

@app.post("/api/send-email")
async def send_email(request: EmailRequest):
    return await mcp_worker.call_tool("send_email", request.model_dump())

class DashboardMetrics(BaseModel):
    total_customers: int
    average_churn_risk: float
    high_risk_count: int
    revenue_at_risk: float
    churn_by_country: Dict[str, int]
    churn_by_age_group: Dict[str, int]
    churn_by_products: Dict[str, int]
    churn_by_credit_score: Dict[str, int]

class BatchPredictionRequest(BaseModel):
    customer_ids: List[str]

@app.get("/api/dashboard", response_model=DashboardMetrics)
async def get_dashboard_metrics():
    # In a real app, this would query a database. 
    # Here we'll calculate from our CSV/Mock data + some simulated risk scores
    customers = await get_customers()
    
    total_customers = len(customers)
    high_risk_count = 0
    total_risk = 0
    revenue_at_risk = 0.0
    churn_by_country = {}
    churn_by_age_group = {}
    churn_by_products = {}
    churn_by_credit_score = {}
    
    for c in customers:
        # Simulate a risk score for aggregation (since we don't store predictions yet)
        # Using the same simple logic as the demo mode for consistency
        risk_score = 0
        if c.tenure < 6: risk_score += 0.3
        elif c.tenure < 12: risk_score += 0.2
        if c.products_number == 1: risk_score += 0.25
        if c.balance < 5000: risk_score += 0.2
        if c.active_member == 0: risk_score += 0.25
        prob = min(risk_score, 0.99)
        
        total_risk += prob
        if prob > 0.5:
            high_risk_count += 1
            revenue_at_risk += c.balance
            
            # Age grouping logic for high risk customers
            age_group = "Unknown"
            if c.age < 25: age_group = "18-24"
            elif c.age < 35: age_group = "25-34"
            elif c.age < 45: age_group = "35-44"
            elif c.age < 55: age_group = "45-54"
            elif c.age < 65: age_group = "55-64"
            else: age_group = "65+"

            churn_by_age_group[age_group] = churn_by_age_group.get(age_group, 0) + 1

            # Products count logic
            prod_key = f"{c.products_number} Products" if c.products_number > 0 else "No Products"
            churn_by_products[prod_key] = churn_by_products.get(prod_key, 0) + 1

            # Credit score banding logic
            cs_band = "Unknown"
            if c.credit_score < 500: cs_band = "< 500"
            elif c.credit_score < 600: cs_band = "500-600"
            elif c.credit_score < 700: cs_band = "600-700"
            else: cs_band = "> 700"
            churn_by_credit_score[cs_band] = churn_by_credit_score.get(cs_band, 0) + 1

        churn_by_country[c.country] = churn_by_country.get(c.country, 0) + (1 if prob > 0.5 else 0)

    return DashboardMetrics(
        total_customers=total_customers,
        average_churn_risk=total_risk / total_customers if total_customers > 0 else 0,
        high_risk_count=high_risk_count,
        revenue_at_risk=revenue_at_risk,
        churn_by_country=churn_by_country,
        churn_by_age_group=churn_by_age_group,
        churn_by_products=churn_by_products,
        churn_by_credit_score=churn_by_credit_score
    )

@app.post("/api/batch-predict")
async def batch_predict(request: BatchPredictionRequest):
    results = []
    customers = await get_customers()
    customer_map = {c.customer_id: c for c in customers}
    
    # Limit concurrency to prevent "thundering herd"
    sem = asyncio.Semaphore(10)

    async def predict_with_limit(cid):
        async with sem:
            if cid in customer_map:
                c = customer_map[cid]
                return await mcp_worker.call_tool("predict_churn", {
                    "customer_id": c.customer_id,
                    "credit_score": c.credit_score,
                    "country": c.country,
                    "gender": c.gender,
                    "age": c.age,
                    "tenure": c.tenure,
                    "balance": c.balance,
                    "num_products": c.products_number,
                    "has_credit_card": c.credit_card,
                    "is_active": c.active_member,
                    "salary": c.estimated_salary
                })
            return None

    tasks = [predict_with_limit(cid) for cid in request.customer_ids if cid in customer_map]
            
    if tasks:
        results = await asyncio.gather(*tasks)
        # Filter out None results if any (though loop condition handles it)
        results = [r for r in results if r is not None]

    return results

from fastapi import UploadFile, File
import io

@app.post("/api/upload-csv")
async def upload_csv(file: UploadFile = File(...)):
    """Upload CSV file and return parsed customer data"""
    try:
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))
        
        # Validate required columns
        required_cols = ['customer_id', 'customer_name', 'email', 'credit_score', 'country', 
                        'gender', 'age', 'tenure', 'balance', 'products_number', 
                        'credit_card', 'active_member', 'estimated_salary']
        
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            raise HTTPException(status_code=400, detail=f"Missing columns: {', '.join(missing_cols)}")
        
        customers = []
        for _, row in df.iterrows():
            customers.append(Customer(
                customer_id=str(row['customer_id']),
                customer_name=str(row['customer_name']),
                email=str(row['email']),
                credit_score=int(row['credit_score']),
                country=str(row['country']),
                gender=str(row['gender']),
                age=int(row['age']),
                tenure=int(row['tenure']),
                balance=float(row['balance']),
                products_number=int(row['products_number']),
                credit_card=int(row['credit_card']),
                active_member=int(row['active_member']),
                estimated_salary=float(row['estimated_salary']),
                churn=int(row['churn']) if 'churn' in row and pd.notna(row['churn']) else None
            ))
        
        return {"customers": customers, "count": len(customers)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing CSV: {str(e)}")

class BatchMessageRequest(BaseModel):
    customers: List[Dict[str, Any]]  # List of customer objects with predictions

@app.post("/api/batch-generate-messages")
async def batch_generate_messages(request: BatchMessageRequest):
    """Generate messages for multiple customers"""
    results = []
    
    for customer_data in request.customers:
        try:
            # Generate message for each customer
            result = await mcp_worker.call_tool("generate_retention_message", {
                "customer_id": customer_data["customer_id"],
                "churn_probability": customer_data["churn_probability"],
                "customer_profile": {
                    "customer_name": customer_data["customer_name"],
                    "age": customer_data["age"],
                    "country": customer_data["country"],
                    "gender": customer_data["gender"],
                    "tenure": customer_data["tenure"],
                    "balance": customer_data["balance"],
                    "num_products": customer_data["products_number"],
                    "has_credit_card": customer_data["credit_card"],
                    "salary": customer_data["estimated_salary"]
                }
            })
            results.append({
                "customer_id": customer_data["customer_id"],
                "customer_name": customer_data["customer_name"],
                "email": customer_data["email"],
                **result
            })
        except Exception as e:
            results.append({
                "customer_id": customer_data.get("customer_id", "unknown"),
                "error": str(e)
            })
    
    return results

class BulkEmailRequest(BaseModel):
    emails: List[Dict[str, str]]  # List of {customer_id, email, subject, message}

@app.post("/api/bulk-send-emails")
async def bulk_send_emails(request: BulkEmailRequest):
    """Send emails to multiple customers"""
    results = []
    
    for email_data in request.emails:
        try:
            result = await mcp_worker.call_tool("send_email", {
                "customer_id": email_data["customer_id"],
                "recipient_email": email_data["email"],
                "subject": email_data.get("subject", "Important: Your Banking Relationship"),
                "message": email_data["message"]
            })
            results.append({
                "customer_id": email_data["customer_id"],
                "email": email_data["email"],
                "status": "success",
                **result
            })
        except Exception as e:
            results.append({
                "customer_id": email_data.get("customer_id", "unknown"),
                "email": email_data.get("email", "unknown"),
                "status": "error",
                "error": str(e)
            })
    
    return results

class DashboardInsightsRequest(BaseModel):
    total_customers: int
    average_risk: float
    high_risk_count: int
    revenue_at_risk: float
    top_risk_country: str
    churn_by_products: Optional[Dict[str, int]] = None
    churn_by_credit_score: Optional[Dict[str, int]] = None

@app.post("/api/generate-dashboard-insights")
async def generate_dashboard_insights(request: DashboardInsightsRequest):
    """Generate AI insights for dashboard"""
    return await mcp_worker.call_tool("generate_dashboard_insights", request.model_dump())

# Serve Frontend (after build)
frontend_dist = Path(__file__).parent / "frontend/dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
