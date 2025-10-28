from typing import Dict
import sendgrid
from sendgrid.helpers.mail import Email, Mail, Content, To
from agents import Agent, function_tool
from agents.extensions.models.litellm_model import LitellmModel
from dotenv import load_dotenv
import os

load_dotenv(override=True)
grok_api_key = os.getenv("GROK_API_KEY")
sendgrid_api_key = os.getenv("SENDGRID_API_KEY")

@function_tool
def send_email(subject: str, html_body: str) -> Dict[str, str]:
    """ Send an email with the given subject and HTML body """
    sg = sendgrid.SendGridAPIClient(api_key=sendgrid_api_key)
    from_email = Email("aakash22mahawar@gmail.com")  # Change to your verified sender
    to_email = To("aakash.mahawar@keysight.com")  # Change to your recipient
    content = Content("text/html", html_body)
    mail = Mail(from_email, to_email, subject, content)
     # ✅ use high-level send()
    response = sg.send(mail) 
    print("Email response:", response.status_code)
    #print("Response headers:", response.headers)
    return {"status": "success" if response.status_code == 202 else "failed"}

INSTRUCTIONS = """You are able to send a nicely formatted HTML email based on a detailed report.
You will be provided with a detailed report. You should use your tool to send one email, providing the 
report converted into clean, well presented HTML with an appropriate subject line."""

email_agent = Agent(
    name="Email agent",
    instructions=INSTRUCTIONS,
    tools=[send_email],
    model=LitellmModel(model="xai/grok-4-fast", api_key=grok_api_key),
)
