# app/__init__.py
from flask import Flask

app = Flask(__name__)
app.secret_key = "super_secret_key_for_huffman"  # Needed for error messages (Flash)

# Import routes at the bottom to avoid circular imports
from app import routes