from flask import Flask, request, jsonify, render_template, redirect
import redis
import db
import shortener

app = Flask(__name__)

# Initialize SQLite database schema
db.init_db()

# Initialize Redis client (optional/graceful fallback)
try:
    redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
    redis_client.ping()
except Exception:
    redis_client = None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/shorten', methods=['POST'])
def shorten():
    data = request.get_json() or {}
    original_url = data.get('url')
    
    if not original_url:
        return jsonify({"error": "URL parameter is required"}), 400
        
    # Save URL in SQLite and retrieve inserted row ID
    url_id = db.save_url(original_url)
    
    # Encode ID to base62 string key
    short_code = shortener.encode(url_id)
    
    # Cache URL mapping in Redis if available
    if redis_client:
        try:
            redis_client.setex(f"url:{short_code}", 86400, original_url)
        except Exception:
            pass
            
    return jsonify({
        "short_code": short_code,
        "short_url": f"{request.host_url}{short_code}"
    })

@app.route('/<short_code>')
def redirect_to_url(short_code):
    original_url = None
    
    # Try fetching from Redis first
    if redis_client:
        try:
            original_url = redis_client.get(f"url:{short_code}")
        except Exception:
            pass
            
    try:
        # Decode base62 to recover DB ID
        url_id = shortener.decode(short_code)
    except ValueError:
        return "Invalid short code", 400
        
    # If not found in Redis, fetch from SQLite database
    if not original_url:
        original_url = db.get_url(url_id)
        if not original_url:
            return "Short URL not found", 404
            
        # Store in Redis for future hits
        if redis_client:
            try:
                redis_client.setex(f"url:{short_code}", 86400, original_url)
            except Exception:
                pass
                
    # Log analytics data
    ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    ua = request.user_agent.string
    referrer = request.referrer or "Direct"
    
    db.log_click(url_id, ip, ua, referrer)
    
    return redirect(original_url)

@app.route('/analytics/<short_code>')
def analytics(short_code):
    try:
        url_id = shortener.decode(short_code)
    except ValueError:
        return "Invalid short code", 400
        
    analytics_data = db.get_analytics(url_id)
    if not analytics_data:
        return "Short URL not found", 404
        
    short_url = f"{request.host_url}{short_code}"
    return render_template('analytics.html', analytics=analytics_data, short_url=short_url)

if __name__ == '__main__':
    app.run(debug=True)
