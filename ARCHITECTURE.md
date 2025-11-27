# 🏗️ System Architecture & Design Philosophy

This document details the architecture of the Bank Customer Churn Prediction System, explaining **how it works**, **why specific features were chosen**, and **why this architecture is superior** to traditional alternatives.

## 1. System Overview

The system is built on a **Decoupled Agentic Architecture** using the **Model Context Protocol (MCP)**. Unlike traditional monolithic apps, this system separates the User Interface, the API Gateway, and the AI Intelligence into distinct, specialized layers.

### Core Components

| Component | Technology | Responsibility |
|-----------|------------|----------------|
| **Frontend** | React + Vite | **The "Face"**: Handles user interaction, state management, and real-time updates. |
| **Backend Gateway** | FastAPI (Python) | **The "Router"**: Validates requests, manages security, and routes tasks to the MCP server. |
| **MCP Server** | Python + MCP SDK | **The "Brain"**: Hosts AI agents (Tools) that perform the actual work (Prediction, Emailing, Reasoning). |

---

## 2. Detailed Data Flow

How does a user action translate into an AI result?

### Scenario: "Generate Retention Message"

1.  **User Action**: The Bank Manager clicks "Generate Message" for Customer A (High Risk).
2.  **Frontend Request**: React sends a JSON payload to `POST /api/generate-message`.
    ```json
    { "customer_id": "123", "churn_prob": 0.85, "profile": { ... } }
    ```
3.  **Gateway Routing**: FastAPI receives the request. It doesn't know *how* to generate a message. It only knows that the `generate_retention_message` tool exists on the MCP Server.
4.  **MCP Protocol Call**: FastAPI opens a secure channel to the MCP Server and executes the tool.
5.  **Agent Execution (The "Brain")**:
    *   The **Message Agent** receives the data.
    *   It constructs a prompt: *"You are a bank manager. Write a polite email to a high-risk customer in Germany..."*
    *   It calls **Azure OpenAI (GPT-4o)**.
    *   It parses the AI response.
6.  **Response Chain**: The generated email flows back: `Agent -> MCP Server -> FastAPI -> Frontend`.
7.  **UI Update**: The React UI displays the email in the text editor, ready for review.

```mermaid
sequenceDiagram
    participant User
    participant React as React Frontend
    participant API as FastAPI Gateway
    participant MCP as MCP Server
    participant AI as Azure OpenAI

    User->>React: Clicks "Generate Message"
    React->>API: POST /api/generate-message
    API->>MCP: Call Tool: generate_retention_message
    MCP->>AI: Send Prompt (Context + Data)
    AI-->>MCP: Return Generated Email
    MCP-->>API: Return Result JSON
    API-->>React: Return HTTP 200 OK
    React-->>User: Display Email
```

---

## 3. Why This Architecture? (The "Why")

### 🌟 Why Model Context Protocol (MCP)?
*   **Standardization**: MCP provides a universal way for AI models to connect to data and tools. If we want to switch from Azure OpenAI to Anthropic Claude, or add a local LLM, we only change the agent configuration, not the entire app.
*   **Security**: The AI doesn't have direct access to the database or the frontend. It only interacts through strictly defined "Tools". This prevents the AI from hallucinating database commands.

### 🌟 Why React + Vite?
*   **Speed**: Vite offers instant server start and hot module replacement, making development 10x faster than Create-React-App.
*   **Component Isolation**: React allows us to build reusable UI components (e.g., the "Churn Risk Card") that manage their own state.

### 🌟 Why FastAPI?
*   **Async Performance**: FastAPI is built on Starlette and Pydantic, making it one of the fastest Python frameworks. It handles concurrent requests (like multiple users predicting churn) efficiently.
*   **Type Safety**: Automatic data validation ensures that bad data never reaches the AI agents.

---

## 4. Competitive Analysis: Why is this "Best"?

Why did we choose this architecture over other common approaches?

### Option A: The "Monolith" (Streamlit / Django)
*   **How it works**: Everything (UI, Logic, AI) is in one big Python file.
*   **Pros**: Easy to start.
*   **Cons**: **Hard to scale.** If the UI freezes, the backend freezes. You can't easily hire a frontend developer to make it look "premium" because they have to know Python.
*   **Verdict**: Good for prototypes, bad for enterprise production.

### Option B: The "Serverless" (AWS Lambda / Vercel Functions)
*   **How it works**: Each function runs in the cloud and dies after execution.
*   **Pros**: Cheap, infinite scaling.
*   **Cons**: **Bad for AI Agents.** AI agents often need to maintain state or "memory" of the conversation. Serverless functions are "stateless" (they forget everything after running). Cold starts can make the UI feel slow.
*   **Verdict**: Good for simple APIs, bad for complex AI workflows.

### Option C: Our Approach (Decoupled Agentic) ✅
*   **Pros**:
    *   **Best of Both Worlds**: Premium React UI (like a consumer app) + Powerful Python AI Backend.
    *   **Future Proof**: You can swap out the AI model without breaking the UI. You can redesign the UI without breaking the AI.
    *   **Scalable**: You can run the Frontend on a CDN (Vercel) and the Backend on a heavy GPU server (Azure).
*   **Verdict**: **The Enterprise Standard.** This is how companies like Uber, Netflix, and Airbnb build their internal AI tools.

---

## 5. Feature Justifications

| Feature | Why it's included |
|---------|-------------------|
| **Rule-Based Fallback** | AI services (Azure ML) can go down. The system includes "Demo Mode" logic to ensure the app *always* works, even if the cloud is offline. |
| **Human-in-the-Loop** | We don't auto-send emails. The AI *drafts* the message, but the Human *reviews* and *sends* it. This is critical for banking compliance. |
| **Strict Typing** | We use Pydantic models for everything. This prevents "garbage in, garbage out" errors that confuse AI models. |
