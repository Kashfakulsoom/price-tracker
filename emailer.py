import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

def send_price_alert(to_email, product_title, current_price, threshold_price, product_url, site):
    subject = f"🎉 Price Drop Alert! {product_title[:50]}..."

    body = f"""
Hello!

Great news! A product you're tracking has dropped below your target price.

📦 Product: {product_title}
🛒 Site: {site}
💰 Current Price: ₹{current_price:,.2f}
🎯 Your Target: ₹{threshold_price:,.2f}
💸 You Save: ₹{threshold_price - current_price:,.2f}

🔗 Buy Now: {product_url}

This alert was sent by your Price Tracker app.
    """

    msg = MIMEMultipart()
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)
        print(f"✅ Alert email sent to {to_email}")
        return True
    except Exception as e:
        print(f"❌ Email error: {e}")
        return False