from flask import Flask, request, jsonify, render_template, redirect

app = Flask(__name__)

@app.route('/')
def index():
    return "URL Shortener Scaffold"

@app.route('/shorten', methods=['POST'])
def shorten():
    return jsonify({"status": "placeholder"})

@app.route('/<short_code>')
def redirect_to_url(short_code):
    return f"Redirect placeholder for: {short_code}"

@app.route('/analytics/<short_code>')
def analytics(short_code):
    return f"Analytics placeholder for: {short_code}"

if __name__ == '__main__':
    app.run(debug=True)
