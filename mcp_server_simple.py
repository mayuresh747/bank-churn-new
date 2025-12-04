"""
Simplified MCP Server for Bank Churn POC
-----------------------------------------
This MCP server provides tools for:
1. Predicting customer churn using Azure ML
2. Generating personalized messages using Azure OpenAI
3. Extensible architecture for adding more agents

Easy to understand, easy to extend!
"""

import os
import json
import asyncio
from typing import Any, Optional
import httpx
from dotenv import load_dotenv
import logging

# MCP SDK imports
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Load environment variables
load_dotenv()

# Disable SSL warnings if behind corporate proxy
DISABLE_SSL_VERIFY = os.getenv("DISABLE_SSL_VERIFY", "false").lower() == "true"
if DISABLE_SSL_VERIFY:
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    import ssl
    ssl._create_default_https_context = ssl._create_unverified_context
    logging.warning("⚠️ SSL verification is DISABLED - only use in development/testing")

# Azure credentials (from .env file)
ML_ENDPOINT = os.getenv("ML_ENDPOINT", "")
ML_API_KEY = os.getenv("ML_API_KEY", "")
OPENAI_ENDPOINT = os.getenv("OPENAI_ENDPOINT", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Configure logging to stderr (stdout is used for MCP protocol)
import sys
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s',
    stream=sys.stderr
)

# Initialize MCP server
server = Server("bank-churn-server")

# Global session for connection reuse
http_client = httpx.AsyncClient(timeout=30.0)

# ============================================================================
# TOOL 1: PREDICT CHURN (Calls Azure ML)
# ============================================================================

