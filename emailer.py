"""
emailer.py - Formats HTML email template and dispatches emails via SMTP or Resend API.
"""

import os
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timezone
import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("emailer")

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>@antirez Daily Digest</title>
  <style>
    body {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
      background-color: #0f172a;
      color: #f8fafc;
      margin: 0;
      padding: 0;
      -webkit-font-smoothing: antialiased;
    }
    .wrapper {
      max-width: 640px;
      margin: 0 auto;
      padding: 24px 16px;
    }
    .header {
      background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
      border: 1px solid #334155;
      border-radius: 16px;
      padding: 28px 24px;
      text-align: center;
      margin-bottom: 24px;
      box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
    }
    .header h1 {
      margin: 0;
      font-size: 24px;
      font-weight: 700;
      color: #38bdf8;
      letter-spacing: -0.5px;
    }
    .header p {
      margin: 8px 0 0 0;
      color: #94a3b8;
      font-size: 14px;
    }
    .badge {
      display: inline-block;
      background: rgba(56, 189, 248, 0.15);
      color: #38bdf8;
      border: 1px solid rgba(56, 189, 248, 0.3);
      padding: 4px 12px;
      border-radius: 20px;
      font-size: 13px;
      font-weight: 600;
      margin-top: 12px;
    }
    .tweet-card {
      background-color: #1e293b;
      border: 1px solid #334155;
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 16px;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }
    .tweet-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;
      font-size: 13px;
      color: #94a3b8;
    }
    .tweet-author {
      font-weight: 600;
      color: #f8fafc;
    }
    .tweet-date {
      color: #64748b;
    }
    .tweet-body {
      font-size: 15px;
      line-height: 1.6;
      color: #e2e8f0;
      white-space: pre-wrap;
      word-break: break-word;
      margin-bottom: 16px;
    }
    .video-tag {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: rgba(239, 68, 68, 0.15);
      color: #f87171;
      border: 1px solid rgba(239, 68, 68, 0.3);
      padding: 4px 10px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 600;
      margin-bottom: 12px;
    }
    .btn {
      display: inline-block;
      background-color: #0284c7;
      color: #ffffff !important;
      text-decoration: none;
      font-size: 13px;
      font-weight: 600;
      padding: 8px 16px;
      border-radius: 8px;
      transition: background-color 0.2s;
    }
    .btn:hover {
      background-color: #0369a1;
    }
    .empty-state {
      background-color: #1e293b;
      border: 1px dashed #334155;
      border-radius: 12px;
      padding: 36px 20px;
      text-align: center;
      color: #94a3b8;
    }
    .empty-state h3 {
      margin: 0 0 8px 0;
      color: #f8fafc;
    }
    .footer {
      text-align: center;
      margin-top: 32px;
      padding-top: 16px;
      border-top: 1px solid #1e293b;
      font-size: 12px;
      color: #64748b;
    }
    .footer a {
      color: #38bdf8;
      text-decoration: none;
    }
  </style>
</head>
<body>
  <div class="wrapper">
    <div class="header">
      <h1>⚡ @antirez Daily Digest</h1>
      <p>Latest updates & thoughts from Salvatore Sanfilippo</p>
      <div class="badge">
        {% if tweets|length > 0 %}
          {{ tweets|length }} New Tweet{% if tweets|length > 1 %}s{% endif %} (Last 24 Hours)
        {% else %}
          0 New Tweets Today
        {% endif %}
      </div>
    </div>

    {% if tweets|length > 0 %}
      {% for tweet in tweets %}
        <div class="tweet-card">
          <div class="tweet-header">
            <span class="tweet-author">@antirez</span>
            <span class="tweet-date">{{ tweet.created_at.strftime('%b %d, %Y • %H:%M UTC') }}</span>
          </div>
          {% if tweet.has_video %}
            <div class="video-tag">🎥 Contains Video / Media</div>
          {% endif %}
          <div class="tweet-body">{{ tweet.text }}</div>
          <a href="{{ tweet.url }}" target="_blank" class="btn">View Tweet on X.com →</a>
        </div>
      {% endfor %}
    {% else %}
      <div class="empty-state">
        <h3>No new tweets in the last 24 hours</h3>
        <p>Salvatore (@antirez) hasn't posted any new tweets today. Check back tomorrow!</p>
      </div>
    {% endif %}

    <div class="footer">
      Generated automatically by <a href="https://github.com" target="_blank">Antirez Tweet Digest Bot</a> • {{ date_str }}
    </div>
  </div>
