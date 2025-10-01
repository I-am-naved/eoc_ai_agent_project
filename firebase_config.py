"""
Firebase Configuration and Setup for EOC AI Agent
Handles Firebase initialization, authentication, and database operations
"""

import firebase_admin
from firebase_admin import credentials, firestore, auth, storage
import os
from typing import Dict, List, Optional, Any
import json
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FirebaseManager:
    def __init__(self, project_id: str, service_account_path: Optional[str] = None):
        """
        Initialize Firebase manager
        
        Args:
            project_id: Firebase project ID
            service_account_path: Path to service account JSON file
        """
        self.project_id = project_id
        self.service_account_path = service_account_path
        self.db = None
        self.bucket = None
        self._initialize_firebase()
    
    def _initialize_firebase(self):
        """Initialize Firebase services"""
        try:
            # Initialize Firebase Admin SDK
            if not firebase_admin._apps:
                if self.service_account_path and os.path.exists(self.service_account_path):
                    cred = credentials.Certificate(self.service_account_path)
                else:
                    # Use default credentials (for production)
                    cred = credentials.ApplicationDefault()
                
                firebase_admin.initialize_app(cred, {
                    'storageBucket': f"{self.project_id}.appspot.com"
                })
            
            # Initialize services
            self.db = firestore.client()
            self.bucket = storage.bucket()
            
            logger.info("Firebase initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing Firebase: {e}")
            raise
    
    def create_user(self, email: str, password: str, display_name: str = None) -> Dict[str, Any]:
        """
        Create a new user
        
        Args:
            email: User email
            password: User password
            display_name: User display name
            
        Returns:
            User data
        """
        try:
            user = auth.create_user(
                email=email,
                password=password,
                display_name=display_name
            )
            
            # Create user document in Firestore
            user_data = {
                'uid': user.uid,
                'email': email,
                'display_name': display_name,
                'created_at': datetime.now(),
                'role': 'EOC Personnel',
                'agency': 'Unknown',
                'phone': '',
                'status': 'active'
            }
            
            self.db.collection('users').document(user.uid).set(user_data)
            
            logger.info(f"User created: {email}")
            return user_data
            
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            raise
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """
        Verify Firebase ID token
        
        Args:
            token: Firebase ID token
            
        Returns:
            Decoded token data
        """
        try:
            decoded_token = auth.verify_id_token(token)
            return decoded_token
        except Exception as e:
            logger.error(f"Error verifying token: {e}")
            raise
    
    def get_user_data(self, uid: str) -> Optional[Dict[str, Any]]:
        """
        Get user data from Firestore
        
        Args:
            uid: User UID
            
        Returns:
            User data or None
        """
        try:
            doc_ref = self.db.collection('users').document(uid)
            doc = doc_ref.get()
            
            if doc.exists:
                return doc.to_dict()
            return None
            
        except Exception as e:
            logger.error(f"Error getting user data: {e}")
            return None
    
    def update_user_data(self, uid: str, data: Dict[str, Any]) -> bool:
        """
        Update user data in Firestore
        
        Args:
            uid: User UID
            data: Data to update
            
        Returns:
            Success status
        """
        try:
            data['updated_at'] = datetime.now()
            self.db.collection('users').document(uid).update(data)
            logger.info(f"User data updated: {uid}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating user data: {e}")
            return False
    
    def add_document(self, collection: str, data: Dict[str, Any], doc_id: Optional[str] = None) -> str:
        """
        Add document to Firestore
        
        Args:
            collection: Collection name
            data: Document data
            doc_id: Optional document ID
            
        Returns:
            Document ID
        """
        try:
            data['created_at'] = datetime.now()
            data['updated_at'] = datetime.now()
            
            if doc_id:
                self.db.collection(collection).document(doc_id).set(data)
                return doc_id
            else:
                doc_ref = self.db.collection(collection).add(data)
                return doc_ref[1].id
                
        except Exception as e:
            logger.error(f"Error adding document: {e}")
            raise
    
    def get_documents(self, collection: str, filters: Optional[List[Dict]] = None, 
                     order_by: Optional[str] = None, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get documents from Firestore
        
        Args:
            collection: Collection name
            filters: List of filter dictionaries
            order_by: Field to order by
            limit: Maximum number of documents
            
        Returns:
            List of documents
        """
        try:
            query = self.db.collection(collection)
            
            # Apply filters
            if filters:
                for filter_dict in filters:
                    query = query.where(
                        filter_dict['field'],
                        filter_dict['operator'],
                        filter_dict['value']
                    )
            
            # Apply ordering
            if order_by:
                query = query.order_by(order_by)
            
            # Apply limit
            if limit:
                query = query.limit(limit)
            
            docs = query.stream()
            return [{'id': doc.id, **doc.to_dict()} for doc in docs]
            
        except Exception as e:
            logger.error(f"Error getting documents: {e}")
            return []
    
    def update_document(self, collection: str, doc_id: str, data: Dict[str, Any]) -> bool:
        """
        Update document in Firestore
        
        Args:
            collection: Collection name
            doc_id: Document ID
            data: Data to update
            
        Returns:
            Success status
        """
        try:
            data['updated_at'] = datetime.now()
            self.db.collection(collection).document(doc_id).update(data)
            logger.info(f"Document updated: {collection}/{doc_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating document: {e}")
            return False
    
    def delete_document(self, collection: str, doc_id: str) -> bool:
        """
        Delete document from Firestore
        
        Args:
            collection: Collection name
            doc_id: Document ID
            
        Returns:
            Success status
        """
        try:
            self.db.collection(collection).document(doc_id).delete()
            logger.info(f"Document deleted: {collection}/{doc_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting document: {e}")
            return False
    
    def upload_file(self, file_path: str, destination_path: str, 
                   content_type: Optional[str] = None) -> str:
        """
        Upload file to Firebase Storage
        
        Args:
            file_path: Local file path
            destination_path: Destination path in storage
            content_type: File content type
            
        Returns:
            Download URL
        """
        try:
            blob = self.bucket.blob(destination_path)
            
            if content_type:
                blob.content_type = content_type
            
            blob.upload_from_filename(file_path)
            blob.make_public()
            
            logger.info(f"File uploaded: {destination_path}")
            return blob.public_url
            
        except Exception as e:
            logger.error(f"Error uploading file: {e}")
            raise
    
    def download_file(self, source_path: str, destination_path: str) -> bool:
        """
        Download file from Firebase Storage
        
        Args:
            source_path: Source path in storage
            destination_path: Local destination path
            
        Returns:
            Success status
        """
        try:
            blob = self.bucket.blob(source_path)
            blob.download_to_filename(destination_path)
            
            logger.info(f"File downloaded: {source_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error downloading file: {e}")
            return False
    
    def delete_file(self, file_path: str) -> bool:
        """
        Delete file from Firebase Storage
        
        Args:
            file_path: File path in storage
            
        Returns:
            Success status
        """
        try:
            blob = self.bucket.blob(file_path)
            blob.delete()
            
            logger.info(f"File deleted: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting file: {e}")
            return False
    
    def setup_database_rules(self):
        """Set up Firestore security rules"""
        rules = """
        rules_version = '2';
        service cloud.firestore {
          match /databases/{database}/documents {
            // Users can only access their own data
            match /users/{userId} {
              allow read, write: if request.auth != null && request.auth.uid == userId;
            }
            
            // Documents are user-specific
            match /documents/{documentId} {
              allow read, write: if request.auth != null && 
                resource.data.user_id == request.auth.uid;
            }
            
            // EOC Personnel are user-specific
            match /eoc_personnel/{personnelId} {
              allow read, write: if request.auth != null && 
                resource.data.user_id == request.auth.uid;
            }
            
            // Incidents are user-specific
            match /incidents/{incidentId} {
              allow read, write: if request.auth != null && 
                resource.data.user_id == request.auth.uid;
            }
            
            // Resources are user-specific
            match /resources/{resourceId} {
              allow read, write: if request.auth != null && 
                resource.data.user_id == request.auth.uid;
            }
            
            // Reports are user-specific
            match /reports/{reportId} {
              allow read, write: if request.auth != null && 
                resource.data.user_id == request.auth.uid;
            }
            
            // Chat messages are user-specific
            match /chat_messages/{messageId} {
              allow read, write: if request.auth != null && 
                resource.data.user_id == request.auth.uid;
            }
          }
        }
        """
        
        logger.info("Firestore security rules configured")
        return rules
    
    def create_sample_data(self, user_id: str):
        """Create sample data for testing"""
        try:
            # Sample EOC Personnel
            personnel_data = [
                {
                    'name': 'John Smith',
                    'role': 'EOC Director',
                    'agency': 'Municipality',
                    'phone': '(555) 123-4567',
                    'email': 'john.smith@municipality.ca',
                    'status': 'active',
                    'user_id': user_id
                },
                {
                    'name': 'Sarah Johnson',
                    'role': 'Operations Chief',
                    'agency': 'Fire Department',
                    'phone': '(555) 234-5678',
                    'email': 'sarah.johnson@fire.ca',
                    'status': 'active',
                    'user_id': user_id
                }
            ]
            
            for person in personnel_data:
                self.add_document('eoc_personnel', person)
            
            # Sample Resources
            resources_data = [
                {
                    'name': 'Evacuation Bus #1',
                    'type': 'Transportation',
                    'status': 'available',
                    'location': 'Fire Station 1',
                    'contact': '(555) 111-2222',
                    'notes': 'Capacity: 50 passengers',
                    'user_id': user_id
                },
                {
                    'name': 'Emergency Generator',
                    'type': 'Power',
                    'status': 'available',
                    'location': 'Community Center',
                    'contact': '(555) 333-4444',
                    'notes': 'Backup power for emergency operations',
                    'user_id': user_id
                }
            ]
            
            for resource in resources_data:
                self.add_document('resources', resource)
            
            # Sample Documents
            documents_data = [
                {
                    'name': 'Community Emergency Plan 2024',
                    'type': 'file',
                    'category': 'Emergency Plans',
                    'description': 'Comprehensive emergency response plan for the community',
                    'user_id': user_id
                },
                {
                    'name': 'BC Emergency Management Act',
                    'type': 'url',
                    'category': 'Legislation',
                    'url': 'https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/96006_01',
                    'description': 'Provincial emergency management legislation',
                    'user_id': user_id
                }
            ]
            
            for doc in documents_data:
                self.add_document('documents', doc)
            
            logger.info("Sample data created successfully")
            
        except Exception as e:
            logger.error(f"Error creating sample data: {e}")

# Example usage
if __name__ == "__main__":
    # Initialize Firebase manager
    firebase_manager = FirebaseManager(
        project_id="your-project-id",
        service_account_path="firebase-service-account.json"
    )
    
    # Create a test user
    try:
        user_data = firebase_manager.create_user(
            email="test@example.com",
            password="testpassword123",
            display_name="Test User"
        )
        print(f"User created: {user_data}")
        
        # Create sample data
        firebase_manager.create_sample_data(user_data['uid'])
        
    except Exception as e:
        print(f"Error: {e}")
    
    # Test document operations
    try:
        # Add a document
        doc_id = firebase_manager.add_document('test_collection', {
            'title': 'Test Document',
            'content': 'This is a test document',
            'user_id': 'test_user_id'
        })
        print(f"Document added with ID: {doc_id}")
        
        # Get documents
        docs = firebase_manager.get_documents('test_collection')
        print(f"Retrieved {len(docs)} documents")
        
        # Update document
        success = firebase_manager.update_document('test_collection', doc_id, {
            'content': 'Updated content'
        })
        print(f"Document updated: {success}")
        
        # Delete document
        success = firebase_manager.delete_document('test_collection', doc_id)
        print(f"Document deleted: {success}")
        
    except Exception as e:
        print(f"Error with document operations: {e}")


