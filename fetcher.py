"""
fetcher.py - Fetches recent tweets from @antirez via Twitter/X API (Option 1C) or RSS fallback.
"""

import os
import re
import logging
from datetime import datetime, timedelta, timezone
from dateutil import parser as date_parser
import requests
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("fetcher")

# RSS instances fallback list
NITTER_INSTANCES = [
    "https://nitter.net/antirez/rss",
    "https://nitter.poast.org/antirez/rss",
    "https://nitter.cz/antirez/rss",
]

def fetch_tweets_from_rss():
    """
    Fetch tweets from Nitter / RSS feeds.
    Returns raw item dicts.
    """
    import xml.etree.ElementTree as ET

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    for rss_url in NITTER_INSTANCES:
        try:
            logger.info(f"Attempting to fetch tweets from RSS: {rss_url}")
            res = requests.get(rss_url, headers=headers, timeout=10)
            if res.status_code == 200 and "<rss" in res.text:
                root = ET.fromstring(res.content)
                channel = root.find("channel")
                if channel is not None:
                    items = channel.findall("item")
                    logger.info(f"Successfully fetched {len(items)} items from {rss_url}")
                    return parse_rss_items(items)
        except Exception as e:
            logger.warning(f"Failed to fetch RSS from {rss_url}: {e}")

    logger.error("All RSS instances failed.")
    return []


def parse_rss_items(items):
    parsed = []
    for item in items:
        try:
            title = item.find("title").text if item.find("title") is not None else ""
            raw_link = item.find("link").text if item.find("link") is not None else ""
            pub_date_str = item.find("pubDate").text if item.find("pubDate") is not None else ""
            desc = item.find("description").text if item.find("description") is not None else ""

            # Normalize link to x.com
            x_link = raw_link.replace("nitter.net", "x.com").replace("nitter.poast.org", "x.com").replace("nitter.cz", "x.com").rstrip("#m")

            # Parse date
            dt = date_parser.parse(pub_date_str)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            else:
                dt = dt.astimezone(timezone.utc)

            # Parse description HTML for media & video detection
            soup = BeautifulSoup(desc, "html.parser")
            images = [img["src"] for img in soup.find_all("img") if "src" in img.attrs]
            videos = [v["src"] for v in soup.find_all("video") if "src" in v.attrs]

            has_video = len(videos) > 0 or any("amplify_video_thumb" in img or "ext_tw_video_thumb" in img for img in images)
            is_retweet = title.startswith("RT by @antirez") or "RT by @antirez" in title

            parsed.append({
                "text": title,
                "url": x_link,
                "created_at": dt,
                "has_video": has_video,
                "images": images,
                "videos": videos,
                "is_retweet": is_retweet,
            })
        except Exception as e:
            logger.warning(f"Error parsing RSS item: {e}")
            continue

    return parsed


def fetch_tweets_from_third_party_api(api_key):
    """
    Option 1C: Fetch tweets via Third-Party API (e.g., SocialData.tools or RapidAPI).
    """
    logger.info("Attempting to fetch tweets via Third-Party API (Option 1C)...")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json"
    }
    
    # Example SocialData.tools user tweets endpoint
    url = "https://api.socialdata.tools/twitter/user/antirez/tweets"
    try:
        res = requests.get(url, headers=headers, timeout=10)
        if res.status_code == 200:
            data = res.json()
            tweets = data.get("tweets", [])
            logger.info(f"Fetched {len(tweets)} tweets via SocialData API.")
            
            parsed = []
            for t in tweets:
                dt = date_parser.parse(t.get("created_at"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                else:
                    dt = dt.astimezone(timezone.utc)

                tweet_id = t.get("id_str") or t.get("id")
                x_link = f"https://x.com/antirez/status/{tweet_id}"
                
                # Check media for video
                media = t.get("extended_entities", {}).get("media", []) or t.get("entities", {}).get("media", [])
                has_video = any(m.get("type") in ["video", "animated_gif"] for m in media)
                
                video_urls = []
                for m in media:
                    if m.get("type") in ["video", "animated_gif"]:
                        variants = m.get("video_info", {}).get("variants", [])
                        mp4s = [v for v in variants if v.get("content_type") == "video/mp4"]
                        if mp4s:
                            mp4s.sort(key=lambda x: x.get("bitrate", 0), reverse=True)
                            video_urls.append(mp4s[0]["url"])

                parsed.append({
                    "text": t.get("full_text") or t.get("text", ""),
                    "url": x_link,
                    "created_at": dt,
                    "has_video": has_video,
                    "images": [m.get("media_url_https") for m in media if m.get("media_url_https")],
                    "videos": video_urls,
                    "is_retweet": t.get("full_text", "").startswith("RT @"),
                })
            return parsed
        else:
            logger.warning(f"Third-Party API returned status {res.status_code}. Falling back to RSS.")
    except Exception as e:
        logger.warning(f"Third-Party API error: {e}. Falling back to RSS.")

    return []


def get_recent_antirez_tweets(hours_lookback=24, api_key=None):
    """
    Main function to get tweets from @antirez in the last N hours.
    """
    tweets = []
    
    # Try Option 1C if API Key is provided
    if api_key:
        tweets = fetch_tweets_from_third_party_api(api_key)
        
    # Fallback to RSS if no tweets found or no API key provided
    if not tweets:
        tweets = fetch_tweets_from_rss()

    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=hours_lookback)

    recent_tweets = [t for t in tweets if t["created_at"] >= cutoff]
    logger.info(f"Total tweets fetched: {len(tweets)}. Tweets in the last {hours_lookback}h: {len(recent_tweets)}")

    return recent_tweets

if __name__ == "__main__":
    tweets = get_recent_antirez_tweets(hours_lookback=48)
    for i, t in enumerate(tweets, 1):
        print(f"\n--- Tweet #{i} ---")
        print(f"Date: {t['created_at'].strftime('%Y-%m-%d %H:%M:%S UTC')}")
        print(f"URL: {t['url']}")
        print(f"Video: {'YES 🎥' if t['has_video'] else 'No'}")
        print(f"Text: {t['text']}")
