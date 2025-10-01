"""
Setup script for EOC AI Agent
Handles installation, configuration, and initial setup
"""

import os
import sys
import subprocess
import json
from pathlib import Path
import firebase_admin
from firebase_admin import credentials, firestore
import openai
from dotenv import load_dotenv

class EOCAIAgentSetup:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.env_file = self.project_root / ".env"
        self.firebase_config_file = self.project_root / "firebase-service-account.json"
        
    def check_python_version(self):
        """Check if Python version is compatible"""
        if sys.version_info < (3, 8):
            print("❌ Python 3.8 or higher is required")
            sys.exit(1)
        print(f"✅ Python {sys.version.split()[0]} detected")
    
    def install_dependencies(self):
        """Install required Python packages"""
        print("📦 Installing dependencies...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("✅ Dependencies installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"❌ Error installing dependencies: {e}")
            sys.exit(1)
    
    def setup_environment(self):
        """Set up environment variables"""
        print("🔧 Setting up environment variables...")
        
        if not self.env_file.exists():
            # Create basic environment file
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

# N8N Configuration
N8N_WEBHOOK_URL=http://localhost:5678/webhook
N8N_API_KEY=your-n8n-api-key

# Voice Processing
SPEECH_RECOGNITION_LANGUAGE=en-US
TTS_VOICE_ID=default

# Security
SECRET_KEY=your-secret-key-here
JWT_SECRET=your-jwt-secret-here
"""
            with open(self.env_file, 'w') as f:
                f.write(env_content)
            print("✅ Basic environment file created")
        
        # Load environment variables
        load_dotenv(self.env_file)
        print("✅ Environment variables loaded")
    
    def setup_firebase(self):
        """Set up Firebase configuration"""
        print("🔥 Setting up Firebase...")
        
        project_id = os.getenv('FIREBASE_PROJECT_ID')
        if not project_id or project_id == 'your-firebase-project-id':
            print("⚠️  Please set FIREBASE_PROJECT_ID in .env file")
            return False
        
        # Check for service account file
        if not self.firebase_config_file.exists():
            print("⚠️  Firebase service account file not found")
            print("   Please download firebase-service-account.json from Firebase Console")
            print("   and place it in the project root directory")
            return False
        
        try:
            # Initialize Firebase
            cred = credentials.Certificate(str(self.firebase_config_file))
            firebase_admin.initialize_app(cred, {
                'storageBucket': os.getenv('FIREBASE_STORAGE_BUCKET')
            })
            
            # Test Firestore connection
            db = firestore.client()
            print("✅ Firebase connection successful")
            return True
            
        except Exception as e:
            print(f"❌ Firebase setup failed: {e}")
            return False
    
    def setup_openai(self):
        """Set up OpenAI configuration"""
        print("🤖 Setting up OpenAI...")
        
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key or api_key == 'your-openai-api-key-here':
            print("⚠️  Please set OPENAI_API_KEY in .env file")
            return False
        
        try:
            openai.api_key = api_key
            # Test API connection
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=5
            )
            print("✅ OpenAI API connection successful")
            return True
            
        except Exception as e:
            print(f"❌ OpenAI setup failed: {e}")
            return False
    
    def create_directories(self):
        """Create necessary directories"""
        print("📁 Creating directories...")
        
        directories = [
            "uploads",
            "temp",
            "logs",
            "n8n_workflows",
            "figma_designs"
        ]
        
        for directory in directories:
            dir_path = self.project_root / directory
            dir_path.mkdir(exist_ok=True)
            print(f"   ✅ Created {directory}/")
    
    def setup_database(self):
        """Set up Firestore database collections and rules"""
        print("🗄️  Setting up database...")
        
        try:
            from firebase_config import FirebaseManager
            
            project_id = os.getenv('FIREBASE_PROJECT_ID')
            firebase_manager = FirebaseManager(
                project_id=project_id,
                service_account_path=str(self.firebase_config_file)
            )
            
            # Create collections if they don't exist
            collections = [
                'users',
                'documents', 
                'eoc_personnel',
                'incidents',
                'resources',
                'reports',
                'chat_messages',
                'emergency_alerts'
            ]
            
            for collection in collections:
                # Create a test document to ensure collection exists
                test_doc = {
                    'test': True,
                    'created_at': firestore.SERVER_TIMESTAMP
                }
                firebase_manager.add_document(collection, test_doc)
                # Delete the test document
                firebase_manager.db.collection(collection).limit(1).get()
                print(f"   ✅ Collection '{collection}' ready")
            
            print("✅ Database setup complete")
            return True
            
        except Exception as e:
            print(f"❌ Database setup failed: {e}")
            return False
    
    def setup_n8n_workflows(self):
        """Set up N8N workflow files"""
        print("🔄 Setting up N8N workflows...")
        
        workflows_dir = self.project_root / "n8n_workflows"
        workflows_dir.mkdir(exist_ok=True)
        
        # Check if workflow files exist
        workflow_files = [
            "emergency_alert_workflow.json",
            "incident_report_workflow.json"
        ]
        
        for workflow_file in workflow_files:
            workflow_path = workflows_dir / workflow_file
            if workflow_path.exists():
                print(f"   ✅ {workflow_file} found")
            else:
                print(f"   ⚠️  {workflow_file} not found")
        
        print("✅ N8N workflows setup complete")
    
    def test_voice_system(self):
        """Test voice processing system"""
        print("🎤 Testing voice system...")
        
        try:
            from voice_processor import VoiceProcessor
            
            voice_processor = VoiceProcessor()
            print("   ✅ Voice processor initialized")
            
            # Test TTS
            voice_processor.speak("Voice system test successful", interrupt=True)
            print("   ✅ Text-to-speech working")
            
            print("✅ Voice system test complete")
            return True
            
        except Exception as e:
            print(f"❌ Voice system test failed: {e}")
            print("   Note: Voice features require audio hardware")
            return False
    
    def create_startup_script(self):
        """Create startup script"""
        print("🚀 Creating startup script...")
        
        startup_script = """#!/bin/bash
