#  Python Automation Suite

A powerful, all-in-one Python automation suite designed to handle background tasks seamlessly. This repository contains three independent automation tools managed by a single orchestrator script. 

Whether you need API interactions, file system monitoring, or automated web scraping, this suite handles it efficiently using time-based scheduling and event-driven architecture.

##  Features

### 1.  Exchange Rate Reporter (`report_bot.py`)
- **What it does:** Automatically fetches daily exchange rates (USD/INR, EUR/INR, GBP/INR) and emails you a formatted HTML report.
- **Technologies:** `requests`, `smtplib`, `APScheduler`
- **Schedule:** Runs every day at **08:00 AM**.

### 2.  Automated File Watcher (`file_watcher.py`)
- **What it does:** Silently monitors the `incoming/` directory. When a new `.csv` file is dropped in, it processes the numeric data to find the mean, max, min, and item count.
- **Technologies:** `watchdog`, `pandas`, `sqlite3`
- **Schedule:** Event-driven (Reacts instantly to new file creations).

### 3.  Hacker News Scraper Alert (`scrape_alert.py`)
- **What it does:** Scrapes Hacker News for the Top 10 headlines. It caches previous results locally and only alerts you when *new* headlines appear.
- **Technologies:** `BeautifulSoup`, `requests`, `sqlite3`
- **Schedule:** Runs every **60 minutes**.

---

##  Quick Start Guide

### 1. Requirements
Ensure you have Python 3 installed. It is recommended to use a virtual environment.

```bash
python3 -m venv venv
source venv/bin/activate
```

Install the required Python dependencies:
```bash
pip install apscheduler watchdog pandas beautifulsoup4 requests python-dotenv
```

### 2. Setup Configuration
A `.env` file must be created at the root of the project to hold your credentials securely.

Create `.env` and configure your API and Email credentials:
```env
EXCHANGE_RATE_API_KEY=your_free_api_key_from_exchangerate-api.com
GMAIL_USER=your_email@gmail.com
GMAIL_APP_PASSWORD=your_gmail_app_password
RECEIVER_EMAIL=recipient_email@gmail.com
```

**Need help with credentials?**
- **ExchangeRate-API:** Get a free API key at [exchangerate-api.com](https://www.exchangerate-api.com/).
- **Gmail App Passwords:** To send emails, you must use a [Google App Password](https://myaccount.google.com/apppasswords), NOT your standard account password.

### 3. Run the Suite
Start the central orchestrator script, which will launch the file watcher and initialize all scheduled jobs:

```bash
python main.py
```

*Note: Upon startup, the script will immediately run an initial news scrape and send the first daily exchange rate email so you can verify that everything is working instantly, before settling into its normal 60-minute and 8:00 AM routines.*

### 4. Test the File Watcher
While the script is running, try dropping any `.csv` file containing numeric columns into the `/incoming` directory. You will immediately see the summary pop up in your console, and the data will be logged to `logs.db`.

---

## Database
All scraping history and file analysis summaries are automatically saved in a local SQLite database named `logs.db` located in the root folder. You can use tools like DBeaver or SQLite Browser to inspect the saved data.
