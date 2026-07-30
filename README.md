# ⚡ @antirez Daily Tweet Digest Bot

An automated Python bot that fetches tweets posted by **Salvatore Sanfilippo (@antirez)** in the last 24 hours (including video/media detection) and emails a daily digest every morning at **9:00 AM UTC** using **GitHub Actions**.

---

## 🌟 Features

* 📩 **Daily Automated Emails**: Received directly in your inbox every day at 09:00 AM.
* 🎥 **Video & Media Detection**: Highlights tweets containing attached videos or media.
* 🔌 **Option 1C & RSS Fallback**: Supports Third-Party APIs (SocialData, RapidAPI, Apify) via `TWITTER_API_KEY`, with zero-config RSS fallback so it works out of the box.
* 🚀 **GitHub Actions Ready**: 100% free, cloud-hosted daily execution without needing a running server or computer.
* 🎨 **Sleek HTML Template**: Modern dark-themed email layout with direct buttons to view each tweet on X.com.
* 🧪 **Dry-Run & Preview**: Test locally anytime without sending real emails.

---

## 🛠️ Project Structure

```
.
├── .github/workflows/
│   └── daily_antirez_tweets.yml  # GitHub Actions schedule (09:00 AM UTC)
├── fetcher.py                     # Fetches tweets (Option 1C & RSS)
├── emailer.py                     # Generates HTML email & handles SMTP / Resend API
├── main.py                        # Orchestrator & CLI entrypoint
├── test_bot.py                    # Automated test suite
├── requirements.txt               # Dependencies
├── .env.example                   # Environment variable template
└── README.md                      # Documentation
```

---

## 🚀 Step 1: Local Setup & Testing

1. **Clone & Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Generate a Local Preview (Dry-Run)**:
   ```bash
   python main.py --dry-run --hours 48
   ```
   This will fetch recent tweets from `@antirez` and generate an `antirez_digest_preview.html` file that you can open in any browser.

3. **Test with local `.env` file**:
   Copy `.env.example` to `.env` and fill in your email credentials:
   ```bash
   cp .env.example .env
   ```

---

## ☁️ Step 2: GitHub Actions Deployment

### 1. Push code to your GitHub Repository
```bash
git init
git add .
git commit -m "Initial commit of antirez daily tweet digest bot"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/antirez-tweet-digest.git
git push -u origin main
```

### 2. Configure GitHub Repository Secrets
Go to your GitHub repository -> **Settings** -> **Secrets and variables** -> **Actions** -> click **New repository secret** and add:

#### Required:
* **`TO_EMAIL`**: Your email address (where you want to receive the daily digest).

#### Email Credentials (Choose Option A or Option B):
* **Option A: Gmail / Standard SMTP (Recommended)**
  * `SMTP_SERVER`: `smtp.gmail.com`
  * `SMTP_PORT`: `587`
  * `SMTP_USERNAME`: `your_email@gmail.com`
  * `SMTP_PASSWORD`: Your Gmail **App Password** (Create at [Google App Passwords](https://myaccount.google.com/apppasswords))
* **Option B: Resend API (Alternative)**
  * `RESEND_API_KEY`: `re_xxxxxxxxx` (Get a free key at [Resend.com](https://resend.com))
  * `FROM_EMAIL`: `Antirez Digest <onboarding@resend.dev>`

#### Optional (Option 1C API Key):
* **`TWITTER_API_KEY`**: Your API key if using SocialData.tools / RapidAPI. *(If left blank, the bot automatically uses the RSS fallback mechanism!)*

---

## 🧪 Step 3: Test on GitHub Actions

1. Go to the **Actions** tab in your GitHub repository.
2. Select **Daily @antirez Tweet Digest**.
3. Click **Run workflow** -> **Run workflow** (Manual trigger).
4. Check your inbox! 📩

Every morning at **09:00 AM UTC**, GitHub Actions will automatically execute this workflow and email you the latest `@antirez` tweets!
