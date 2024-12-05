# URL Shortener with Analytics

A lightweight Flask web application that shortens long URLs using a base62 encoding algorithm. It records visitor analytics (IP, User Agent, Referrer) in SQLite and leverages Redis for caching redirects.

## Features

- Fast redirection with optional Redis caching (automatically falls back to SQLite if Redis is offline)
- Base62 encoding algorithm to map database auto-increment IDs to short paths
- Analytics logging (total redirects, referrer traffic sources, and detailed access log)
- Sleek and simple responsive user interface

## Setup

1. **Install dependencies**:
   ```bash
   pip install flask redis
   ```

2. **Run Redis** (Optional):
   Make sure a Redis instance is running locally on port `6379` for redirection caching. If Redis isn't running, the application will fallback to query SQLite directly.

3. **Start the application**:
   ```bash
   python app.py
   ```

4. **Access the application**:
   Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your web browser.
