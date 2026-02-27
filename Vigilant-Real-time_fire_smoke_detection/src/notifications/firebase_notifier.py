import firebase_admin
from firebase_admin import credentials, messaging, storage
import os
from datetime import datetime
import uuid

class FirebaseNotifier:
    def __init__(self, cred_path: str = "firebase-service-account.json"):

        if not firebase_admin._apps:
            if not os.path.exists(cred_path):
                raise FileNotFoundError(f"Firebase service account not found: {cred_path}\n"
                                      "Download it from Firebase Console → Project Settings → Service Accounts")
            
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred, {
                'storageBucket': os.getenv('FIREBASE_STORAGE_BUCKET')  
            })
            print("Firebase Admin SDK initialized successfully")

        self.bucket = storage.bucket()

    def upload_image(self, local_path: str) -> str:

        filename = f"alerts/{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}.jpg"
        blob = self.bucket.blob(filename)
        blob.upload_from_filename(local_path)
        blob.make_public()
        
        print(f"Image uploaded to Firebase Storage: {blob.public_url}")
        return blob.public_url

    def send_push_notification(self, 
                               tokens: list = None, 
                               topic: str = None,
                               title: str = "FIRE / SMOKE DETECTED!",
                               body: str = "Immediate attention required!",
                               image_url: str = None,
                               confidence: float = 0.0):
        """
        Send FCM notification to tokens OR topic with image
        """
        notification = messaging.Notification(
            title=title,
            body=body,
            image=image_url
        )

        data_payload = {
            "confidence": str(confidence),
            "timestamp": datetime.now().isoformat(),
            "type": "fire_alert",
            "image_url": image_url or ""
        }

        try:
            if topic:
                message = messaging.Message(
                    notification=notification,
                    data=data_payload,
                    topic=topic
                )
                response = messaging.send(message)
                print(f"FCM sent to topic '{topic}': {response}")
                
            elif tokens:
                message = messaging.MulticastMessage(
                    notification=notification,
                    data=data_payload,
                    tokens=tokens
                )
                response = messaging.send_each_for_multicast(message)
                print(f"FCM sent to {len(tokens)} tokens | Success: {response.success_count}")
            
            else:
                print("No tokens or topic provided for notification")
                
        except Exception as e:
            print(f"FCM Error: {e}")