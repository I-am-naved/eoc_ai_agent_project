"""
Quick Start Script for EOC AI Agent
This script will help you get started quickly without full setup
"""

import os
import sys
import subprocess
from pathlib import Path

def create_requirements():
    """Create requirements.txt file"""
    requirements = """# Core Framework
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6

# Firebase
firebase-admin==6.4.0

# AI and ML
openai==1.3.7

# Voice Processing
speechrecognition==3.10.0
pyttsx3==2.90

# Document Processing
PyPDF2==3.0.1
python-docx==1.1.0

# Web and API
requests==2.31.0

# Data Processing
pandas==2.1.4
python-dotenv==1.0.0

# Utilities
pydantic==2.5.0
"""
    
    with open("requirements.txt", "w") as f:
        f.write(requirements)
    print("✅ Created requirements.txt")

def create_env_file():
    """Create .env file"""
    env_content = """# Firebase Configuration
FIREBASE_PROJECT_ID=your-firebase-project-id
FIREBASE_STORAGE_BUCKET=your-project.appspot.com
FIREBASE_SERVICE_ACCOUNT_PATH=firebase-service-account.json

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key-here

# Application Configuration
DEBUG=True
HOST=0.0.0.0
PORT=8000
"""
    
    with open(".env", "w") as f:
        f.write(env_content)
    print("✅ Created .env file")

