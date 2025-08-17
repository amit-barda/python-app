from flask import Flask, render_template_string, request
from datetime import datetime
import redis
import os
import time
import platform

app = Flask(__name__)

# Redis connection - trying to connect
# TODO: add better error handling later
redis_host = os.getenv('REDIS_HOST', 'localhost')
redis_port = int(os.getenv('REDIS_PORT', 6379))

# Create redis client
try:
    redis_client = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)
    print(f"Connected to Redis at {redis_host}:{redis_port}")
except Exception as e:
    print(f"Failed to connect to Redis: {e}")
    redis_client = None

def get_visit_count():
    """Get total visit count from Redis"""
    if redis_client is None:
        return 0
    
    try:
        count = redis_client.get('total_visits')
        if count is None:
            return 0
        return int(count)
    except Exception as e:
        print(f"Error getting visit count: {e}")
        return 0

def increment_visit_count():
    """Increment visit count in Redis"""
    if redis_client is None:
        return 1
    
    try:
        # Using incr to add 1 to counter
        new_count = redis_client.incr('total_visits')
        return new_count
    except Exception as e:
        print(f"Error incrementing count: {e}")
        return 1

def add_visit_record(ip, time_str, page):
    """Add visit record to Redis list"""
    if redis_client is None:
        return
    
    try:
        # Store visit info as string
        visit_data = f"{ip}|{time_str}|{page}"
        redis_client.lpush('visits', visit_data)
        
        # Keep only last 50 visits to save memory
        redis_client.ltrim('visits', 0, 49)
    except Exception as e:
        print(f"Error adding visit record: {e}")

def get_basic_system_info():
    """Get basic system information without psutil"""
    try:
        return {
            'platform': platform.system(),
            'python_version': platform.python_version(),
            'hostname': platform.node(),
            'architecture': platform.architecture()[0],
            'processor': platform.processor()
        }
    except:
        return None

@app.route('/')
def home():
    # Get visitor info
    visitor_ip = request.remote_addr
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Increment visit count
    total_visits = increment_visit_count()
    
    # Add visit record
    add_visit_record(visitor_ip, current_time, "home")
    
    # Create HTML page
    html = f"""
    <!DOCTYPE html>
    <html dir="rtl" lang="he">
    <head>
        <meta charset="UTF-8">
        <title>Website Visit Counter</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                text-align: center;
                background-color: #f0f8ff;
                margin: 0;
                padding: 20px;
            }}
            .container {{
                max-width: 600px;
                margin: 0 auto;
                background: white;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }}
            h1 {{
                color: #2c3e50;
                margin-bottom: 30px;
            }}
            .counter {{
                font-size: 72px;
                color: #e74c3c;
                font-weight: bold;
                margin: 20px 0;
            }}
            .info {{
                background: #ecf0f1;
                padding: 20px;
                border-radius: 10px;
                margin: 20px 0;
            }}
            .button {{
                background: #3498db;
                color: white;
                padding: 12px 24px;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                margin: 10px;
                font-size: 16px;
                text-decoration: none;
                display: inline-block;
            }}
            .button:hover {{
                background: #2980b9;
            }}
            .danger {{
                background: #e74c3c;
            }}
            .danger:hover {{
                background: #c0392b;
            }}
            .status {{
                background: #e8f4fd;
                border: 1px solid #3498db;
                padding: 15px;
                border-radius: 8px;
                margin: 20px 0;
            }}
            .error {{
                background: #f8d7da;
                border: 1px solid #dc3545;
                color: #721c24;
                padding: 15px;
                border-radius: 8px;
                margin: 20px 0;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Welcome to my website! 🎉</h1>
            
            <div class="counter">{total_visits}</div>
            <p style="font-size: 18px; color: #7f8c8d;">Total website visits</p>
            
            <div class="info">
                <h3>Your visit info:</h3>
                <p><strong>IP:</strong> {visitor_ip}</p>
                <p><strong>Time:</strong> {current_time}</p>
            </div>
            
            <div class="status">
                <h3>🐳 Docker & Redis Status</h3>
                <p><strong>Redis Host:</strong> {redis_host}</p>
                <p><strong>Redis Port:</strong> {redis_port}</p>
                <p><strong>Connection:</strong> {'✅ Connected' if redis_client else '❌ Disconnected'}</p>
            </div>
            
            <div>
                <a href="/" class="button">Refresh page</a>
                <a href="/reset" class="button danger">Reset counter</a>
                <a href="/health" class="button">Health Check</a>
                <a href="/monitor" class="button">📈 Monitor</a>
            </div>
        </div>
    </body>
    </html>
    """
    
    return html