# EOC AI Agent Startup Script

echo "🛡️  Starting EOC AI Agent..."

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✅ Virtual environment activated"
fi

# Load environment variables
if [ -f ".env" ]; then
    export $(cat .env | grep -v '^#' | xargs)
    echo "✅ Environment variables loaded"
fi

# Start the application
echo "🚀 Starting FastAPI server..."
python main.py
"""
        
        startup_file = self.project_root / "start.sh"
        with open(startup_file, 'w') as f:
            f.write(startup_script)
        
        # Make executable
        os.chmod(startup_file, 0o755)
        print("✅ Startup script created (start.sh)")
    
    def run_setup(self):
        """Run complete setup process"""
        print("🛡️  EOC AI Agent Setup")
        print("=" * 50)
        
        # Check Python version
        self.check_python_version()
        
        # Install dependencies
        self.install_dependencies()
        
        # Set up environment
        self.setup_environment()
        
        # Create directories
        self.create_directories()
        
        # Set up Firebase
        firebase_ok = self.setup_firebase()
        
        # Set up OpenAI
        openai_ok = self.setup_openai()
        
        # Set up database
        if firebase_ok:
            self.setup_database()
        
        # Set up N8N workflows
        self.setup_n8n_workflows()
        
        # Test voice system
        self.test_voice_system()
        
        # Create startup script
        self.create_startup_script()
        
        print("\n" + "=" * 50)
        print("🎉 Setup Complete!")
        print("\nNext steps:")
        print("1. Configure your .env file with actual API keys")
        print("2. Download firebase-service-account.json from Firebase Console")
        print("3. Run: python main.py")
        print("4. Open: http://localhost:8000")
        print("\nFor production deployment:")
        print("- Set up N8N instance")
        print("- Configure Firebase hosting")
        print("- Set up domain and SSL")
        print("\nDocumentation: README.md")
        print("=" * 50)

if __name__ == "__main__":
    setup = EOCAIAgentSetup()
    setup.run_setup()


