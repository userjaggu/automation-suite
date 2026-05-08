import os
import sqlite3
import pandas as pd
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

DB_NAME = 'logs.db'

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS file_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            column_name TEXT,
            mean REAL,
            max_val REAL,
            min_val REAL,
            count INTEGER,
            processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def process_csv(filepath):
    filename = os.path.basename(filepath)
    print(f"\n[Watcher] Processing new CSV: {filename}")
    try:
        # Short delay to ensure file write is fully completed
        import time
        time.sleep(1)
        
        df = pd.read_csv(filepath)
        numeric_df = df.select_dtypes(include='number')
        
        if numeric_df.empty:
            print(f"No numeric columns found in {filename}.")
            return
        
        results = []
        for col in numeric_df.columns:
            mean_val = float(numeric_df[col].mean())
            max_val = float(numeric_df[col].max())
            min_val = float(numeric_df[col].min())
            count_val = int(numeric_df[col].count())
            results.append((filename, col, mean_val, max_val, min_val, count_val))
        
        # Insert into SQLite
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.executemany('''
            INSERT INTO file_stats (filename, column_name, mean, max_val, min_val, count)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', results)
        conn.commit()
        conn.close()
        
        # Display formatted output
        print(f"--- Summary for {filename} ---")
        for r in results:
            print(f"Column: {r[1]:<15} | Count: {r[5]:<5} | Mean: {r[2]:<8.2f} | Min: {r[4]:<8.2f} | Max: {r[3]:<8.2f}")
        print("-------------------------------")
        
    except Exception as e:
        print(f"Error processing {filepath}: {e}")

class CSVHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory and event.src_path.lower().endswith('.csv'):
            process_csv(event.src_path)

def start_watcher(path='incoming'):
    init_db()
    if not os.path.exists(path):
        os.makedirs(path)
        print(f"Created watch directory: {path}/")
        
    event_handler = CSVHandler()
    observer = Observer()
    observer.schedule(event_handler, path, recursive=False)
    observer.start()
    return observer

if __name__ == "__main__":
    observer = start_watcher()
    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
