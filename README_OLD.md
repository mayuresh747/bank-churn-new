# 🏦 Bank Customer Churn Prediction System
### AI-Powered Retention Platform with MCP Architecture

**Enterprise-grade solution for predicting customer churn and executing automated retention strategies.**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.40+-red.svg)](https://streamlit.io/)
[![Azure ML](https://img.shields.io/badge/Azure-ML-0078D4.svg)](https://azure.microsoft.com/en-us/services/machine-learning/)
[![MCP](https://img.shields.io/badge/Protocol-MCP-green.svg)](https://modelcontextprotocol.io/)

---

## 🎯 Overview

This system leverages **Model Context Protocol (MCP)** for a modular, extensible AI agent architecture that:

- 🤖 **Predicts churn risk** using Azure ML (AutoML trained model)
- ✨ **Generates personalized retention messages** with Azure OpenAI GPT-4o
- 📧 **Sends emails** via SendGrid integration
- 📱 **Sends SMS notifications** via Twilio
- 📅 **Schedules callbacks** in Google Calendar
- 🔌 **Extensible design** - easily add new agents (CRM, Slack, etc.)

---

## 🏗️ Architecture

```
Customer Input (Streamlit Dashboard)
         ↓
    MCP Protocol
         ↓
┌────────────────────────────────────┐
│        MCP SERVER                  │
│    (Orchestration Layer)           │
│                                    │
│  ┌──────────────────────────────┐ │
│  │ Agent 1: Predict Churn       │ │
│  │          → Azure ML          │ │
│  └──────────────────────────────┘ │
│                                    │
│  ┌──────────────────────────────┐ │
│  │ Agent 2: Generate Message    │ │
│  │          → Azure OpenAI      │ │
│  └──────────────────────────────┘ │
│                                    │
│  ┌──────────────────────────────┐ │
│  │ Agent 3: Send Email          │ │
│  │          → SendGrid          │ │
│  └──────────────────────────────┘ │
│                                    │
│  ┌──────────────────────────────┐ │
│  │ Agent 4: Send SMS            │ │
│  │          → Twilio            │ │
│  └──────────────────────────────┘ │
│                                    │
│  ┌──────────────────────────────┐ │
│  │ Agent 5: Schedule Callback   │ │
│  │          → Google Calendar   │ │
│  └──────────────────────────────┘ │
└────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

1. **Python 3.10+**
2. **Azure Account** (free tier works!)
3. **Optional for agents:**
   - SendGrid account (free tier available)
   - Twilio account (free trial available)
   - Google Calendar API credentials

### Installation

```bash
# 1. Clone or navigate to project directory
cd /Users/mayureshmore/Documents/files

# 2. Install core dependencies
pip install -r requirements_mcp.txt
pip install -r requirements_demo.txt

# 3. Install agent dependencies (optional, install as needed)
pip install sendgrid twilio
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client

# 4. Generate sample data
python create_simple_data.py

# 5. Configure environment variables
cp .env.template .env
# Edit .env and add your Azure credentials
```

### Azure Setup (Required)

Follow `HYBRID_APPROACH_GUIDE.md` for detailed Azure setup:
1. Create Azure ML Workspace
2. Upload `bank_customers.csv`
3. Train model with AutoML (15 min)
4. Deploy model endpoint
5. Create Azure OpenAI resource
6. Deploy GPT-4 model

**Get credentials and add to `.env`:**
- `ML_ENDPOINT` - Your Azure ML endpoint URL
- `ML_API_KEY` - Your Azure ML API key
- `OPENAI_ENDPOINT` - Your Azure OpenAI endpoint URL
- `OPENAI_API_KEY` - Your Azure OpenAI API key

### Run the Demo

```bash
# Terminal 1: Start MCP Server
python mcp_server_simple.py

# Terminal 2: Start Demo App (open new terminal)
streamlit run demo_with_mcp.py
```

**Demo opens at: http://localhost:8501**

---

## 🎮 Demo Mode

**All agents work in demo mode without credentials!**

If you don't add agent credentials to `.env`, they run in simulation mode:
- Email agent returns simulated email send
- SMS agent returns simulated SMS send
- Calendar agent returns simulated event creation

Perfect for testing the architecture before setting up integrations!

---

## 🔧 Agent Configuration

### Email Agent (SendGrid)

1. Sign up at https://sendgrid.com/ (free tier: 100 emails/day)
2. Get API key from dashboard
3. Add to `.env`:
   ```bash
   SENDGRID_API_KEY=your_key_here
   ```
4. Restart MCP server

**Usage:**
```python
call_mcp_sync("send_email", {
    "customer_id": "CUST001",
    "recipient_email": "customer@example.com",
    "subject": "Important Banking Update",
    "message": "Your personalized message here..."
})
```

### SMS Agent (Twilio)

1. Sign up at https://twilio.com/ (free trial with credits)
2. Get Account SID, Auth Token, and Phone Number
3. Add to `.env`:
   ```bash
   TWILIO_ACCOUNT_SID=your_sid_here
   TWILIO_AUTH_TOKEN=your_token_here
   TWILIO_PHONE_NUMBER=+1234567890
   ```
4. Restart MCP server

**Usage:**
```python
call_mcp_sync("send_sms", {
    "customer_id": "CUST001",
    "phone_number": "+1234567890",
    "message": "Important: Please contact us..."
})
```

### Calendar Agent (Google Calendar)

1. Enable Google Calendar API: https://developers.google.com/calendar/api/quickstart/python
2. Download credentials and create `token.json`
3. Place `token.json` in project root
4. Restart MCP server

**Usage:**
```python
call_mcp_sync("schedule_callback", {
    "customer_id": "CUST001",
    "customer_name": "John Doe",
    "callback_datetime": "2025-11-15T14:30:00",
    "duration_minutes": 15,
    "notes": "High churn risk - discuss retention offers"
})
```

---

## 📁 Project Structure

```
/Users/mayureshmore/Documents/files/
├── README.md ⭐ (This file)
├── HYBRID_APPROACH_GUIDE.md (Complete setup guide)
├── YOUR_QUICK_START.md (Step-by-step walkthrough)
├── MCP_ALL_SET.md (Overview of MCP architecture)
├── MCP_VISUAL_DIAGRAMS.md (Architecture diagrams)
├── INDEX.md (File navigation guide)
│
├── mcp_server_simple.py ⭐ (MCP server with 5 agents)
├── demo_with_mcp.py ⭐ (Streamlit demo dashboard)
├── create_simple_data.py (Data generator)
│
├── requirements_mcp.txt (Server dependencies)
├── requirements_demo.txt (Demo dependencies)
├── .env.template (Configuration template)
└── .env (Your configuration - create this!)
```

---

## 🎬 Running the 15-Minute Demo

### Demo Script

**Minutes 0-3: Introduction**
- Introduce bank churn problem
- Show POC architecture diagram
- Explain MCP benefits

**Minutes 3-5: Architecture Overview**
- Show MCP server with 5 agents
- Explain extensibility
- Demo vs production mode

**Minutes 5-8: Live Demo - Prediction**
- Enter customer data in Streamlit
- Click "Predict Churn Risk"
- Show 72.3% churn probability
- Explain risk level

**Minutes 8-11: Live Demo - Message Generation**
- Click "Generate Personalized Message"
- Show AI-generated retention message
- Explain personalization

**Minutes 11-14: Live Demo - Actions**
- Click "Send Email" - show simulation or real send
- Click "Send SMS" - show simulation or real send
- Click "Schedule Callback" - show simulation or real event
- Explain demo vs production mode

**Minutes 14-15: Business Value & Next Steps**
- Automated early detection
- Personalized outreach at scale
- Easy to add more agents (CRM, Slack, etc.)
- Production deployment plan

---

## 💰 Cost Breakdown

### POC Phase (First Month)
- Azure ML training: $0 (free tier, 1 hour)
- Azure ML endpoint: $0 (serverless, pay per use)
- Azure OpenAI: ~$5 (GPT-4 tokens for testing)
- SendGrid: $0 (free tier, 100 emails/day)
- Twilio: $0 (free trial credits)
- Google Calendar: $0 (free API)

**Total POC Cost: ~$5** ✅

### Production (Monthly)
- Azure ML endpoint (always-on): ~$50
- Azure OpenAI (1000 customers/day): ~$20
- SendGrid (5000 emails/month): $15
- Twilio (500 SMS/month): $10
- Storage & logs: ~$5

**Total Production: ~$100/month** ✅

---

## 🎯 Key Features

### 1. MCP Architecture
- **Standard Protocol** - Industry standard for AI agents
- **Extensible** - Add new agents in minutes
- **Type-Safe** - Built-in input validation
- **Testable** - Each agent is independent

### 2. Integrated Agents
- **Email Agent** - SendGrid integration with demo mode
- **SMS Agent** - Twilio integration with demo mode
- **Calendar Agent** - Google Calendar with demo mode
- **ML Agent** - Azure ML AutoML predictions
- **AI Agent** - Azure OpenAI GPT-4 message generation

### 3. Production Ready
- Error handling and logging
- Demo mode for testing
- Environment-based configuration
- Clean separation of concerns

---

## 🔍 Troubleshooting

### MCP Server Won't Start

**Error:** `ModuleNotFoundError: No module named 'mcp'`

**Fix:**
```bash
pip install mcp==1.0.0
```

### Demo App Can't Connect

**Error:** "Connection refused"

**Fix:**
1. Make sure MCP server is running in separate terminal
2. Check server output for errors
3. Restart both server and demo app

### Agent Returns "simulated" Status

This is expected! Agents run in demo mode without credentials.

**To activate:**
1. Add credentials to `.env` file
2. Restart MCP server
3. Test agent - should now show "production" mode

### ImportError for Agent Libraries

**Error:** `ImportError: No module named 'sendgrid'`

**Fix:**
```bash
# Install agent dependencies as needed
pip install sendgrid  # For email agent
pip install twilio    # For SMS agent
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client  # For calendar agent
```

---

## 📚 Documentation

- **README.md** (this file) - Quick start and overview
- **HYBRID_APPROACH_GUIDE.md** - Complete setup guide with Azure instructions
- **YOUR_QUICK_START.md** - Personalized step-by-step path
- **MCP_ALL_SET.md** - Summary of MCP architecture changes
- **MCP_VISUAL_DIAGRAMS.md** - Architecture diagrams and flows
- **INDEX.md** - Navigation guide for all files

---

## 🚀 Adding More Agents

The MCP architecture makes it easy to add new agents!

### Example: Add Slack Notification Agent

1. **Add tool definition** in `mcp_server_simple.py`:
```python
Tool(
    name="send_slack_notification",
    description="Send notification to Slack channel",
    inputSchema={...}
)
```

2. **Implement agent function**:
```python
async def send_slack_notification_tool(args: dict) -> list[TextContent]:
    # Your Slack integration code
    from slack_sdk import WebClient
    client = WebClient(token=os.getenv("SLACK_BOT_TOKEN"))
    response = client.chat_postMessage(...)
    return [TextContent(text=json.dumps(result))]
```

3. **Wire it up**:
```python
elif name == "send_slack_notification":
    return await send_slack_notification_tool(arguments)
```

4. **Install & configure**:
```bash
pip install slack-sdk
# Add SLACK_BOT_TOKEN to .env
```

**That's it!** New agent is live. 🎉

---

## 🎓 Next Steps

### After Successful Demo

1. **Week 1-2:** Test with real customer data
2. **Week 3-4:** Add production credentials for all agents
3. **Month 2:** Deploy to Azure App Service
4. **Month 3:** Add more agents (CRM, Database, Workflow)
5. **Month 4:** Integrate with production systems

### Production Deployment

See `HYBRID_APPROACH_GUIDE.md` for:
- Azure App Service deployment
- CI/CD pipeline setup
- Monitoring and logging
- Load testing
- Security hardening

---

## 🤝 Contributing

This is a POC project. To extend:

1. Add new agents in `mcp_server_simple.py`
2. Update tool definitions in `list_tools()`
3. Wire up in `call_tool()`
4. Add UI buttons in `demo_with_mcp.py`
5. Update this README

---

## 📄 License

MIT License - Feel free to use and modify for your needs.

---

## 💬 Support

For questions or issues:
1. Check the documentation files (INDEX.md)
2. Review troubleshooting section above
3. Check MCP server logs for errors
4. Verify .env configuration

---

## 🎉 You're All Set!

Your hybrid MCP architecture is ready with:
- ✅ 5 integrated agents
- ✅ Demo mode for all agents
- ✅ Production-ready code
- ✅ Complete documentation
- ✅ 15-minute demo script

**Start the servers and begin your demo!** 🚀

```bash
# Terminal 1
python mcp_server_simple.py

# Terminal 2
streamlit run demo_with_mcp.py
```

**Good luck with your presentation!** 🎯
