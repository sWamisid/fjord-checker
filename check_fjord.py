"""
Fjord Weekend Availability Checker
"""
import os, smtplib, requests
from bs4 import BeautifulSoup
from email.mime.text import MIMEText
from datetime import datetime

GMAIL_ADDRESS = os.environ["GMAIL_ADDRESS"]
GMAIL_APP_PASSWORD = os.environ["GMAIL_APP_PASSWORD"]
NOTIFY_EMAIL = os.environ.get("NOTIFY_EMAIL", GMAIL_ADDRESS)
FJORD_URL = "https://fjord.try.be/items/69aaee77fa12e102aa02bd13/shared-session"
WEEKEND_DAYS = {"Su", "Sa"}

def fetch_calendar():
    resp = requests.get(FJORD_URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    resp.raise_for_status()
    return resp.text

def find_weekend_availability(html):
    soup = BeautifulSoup(html, "html.parser")
    available = []
    for table in soup.find_all("table"):
        headers = [th.get_text(strip=True) for th in table.find_all("th")]
        if not headers:
            continue
        weekend_indices = [i for i, h in enumerate(headers) if h in WEEKEND_DAYS]
        if not weekend_indices:
            continue
        for row in table.find_all("tr")[1:]:
            cells = row.find_all("td")
            for idx in weekend_indices:
                if idx < len(cells):
                    text = cells[idx].get_text(strip=True)
                    if text and text != "-" and text.isdigit():
                        available.append(f"{headers[idx]} {text}")
    return available

def send_email(available_slots):
    slots_text = "\n".join(f"  • {s}" for s in available_slots)
    body = f"🧖 Fjord Weekend Spot Available!\n\n{slots_text}\n\nBook: {FJORD_URL}"
    msg = MIMEText(body)
    msg["Subject"] = f"🧖 Fjord Weekend Available – {len(available_slots)} slot(s) open!"
    msg["From"] = GMAIL_ADDRESS
    msg["To"] = NOTIFY_EMAIL
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
        server.sendmail(GMAIL_ADDRESS, NOTIFY_EMAIL, msg.as_string())

def main():
    print(f"[{datetime.now()}] Checking Fjord...")
    html = fetch_calendar()
    available = find_weekend_availability(html)
    if available:
        print(f"Found: {available}")
        send_email(available)
    else:
        print("No weekend availability.")

if __name__ == "__main__":
    main()