@app.route('/reset')
def reset():
    """Reset the visit counter"""
    try:
        if redis_client is None:
            return "Redis not connected!", 500
        
        # Reset counter to 0
        redis_client.set('total_visits', 0)
        
        # Clear visit records
        redis_client.delete('visits')
        
        html = """
        <!DOCTYPE html>
        <html dir="rtl" lang="he">
        <head>
            <meta charset="UTF-8">
            <title>Counter Reset</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    text-align: center;
                    background-color: #f0f8ff;
                    margin: 0;
                    padding: 20px;
                }
                .container {
                    max-width: 600px;
                    margin: 0 auto;
                    background: white;
                    padding: 30px;
                    border-radius: 15px;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                }
                .success {
                    background: #d4edda;
                    color: #155724;
                    padding: 20px;
                    border-radius: 10px;
                    margin: 20px 0;
                }
                .button {
                    background: #3498db;
                    color: white;
                    padding: 12px 24px;
                    text-decoration: none;
                    border-radius: 5px;
                    display: inline-block;
                    margin-top: 20px;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Counter Reset</h1>
                <div class="success">
                    <h3>✅ Success!</h3>
                    <p>The counter has been reset to 0.</p>
                    <p>Redis database cleared successfully!</p>
                </div>
                <a href="/" class="button">Back to Home</a>
            </div>
        </body>
        </html>
        """
        
        return html
        
    except Exception as e:
        return f"Error resetting counter: {str(e)}", 500

@app.route('/health')
def health():
    """Health check endpoint"""
    try:
        if redis_client is None:
            return {"status": "unhealthy", "redis": "disconnected", "error": "Redis client not initialized"}, 500
        
        # Test Redis connection
        redis_client.ping()
        
        # Get some basic info
        total_visits = get_visit_count()
        visit_count = redis_client.llen('visits') if redis_client.exists('visits') else 0
        
        return {
            "status": "healthy",
            "redis": "connected",
            "total_visits": total_visits,
            "visit_records": visit_count,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "unhealthy", 
            "redis": "error", 
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }, 500

@app.route('/visits')
def show_visits():
    """Show recent visits"""
    try:
        if redis_client is None:
            return "Redis not connected!", 500
        
        # Get recent visits
        visits = redis_client.lrange('visits', 0, 9)  # Last 10 visits
        
        html = """
        <!DOCTYPE html>
        <html dir="rtl" lang="he">
        <head>
            <meta charset="UTF-8">
            <title>Recent Visits</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    text-align: center;
                    background-color: #f0f8ff;
                    margin: 0;
                    padding: 20px;
                }
                .container {
                    max-width: 800px;
                    margin: 0 auto;
                    background: white;
                    padding: 30px;
                    border-radius: 15px;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                }
                .visit-item {
                    background: #f8f9fa;
                    padding: 10px;
                    margin: 5px 0;
                    border-radius: 5px;
                    text-align: right;
                }
                .button {
                    background: #3498db;
                    color: white;
                    padding: 12px 24px;
                    text-decoration: none;
                    border-radius: 5px;
                    display: inline-block;
                    margin-top: 20px;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Recent Visits</h1>
                <div>
        """
        
        if visits:
            for visit in visits:
                parts = visit.split('|')
                if len(parts) == 3:
                    ip, time_str, page = parts
                    html += f'<div class="visit-item"><strong>{time_str}</strong> - IP: {ip} - Page: {page}</div>'
        else:
            html += '<p>No visits recorded yet.</p>'
        
        html += """
                </div>
                <a href="/" class="button">Back to Home</a>
            </div>
        </body>
        </html>
        """
        
        return html
        
    except Exception as e:
        return f"Error showing visits: {str(e)}", 500

