import sqlite3
import requests
from bs4 import BeautifulSoup

DB_NAME = 'logs.db'

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS headlines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT UNIQUE,
            url TEXT,
            scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def check_hacker_news():
    print("Checking Hacker News for new headlines...")
    init_db()
    try:
        response = requests.get('https://news.ycombinator.com/')
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract top 10 items
        title_spans = soup.find_all('span', class_='titleline', limit=10)
        
        new_headlines = []
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        for span in title_spans:
            a_tag = span.find('a')
            if a_tag:
                title = a_tag.text.strip()
                url = a_tag['href']
                
                # Check if it was previously scraped
                cursor.execute("SELECT 1 FROM headlines WHERE title=?", (title,))
                if not cursor.fetchone():
                    new_headlines.append((title, url))
                    cursor.execute("INSERT INTO headlines (title, url) VALUES (?, ?)", (title, url))
        
        conn.commit()
        conn.close()
        
        if new_headlines:
            print(f"\n[ALERT] Found {len(new_headlines)} new headline(s)!")
            for idx, item in enumerate(new_headlines, start=1):
                print(f" {idx}. {item[0]}\n    Link: {item[1]}")
            print()
        else:
            print("No new headlines found at this time.\n")
            
    except Exception as e:
        print(f"Failed to scrape Hacker News: {e}")

if __name__ == "__main__":
    check_hacker_news()
