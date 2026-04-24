from fastapi import FastAPI, HTTPException, Depends, File, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import json
import asyncio
from datetime import datetime
import cv2
import numpy as np
import face_recognition
from PIL import Image
import io
import base64

from database import get_db, engine, Base
from models import User, AttendanceRecord
from schemas import UserCreate, UserResponse, AttendanceResponse
from auth import get_current_user, create_access_token, verify_password
from face_service import FaceRecognitionService
from liveness_detection import LivenessDetector
from websocket_manager import ConnectionManager

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Attendance System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

face_service = FaceRecognitionService()
liveness_detector = LivenessDetector()
manager = ConnectionManager()

@app.post("/api/auth/login")
async def login(username: str, password: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer", "user": UserResponse.from_orm(user)}

@app.post("/api/users/", response_model=UserResponse)
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    db_user = User(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        hashed_password=user.password  # In production, hash this
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return UserResponse.from_orm(db_user)

@app.post("/api/users/{user_id}/register-face")
async def register_face(
    user_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    contents = await file.read()
    image = Image.open(io.BytesIO(contents))
    image_array = np.array(image)
    
    face_encodings = face_recognition.face_encodings(image_array)
    if not face_encodings:
        raise HTTPException(status_code=400, detail="No face detected in image")
    
    face_encoding = face_encodings[0]
    face_service.register_face(user_id, face_encoding)
    
    # Save face image
    filename = f"face_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    filepath = os.path.join("uploads", filename)
    image.save(filepath)
    
    user.face_image_path = filename
    db.commit()
    
    return {"message": "Face registered successfully"}

@app.post("/api/attendance/mark")
async def mark_attendance(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    contents = await file.read()
    image = Image.open(io.BytesIO(contents))
    image_array = np.array(image)
    
    # Liveness detection
    is_live = liveness_detector.detect_liveness(image_array)
    if not is_live:
        raise HTTPException(status_code=400, detail="Liveness detection failed. Please ensure you are a live person.")
    
    # Face recognition
    face_encodings = face_recognition.face_encodings(image_array)
    if not face_encodings:
        raise HTTPException(status_code=400, detail="No face detected")
    
    face_encoding = face_encodings[0]
    user_id = face_service.recognize_face(face_encoding)
    
    if not user_id:
        raise HTTPException(status_code=401, detail="Face not recognized")
    
    # Check if already marked today
    today = datetime.now().date()
    existing = db.query(AttendanceRecord).filter(
        AttendanceRecord.user_id == user_id,
        AttendanceRecord.date == today
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Attendance already marked for today")
    
    # Mark attendance
    attendance = AttendanceRecord(
        user_id=user_id,
        date=today,
        check_in=datetime.now(),
        status="present"
    )
    db.add(attendance)
    db.commit()
    db.refresh(attendance)
    
    # Notify via WebSocket
    await manager.broadcast(json.dumps({
        "type": "attendance_marked",
        "user_id": user_id,
        "timestamp": datetime.now().isoformat()
    }))
    
    return {"message": "Attendance marked successfully", "attendance_id": attendance.id}

@app.get("/api/attendance/", response_model=List[AttendanceResponse])
async def get_attendance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    date: Optional[str] = None
):
    query = db.query(AttendanceRecord).join(User)
    
    if date:
        query = query.filter(AttendanceRecord.date == date)
    
    records = query.all()
    return [AttendanceResponse.from_orm(record) for record in records]

@app.get("/api/users/", response_model=List[UserResponse])
async def get_users(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    users = db.query(User).all()
    return [UserResponse.from_orm(user) for user in users]

@app.get("/api/attendance/stats")
async def get_attendance_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    total_users = db.query(User).count()
    today = datetime.now().date()
    present_today = db.query(AttendanceRecord).filter(
        AttendanceRecord.date == today,
        AttendanceRecord.status == "present"
    ).count()
    
    return {
        "total_users": total_users,
        "present_today": present_today,
        "absent_today": total_users - present_today,
        "attendance_rate": (present_today / total_users * 100) if total_users > 0 else 0
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.send_personal_message(f"Echo: {data}", websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
