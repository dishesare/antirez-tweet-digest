"""
test_bot.py - Tests for fetching, filtering, and formatting digest emails.
"""

import os
import unittest
from datetime import datetime, timedelta, timezone

from fetcher import get_recent_antirez_tweets
from emailer import generate_email_html

class TestAntirezDigestBot(unittest.TestCase):

    def test_rss_fetcher(self):
        """Test that fetching tweets from RSS returns structured items."""
        tweets = get_recent_antirez_tweets(hours_lookback=168)  # 7 days
        self.assertIsInstance(tweets, list)
        if tweets:
            t = tweets[0]
            self.assertIn("text", t)
            self.assertIn("url", t)
            self.assertIn("created_at", t)
            self.assertIn("has_video", t)
            self.assertTrue(t["url"].startswith("https://x.com/antirez/status/"))

    def test_html_template_generation(self):
        """Test HTML email layout rendering with sample tweets."""
        sample_tweets = [
            {
                "text": "Sample tweet with video update for LLM inference",
                "url": "https://x.com/antirez/status/123456789",
                "created_at": datetime.now(timezone.utc),
                "has_video": True
            },
            {
                "text": "Sample tweet about Redis memory optimizations",
                "url": "https://x.com/antirez/status/987654321",
                "created_at": datetime.now(timezone.utc) - timedelta(hours=5),
                "has_video": False
            }
        ]
        html = generate_email_html(sample_tweets)
        self.assertIn("@antirez Daily Digest", html)
        self.assertIn("2 New Tweets", html)
        self.assertIn("Contains Video / Media", html)
        self.assertIn("Sample tweet about Redis memory optimizations", html)

    def test_empty_html_generation(self):
        """Test HTML rendering when 0 tweets are found."""
        html = generate_email_html([])
        self.assertIn("0 New Tweets Today", html)
        self.assertIn("No new tweets in the last 24 hours", html)

if __name__ == "__main__":
    unittest.main()