def create_simple_main():
    """Create a simplified main.py for quick testing"""
    main_content = '''"""
EOC AI Agent - Simplified Version for Quick Start
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="EOC AI Agent",
    description="AI-powered Emergency Operations Centre Assistant",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main application"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>EOC AI Agent</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { 
                font-family: Arial, sans-serif; 
                margin: 0; 
                padding: 20px; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }
            .container { 
                max-width: 1200px; 
                margin: 0 auto; 
                background: white; 
                padding: 40px; 
                border-radius: 12px; 
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            }
            .header { 
                text-align: center; 
                margin-bottom: 40px; 
            }
            .header h1 { 
                color: #2563EB; 
                font-size: 3em; 
                margin: 0;
            }
            .header p { 
                color: #6B7280; 
                font-size: 1.2em; 
                margin: 10px 0;
            }
            .features { 
                display: grid; 
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); 
                gap: 30px; 
                margin: 40px 0;
            }
            .feature-card { 
                background: #F9FAFB; 
                padding: 30px; 
                border-radius: 12px; 
                border-left: 4px solid #2563EB;
                transition: transform 0.3s ease;
            }
            .feature-card:hover { 
                transform: translateY(-5px); 
                box-shadow: 0 10px 25px rgba(0,0,0,0.1);
            }
            .feature-card h3 { 
                color: #111827; 
                margin: 0 0 15px 0;
            }
            .feature-card p { 
                color: #6B7280; 
                line-height: 1.6;
            }
            .status { 
                background: #D1FAE5; 
                border: 1px solid #A7F3D0; 
                padding: 20px; 
                border-radius: 8px; 
                margin: 30px 0;
            }
            .status h3 { 
                color: #065F46; 
                margin: 0 0 10px 0;
            }
            .status p { 
                color: #047857; 
                margin: 0;
            }
            .api-info { 
                background: #EFF6FF; 
                border: 1px solid #BFDBFE; 
                padding: 20px; 
                border-radius: 8px; 
                margin: 30px 0;
            }
            .api-info h3 { 
                color: #1E40AF; 
                margin: 0 0 10px 0;
            }
            .api-info p { 
                color: #1D4ED8; 
                margin: 0;
            }
            .next-steps { 
                background: #FEF3C7; 
                border: 1px solid #FDE68A; 
                padding: 20px; 
                border-radius: 8px; 
                margin: 30px 0;
            }
            .next-steps h3 { 
                color: #92400E; 
                margin: 0 0 15px 0;
            }
            .next-steps ul { 
                color: #B45309; 
                margin: 0;
                padding-left: 20px;
            }
            .next-steps li { 
                margin: 8px 0;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🛡️ EOC AI Agent</h1>
                <p>Emergency Operations Centre Assistant</p>
                <p>AI-Powered Emergency Management System</p>
            </div>
            
            <div class="status">
                <h3>✅ System Status: Running</h3>
                <p>Your EOC AI Agent is successfully running and ready to assist with emergency management operations.</p>
            </div>
            
            <div class="features">
                <div class="feature-card">
                    <h3>🤖 AI-Powered Assistant</h3>
                    <p>Intelligent voice and text-based assistant for emergency procedures, incident response, and decision support during critical situations.</p>
                </div>
                
                <div class="feature-card">
                    <h3>📚 Knowledge Base</h3>
                    <p>Upload and manage community-specific emergency plans, procedures, and resources. AI assistant can reference these documents for accurate guidance.</p>
                </div>
                
                <div class="feature-card">
                    <h3>👥 EOC Functions</h3>
                    <p>Manage Emergency Operations Centre personnel, track incidents, coordinate resources, and maintain communication logs.</p>
                </div>
                
                <div class="feature-card">
                    <h3>📊 Automated Reports</h3>
                    <p>Generate situation reports, action plans, and resource utilization reports automatically using AI and your data.</p>
                </div>
                
                <div class="feature-card">
                    <h3>🔄 N8N Automation</h3>
                    <p>Ready-to-use automation workflows for emergency alerts, incident notifications, and automated response procedures.</p>
                </div>
                
                <div class="feature-card">
                    <h3>🎨 Professional Design</h3>
                    <p>Complete Figma design system with responsive interface, accessibility features, and emergency management best practices.</p>
                </div>
            </div>
            
            <div class="api-info">
                <h3>🔌 API Documentation</h3>
                <p>Access the interactive API documentation at: <a href="/docs" target="_blank">http://localhost:8000/docs</a></p>
            </div>
            
            <div class="next-steps">
                <h3>🚀 Next Steps</h3>
                <ul>
                    <li>Configure Firebase project and download service account key</li>
                    <li>Set up OpenAI API key in .env file</li>
                    <li>Import N8N workflows for automation</li>
                    <li>Upload your community's emergency plans to the knowledge base</li>
                    <li>Add EOC personnel and resources</li>
                    <li>Test the AI assistant with emergency scenarios</li>
                </ul>
            </div>
        </div>
    </body>
    </html>
    """

@app.get("/api/status")
async def get_status():
    """Get system status"""
    return {
        "status": "running",
        "message": "EOC AI Agent is operational",
        "version": "1.0.0",
        "features": [
            "AI Assistant",
            "Knowledge Base",
            "EOC Functions",
            "Automated Reports",
            "N8N Integration",
            "Voice Processing"
        ]
    }

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": "2024-01-01T00:00:00Z"}

if __name__ == "__main__":
    import uvicorn
    print("🛡️  Starting EOC AI Agent...")
    print("📱 Open your browser to: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
'''
    
    with open("main.py", "w") as f:
        f.write(main_content)
    print("✅ Created main.py")

def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False
    return True

def main():
    """Main setup function"""
    print("🛡️  EOC AI Agent - Quick Start Setup")
    print("=" * 50)
    
    # Create necessary files
    create_requirements()
    create_env_file()
    create_simple_main()
    
    # Install dependencies
    if install_dependencies():
        print("\n" + "=" * 50)
        print("🎉 Quick Start Setup Complete!")
        print("\nTo start the application:")
        print("1. Run: python main.py")
        print("2. Open: http://localhost:8000")
        print("3. View API docs: http://localhost:8000/docs")
        print("\nTo configure for production:")
        print("1. Edit .env file with your API keys")
        print("2. Set up Firebase project")
        print("3. Configure OpenAI API key")
        print("4. Import N8N workflows")
        print("=" * 50)
    else:
        print("❌ Setup failed. Please check the error messages above.")

if __name__ == "__main__":
    main()


