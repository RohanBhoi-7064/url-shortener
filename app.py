from flask import Flask, request, jsonify, render_template, redirect
import db
import shortener

app = Flask(__name__)

# Initialize SQLite database schema
db.init_db()

@app.route('/')
def index():
    return "URL Shortener Scaffold"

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
    
    return jsonify({
        "short_code": short_code,
        "short_url": f"{request.host_url}{short_code}"
    })

@app.route('/<short_code>')
def redirect_to_url(short_code):
    try:
        # Decode base62 to recover DB ID
        url_id = shortener.decode(short_code)
    except ValueError:
        return "Invalid short code", 400
        
    original_url = db.get_url(url_id)
    if not original_url:
        return "Short URL not found", 404
        
    # Log analytics data
    ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    ua = request.user_agent.string
    referrer = request.referrer or "Direct"
    
    db.log_click(url_id, ip, ua, referrer)
    
    return redirect(original_url)

@app.route('/analytics/<short_code>')
def analytics(short_code):
    return f"Analytics placeholder for: {short_code}"

if __name__ == '__main__':
    app.run(debug=True)
