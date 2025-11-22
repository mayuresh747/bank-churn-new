"""
Streamlit Demo App with MCP Server Integration
-----------------------------------------------
This demo app calls the MCP server instead of direct API calls.
Shows extensible architecture for 15-minute POC demo.
"""

import streamlit as st
import json
import asyncio
import pandas as pd
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# Load real customer data
@st.cache_data
def load_customer_data():
    """Load customer data from the CSV file"""
    csv_path = Path(__file__).parent / "Bank Customer Churn Prediction.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        return df
    return None


# Page config
st.set_page_config(
    page_title="Bank Churn Prediction - MCP Architecture",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for better styling
st.markdown("""
<style>
    /* Main title styling */
    .main-title {
        text-align: center;
        padding: 1.5rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
        color: white;
        margin-bottom: 1.5rem;
    }
    
    /* Card-like containers */
    .stContainer {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 1.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    /* Buttons styling */
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    
    /* Metrics styling */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
    }
    
    /* Info boxes */
    .element-container div[data-testid="stMarkdownContainer"] {
        line-height: 1.6;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        font-weight: 600;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

# Title with gradient background
st.markdown("""
<div class="main-title">
    <h1>🏦 Bank Customer Churn Prediction</h1>
    <p style="font-size: 1.1rem; margin-top: 0.5rem;">Powered by MCP Server Architecture - AI-Driven Retention System</p>
</div>
""", unsafe_allow_html=True)

# Architecture info - styled
with st.expander("🏗️ **System Architecture Overview**", expanded=False):
    col_arch1, col_arch2 = st.columns([1, 1])
    
    with col_arch1:
        st.markdown("""
        ### 📊 MCP Protocol Flow
        
        ```
        ┌─────────────────────┐
        │   Demo App          │
        │   (Streamlit UI)    │
        └──────────┬──────────┘
                   │ MCP Protocol
        ┌──────────▼──────────┐
        │   MCP Server        │
        │   (Orchestrator)    │
        └──────────┬──────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
        ▼                     ▼
    [ML Agent]         [OpenAI Agent]
    [Email Agent]      [SMS Agent]
        ```
        """)
    
    with col_arch2:
        st.markdown("""
        ### ✨ Key Benefits
        
        🎯 **Extensible Architecture**
        - Add new agents without modifying core
        - Standard protocol (any AI can integrate)
        
        🔒 **Type-Safe & Reliable**
        - Structured tool definitions
        - Error handling built-in
        
        🚀 **Production Ready**
        - Async operations
        - Scalable design
        - Enterprise-grade patterns
        """)
    
    st.info("💡 **This architecture makes it easy to add Email, SMS, Calendar, CRM, and other integrations!**")


# ============================================================================
# MCP CLIENT CONNECTION
# ============================================================================

async def call_mcp_tool(tool_name: str, arguments: dict) -> dict:
    """
    Call MCP server tool
    
    Args:
        tool_name: Name of the tool to call
        arguments: Tool arguments
        
    Returns:
        Tool result as dictionary
    """
    try:
        print(f"🔵 [Demo App] Calling MCP tool: {tool_name}")
        print(f"🔵 [Demo App] Arguments: {json.dumps(arguments, indent=2)}")
        
        # Get the path to the Python interpreter in the virtual environment
        import sys
        python_path = sys.executable
        print(f"🔵 [Demo App] Using Python: {python_path}")
        
        # Get the full path to the MCP server script
        mcp_server_path = str(Path(__file__).parent / "mcp_server_simple.py")
        print(f"🔵 [Demo App] MCP Server path: {mcp_server_path}")
        
        # Connect to MCP server
        server_params = StdioServerParameters(
            command=python_path,
            args=[mcp_server_path],
            env=None
        )
        
        print(f"🔵 [Demo App] Starting subprocess: {python_path} {mcp_server_path}")
        
        async with stdio_client(server_params) as (read, write):
            print(f"🔵 [Demo App] Subprocess started, creating client session...")
            async with ClientSession(read, write) as session:
                # Initialize the session with timeout
                print(f"🔵 [Demo App] Initializing session...")
                try:
                    await asyncio.wait_for(session.initialize(), timeout=10.0)
                    print(f"🔵 [Demo App] Session initialized successfully!")
                except asyncio.TimeoutError:
                    print(f"� [Demo App] Session initialization timed out after 10 seconds!")
                    return {"error": "Session initialization timeout"}
                
                print(f"🔵 [Demo App] Calling tool: {tool_name}")
                # Call the tool with timeout
                try:
                    result = await asyncio.wait_for(session.call_tool(tool_name, arguments), timeout=30.0)
                    print(f"🔵 [Demo App] Tool call completed!")
                except asyncio.TimeoutError:
                    print(f"� [Demo App] Tool call timed out after 30 seconds!")
                    return {"error": "Tool call timeout"}
                
                print(f"🔵 [Demo App] Parsing result...")
                # Parse result
                if result.content and len(result.content) > 0:
                    text_content = result.content[0].text
                    print(f"🔵 [Demo App] Result received: {text_content[:200]}...")
                    return json.loads(text_content)
                else:
                    print(f"🔵 [Demo App] No content in response!")
                    return {"error": "No content in response"}
                    
    except Exception as e:
        print(f"🔴 [Demo App] ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


def call_mcp_sync(tool_name: str, arguments: dict) -> dict:
    """Synchronous wrapper for async MCP calls"""
    return asyncio.run(call_mcp_tool(tool_name, arguments))


# ============================================================================
# DEMO UI
# ============================================================================

# Create three columns
col1, col2, col3 = st.columns([2, 2, 3])

# Column 1: Customer Input
with col1:
    st.markdown("### 👤 Customer Information")
    st.markdown("---")
    
    # Load customer data
    customer_df = load_customer_data()
    
    # Option to load real customer
    if customer_df is not None:
        st.markdown("**📁 Load from Real Data:**")
        use_real_data = st.checkbox("Use real customer from CSV", value=False)
        
        if use_real_data:
            # Show customer selector
            customer_ids = customer_df['customer_id'].astype(str).tolist()
            selected_idx = st.selectbox(
                "Select Customer",
                range(len(customer_ids)),
                format_func=lambda x: f"Customer {customer_ids[x]} (Row {x+1})"
            )
            
            # Load selected customer data
            selected_customer = customer_df.iloc[selected_idx]
            customer_id = str(selected_customer['customer_id'])
            credit_score = int(selected_customer['credit_score'])
            country = str(selected_customer['country'])
            gender = str(selected_customer['gender'])
            age = int(selected_customer['age'])
            tenure = int(selected_customer['tenure'])
            balance = float(selected_customer['balance'])
            num_products = int(selected_customer['products_number'])
            has_credit_card = int(selected_customer['credit_card'])
            is_active = int(selected_customer['active_member'])
            salary = float(selected_customer['estimated_salary'])
            
            # Display loaded values (read-only)
            st.info(f"**Loaded Customer:** {customer_id}")
            st.write(f"• Credit Score: {credit_score}")
            st.write(f"• Country: {country}")
            st.write(f"• Gender: {gender}")
            st.write(f"• Age: {age}")
            st.write(f"• Tenure: {tenure} months")
            st.write(f"• Balance: ${balance:,.2f}")
            st.write(f"• Products: {num_products}")
            st.write(f"• Credit Card: {'Yes' if has_credit_card else 'No'}")
            st.write(f"• Active: {'Yes' if is_active else 'No'}")
            st.write(f"• Salary: ${salary:,.2f}")
            
            if 'churn' in selected_customer:
                actual_churn = int(selected_customer['churn'])
                st.write(f"• **Actual Churn:** {'⚠️ Yes' if actual_churn else '✅ No'}")
        else:
            # Manual input (original functionality)
            st.markdown("**✏️ Manual Input:**")
            customer_id = st.text_input("Customer ID", value="CUST001", key="customer_id")
            credit_score = st.number_input("Credit Score", min_value=300, max_value=850, value=650, key="credit_score")
            country = st.selectbox("Country", options=["France", "Germany", "Spain"], key="country")
            gender = st.selectbox("Gender", options=["Female", "Male"], key="gender")
            age = st.number_input("Age", min_value=18, max_value=100, value=35, key="age")
            tenure = st.number_input("Tenure (months)", min_value=0, max_value=240, value=12, key="tenure")
            balance = st.number_input("Account Balance ($)", min_value=0.0, max_value=500000.0, value=50000.0, step=1000.0, key="balance")
            num_products = st.number_input("Number of Products", min_value=1, max_value=4, value=2, key="products")
            has_credit_card = st.selectbox("Has Credit Card?", options=[0, 1], index=1, key="credit_card")
            is_active = st.selectbox("Active Member?", options=[0, 1], index=0, key="active")
            salary = st.number_input("Estimated Salary ($)", min_value=0.0, max_value=500000.0, value=60000.0, step=5000.0, key="salary")
    else:
        st.warning("⚠️ CSV file not found. Using manual input only.")
        customer_id = st.text_input("Customer ID", value="CUST001", key="customer_id")
        credit_score = st.number_input("Credit Score", min_value=300, max_value=850, value=650, key="credit_score")
        country = st.selectbox("Country", options=["France", "Germany", "Spain"], key="country")
        gender = st.selectbox("Gender", options=["Female", "Male"], key="gender")
        age = st.number_input("Age", min_value=18, max_value=100, value=35, key="age")
        tenure = st.number_input("Tenure (months)", min_value=0, max_value=240, value=12, key="tenure")
        balance = st.number_input("Account Balance ($)", min_value=0.0, max_value=500000.0, value=50000.0, step=1000.0, key="balance")
        num_products = st.number_input("Number of Products", min_value=1, max_value=4, value=2, key="products")
        has_credit_card = st.selectbox("Has Credit Card?", options=[0, 1], index=1, key="credit_card")
        is_active = st.selectbox("Active Member?", options=[0, 1], index=0, key="active")
        salary = st.number_input("Estimated Salary ($)", min_value=0.0, max_value=500000.0, value=60000.0, step=5000.0, key="salary")



# Column 2: Prediction
with col2:
    st.markdown("### 🎯 Churn Prediction")
    st.markdown("---")
    
    if st.button("🔮 Predict Churn Risk", type="primary", use_container_width=True):
        with st.spinner("Calling MCP Server - Prediction Agent..."):
            # Call MCP tool: predict_churn
            result = call_mcp_sync("predict_churn", {
                "customer_id": customer_id,
                "credit_score": credit_score,
                "country": country,
                "gender": gender,
                "age": age,
                "tenure": tenure,
                "balance": balance,
                "num_products": num_products,
                "has_credit_card": has_credit_card,
                "is_active": is_active,
                "salary": salary
            })
            
            if "error" in result:
                st.error(f"❌ Error: {result['error']}")
            else:
                st.session_state.prediction = result
    
    # Display prediction if available
    if 'prediction' in st.session_state:
        pred = st.session_state.prediction
        
        churn_prob = pred.get("churn_probability", 0)
        risk_level = pred.get("risk_level", "Unknown")
        mode = pred.get("mode", "unknown")
        
        # Display metrics with styling
        col_metric1, col_metric2 = st.columns(2)
        
        with col_metric1:
            st.metric(
                label="📊 Churn Probability",
                value=f"{churn_prob:.1%}"
            )
        
        with col_metric2:
            st.metric(
                label="🎚️ Risk Level",
                value=risk_level
            )
        
        # Risk indicator with enhanced visuals
        if risk_level == "High":
            st.error(f"🚨 **HIGH RISK CUSTOMER** - Immediate retention action required!")
        elif risk_level == "Medium":
            st.warning(f"⚡ **MEDIUM RISK** - Proactive engagement recommended")
        else:
            st.success(f"✅ **LOW RISK** - Customer is stable, maintain current engagement")
        
        # Mode indicator
        st.caption(f"🔧 Mode: {mode.upper()}")
        
        # Show MCP info
        with st.expander("📊 MCP Tool Details"):
            st.json(pred)


# Column 3: Message Generation
with col3:
    st.markdown("### ✉️ Retention Message")
    st.markdown("---")
    
    if 'prediction' in st.session_state:
        if st.button("✨ Generate Personalized Message", type="secondary", use_container_width=True):
            with st.spinner("Calling MCP Server - Message Generation Agent..."):
                pred = st.session_state.prediction
                
                # Call MCP tool: generate_retention_message
                result = call_mcp_sync("generate_retention_message", {
                    "customer_id": customer_id,
                    "churn_probability": pred.get("churn_probability", 0),
                    "customer_profile": {
                        "age": age,
                        "tenure": tenure,
                        "balance": balance,
                        "num_products": num_products,
                        "salary": salary
                    }
                })
                
                if "error" in result:
                    st.error(f"❌ Error: {result['error']}")
                else:
                    st.session_state.message = result
        
        # Display message if available
        if 'message' in st.session_state:
            msg = st.session_state.message
            
            message_text = msg.get("message", "")
            mode = msg.get("mode", "unknown")
            
            # Display message
            st.text_area(
                "Generated Message",
                value=message_text,
                height=300,
                disabled=False
            )
            
            st.caption(f"🔧 Mode: {mode.upper()}")
            
            # Action buttons with better styling
            st.markdown("---")
            st.markdown("### 🚀 Execute Retention Actions")
            st.caption("Choose an action to engage with this customer")
            
            action_col1, action_col2 = st.columns(2)
            
            with action_col1:
                # Show email input field BEFORE the button
                customer_email = st.text_input("📧 Recipient Email", value="mayuresh33@live.com", key="email_input", help="Edit the email address before sending")
                
                if st.button("📧 Send Email", use_container_width=True):
                    if not customer_email or "@" not in customer_email:
                        st.error("❌ Please enter a valid email address")
                    else:
                        with st.spinner("Calling MCP Server - Email Agent..."):
                            result = call_mcp_sync("send_email", {
                                "customer_id": customer_id,
                                "recipient_email": customer_email,
                                "subject": "Important: Your Banking Relationship",
                                "message": message_text
                            })
                            
                            if "error" in result:
                                st.error(f"❌ Error: {result['error']}")
                            else:
                                if result.get("mode") == "demo":
                                    st.info("💡 Demo Mode: Email simulated. Add SENDGRID_API_KEY to enable real sending.")
                                else:
                                    st.success("✅ Email sent successfully!")
                                with st.expander("Email Details"):
                                    st.json(result)
            
            with action_col2:
                if st.button("📱 Send SMS", use_container_width=True):
                    with st.spinner("Calling MCP Server - SMS Agent..."):
                        # Get customer phone (you'd normally have this in your database)
                        customer_phone = st.text_input("Customer Phone", value="+1234567890", key="phone_input")
                        
                        # Shorten message for SMS
                        sms_text = f"Important: We value your relationship. Please call us at 1-800-BANK to discuss special offers for valued customers like you."
                        
                        result = call_mcp_sync("send_sms", {
                            "customer_id": customer_id,
                            "phone_number": customer_phone,
                            "message": sms_text
                        })
                        
                        if "error" in result:
                            st.error(f"❌ Error: {result['error']}")
                        else:
                            if result.get("mode") == "demo":
                                st.info("💡 Demo Mode: SMS simulated. Add Twilio credentials to enable real sending.")
                            else:
                                st.success("✅ SMS sent successfully!")
                            with st.expander("SMS Details"):
                                st.json(result)
            
            # More action buttons
            action_col3, action_col4 = st.columns(2)
            
            with action_col3:
                if st.button("� Schedule Callback", use_container_width=True):
                    with st.spinner("Calling MCP Server - Calendar Agent..."):
                        from datetime import datetime, timedelta
                        
                        # Schedule callback for tomorrow at 2 PM
                        callback_time = (datetime.now() + timedelta(days=1)).replace(hour=14, minute=0, second=0)
                        
                        result = call_mcp_sync("schedule_callback", {
                            "customer_id": customer_id,
                            "customer_name": f"Customer {customer_id}",
                            "callback_datetime": callback_time.isoformat(),
                            "duration_minutes": 15,
                            "notes": f"High churn risk customer. Risk score: {st.session_state.prediction.get('churn_probability', 0):.1%}"
                        })
                        
                        if "error" in result:
                            st.error(f"❌ Error: {result['error']}")
                        else:
                            if result.get("mode") == "demo":
                                st.info("💡 Demo Mode: Calendar event simulated. Set up Google Calendar API (token.json) to enable real scheduling.")
                            else:
                                st.success("✅ Callback scheduled successfully!")
                            with st.expander("Calendar Details"):
                                st.json(result)
            
            with action_col4:
                if st.button("📊 View All Actions", use_container_width=True):
                    st.info("""
                    **Available Actions:**
                    - ✅ Send Email (SendGrid)
                    - ✅ Send SMS (Twilio)
                    - ✅ Schedule Callback (Google Calendar)
                    
                    **Ready to Add:**
                    - Create CRM Task (Salesforce)
                    - Send Slack Notification
                    - Log to Database
                    - Trigger Workflow
                    - And more!
                    """)
            
            # Show MCP info
            with st.expander("📊 MCP Tool Details"):
                st.json(msg)
    else:
        st.info("👈 Click 'Predict Churn Risk' first to generate a message")


# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")

# Footer with styled sections
footer_col1, footer_col2, footer_col3 = st.columns(3)

with footer_col1:
    st.markdown("""
    ### 🤖 Active AI Agents
    
    ✅ **ML Prediction Agent**  
    *Azure ML powered churn analysis*
    
    ✅ **Message Generation Agent**  
    *GPT-4o personalized messaging*
    
    ✅ **Email Agent**  
    *SendGrid integration ready*
    
    ✅ **SMS Agent**  
    *Twilio SMS notifications*
    
    ✅ **Calendar Agent**  
    *Google Calendar scheduling*
    """)

with footer_col2:
    st.markdown("""
    ### ⚙️ Configuration
    
    **Demo Mode:** All agents work without setup!
    
    **Production Setup:**
    Add to `.env` file:
    ```bash
    SENDGRID_API_KEY=SG.xxx
    TWILIO_ACCOUNT_SID=ACxxx
    OPENAI_API_KEY=sk-xxx
    ML_ENDPOINT=https://...
    ```
    
    **Google Calendar:**
    Place `token.json` in root
    """)

with footer_col3:
    st.markdown("""
    ### 🎯 Architecture Benefits
    
    🔹 **Modular Design**  
    Add agents independently
    
    🔹 **Type-Safe**  
    Structured tool definitions
    
    🔹 **Production Ready**  
    Async, scalable, testable
    
    🔹 **Standards Based**  
    Uses MCP protocol
    
    🔹 **Easy Integration**  
    Connect to any service
    """)

st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 1rem; background-color: #f0f2f6; border-radius: 10px;">
    <p style="margin: 0; color: #666;">
        💡 <strong>Built with Model Context Protocol (MCP)</strong> | 
        🏦 Enterprise-Grade AI Banking Solution | 
        🚀 Production-Ready Architecture
    </p>
</div>
""", unsafe_allow_html=True)
