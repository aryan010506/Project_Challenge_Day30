from flask import Flask, request, redirect, render_template, jsonify
from flask_sqlalchemy import SQLAlchemy
import string, random

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///urls.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database model
class URL(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original_url = db.Column(db.String(500), nullable=False)
    short_url = db.Column(db.String(10), unique=True, nullable=False)

# Generate random short code
def generate_short_code(num_chars=6):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=num_chars))

# Homepage
@app.route('/')
def home():
    return render_template('index.html')

# Create short URL
@app.route('/shorten', methods=['POST'])
def shorten():
    data = request.form.get('url')
    if not data:
        return jsonify({'error': 'URL is required!'}), 400

    # Check if already exists
    existing = URL.query.filter_by(original_url=data).first()
    if existing:
        return jsonify({'short_url': request.host_url + existing.short_url})

    # Generate unique short code
    short_code = generate_short_code()
    while URL.query.filter_by(short_url=short_code).first():
        short_code = generate_short_code()

    new_url = URL(original_url=data, short_url=short_code)
    db.session.add(new_url)
    db.session.commit()

    return jsonify({'short_url': request.host_url + short_code})

# Redirect short URL
@app.route('/<short_code>')
def redirect_short_url(short_code):
    url = URL.query.filter_by(short_url=short_code).first()
    if url:
        return redirect(url.original_url)
    else:
        return "URL not found!", 404

# Run app
if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # Fix: run inside application context
    app.run(debug=True)
