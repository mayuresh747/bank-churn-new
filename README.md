# 🏦 Bank Customer Churn Prediction System
### AI-Powered Retention Platform with MCP Architecture

**Enterprise-grade solution for predicting customer churn and executing automated retention strategies.**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.40+-red.svg)](https://streamlit.io/)
[![Azure ML](https://img.shields.io/badge/Azure-ML-0078D4.svg)](https://azure.microsoft.com/en-us/services/machine-learning/)
[![MCP](https://img.shields.io/badge/Protocol-MCP-green.svg)](https://modelcontextprotocol.io/)

---

## 🎯 Features

- 🤖 **ML Churn Prediction** - Azure ML AutoML trained model
- ✨ **AI Message Generation** - Azure OpenAI GPT-4o personalized messages
- 📧 **Email Integration** - SendGrid automated emails
- 📱 **SMS Notifications** - Twilio text messaging
- 📅 **Calendar Scheduling** - Google Calendar callback booking
- 🔌 **Extensible MCP Architecture** - Easy to add new agents

---

## 📁 Project Structure

```
bank-churn-prediction/
├── demo_with_mcp.py              # Streamlit UI application
├── mcp_server_simple.py          # MCP server with AI agents
├── train_model.py                # Model training script
├── score.py                      # Azure ML scoring script
├── Bank Customer Churn Prediction.csv  # Dataset
├── model_files/                  # Trained model artifacts
│   ├── churn_model.pkl
│   ├── feature_columns.pkl
│   └── label_encoders.pkl
├── requirements_mcp.txt          # MCP server dependencies
├── requirements_demo.txt         # Demo app dependencies
├── .env.template                 # Environment variable template
├── .env                          # Your credentials (not in git)
├── MCP_ARCHITECTURE_EXPLAINED.md # Architecture documentation
└── README.md                     # This file
```

---

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.11+
- Azure account (free tier works)
- Optional: SendGrid, Twilio, Google Calendar API

### 2. Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd bank-churn-prediction

# Install dependencies
pip install -r requirements_mcp.txt
pip install -r requirements_demo.txt

# Optional: Install agent integrations
pip install sendgrid twilio google-auth google-auth-oauthlib google-api-python-client
```

### 3. Configuration

```bash
# Copy environment template
cp .env.template .env

# Edit .env and add your credentials:
# - ML_ENDPOINT (Azure ML endpoint URL)
# - ML_API_KEY (Azure ML API key)
# - OPENAI_ENDPOINT (Azure OpenAI endpoint URL)
# - OPENAI_API_KEY (Azure OpenAI API key)
# - SENDGRID_API_KEY (optional, for email)
# - TWILIO_* credentials (optional, for SMS)
```

### 4. Run the Application

```bash
# Start the Streamlit demo
streamlit run demo_with_mcp.py
```

**Demo opens at: http://localhost:8501**

---

## 🎮 Demo Mode

**Works without any credentials!**

All agents support demo mode:
- ✅ Churn prediction (rule-based fallback)
- ✅ Message generation (template-based)
- ✅ Email/SMS/Calendar (simulated)

Add credentials to `.env` to enable production features.

---

## 🏗️ Architecture

### MCP Protocol Flow

```
┌─────────────────────┐
│   Streamlit UI      │
│   (User Interface)  │
└──────────┬──────────┘
           │ MCP Protocol
┌──────────▼──────────┐
│   MCP Server        │
│   (Orchestrator)    │
└──────────┬──────────┘
           │
    ┌──────┴──────┐
    │             │
    ▼             ▼
┌─────────┐  ┌─────────┐
│ML Agent │  │AI Agent │
│Azure ML │  │OpenAI   │
└─────────┘  └─────────┘
    
┌─────────┐  ┌─────────┐
│Email    │  │SMS      │
│SendGrid │  │Twilio   │
└─────────┘  └─────────┘
```

### Benefits

- **Modular Design**: Each agent is independent
- **Type-Safe**: MCP protocol ensures structured communication
- **Extensible**: Add new agents without modifying core
- **Production Ready**: Async operations, error handling, logging

---

## 📊 Azure ML Setup

### Option 1: Use Existing Model

If you have access to the Azure ML workspace `azure-14Nov-WS`:

1. Get endpoint credentials from Azure Portal
2. Add to `.env`
3. Run the demo

### Option 2: Train Your Own Model

1. **Create Azure ML Workspace**
   ```bash
   az ml workspace create -n my-workspace -g my-resource-group
   ```

2. **Upload Dataset**
   - Go to Azure ML Studio
   - Upload `Bank Customer Churn Prediction.csv`

3. **Train AutoML Model** (15 minutes)
   - Create new AutoML job
   - Select Classification
   - Target: `churn`
   - Train for 15 minutes

4. **Deploy Endpoint**
   - Deploy best model as online endpoint
   - Get scoring URI and API key
   - Add to `.env`

Detailed guide: See `MCP_ARCHITECTURE_EXPLAINED.md`

---

## 🔧 Agent Configuration

### Email Agent (SendGrid)

```bash
# Get free API key from https://sendgrid.com/ (100 emails/day free)
SENDGRID_API_KEY=SG.your_key_here
```

Verify sender email in SendGrid dashboard before sending.

### SMS Agent (Twilio)

```bash
# Get free trial from https://www.twilio.com/
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_token_here
TWILIO_PHONE_NUMBER=+1234567890
```

### Calendar Agent (Google)

1. Enable Google Calendar API
2. Download credentials as `token.json`
3. Place in project root

---

## 🧪 Testing

```bash
# Test with real customer data
# The UI includes a dropdown to select from actual CSV records

# Test churn prediction
python -c "from mcp_server_simple import predict_churn_tool; import asyncio; print(asyncio.run(predict_churn_tool({...})))"

# Test in demo mode (no credentials needed)
streamlit run demo_with_mcp.py
```

---

## 📝 Environment Variables

```bash
# Azure ML (Required for production)
ML_ENDPOINT=https://your-endpoint.eastus2.inference.ml.azure.com/score
ML_API_KEY=your_key_here

# Azure OpenAI (Required for production)
OPENAI_ENDPOINT=https://your-resource.cognitiveservices.azure.com/openai/deployments/gpt-4o/chat/completions?api-version=2025-01-01-preview
OPENAI_API_KEY=your_key_here
OPENAI_DEPLOYMENT=gpt-4o

# Email Integration (Optional)
SENDGRID_API_KEY=SG.your_key_here

# SMS Integration (Optional)
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_token_here
TWILIO_PHONE_NUMBER=+1234567890

# SSL Configuration (For corporate networks)
DISABLE_SSL_VERIFY=false  # Set to true if behind corporate proxy
```

---

## 🤝 Contributing

Contributions welcome! To add a new agent:

1. Add tool definition in `mcp_server_simple.py` `@server.list_tools()`
2. Implement tool function `async def your_agent_tool(args: dict)`
3. Add to `call_tool()` routing
4. Update UI in `demo_with_mcp.py`
5. Test in demo mode

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🙏 Acknowledgments

- **Model Context Protocol (MCP)** - Anthropic
- **Azure ML** - Microsoft
- **Streamlit** - Streamlit Inc.
- Dataset: Kaggle Bank Customer Churn

---

## 📞 Support

For issues or questions:
- Create an issue in this repository
- Check `MCP_ARCHITECTURE_EXPLAINED.md` for detailed architecture
- Review `MCP_VISUAL_DIAGRAMS.md` for visual guides

---

**Built with ❤️ using Model Context Protocol**
