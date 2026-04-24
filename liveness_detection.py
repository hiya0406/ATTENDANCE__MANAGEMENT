import cv2
import numpy as np
from typing import Tuple

class LivenessDetector:
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
    
    def detect_liveness(self, image: np.ndarray) -> bool:
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Detect face
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            return False
        
        # For each face, check for eyes (basic liveness check)
        for (x, y, w, h) in faces:
            roi_gray = gray[y:y+h, x:x+w]
            eyes = self.eye_cascade.detectMultiScale(roi_gray)
            
            # Should detect at least 2 eyes for a real face
            if len(eyes) >= 2:
                return True
        
        return False
    
    def detect_blink(self, image_sequence: list) -> bool:
        # More sophisticated liveness detection using blink detection
        # This would require a sequence of images
        if len(image_sequence) < 3:
            return False
        
        eyes_closed_frames = 0
        
        for frame in image_sequence:
            gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            if len(faces) > 0:
                for (x, y, w, h) in faces:
                    roi_gray = gray[y:y+h, x:x+w]
                    eyes = self.eye_cascade.detectMultiScale(roi_gray)
                    
                    if len(eyes) < 2:
                        eyes_closed_frames += 1
        
        # If eyes were closed in at least one frame, likely a real person
        return eyes_closed_frames > 0
    
    def check_image_quality(self, image: np.ndarray) -> Tuple[bool, str]:
        # Check basic image quality metrics
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Check brightness
        brightness = np.mean(gray)
        if brightness < 50:
            return False, "Image too dark"
        elif brightness > 200:
            return False, "Image too bright"
        
        # Check blur
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        if laplacian_var < 100:
            return False, "Image too blurry"
        
        # Check contrast
        contrast = np.std(gray)
        if contrast < 30:
            return False, "Low contrast"
        
        return True, "Image quality acceptable"
