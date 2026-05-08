import os
import smtplib
import requests
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

def fetch_rates():
    api_key = os.getenv("EXCHANGE_RATE_API_KEY", "")
    if not api_key or api_key == 'your_exchangerate_api_key_here':
        print("Invalid or missing Exchange Rate API Key. Using mock rates for demonstration.")
        return {"USD": 83.5, "EUR": 90.1, "GBP": 105.2}
    
    url = f"https://v6.exchangerate-api.com/v6/{api_key}/latest/INR"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        if "conversion_rates" in data:
            rates = data["conversion_rates"]
            # Convert INR-to-XXX relative back to XXX-to-INR
            return {
                "USD": 1 / rates.get("USD", 1),
                "EUR": 1 / rates.get("EUR", 1),
                "GBP": 1 / rates.get("GBP", 1)
            }
    else:
        print(f"Failed to fetch rates: {response.text}")
    return None

def send_daily_report():
    print("Fetching exchange rates...")
    rates = fetch_rates()
    if not rates:
        print("Could not retrieve rates to send.")
        return

    html_content = f"""
    <html>
        <body>
            <h2>Daily Exchange Rates to INR</h2>
            <table border="1" cellpadding="5" cellspacing="0">
                <tr><th>Currency</th><th>Rate (INR)</th></tr>
                <tr><td>USD</td><td>{rates['USD']:.2f}</td></tr>
                <tr><td>EUR</td><td>{rates['EUR']:.2f}</td></tr>
                <tr><td>GBP</td><td>{rates['GBP']:.2f}</td></tr>
            </table>
        </body>
    </html>
    """
    
    sender = os.getenv("GMAIL_USER")
    password = os.getenv("GMAIL_APP_PASSWORD")
    receiver = os.getenv("RECEIVER_EMAIL", sender)
    
    if not sender or not password or sender == 'your_email@gmail.com':
        print("SMTP credentials missing in .env. Skipping email sending.")
        print(html_content)
        return

    msg = EmailMessage()
    msg['Subject'] = 'Daily Exchange Rates Report'
    msg['From'] = sender
    msg['To'] = receiver
    msg.set_content("Please enable HTML to view this email.")
    msg.add_alternative(html_content, subtype='html')

    try:
        print("Sending email report...")
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender, password)
            server.send_message(msg)
        print("Exchange rate report sent successfully.")
    except Exception as e:
        print(f"Failed to send email: {e}")

if __name__ == "__main__":
    send_daily_report()
