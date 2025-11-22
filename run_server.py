import threading
import time
import os
import logging
from flask import Flask, render_template, jsonify, send_file
from server.file_server import ConcurrentFileServer
from config import Config

# Initialize configuration
Config.init_app()

# Create sample files
def create_sample_files():
    """Create sample files for testing"""
    sample_files = {
        'sample1.txt': 'This is sample file 1 content. ' * 100,  # ~2.8KB
        'sample2.txt': 'This is sample file 2 content. ' * 500,  # ~14KB
        'sample3.txt': 'This is sample file 3 content. ' * 1000, # ~28KB
        'document.pdf': 'PDF sample content (simulated). ' * 200,
        'image.jpg': 'JPEG sample content (simulated). ' * 150
    }
    
    for filename, content in sample_files.items():
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        if not os.path.exists(filepath):
            with open(filepath, 'w') as f:
                f.write(content)
            print(f"📁 Created sample file: {filename}")

# Initialize Flask application
app = Flask(__name__)
app.config.from_object(Config)

# Initialize file server
file_server = ConcurrentFileServer(
    host=Config.HOST,
    port=Config.PORT,
    file_directory=Config.UPLOAD_FOLDER
)

# Global variable to track file server thread
file_server_thread = None

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """Dashboard page"""
    return render_template('dashboard.html')

@app.route('/download')
def download_page():
    """Download page"""
    return render_template('download.html')

@app.route('/api/server-status')
def server_status():
    """API endpoint for server status"""
    status = file_server.get_server_status()
    return jsonify(status)

@app.route('/api/available-files')
def available_files():
    """API endpoint for available files"""
    files = []
    try:
        for filename in os.listdir(Config.UPLOAD_FOLDER):
            filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
            if os.path.isfile(filepath):
                size = os.path.getsize(filepath)
                files.append({
                    'name': filename,
                    'size': utils.format_bytes(size),
                    'size_bytes': size
                })
    except Exception as e:
        logging.error(f"Error reading files: {e}")
    
    return jsonify(files)

@app.route('/api/download/<filename>')
def download_file(filename):
    """API endpoint to download a file"""
    try:
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        if os.path.exists(filepath):
            return send_file(filepath, as_attachment=True)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def start_file_server():
    """Start the file server in a separate thread"""
    global file_server
    file_server.start_server()

def format_bytes(size):
    """Format bytes to human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} TB"

# Add format_bytes to utils for templates (use SimpleNamespace to avoid method binding)
import sys
import types
current_module = sys.modules[__name__]
setattr(current_module, 'utils', types.SimpleNamespace(format_bytes=format_bytes))

if __name__ == '__main__':
    # Create sample files
    create_sample_files()
    
    # Start file server in background thread
    file_server_thread = threading.Thread(target=start_file_server, daemon=True)
    file_server_thread.start()
    
    print("🚀 Starting File Server...")
    print(f"📁 File Server running on {Config.HOST}:{Config.PORT}")
    print(f"🌐 Web Interface running on http://{Config.HOST}:{Config.WEB_PORT}")
    print("💡 Access the web interface in your browser!")
    print("⏹️  Press Ctrl+C to stop the server")
    
    # Start Flask web interface
    try:
        app.run(
            host=Config.HOST,
            port=Config.WEB_PORT,
            debug=False,
            use_reloader=False
        )
    except KeyboardInterrupt:
        print("\n🛑 Shutting down servers...")
        file_server.stop_server()
        print("✅ Servers stopped gracefully")