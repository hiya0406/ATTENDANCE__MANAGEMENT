import pickle
import os
import numpy as np
import face_recognition
from typing import Dict, Optional

class FaceRecognitionService:
    def __init__(self):
        self.face_encodings: Dict[int, np.ndarray] = {}
        self.encoding_file = "face_encodings.pkl"
        self.load_encodings()
    
    def load_encodings(self):
        if os.path.exists(self.encoding_file):
            with open(self.encoding_file, 'rb') as f:
                self.face_encodings = pickle.load(f)
    
    def save_encodings(self):
        with open(self.encoding_file, 'wb') as f:
            pickle.dump(self.face_encodings, f)
    
    def register_face(self, user_id: int, face_encoding: np.ndarray):
        self.face_encodings[user_id] = face_encoding
        self.save_encodings()
    
    def recognize_face(self, face_encoding: np.ndarray, tolerance: float = 0.6) -> Optional[int]:
        if not self.face_encodings:
            return None
        
        known_encodings = list(self.face_encodings.values())
        known_user_ids = list(self.face_encodings.keys())
        
        distances = face_recognition.face_distance(known_encodings, face_encoding)
        
        if len(distances) > 0:
            min_distance = min(distances)
            if min_distance <= tolerance:
                return known_user_ids[np.argmin(distances)]
        
        return None
    
    def remove_face(self, user_id: int):
        if user_id in self.face_encodings:
            del self.face_encodings[user_id]
            self.save_encodings()
    
    def get_all_registered_users(self) -> list:
        return list(self.face_encodings.keys())
