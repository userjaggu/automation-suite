import os
import time
from dotenv import load_dotenv
from apscheduler.schedulers.background import BackgroundScheduler

# Import functions from scripts
from report_bot import send_daily_report
from scrape_alert import check_hacker_news
from file_watcher import start_watcher

def main():
    # Load env variables globally
    load_dotenv()

    # Pre-create incoming directory
    if not os.path.exists('incoming'):
        os.makedirs('incoming')

    print("=== Starting Python Automation Suite ===")
    
    # 1. Initialize APScheduler for time-based jobs
    scheduler = BackgroundScheduler()
    
    # Schedule Script 1: Exchange Rate Report Bot (Daily at 8 AM)
    scheduler.add_job(send_daily_report, 'cron', hour=8, minute=0)
    print("[Scheduler] -> Added 'report_bot' (Daily @ 08:00 AM)")
    
    # Schedule Script 3: Scrape Alert (Every 60 minutes)
    scheduler.add_job(check_hacker_news, 'interval', minutes=60)
    print("[Scheduler] -> Added 'scrape_alert' (Every 60 minutes)")
    
    # Run both immediately on startup so you can test them right away
    scheduler.add_job(check_hacker_news, 'date')
    scheduler.add_job(send_daily_report, 'date')
    print("[Scheduler] -> Running initial scrape and email report immediately...")

    # Start the scheduler
    scheduler.start()

    # 2. Start Script 2: File Watcher (Runs continuously natively)
    print("[Watcher]   -> Starting 'file_watcher' on directory 'incoming/'")
    observer = start_watcher('incoming')

    try:
        # Keep main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping Automation Suite...")
        scheduler.shutdown()
        observer.stop()
    observer.join()
    print("Clean exit.")

if __name__ == "__main__":
    main()
