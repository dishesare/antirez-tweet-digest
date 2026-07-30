"""
main.py - Main entrypoint for Antirez Tweet Digest Bot.
Can be executed locally or via GitHub Actions.
"""

import os
import sys
import argparse
import logging
from dotenv import load_dotenv

from fetcher import get_recent_antirez_tweets
from emailer import dispatch_email, generate_email_html

# Load .env file if available
load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("main")

def main():
    parser = argparse.ArgumentParser(description="Antirez Daily Tweet Digest Bot")
    parser.add_argument("--hours", type=int, default=int(os.getenv("HOURS_LOOKBACK", 24)), help="Hours lookback window (default: 24)")
    parser.add_argument("--dry-run", action="store_true", help="Fetch tweets and generate HTML preview without sending email")
    parser.add_argument("--skip-if-empty", action="store_true", help="Do not send email if there are no new tweets in window")
    args = parser.parse_args()

    logger.info("=== Starting Antirez Daily Tweet Digest Bot ===")
    logger.info(f"Lookback window: {args.hours} hours")

    # Fetch tweets
    twitter_api_key = os.getenv("TWITTER_API_KEY") or os.getenv("SOCIALDATA_API_KEY") or os.getenv("RAPIDAPI_KEY")
    tweets = get_recent_antirez_tweets(hours_lookback=args.hours, api_key=twitter_api_key)

    if not tweets and args.skip_if_empty:
        logger.info("No new tweets found and --skip-if-empty is set. Exiting without sending email.")
        return

    # Check dry-run mode
    if args.dry_run:
        logger.info("DRY-RUN mode enabled. Generating digest preview file...")
        html = generate_email_html(tweets)
        preview_filename = "antirez_digest_preview.html"
        with open(preview_filename, "w", encoding="utf-8") as f:
            f.write(html)
        logger.info(f"Preview saved to {preview_filename}. Total tweets: {len(tweets)}")
        return

    # Config dict for emailer
    config = {
        "TO_EMAIL": os.getenv("TO_EMAIL"),
        "FROM_EMAIL": os.getenv("FROM_EMAIL"),
        "RESEND_API_KEY": os.getenv("RESEND_API_KEY"),
        "SMTP_SERVER": os.getenv("SMTP_SERVER", "smtp.gmail.com"),
        "SMTP_PORT": os.getenv("SMTP_PORT", "587"),
        "SMTP_USERNAME": os.getenv("SMTP_USERNAME"),
        "SMTP_PASSWORD": os.getenv("SMTP_PASSWORD"),
    }

    if not config["TO_EMAIL"]:
        logger.error("TO_EMAIL environment variable is missing! Please configure TO_EMAIL in .env or GitHub Secrets.")
        sys.exit(1)

    success = dispatch_email(tweets, config)
    if success:
        logger.info("=== Digest Bot Finished Successfully ===")
    else:
        logger.error("=== Digest Bot Failed to Send Email ===")
        sys.exit(1)

if __name__ == "__main__":
    main()