</body>
</html>
"""

def generate_email_html(tweets):
    from jinja2 import Template
    tmpl = Template(HTML_TEMPLATE)
    now_str = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    return tmpl.render(tweets=tweets, date_str=now_str)


def send_email_via_resend(api_key, from_email, to_email, subject, html_content):
    """Send email via Resend API."""
    logger.info("Sending email via Resend API...")
    url = "https://api.resend.com/emails"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "from": from_email or "Antirez Digest <onboarding@resend.dev>",
        "to": [to_email],
        "subject": subject,
        "html": html_content
    }
    res = requests.post(url, headers=headers, json=payload, timeout=15)
    if res.status_code in [200, 201]:
        logger.info(f"Email successfully sent to {to_email} via Resend! ID: {res.json().get('id')}")
        return True
    else:
        logger.error(f"Resend API error: {res.status_code} - {res.text}")
        return False


def send_email_via_smtp(server_host, port, username, password, to_email, subject, html_content):
    """Send email via standard SMTP (e.g. Gmail)."""
    logger.info(f"Sending email via SMTP ({server_host}:{port})...")
    
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"Antirez Digest <{username}>"
    msg["To"] = to_email

    html_part = MIMEText(html_content, "html")
    msg.attach(html_part)

    try:
        if port == 465:
            with smtplib.SMTP_SSL(server_host, port, timeout=15) as server:
                server.login(username, password)
                server.sendmail(username, [to_email], msg.as_string())
        else:
            with smtplib.SMTP(server_host, port, timeout=15) as server:
                server.starttls()
                server.login(username, password)
                server.sendmail(username, [to_email], msg.as_string())
                
        logger.info(f"Email successfully sent to {to_email} via SMTP!")
        return True
    except Exception as e:
        logger.error(f"Failed to send email via SMTP: {e}")
        return False


def dispatch_email(tweets, config):
    """
    Main function to format and send the digest email according to config environment variables.
    """
    to_email = config.get("TO_EMAIL")
    if not to_email:
        logger.warning("TO_EMAIL is not set. Skipping email dispatch.")
        return False

    tweet_count = len(tweets)
    subject = f"⚡ @antirez Daily Digest ({tweet_count} new tweet{'s' if tweet_count != 1 else ''})"
    if tweet_count == 0:
        subject = "⚡ @antirez Daily Digest (No new tweets today)"

    html_content = generate_email_html(tweets)

    # 1. Try Resend API if API Key provided
    resend_key = config.get("RESEND_API_KEY")
    if resend_key:
        return send_email_via_resend(
            api_key=resend_key,
            from_email=config.get("FROM_EMAIL"),
            to_email=to_email,
            subject=subject,
            html_content=html_content
        )

    # 2. Try SMTP if credentials provided
    smtp_server = config.get("SMTP_SERVER") or "smtp.gmail.com"
    raw_port = config.get("SMTP_PORT") or "587"
    try:
        smtp_port = int(raw_port)
    except ValueError:
        smtp_port = 587

    smtp_user = config.get("SMTP_USERNAME")
    smtp_pass = config.get("SMTP_PASSWORD")

    if smtp_user and smtp_pass:
        return send_email_via_smtp(
            server_host=smtp_server,
            port=smtp_port,
            username=smtp_user,
            password=smtp_pass,
            to_email=to_email,
            subject=subject,
            html_content=html_content
        )

    logger.error("No valid email credentials provided (neither RESEND_API_KEY nor SMTP_USERNAME/PASSWORD).")
    return False

if __name__ == "__main__":
    # Test HTML generation
    mock_tweets = [
        {
            "text": "Fable - Sol loops found another 23% memory reduction in the already very optimized sorted set PR.",
            "url": "https://x.com/antirez/status/2082433343371591909",
            "created_at": datetime.now(timezone.utc),
            "has_video": False
        },
        {
            "text": "Testing video demo of local LLM inference.",
            "url": "https://x.com/antirez/status/2082136334160818528",
            "created_at": datetime.now(timezone.utc),
            "has_video": True
        }
    ]
    html = generate_email_html(mock_tweets)
    with open("preview.html", "w") as f:
        f.write(html)
    print("Generated preview.html successfully!")