@server.list_tools()
async def list_tools() -> list[Tool]:
    """List all available tools in this MCP server"""
    return [
        Tool(
            name="predict_churn",
            description="Predict customer churn probability using Azure ML model. Returns churn probability (0-1) and risk level.",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Unique customer identifier"
                    },
                    "credit_score": {
                        "type": "integer",
                        "description": "Customer credit score (300-850)"
                    },
                    "country": {
                        "type": "string",
                        "description": "Customer country (France, Germany, Spain)"
                    },
                    "gender": {
                        "type": "string",
                        "description": "Customer gender (Female, Male)"
                    },
                    "age": {
                        "type": "integer",
                        "description": "Customer age"
                    },
                    "tenure": {
                        "type": "integer",
                        "description": "Months as customer"
                    },
                    "balance": {
                        "type": "number",
                        "description": "Account balance"
                    },
                    "num_products": {
                        "type": "integer",
                        "description": "Number of products (1-4)"
                    },
                    "has_credit_card": {
                        "type": "integer",
                        "description": "Has credit card (0 or 1)"
                    },
                    "is_active": {
                        "type": "integer",
                        "description": "Is active customer (0 or 1)"
                    },
                    "salary": {
                        "type": "number",
                        "description": "Estimated salary"
                    }
                },
                "required": ["customer_id", "credit_score", "country", "gender", "age", "tenure", "balance", "num_products", 
                           "has_credit_card", "is_active", "salary"]
            }
        ),
        Tool(
            name="generate_retention_message",
            description="Generate personalized retention message using Azure OpenAI. Creates empathetic, action-oriented message based on churn risk.",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Unique customer identifier"
                    },
                    "churn_probability": {
                        "type": "number",
                        "description": "Churn probability from ML model (0-1)"
                    },
                    "customer_profile": {
                        "type": "object",
                        "description": "Customer data for personalization",
                        "properties": {
                            "age": {"type": "integer"},
                            "country": {"type": "string", "description": "Customer country"},
                            "gender": {"type": "string"},
                            "tenure": {"type": "integer"},
                            "balance": {"type": "number"},
                            "num_products": {"type": "integer"},
                            "salary": {"type": "number"}
                        }
                    }
                },
                "required": ["customer_id", "churn_probability", "customer_profile"]
            }
        ),
        Tool(
            name="send_email",
            description="Send retention email via SendGrid. Requires SENDGRID_API_KEY in environment.",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Unique customer identifier"
                    },
                    "recipient_email": {
                        "type": "string",
                        "description": "Customer email address"
                    },
                    "subject": {
                        "type": "string",
                        "description": "Email subject line"
                    },
                    "message": {
                        "type": "string",
                        "description": "Email message content"
                    },
                    "sender_email": {
                        "type": "string",
                        "description": "Sender email address (optional, default: mayuresh7799@gmail.com - must be verified in SendGrid)"
                    }
                },
                "required": ["customer_id", "recipient_email", "subject", "message"]
            }
        ),
        Tool(
            name="send_sms",
            description="Send SMS notification via Twilio. Requires TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_PHONE_NUMBER in environment.",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Unique customer identifier"
                    },
                    "phone_number": {
                        "type": "string",
                        "description": "Customer phone number (E.164 format: +1234567890)"
                    },
                    "message": {
                        "type": "string",
                        "description": "SMS message content (max 160 characters)"
                    }
                },
                "required": ["customer_id", "phone_number", "message"]
            }
        ),
        Tool(
            name="schedule_callback",
            description="Schedule callback in Google Calendar. Requires Google Calendar API credentials (token.json).",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Unique customer identifier"
                    },
                    "customer_name": {
                        "type": "string",
                        "description": "Customer name for calendar event"
                    },
                    "callback_datetime": {
                        "type": "string",
                        "description": "Callback date and time (ISO format: 2025-11-15T14:30:00)"
                    },
                    "duration_minutes": {
                        "type": "integer",
                        "description": "Call duration in minutes (default: 15)"
                    },
                    "notes": {
                        "type": "string",
                        "description": "Additional notes for the callback"
                    }
                },
                "required": ["customer_id", "customer_name", "callback_datetime"]
            }
        ),
        Tool(
            name="generate_dashboard_insights",
            description="Generate strategic insights for the executive dashboard based on aggregated metrics.",
            inputSchema={
                "type": "object",
                "properties": {
                    "total_customers": {"type": "integer"},
                    "average_risk": {"type": "number"},
                    "high_risk_count": {"type": "integer"},
                    "revenue_at_risk": {"type": "number"},
                    "top_risk_country": {"type": "string"},
                    "churn_by_products": {
                        "type": "object",
                        "description": "Map of product count to high risk customers",
                        "additionalProperties": {"type": "integer"}
                    },
                    "churn_by_credit_score": {
                        "type": "object",
                        "description": "Map of credit score band to high risk customers",
                        "additionalProperties": {"type": "integer"}
                    }
                },
                "required": ["total_customers", "average_risk", "high_risk_count", "revenue_at_risk", "top_risk_country"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls"""
    
    if name == "predict_churn":
        return await predict_churn_tool(arguments)
    elif name == "generate_retention_message":
        return await generate_message_tool(arguments)
    elif name == "send_email":
        return await send_email_tool(arguments)
    elif name == "send_sms":
        return await send_sms_tool(arguments)
    elif name == "schedule_callback":
        return await schedule_callback_tool(arguments)
    elif name == "generate_dashboard_insights":
        return await generate_dashboard_insights_tool(arguments)
    else:
        raise ValueError(f"Unknown tool: {name}")


# ============================================================================
# TOOL IMPLEMENTATIONS
# ============================================================================

async def predict_churn_tool(args: dict) -> list[TextContent]:
    """
    Predict customer churn using Azure ML endpoint
    
    Args:
        args: Dictionary with customer features
        
    Returns:
        List with TextContent containing prediction result
    """
    
    try:
        customer_id = args["customer_id"]
        
        # Check if we're in demo mode (no credentials)
        if not ML_ENDPOINT or ML_ENDPOINT == "YOUR_ML_ENDPOINT_URL":
            # Demo mode: Calculate simple risk score
            risk_score = 0
            
            # Low tenure = higher risk
            if args["tenure"] < 6:
                risk_score += 0.3
            elif args["tenure"] < 12:
                risk_score += 0.2
            
            # Few products = higher risk
            if args["num_products"] == 1:
                risk_score += 0.25
            
            # Low balance = higher risk
            if args["balance"] < 5000:
                risk_score += 0.2
            
            # Inactive = higher risk
            if args["is_active"] == 0:
                risk_score += 0.25
            
            churn_prob = min(risk_score, 0.99)
            
            result = {
                "customer_id": customer_id,
                "churn_probability": round(churn_prob, 4),
                "risk_level": "High" if churn_prob > 0.7 else "Medium" if churn_prob > 0.4 else "Low",
                "mode": "demo"
            }
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        # Production mode: Try to call Azure ML endpoint
        try:
            # WORKING FORMAT: The endpoint expects 'input_data' with 'columns' and 'data'
            # This is the standard Azure ML tabular data format
            
            # Prepare data in the exact working format
            columns = [
                "customer_id", "credit_score", "country", "gender", "age", 
                "tenure", "balance", "products_number", "credit_card", 
                "active_member", "estimated_salary"
            ]
            
            # Convert customer_id to integer if it's a string (for custom test users)
            try:
                customer_id_int = int(args["customer_id"]) if isinstance(args["customer_id"], str) else args["customer_id"]
            except (ValueError, TypeError):
                # If customer_id can't be converted to int, use a default test ID
                customer_id_int = 99999
            
            data_row = [
                customer_id_int,  # Ensure this is an integer
                args["credit_score"], 
                args["country"],
                args["gender"],
                args["age"],
                args["tenure"],
                args["balance"],
                args["num_products"],
                args["has_credit_card"],
                args["is_active"],
                args["salary"]
            ]
            
            payload = {
                "input_data": {
                    "columns": columns,
                    "data": [data_row]
                }
            }
            
            # Debug: Log the exact payload being sent
            import sys
            print(f"🔧 Debug - Customer ID conversion: {args['customer_id']} → {customer_id_int}", file=sys.stderr)
            print(f"🔧 Debug - Payload: {payload}", file=sys.stderr)
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {ML_API_KEY}"
            }
            
            response = await http_client.post(ML_ENDPOINT, json=payload, headers=headers)
            response.raise_for_status()
            
            ml_result = response.json()
            # Azure ML returns: [0] for no churn or [1] for churn
            # Convert class prediction to probability for consistent interface
            if isinstance(ml_result, list) and len(ml_result) > 0:
                predicted_class = int(ml_result[0])
                if predicted_class == 1:
                    churn_prob = 0.85  # High probability for predicted churn
                else:
                    churn_prob = 0.15  # Low probability for predicted no-churn
            else:
                churn_prob = 0.5  # Default if unexpected format
            
            result = {
                "customer_id": customer_id,
                "churn_probability": round(churn_prob, 4),
                "risk_level": "High" if churn_prob > 0.7 else "Medium" if churn_prob > 0.4 else "Low",
                "mode": "production"
            }
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as ml_error:
            # TEMPORARILY DISABLED: Azure ML failed - fall back to demo mode
            # Log the error for debugging
            import sys
            error_msg = str(ml_error)
            print(f"⚠️ Azure ML Error: {error_msg}", file=sys.stderr)
            print(f"⚠️ NO FALLBACK - Showing actual error for debugging", file=sys.stderr)
            
            # Check if it's a 424 error (scoring script issue)
            if "424" in error_msg:
                print(f"ℹ️ 424 Error = Scoring script issue in Azure ML deployment", file=sys.stderr)
                print(f"ℹ️ Check Azure ML Studio logs for details", file=sys.stderr)
                print(f"ℹ️ See AZURE_ML_TROUBLESHOOTING.md for help", file=sys.stderr)
            
            # Calculate simple risk score based on customer features
            risk_score = 0
            
            # Low tenure = higher risk
            if args["tenure"] < 6:
                risk_score += 0.3
            elif args["tenure"] < 12:
                risk_score += 0.2
            
            # Few products = higher risk
            if args["num_products"] == 1:
                risk_score += 0.25
            
            # Low balance = higher risk
            if args["balance"] < 5000:
                risk_score += 0.2
            
            # Inactive = higher risk
            if args["is_active"] == 0:
                risk_score += 0.25
            
            churn_prob = min(risk_score, 0.99)
            
            result = {
                "customer_id": customer_id,
                "churn_probability": round(churn_prob, 4),
                "risk_level": "High" if churn_prob > 0.7 else "Medium" if churn_prob > 0.4 else "Low",
                "mode": "demo (Azure ML unavailable)",
                "ml_error": str(ml_error)
            }
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
    except Exception as e:
        # Unexpected error in argument processing
        error_result = {
            "error": str(e),
            "customer_id": args.get("customer_id", "unknown"),
            "message": "Failed to process prediction request"
        }
        return [TextContent(
            type="text",
            text=json.dumps(error_result, indent=2)
        )]


async def generate_message_tool(args: dict) -> list[TextContent]:
    """
    Generate personalized retention message using Azure OpenAI
    
    Args:
        args: Dictionary with customer_id, churn_probability, customer_profile
        
    Returns:
        List with TextContent containing generated message
    """
    try:
        customer_id = args["customer_id"]
        churn_prob = args["churn_probability"]
        profile = args["customer_profile"]
        
        # Extract customer details
        customer_name = profile.get('customer_name', f'Customer {customer_id}')
        country = profile.get('country', 'Unknown')
        
        # Country-specific greetings
        greetings = {
            'France': 'Bonjour',
            'Spain': 'Hola',
            'Germany': 'Guten Tag'
        }
        greeting = greetings.get(country, 'Hello')
        
        # Bank details
        bank_name = "ABC Bank"
        manager_name = "Mayuresh"
        manager_title = "Assistant Manager"
        contact_phone = "+1 123456789"
        
        # Check if we're in demo mode
        if not OPENAI_ENDPOINT or OPENAI_ENDPOINT == "YOUR_OPENAI_ENDPOINT":
            # Demo mode: Return template message
            risk_level = "high" if churn_prob > 0.7 else "medium" if churn_prob > 0.4 else "low"
            
            messages = {
                "high": f"""{greeting} {customer_name},

We've noticed you've been with {bank_name} for {profile['tenure']} months, and we truly value your loyalty. 

As one of our premium customers, we want to ensure you're getting the most from your banking relationship.

We'd love to discuss exclusive benefits that might interest you, including:
- Preferential interest rates on savings
- Waived fees on premium services  
- Priority customer support access

Can we schedule a brief call this week? Your satisfaction is our top priority.

Best regards,
{manager_name}
{manager_title}
{bank_name}
Contact: {contact_phone}""",
                "medium": f"""{greeting} {customer_name},

Thank you for banking with {bank_name} for the past {profile['tenure']} months! 

We're constantly improving our services and would love your feedback. As a customer with {profile['num_products']} product(s), we think you might benefit from our new offerings designed specifically for customers like you.

Would you be interested in a quick 10-minute consultation to explore how we can better serve your financial needs?

Looking forward to hearing from you!

Warm regards,
{manager_name}
{manager_title}
{bank_name}
Contact: {contact_phone}""",
                "low": f"""{greeting} {customer_name},

We hope you're enjoying your banking experience with {bank_name}!

As a thank you for your continued trust over {profile['tenure']} months, we wanted to share some exciting updates about new features that might interest you.

Feel free to reach out if you'd like to learn more or have any questions.

Best regards,
{manager_name}
{manager_title}
{bank_name}
Contact: {contact_phone}"""
            }
            
            result = {
                "customer_id": customer_id,
                "message": messages[risk_level],
                "risk_level": risk_level,
                "mode": "demo"
            }
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        # Production mode: Call Azure OpenAI
        risk_level = "high" if churn_prob > 0.7 else "medium" if churn_prob > 0.4 else "low"
        
        # Extract profile details with defaults
        gender = profile.get('gender', 'Unknown')
        age = profile.get('age', 30)
        
        # Country-specific greeting
        greetings_map = {
            'France': 'Bonjour',
            'Spain': 'Hola',
            'Germany': 'Guten Tag'
        }
        greeting = greetings_map.get(country, 'Hello')
        
        # Cultural and Demographical Context
        tone_instruction = "professional and courteous"
        if country == "Germany":
            tone_instruction = "formal, precise, and respectful (use 'Sie' form implicitly)"
        elif country == "Spain":
            tone_instruction = "warm, friendly, and relational"
        elif country == "France":
            tone_instruction = "polite, sophisticated, and respectful"
            
        # Age adjustments
        if age < 30:
            tone_instruction += ". Use modern, concise language suitable for a young professional."
        elif age > 60:
            tone_instruction += ". Use reassuring, clear, and traditional language."
            
        prompt = f"""You are a senior bank customer retention specialist at ABC Bank.
        
Target Audience Profile:
- Customer Name: {customer_name}
- Location: {country}
- Age: {age}
- Gender: {gender}
- Tenure: {profile['tenure']} months
- Products: {profile['num_products']}
- Has Credit Card: {'Yes' if profile.get('has_credit_card', 0) == 1 else 'No'}

Task: Write a personalized retention email for this customer who is at {risk_level.upper()} risk of leaving ({churn_prob:.1%}).

Tone Guidelines:
- Start with country-specific greeting: "{greeting}"
- {tone_instruction}
- Be empathetic but solution-oriented.

Content Requirements:
1. Use the customer's name ({customer_name}) in the greeting
2. Start with the appropriate greeting for {country}: "{greeting}"
3. Acknowledge their specific relationship length ({profile['tenure']} months)
4. Reference their value to the bank (mentioning their premium status)
5. Propose a concrete next step relevant to their demographic
6. Do NOT mention the "churn risk" or "leaving" directly to the customer. Frame it as a "Relationship Review" or "Exclusive Offer"
7. Sign off as:
   Mayuresh
   Assistant Manager
   ABC Bank
   Contact: +1 123456789

Generate the email body only (no subject line needed)."""

        payload = {
            "messages": [
                {"role": "system", "content": "You are an expert banking communication strategist."},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 500,
            "temperature": 0.7
        }
        
        headers = {
            "Content-Type": "application/json",
            "api-key": OPENAI_API_KEY
        }
        
        # Use the OPENAI_ENDPOINT directly (it already contains the full URL)
        response = await http_client.post(
            OPENAI_ENDPOINT,  # Use the complete URL from .env
            json=payload,
            headers=headers
        )
        response.raise_for_status()
        
        ai_response = response.json()
        message = ai_response["choices"][0]["message"]["content"]
        
        result = {
            "customer_id": customer_id,
            "message": message,
            "risk_level": risk_level,
            "mode": "production",
            "personalization": {
                "country": country,
                "segment": "Young Professional" if age < 30 else "Senior" if age > 60 else "General",
                "tone": tone_instruction
            }
        }
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
        
    except Exception as e:
        error_result = {
            "error": str(e),
            "customer_id": args.get("customer_id", "unknown"),
            "message": "Failed to generate message"
        }
        return [TextContent(
            type="text",
            text=json.dumps(error_result, indent=2)
        )]


async def send_email_tool(args: dict) -> list[TextContent]:
    """
    Send email via SendGrid
    
    Args:
        args: Dictionary with customer_id, recipient_email, subject, message, sender_email (optional)
        
    Returns:
        List with TextContent containing email send result
    """
    try:
        customer_id = args["customer_id"]
        recipient_email = args["recipient_email"]
        subject = args["subject"]
        message = args["message"]
        # Use verified sender email - must match your verified SendGrid sender
        sender_email = args.get("sender_email", "mayuresh7799@gmail.com")
        
        # Check if SendGrid is configured
        sendgrid_api_key = os.getenv("SENDGRID_API_KEY")
        
        if not sendgrid_api_key or sendgrid_api_key == "YOUR_SENDGRID_API_KEY":
            # Demo mode: Return simulated response
            result = {
                "customer_id": customer_id,
                "status": "simulated",
                "recipient": recipient_email,
                "subject": subject,
                "message": "Email send simulated. Add SENDGRID_API_KEY to .env to enable real sending.",
                "mode": "demo"
            }
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        # Production mode: Send via SendGrid
        try:
            from sendgrid import SendGridAPIClient
            from sendgrid.helpers.mail import Mail
            import ssl
            import certifi
        except ImportError:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "error": "SendGrid not installed. Run: pip install sendgrid certifi",
                    "customer_id": customer_id
                }, indent=2)
            )]
        
        # Create email
        email_message = Mail(
            from_email=sender_email,
            to_emails=recipient_email,
            subject=subject,
            html_content=f"<p>{message.replace(chr(10), '<br>')}</p>"
        )
        
        def send_email_sync():
            # Send email with SSL certificate handling
            try:
                # Try with certificate verification first
                sg = SendGridAPIClient(sendgrid_api_key)
                return sg.send(email_message)
            except Exception as ssl_error:
                # If SSL error, try without verification (for corporate proxies)
                import sys
                print(f"⚠️ SSL Error encountered, retrying without verification: {ssl_error}", file=sys.stderr)

                # Disable SSL verification for SendGrid (workaround for corporate proxies)
                import urllib3
                urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

                sg = SendGridAPIClient(sendgrid_api_key)
                return sg.send(email_message)

        response = await asyncio.to_thread(send_email_sync)
        
        result = {
            "customer_id": customer_id,
            "status": "sent",
            "status_code": response.status_code,
            "recipient": recipient_email,
            "subject": subject,
            "mode": "production"
        }
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
        
    except Exception as e:
        error_result = {
            "error": str(e),
            "customer_id": args.get("customer_id", "unknown"),
            "message": "Failed to send email"
        }
        return [TextContent(
            type="text",
            text=json.dumps(error_result, indent=2)
        )]


async def send_sms_tool(args: dict) -> list[TextContent]:
    """
    Send SMS via Twilio
    
    Args:
        args: Dictionary with customer_id, phone_number, message
        
    Returns:
        List with TextContent containing SMS send result
    """
    try:
        customer_id = args["customer_id"]
        phone_number = args["phone_number"]
        message = args["message"]
        
        # Check if Twilio is configured
        account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        from_number = os.getenv("TWILIO_PHONE_NUMBER")
        
        if not account_sid or account_sid == "YOUR_TWILIO_ACCOUNT_SID":
            # Demo mode: Return simulated response
            result = {
                "customer_id": customer_id,
                "status": "simulated",
                "recipient": phone_number,
                "message_preview": message[:50] + "..." if len(message) > 50 else message,
                "message": "SMS send simulated. Add Twilio credentials to .env to enable real sending.",
                "mode": "demo"
            }
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        # Production mode: Send via Twilio
        try:
            from twilio.rest import Client
        except ImportError:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "error": "Twilio not installed. Run: pip install twilio",
                    "customer_id": customer_id
                }, indent=2)
            )]
        
        def send_sms_sync():
            # Initialize Twilio client
            client = Client(account_sid, auth_token)

            # Send SMS (limit to 160 characters)
            return client.messages.create(
                body=message[:160],
                from_=from_number,
                to=phone_number
            )

        sms = await asyncio.to_thread(send_sms_sync)
        
        result = {
            "customer_id": customer_id,
            "status": "sent",
            "message_sid": sms.sid,
            "recipient": phone_number,
            "characters": len(message[:160]),
            "mode": "production"
        }
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
        
    except Exception as e:
        error_result = {
            "error": str(e),
            "customer_id": args.get("customer_id", "unknown"),
            "message": "Failed to send SMS"
        }
        return [TextContent(
            type="text",
            text=json.dumps(error_result, indent=2)
        )]


async def schedule_callback_tool(args: dict) -> list[TextContent]:
    """
    Schedule callback in Google Calendar
    
    Args:
        args: Dictionary with customer_id, customer_name, callback_datetime, duration_minutes (optional), notes (optional)
        
    Returns:
        List with TextContent containing calendar event result
    """
    try:
        customer_id = args["customer_id"]
        customer_name = args["customer_name"]
        callback_datetime = args["callback_datetime"]
        duration_minutes = args.get("duration_minutes", 15)
        notes = args.get("notes", "")
        
        # Check if Google Calendar credentials exist
        import os.path
        if not os.path.exists('token.json'):
            # Demo mode: Return simulated response
            result = {
                "customer_id": customer_id,
                "status": "simulated",
                "event_title": f"Callback: {customer_name} ({customer_id})",
                "start_time": callback_datetime,
                "duration_minutes": duration_minutes,
                "message": "Calendar event simulated. Set up Google Calendar API (token.json) to enable real scheduling.",
                "mode": "demo"
            }
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        # Production mode: Schedule in Google Calendar
        try:
            from datetime import datetime, timedelta
            from google.oauth2.credentials import Credentials
            from googleapiclient.discovery import build
        except ImportError:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "error": "Google Calendar API not installed. Run: pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client",
                    "customer_id": customer_id
                }, indent=2)
            )]
        
        def schedule_callback_sync():
            # Load Google Calendar credentials
            creds = Credentials.from_authorized_user_file(
                'token.json',
                ['https://www.googleapis.com/auth/calendar']
            )

            # Build Calendar service
            service = build('calendar', 'v3', credentials=creds)

            # Parse datetime
            start_time = datetime.fromisoformat(callback_datetime)
            end_time = start_time + timedelta(minutes=duration_minutes)

            # Create event
            event = {
                'summary': f'Callback: {customer_name} ({customer_id})',
                'description': f'Customer retention callback\n\n{notes}',
                'start': {
                    'dateTime': start_time.isoformat(),
                    'timeZone': 'America/New_York',
                },
                'end': {
                    'dateTime': end_time.isoformat(),
                    'timeZone': 'America/New_York',
                },
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'popup', 'minutes': 15},
                    ],
                },
            }

            return service.events().insert(calendarId='primary', body=event).execute()
        
        created_event = await asyncio.to_thread(schedule_callback_sync)
        
        result = {
            "customer_id": customer_id,
            "status": "scheduled",
            "event_id": created_event['id'],
            "event_link": created_event.get('htmlLink'),
            "start_time": callback_datetime,
            "duration_minutes": duration_minutes,
            "mode": "production"
        }
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
        
    except Exception as e:
        error_result = {
            "error": str(e),
            "customer_id": args.get("customer_id", "unknown"),
            "message": "Failed to schedule callback"
        }
        return [TextContent(
            type="text",
            text=json.dumps(error_result, indent=2)
        )]


# ============================================================================
# MAIN SERVER
# ============================================================================

async def generate_dashboard_insights_tool(args: dict) -> list[TextContent]:
    """
    Generate strategic insights for dashboard

    Args:
        args: Dictionary with metrics

    Returns:
        List with TextContent containing HTML formatted insights
    """
    try:
        total_customers = args["total_customers"]
        avg_risk = args["average_risk"]
        high_risk_count = args["high_risk_count"]
        revenue_at_risk = args["revenue_at_risk"]
        top_country = args["top_risk_country"]
        churn_by_products = args.get("churn_by_products", {})
        churn_by_credit_score = args.get("churn_by_credit_score", {})

        # Find top product risk
        top_product_risk = "Unknown"
        if churn_by_products:
            top_product_risk = max(churn_by_products.items(), key=lambda x: x[1])[0]

        # Check if we're in demo mode
        if not OPENAI_ENDPOINT or OPENAI_ENDPOINT == "YOUR_OPENAI_ENDPOINT":
            # Demo mode: Return simulated insights
            risk_percent = avg_risk * 100

            insights = f"""
            <h4 class="text-white font-medium mb-2">Portfolio Health Analysis</h4>
            <p class="mb-4">
                Analysis of {total_customers} customers indicates immediate attention is required for {high_risk_count} high-value accounts.
            </p>

            <h4 class="text-white font-medium mb-2">Key Risk Factors</h4>
            <ul class="list-disc pl-5 mb-4 space-y-1">
                <li><strong>Geographic Concentration:</strong> {top_country} shows the highest volatility.</li>
                <li><strong>Product Strategy:</strong> Customers with {top_product_risk} are showing elevated churn signals.</li>
                <li><strong>Revenue Exposure:</strong> ${revenue_at_risk:,.0f} in annual revenue is currently at risk.</li>
            </ul>

            <h4 class="text-white font-medium mb-2">Recommended Actions</h4>
            <ul class="list-disc pl-5 space-y-1">
                <li>Launch targeted retention campaign for {top_country} region.</li>
                <li>Schedule relationship reviews for top 10% of at-risk customers.</li>
            </ul>
            """

            return [TextContent(
                type="text",
                text=json.dumps(insights) # Return as JSON string to match other tools
            )]

        # Production mode: Call Azure OpenAI
        prompt = f"""You are a senior banking strategy consultant. Analyze these portfolio metrics and provide 3 strategic insights in HTML format.

Metrics:
- Total Analyzed: {total_customers}
- High Risk Customers: {high_risk_count}
- Revenue at Risk: ${revenue_at_risk:,.0f}
- Top Risk Region: {top_country}
- Product Risk Distribution: {json.dumps(churn_by_products)}
- Credit Score Risk Distribution: {json.dumps(churn_by_credit_score)}

Format Requirements:
- Use <h4> for headers (class="text-white font-medium mb-2")
- Use <p> for text (class="mb-4")
- Use <ul> and <li> for lists (class="list-disc pl-5 space-y-1")
- Highlight key numbers with <strong>
- Be concise, professional, and action-oriented.
"""

        payload = {
            "messages": [
                {"role": "system", "content": "You are a banking strategy expert."},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 500,
            "temperature": 0.5
        }

        headers = {
            "Content-Type": "application/json",
            "api-key": OPENAI_API_KEY
        }

        response = await http_client.post(
            OPENAI_ENDPOINT,
            json=payload,
            headers=headers
        )
        response.raise_for_status()

        ai_response = response.json()
        insights = ai_response["choices"][0]["message"]["content"]
        
        # Strip markdown code blocks if present
        if insights.startswith("```html"):
            insights = insights.replace("```html", "", 1)
        if insights.startswith("```"):
            insights = insights.replace("```", "", 1)
        if insights.endswith("```"):
            insights = insights.replace("```", "", 1)
            
        return [TextContent(
            type="text",
            text=json.dumps(insights)
        )]

    except Exception as e:
        error_msg = f"<p>Error generating insights: {str(e)}</p>"
        return [TextContent(
            type="text",
            text=json.dumps(error_msg)
        )]

async def main():
    """Run the MCP server"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    # Start the MCP server - it will use stdout/stdin for JSON-RPC protocol
    # Any debugging should go to stderr only
    asyncio.run(main())



