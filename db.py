import sqlite3

DB_PATH = "urls.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Mapping table: ID will be encoded to generate the short code
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_url TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Detailed analytics logging
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS clicks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url_id INTEGER NOT NULL,
                click_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT,
                user_agent TEXT,
                referrer TEXT,
                FOREIGN KEY (url_id) REFERENCES urls(id)
            )
        """)
        conn.commit()

def save_url(original_url):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO urls (original_url) VALUES (?)", (original_url,))
        conn.commit()
        return cursor.lastrowid

def get_url(url_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT original_url FROM urls WHERE id = ?", (url_id,))
        row = cursor.fetchone()
        return row[0] if row else None

def log_click(url_id, ip, ua, referrer):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO clicks (url_id, ip_address, user_agent, referrer)
            VALUES (?, ?, ?, ?)
        """, (url_id, ip, ua, referrer))
        conn.commit()

def get_analytics(url_id):
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT original_url, created_at FROM urls WHERE id = ?", (url_id,))
        url_row = cursor.fetchone()
        if not url_row:
            return None
            
        cursor.execute("""
            SELECT click_time, ip_address, user_agent, referrer 
            FROM clicks 
            WHERE url_id = ? 
            ORDER BY click_time DESC
        """, (url_id,))
        clicks = [dict(row) for row in cursor.fetchall()]
        
        cursor.execute("""
            SELECT referrer, COUNT(*) as count 
            FROM clicks 
            WHERE url_id = ? 
            GROUP BY referrer 
            ORDER BY count DESC
        """, (url_id,))
        referrers = [dict(row) for row in cursor.fetchall()]
        
        return {
            "original_url": url_row["original_url"],
            "created_at": url_row["created_at"],
            "total_clicks": len(clicks),
            "clicks": clicks,
            "referrers": referrers
        }
