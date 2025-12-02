# Bank Customer Churn Prediction System - Project Summary

## 1. Project Overview
This project is a **Bank Customer Churn Prediction System** designed to identify high-risk customers and proactively engage them with personalized retention strategies. It leverages a **Decoupled Agentic Architecture** where a React frontend interacts with a FastAPI backend, which in turn orchestrates AI agents via the **Model Context Protocol (MCP)**.

## 2. System Architecture
The system is composed of three distinct layers:

### A. Frontend (React + Vite)
- **Tech Stack**: React, TypeScript, Vite, TailwindCSS.
- **Role**: Handles user interaction, state management, and data visualization.
- **Key Components**:
    - `Dashboard.tsx`: Displays high-level metrics (Total Customers, High Risk Count, Revenue at Risk, Churn by Country).
    - `BatchAnalysis.tsx`: Allows bulk operations (CSV upload, batch prediction, message generation, email sending).
    - `CustomerView`: Detailed view of individual customers with manual "Calculate Churn Risk" and "Generate Message" actions.

### B. Backend Gateway (FastAPI)
- **Tech Stack**: Python, FastAPI, Uvicorn.
- **Role**: Acts as the API Gateway and Router. It validates HTTP requests and routes them to the MCP Server.
- **Key Responsibilities**:
    - **Data Serving**: Serves customer data from CSV files (`Bank Customer Churn Prediction.csv` or `test_data.csv`).
    - **MCP Client**: Manages a persistent connection to the MCP Server using a background worker (`MCPWorker` class) to prevent connection drops.
    - **API Endpoints**: Exposes REST endpoints (e.g., `/api/predict`, `/api/generate-message`) that internally call MCP tools.

### C. MCP Server (AI Intelligence)
- **Tech Stack**: Python, MCP SDK, Azure OpenAI, Azure ML.
- **Role**: The "Brain" of the system. It hosts specialized tools that perform the actual intelligence work.
- **Tools**:
    - `predict_churn`: Calls Azure ML (or uses a fallback logic) to calculate churn probability (0-1) and risk level.
    - `generate_retention_message`: Uses Azure OpenAI (GPT-4o) to draft personalized retention emails based on customer profile.
    - `send_email`: Simulates sending emails (or integrates with SendGrid/Twilio).
    - `generate_dashboard_insights`: Generates natural language insights based on aggregated dashboard metrics.

## 3. Key Features & Workflows

### 1. Churn Prediction
- **Workflow**: User clicks "Calculate Churn Risk" -> Frontend calls `/api/predict` -> Backend calls `predict_churn` tool -> MCP Server queries ML Model -> Result returned.
- **Logic**: Returns a probability score (0.0 to 1.0). >0.5 is considered "High Risk".
- **Fallback**: If the ML service is unavailable, a rule-based fallback simulates risk based on tenure, balance, and product count.

### 2. Batch Analysis
- **Workflow**: User uploads a CSV -> Frontend parses and displays data -> User selects "Run Analysis" -> Backend iterates through customers and calls `predict_churn` for each.
- **Persistence**: The system is designed to handle batch operations where state (selected customers, generated messages) is managed in the React state.

### 3. Personalized Retention
- **Workflow**: For high-risk customers, the user clicks "Generate Message".
- **Context**: The prompt to the LLM includes: Customer Name, Age, Country, Tenure, Balance, Number of Products, and Credit Card status.
- **Output**: A polite, professional email draft tailored to the specific customer's situation.

### 4. Dashboard & Insights
- **Metrics**: Aggregates real-time data to show the health of the customer base.
- **Visuals**: Uses charts (likely Recharts or similar) to show churn distribution by country.

## 4. Data Model
The system uses a standardized `Customer` model with the following fields:
- `customer_id` (String)
- `credit_score`, `age`, `tenure`, `products_number`, `credit_card`, `active_member` (Int)
- `balance`, `estimated_salary` (Float)
- `country`, `gender` (String)
- `churn` (Optional Int: 0 or 1)

## 5. Recent Developments
- **MCP Connection Stability**: Implemented a dedicated `MCPWorker` class with a background loop to manage the stdio connection to the MCP server, resolving issues with event loop conflicts.
- **UI Refinements**: Added manual triggers for predictions and message generation to give users more control (Human-in-the-Loop).
- **Batch Processing**: Enhanced `BatchAnalysis.tsx` to support bulk message generation and editing.

## 6. Setup & Deployment
- **Backend**: `python backend_api.py` (Runs on port 8000).
- **Frontend**: `npm run dev` (Runs on port 5173).
- **Environment**: Requires `.env` with Azure ML and OpenAI keys.