@app.route('/monitor')
def monitor():
    """Advanced monitoring dashboard"""
    try:
        # Get basic system info
        system_info = get_basic_system_info()
        
        # Get Redis info
        redis_status = "disconnected"
        total_visits = 0
        visit_records = 0
        
        if redis_client:
            try:
                redis_client.ping()
                redis_status = "connected"
                total_visits = get_visit_count()
                visit_records = redis_client.llen('visits') if redis_client.exists('visits') else 0
            except:
                redis_status = "error"
        
        # Create monitoring dashboard
        html = f"""
        <!DOCTYPE html>
        <html dir="rtl" lang="he">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>System Monitor</title>
            <style>
                * {{
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }}
                
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    color: #333;
                }}
                
                .navbar {{
                    background: rgba(255, 255, 255, 0.95);
                    backdrop-filter: blur(10px);
                    padding: 1rem 2rem;
                    box-shadow: 0 2px 20px rgba(0,0,0,0.1);
                    position: sticky;
                    top: 0;
                    z-index: 1000;
                }}
                
                .nav-container {{
                    max-width: 1200px;
                    margin: 0 auto;
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                }}
                
                .nav-brand {{
                    font-size: 1.5rem;
                    font-weight: bold;
                    color: #667eea;
                    text-decoration: none;
                }}
                
                .nav-links {{
                    display: flex;
                    gap: 1rem;
                }}
                
                .nav-link {{
                    color: #666;
                    text-decoration: none;
                    padding: 0.5rem 1rem;
                    border-radius: 25px;
                    transition: all 0.3s ease;
                }}
                
                .nav-link:hover {{
                    background: #667eea;
                    color: white;
                }}
                
                .container {{
                    max-width: 1200px;
                    margin: 2rem auto;
                    padding: 0 2rem;
                }}
                
                .card {{
                    background: rgba(255, 255, 255, 0.95);
                    backdrop-filter: blur(10px);
                    border-radius: 20px;
                    padding: 2rem;
                    margin-bottom: 2rem;
                    box-shadow: 0 10px 30px rgba(0,0,0,0.1);
                    border: 1px solid rgba(255, 255, 255, 0.2);
                }}
                
                .card-header {{
                    display: flex;
                    align-items: center;
                    margin-bottom: 1.5rem;
                    padding-bottom: 1rem;
                    border-bottom: 2px solid #f0f0f0;
                }}
                
                .card-icon {{
                    font-size: 2rem;
                    margin-left: 1rem;
                }}
                
                .card-title {{
                    font-size: 1.5rem;
                    font-weight: 600;
                    color: #333;
                }}
                
                .status-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                    gap: 1.5rem;
                    margin-bottom: 2rem;
                }}
                
                .status-item {{
                    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
                    padding: 1.5rem;
                    border-radius: 15px;
                    border-left: 4px solid #667eea;
                    transition: transform 0.3s ease;
                }}
                
                .status-item:hover {{
                    transform: translateY(-5px);
                }}
                
                .status-label {{
                    font-size: 0.9rem;
                    color: #666;
                    margin-bottom: 0.5rem;
                }}
                
                .status-value {{
                    font-size: 1.8rem;
                    font-weight: bold;
                    color: #333;
                }}
                
                .status-success {{
                    border-left-color: #28a745;
                }}
                
                .status-warning {{
                    border-left-color: #ffc107;
                }}
                
                .status-danger {{
                    border-left-color: #dc3545;
                }}
                
                .btn {{
                    display: inline-block;
                    padding: 0.75rem 1.5rem;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    text-decoration: none;
                    border-radius: 25px;
                    font-weight: 500;
                    transition: all 0.3s ease;
                    border: none;
                    cursor: pointer;
                    font-size: 1rem;
                }}
                
                .btn:hover {{
                    transform: translateY(-2px);
                    box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
                }}
                
                .refresh-btn {{
                    background: none;
                    border: none;
                    font-size: 1.2rem;
                    cursor: pointer;
                    color: #667eea;
                    transition: transform 0.3s ease;
                }}
                
                .refresh-btn:hover {{
                    transform: rotate(180deg);
                }}
                
                .badge {{
                    display: inline-block;
                    padding: 0.25rem 0.75rem;
                    border-radius: 15px;
                    font-size: 0.8rem;
                    font-weight: 500;
                }}
                
                .badge-success {{
                    background: #d4edda;
                    color: #155724;
                }}
                
                .badge-warning {{
                    background: #fff3cd;
                    color: #856404;
                }}
                
                .badge-danger {{
                    background: #f8d7da;
                    color: #721c24;
                }}
                
                .badge-info {{
                    background: #d1ecf1;
                    color: #0c5460;
                }}
                
                @media (max-width: 768px) {{
                    .container {{
                        padding: 0 1rem;
                        margin: 1rem auto;
                    }}
                    
                    .status-grid {{
                        grid-template-columns: 1fr;
                    }}
                    
                    .nav-container {{
                        flex-direction: column;
                        gap: 1rem;
                    }}
                }}
            </style>
        </head>
        <body>
            <nav class="navbar">
                <div class="nav-container">
                    <a href="/" class="nav-brand">🐳 Website Monitor</a>
                    <div class="nav-links">
                        <a href="/" class="nav-link">🏠 Home</a>
                        <a href="/health" class="nav-link">💚 Health</a>
                        <a href="/visits" class="nav-link">📊 Visits</a>
                        <a href="/monitor" class="nav-link">📈 Monitor</a>
                    </div>
                </div>
            </nav>
            
            <div class="container">
                <div class="card">
                    <div class="card-header">
                        <span class="card-icon">📊</span>
                        <h2 class="card-title">System Status Dashboard</h2>
                        <button class="refresh-btn" onclick="location.reload()">🔄</button>
                    </div>
                    
                    <div class="status-grid">
                        <div class="status-item status-success">
                            <div class="status-label">Redis Connection</div>
                            <div class="status-value">{redis_status.upper()}</div>
                        </div>
                        
                        <div class="status-item status-info">
                            <div class="status-label">Total Visits</div>
                            <div class="status-value">{total_visits}</div>
                        </div>
                        
                        <div class="status-item status-info">
                            <div class="status-label">Visit Records</div>
                            <div class="status-value">{visit_records}</div>
                        </div>
                        
                        <div class="status-item status-info">
                            <div class="status-label">System Time</div>
                            <div class="status-value">{datetime.now().strftime('%H:%M:%S')}</div>
                        </div>
                    </div>
                </div>
                
                <div class="card">
                    <div class="card-header">
                        <span class="card-icon">💻</span>
                        <h2 class="card-title">System Information</h2>
                    </div>
                    
                    <div class="status-grid">
        """
        
        if system_info:
            html += f"""
                        <div class="status-item status-info">
                            <div class="status-label">Platform</div>
                            <div class="status-value">{system_info['platform']}</div>
                        </div>
                        
                        <div class="status-item status-info">
                            <div class="status-label">Python Version</div>
                            <div class="status-value">{system_info['python_version']}</div>
                        </div>
                        
                        <div class="status-item status-info">
                            <div class="status-label">Hostname</div>
                            <div class="status-value">{system_info['hostname']}</div>
                        </div>
                        
                        <div class="status-item status-info">
                            <div class="status-label">Architecture</div>
                            <div class="status-value">{system_info['architecture']}</div>
                        </div>
                        
                        <div class="status-item status-info">
                            <div class="status-label">Processor</div>
                            <div class="status-value">{system_info['processor']}</div>
                        </div>
            """
        else:
            html += """
                        <div class="status-item status-warning">
                            <div class="status-label">System Info</div>
                            <div class="status-value">Not Available</div>
                        </div>
            """
        
        html += """
                    </div>
                </div>
                
                <div class="card">
                    <div class="card-header">
                        <span class="card-icon">🔧</span>
                        <h2 class="card-title">Quick Actions</h2>
                    </div>
                    
                    <div style="display: flex; gap: 1rem; flex-wrap: wrap;">
                        <a href="/" class="btn">🏠 Go Home</a>
                        <a href="/health" class="btn">💚 Health Check</a>
                        <a href="/visits" class="btn">📊 View Visits</a>
                        <a href="/reset" class="btn" style="background: linear-gradient(135deg, #dc3545 0%, #c82333 100%);">🔄 Reset Counter</a>
                    </div>
                </div>
            </div>
            
            <script>
                // Auto-refresh every 30 seconds
                setTimeout(() => {{
                    location.reload();
                }}, 30000);
            </script>
        </body>
        </html>
        """
        
        return html
        
    except Exception as e:
        return f"Error loading monitor: {str(e)}", 500

if __name__ == '__main__':
    print("Starting the application...")
    print(f"Trying to connect to Redis at {redis_host}:{redis_port}")
    print("Open your browser at: http://localhost:8000")
    print("Press Ctrl+C to stop")
    
    # Start Flask app
    app.run(debug=True, host='0.0.0.0', port=8000)
