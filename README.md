# 🏦 Bank Customer Churn Prediction System

A sophisticated, enterprise-grade AI-powered application for predicting customer churn and generating personalized retention strategies. Built with modern architectural patterns and best practices for scalability, maintainability, and user experience.

![React](https://img.shields.io/badge/Frontend-React%20%2B%20Vite-blue)
![Python](https://img.shields.io/badge/Backend-FastAPI%20%2B%20MCP-green)
![AI](https://img.shields.io/badge/AI-Azure%20ML%20%2B%20OpenAI-purple)
![TypeScript](https://img.shields.io/badge/TypeScript-5.0-blue)

## 📖 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Tech Stack](#️-tech-stack)
- [Getting Started](#-getting-started)
- [Project Structure](#-project-structure)
- [API Documentation](#-api-documentation)
- [Configuration](#-configuration)
- [Usage Guide](#-usage-guide)
- [Deployment](#-deployment)
- [Contributing](#-contributing)

## 🌟 Overview

The Bank Customer Churn Prediction System is a production-ready application that helps financial institutions:

- **Identify** high-risk customers before they churn
- **Analyze** customer behavior patterns across multiple dimensions
- **Generate** personalized retention messages using AI
- **Automate** bulk operations for efficiency
- **Visualize** key metrics through interactive dashboards

### Why This System?

- **AI-Powered Predictions**: Leverages Azure Machine Learning for accurate churn probability calculations
- **Intelligent Messaging**: Uses GPT-4o to craft personalized retention strategies based on customer profiles
- **Batch Processing**: Handle hundreds of customers at once with CSV upload and bulk analysis
- **Real-Time Analytics**: Interactive dashboard with multi-dimensional analysis (age groups, products, credit scores, geography)
- **Human-in-the-Loop**: AI assists but humans review and approve, ensuring compliance and quality

## 🚀 Key Features

### 1. Advanced Churn Prediction
- **Real-time Risk Assessment**: Calculate churn probability (0.0 - 1.0) for individual customers
- **Azure ML Integration**: Production ML model deployment with automatic fallback to rule-based logic
- **Batch Analysis**: Process entire customer portfolios efficiently
- **Risk Categorization**: Automatic classification into High/Low risk segments

### 2. Multi-Dimensional Dashboard Analytics
- **Age Group Analysis**: Track churn patterns across demographic segments (18-24, 25-34, 35-44, 45-54, 55-64, 65+)
- **Product Distribution**: Understand relationship between product holdings and churn risk
- **Credit Score Segmentation**: Analyze risk across credit bands (<500, 500-600, 600-700, >700)
- **Geographic Distribution**: Visualize churn risk by country
- **Real-time Metrics**: 
  - Total customers analyzed
  - High-risk customer count
  - Revenue at risk calculation
  - Average churn probability

### 3. AI-Powered Retention Strategies
- **Personalized Messaging**: GPT-4o generates context-aware retention emails
- **Customer Context Integration**: Messages reference:
  - Customer name and demographics
  - Account tenure and activity status
  - Product holdings and credit card status
  - Geographic location for cultural sensitivity
- **Bulk Message Generation**: Generate retention strategies for hundreds of customers
- **Human Review**: All messages editable before sending

### 4. Comprehensive Batch Operations
- **CSV Upload**: Import customer data with validation
- **Bulk Prediction**: Analyze entire datasets in one operation
- **Message Generation**: Create retention strategies for multiple customers
- **Email Orchestration**: Simulated bulk email sending (SendGrid/Twilio ready)

### 5. Executive Insights
- **AI-Generated Insights**: Natural language summaries of portfolio health
- **Actionable Recommendations**: Strategic guidance based on churn patterns
- **Refresh on Demand**: Update insights as data changes

## 🏗️ System Architecture

The system follows a **Decoupled Agentic Architecture** using the Model Context Protocol (MCP):

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface Layer                     │
│  ┌────────────────────────────────────────────────────────┐  │
│  │   React Frontend (Vite + TypeScript + Tailwind)       │  │
│  │   - Customer Views  - Batch Analysis  - Dashboard     │  │
│  └────────────────────────────────────────────────────────┘  │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP/REST
┌──────────────────────────┴──────────────────────────────────┐
│                     API Gateway Layer                        │
│  ┌────────────────────────────────────────────────────────┐  │
│  │   FastAPI Backend (Python + Uvicorn)                  │  │
│  │   - Request Validation  - Authentication  - Routing   │  │
│  └────────────────────────────────────────────────────────┘  │
└──────────────────────────┬──────────────────────────────────┘
                           │ MCP Protocol
┌──────────────────────────┴──────────────────────────────────┐
│                  AI Intelligence Layer (MCP)                 │
│  ┌────────────────────────────────────────────────────────┐  │
│  │   MCP Server (Python + MCP SDK)                       │  │
│  │   Tools:                                               │  │
│  │   • predict_churn (Azure ML)                          │  │
│  │   • generate_retention_message (GPT-4o)               │  │
│  │   • generate_dashboard_insights (GPT-4o)              │  │
│  │   • send_email (SendGrid/Twilio)                      │  │
│  └────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed architectural decisions and comparisons.

## 🛠️ Tech Stack

### Frontend
- **React 18** - Modern UI library with hooks
- **TypeScript** - Type safety and better developer experience
- **Vite** - Lightning-fast development and build tool
- **Axios** - HTTP client for API communication
- **Framer Motion** - Smooth animations and transitions
- **Lucide React** - Beautiful icon library
- **Custom CSS** - Tailored glassmorphism design system

### Backend
- **Python 3.11+** - Modern Python with type hints
- **FastAPI** - High-performance async web framework
- **Pydantic** - Data validation and settings management
- **Uvicorn** - ASGI server for production
- **MCP SDK** - Model Context Protocol implementation
- **Pandas** - Data manipulation and CSV processing

### AI/ML Services
- **Azure Machine Learning** - Production ML model hosting
- **Azure OpenAI (GPT-4o)** - Natural language generation
- **Rule-Based Fallback** - Offline capability when cloud services unavailable

### Optional Integrations
- **SendGrid** - Email delivery service
- **Twilio** - SMS notifications

## 🏁 Getting Started

### Prerequisites

- **Node.js** (v18.0.0 or higher)
- **Python** (v3.11.0 or higher)
- **npm** or **yarn**
- **Git**
- **Azure Account** (for ML and OpenAI features)

### Installation

#### 1. Clone the Repository

```bash
git clone https://github.com/mayuresh747/bank-churn-new.git
cd bank-churn-new
```

#### 2. Backend Setup

```bash
# Install Python dependencies
pip install -r requirements_mcp.txt

# Create environment configuration
cp .env.template .env

# Edit .env with your Azure credentials
# Required: ML_ENDPOINT, ML_API_KEY, OPENAI_ENDPOINT, OPENAI_API_KEY
nano .env  # or use your preferred editor

# Start the backend server
python3 backend_api.py
```

**Backend runs on:** `http://localhost:8000`

**API Documentation:** `http://localhost:8000/docs` (Swagger UI)

#### 3. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

**Frontend runs on:** `http://localhost:5173`

### Quick Start Test

1. Open http://localhost:5173 in your browser
2. Navigate to "Batch Analysis"
3. Upload the sample `test_data.csv` file
4. Click "Run Analysis" to see predictions
5. Explore the Dashboard to view analytics

## 📁 Project Structure

```
bank-churn-prediction/
├── backend_api.py              # FastAPI application & MCP client
├── mcp_server_simple.py        # MCP server with AI tools
├── requirements_mcp.txt        # Python dependencies
├── .env.template               # Environment variables template
├── .env                        # Your configuration (git-ignored)
├── test_data.csv              # Sample customer data (50 records)
├── ARCHITECTURE.md            # Detailed architectural documentation
├── PROJECT_SUMMARY_FOR_LLM.md # Comprehensive project summary
│
├── frontend/                   # React application
│   ├── src/
│   │   ├── components/
│   │   │   ├── Dashboard.tsx        # Analytics dashboard
│   │   │   ├── BatchAnalysis.tsx    # Bulk operations
│   │   │   ├── CustomerView.tsx     # Individual customer view
│   │   │   └── ...
│   │   ├── api.ts              # API client and type definitions
│   │   ├── App.tsx             # Main application component
│   │   ├── index.css           # Global styles
│   │   └── main.tsx            # Application entry point
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
│
├── model_files/               # ML model artifacts (optional)
└── verification/              # Test scripts and screenshots
```

## 📡 API Documentation

### Core Endpoints

#### Customer Management
- `GET /api/customers` - Retrieve all customers
- `POST /api/upload-csv` - Upload customer data via CSV

#### Predictions
- `POST /api/predict` - Predict churn for a single customer
- `POST /api/batch-predict` - Bulk churn predictions

#### Messaging
- `POST /api/generate-message` - Generate retention message for one customer
- `POST /api/batch-generate-messages` - Bulk message generation

#### Email
- `POST /api/send-email` - Send email to single customer
- `POST /api/bulk-send-emails` - Send emails to multiple customers

#### Analytics
- `GET /api/dashboard` - Get dashboard metrics
- `POST /api/generate-dashboard-insights` - Generate AI insights

### Data Models

**Customer**
```typescript
{
  customer_id: string;
  customer_name: string;
  email: string;
  credit_score: number;
  country: string;
  gender: string;
  age: number;
  tenure: number;
  balance: number;
  products_number: number;
  credit_card: number;        // 0 or 1
  active_member: number;      // 0 or 1
  estimated_salary: number;
  churn?: number;             // 0 or 1 (optional)
}
```

**Prediction Result**
```typescript
{
  customer_id: string;
  churn_probability: number;  // 0.0 - 1.0
  risk_level: string;         // "High Risk" or "Low Risk"
  mode: string;               // "azure_ml" or "demo"
}
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Azure Machine Learning
ML_ENDPOINT=https://your-endpoint.azureml.net/score
ML_API_KEY=your_ml_api_key

# Azure OpenAI
OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
OPENAI_API_KEY=your_openai_api_key
OPENAI_DEPLOYMENT=gpt-4o  # or your deployment name

# Optional: Email Integration
SENDGRID_API_KEY=your_sendgrid_key
SENDGRID_FROM_EMAIL=noreply@yourbank.com

# Optional: SMS Integration
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
TWILIO_PHONE_NUMBER=+1234567890
```

### Azure ML Setup

1. Deploy your churn prediction model to Azure ML
2. Create an online endpoint
3. Copy the endpoint URL and API key to `.env`

### Azure OpenAI Setup

1. Create an Azure OpenAI resource
2. Deploy a GPT-4o model
3. Copy the endpoint and API key to `.env`

## 📘 Usage Guide

### Individual Customer Analysis

1. Navigate to "Customer View" tab
2. Select a customer from the list
3. Click "Calculate Churn Risk" to get prediction
4. If high risk, click "Generate Message" for AI-drafted retention email
5. Review and edit the message
6. Click "Send Email" (currently simulated)

### Batch Analysis Workflow

1. Navigate to "Batch Analysis" tab
2. Click "Upload CSV" and select your customer data file
3. Review uploaded data in the table
4. Click "Run Analysis" to predict churn for all customers
5. Filter to high-risk customers using the checkbox
6. Select customers and click "Generate Messages"
7. Review generated messages
8. Click "Send All Emails" to process (simulated)

### Dashboard Analytics

1. Navigate to "Dashboard" tab
2. View high-level metrics (total customers, high-risk count, revenue at risk)
3. Explore churn distribution across:
   - Geographic regions
   - Age groups
   - Product holdings
   - Credit score bands
4. Click "Refresh Insights" for AI-generated strategic recommendations

## 🚀 Deployment

### Production Build

#### Backend
```bash
# Install production dependencies
pip install -r requirements_mcp.txt

# Run with production settings
uvicorn backend_api:app --host 0.0.0.0 --port 8000 --workers 4
```

#### Frontend
```bash
cd frontend

# Build for production
npm run build

# Preview build locally
npm run preview
```

### Docker Deployment (Recommended)

```dockerfile
# Backend Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements_mcp.txt .
RUN pip install -r requirements_mcp.txt
COPY backend_api.py mcp_server_simple.py .env ./
CMD ["uvicorn", "backend_api:app", "--host", "0.0.0.0", "--port", "8000"]
```

```dockerfile
# Frontend Dockerfile
FROM node:18-alpine
WORKDIR /app
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ .
RUN npm run build
FROM nginx:alpine
COPY --from=0 /app/dist /usr/share/nginx/html
```

### Cloud Platforms

- **Azure**: Use Azure Container Apps or App Service
- **AWS**: Use ECS or Elastic Beanstalk
- **Vercel**: Frontend only (backend needs separate hosting)
- **Render**: Full-stack deployment support

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Guidelines

- Follow TypeScript best practices for frontend
- Use type hints in Python code
- Write descriptive commit messages
- Update documentation for new features
- Test thoroughly before submitting PR

## 📄 License

This project is proprietary software. All rights reserved.

## 🙏 Acknowledgments

- Azure ML team for robust model hosting
- OpenAI for GPT-4o capabilities
- Model Context Protocol community
- FastAPI and React communities

## 📞 Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Contact: mayuresh747@github

---

**Built with ❤️ using modern AI and web technologies**
