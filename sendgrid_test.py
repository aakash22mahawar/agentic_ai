import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content
from dotenv import load_dotenv

# Load environment variables
load_dotenv(override=True)

SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")

# Define sender, recipient, and HTML content
from_email = Email("aakash22mahawar@gmail.com")       # must be verified in SendGrid
to_email = To("aakash.mahawar@keysight.com")          # your recipient
subject = "🔍 HTML Email Test via SendGrid (No .get())"
html_body = """
<!DOCTYPE html>
<html>
<head>
  <title>Test HTML Email</title>
  <style>
    body { font-family: Arial, sans-serif; line-height: 1.6; margin: 20px; color: #333; }
    h1 { color: #0056b3; text-align: center; }
    p { font-size: 16px; }
    ul { margin-top: 10px; }
  </style>
</head>
<body>
  <h1>HTML Email Rendering Test</h1>
  <p>This is a <strong>sample HTML email</strong> sent via <em>SendGrid</em> without using <code>.get()</code>.</p>
  <ul>
    <li>✅ Proper headings and styles</li>
    <li>✅ Bold and italic text</li>
    <li>✅ Lists and formatting</li>
  </ul>
  <p>If you see this formatted, HTML rendering works perfectly!</p>
</body>
</html>
"""

# Create email content
content = Content("text/html", html_body)
mail = Mail(from_email, to_email, subject, content)

# Send the email
try:
    sg = SendGridAPIClient(api_key=SENDGRID_API_KEY)
    response = sg.send(mail)
    print(f"✅ Email sent successfully! Status Code: {response.status_code}")
except Exception as e:
    print(f"❌ Error sending email: {e}")
