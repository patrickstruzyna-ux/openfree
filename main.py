#!/usr/bin/env python3
"""
Build Core API Endpoints
Develop the primary API endpoints as specified in the PRD.
"""

from flask import Flask, jsonify, request
import os

app = Flask(__name__)

@app.route('/')
def index():
    return jsonify({
        'message': 'Build Core API Endpoints',
        'description': 'Develop the primary API endpoints as specified in the PRD.',
        'status': 'running'
    })

@app.route('/api/status')
def status():
    return jsonify({
        'status': 'ok',
        'task': 'Build Core API Endpoints'
    })

if __name__ == '__main__':
    # Use SocketIO run instead of app.run for WebSocket support
    socketio.run(app, debug=True, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True)
