"""
FastAPI Backend Server for Recurrence-Based Time OTP Authentication System
Handles OTP storage, updates, and verification via REST API
"""

from fastapi import FastAPI, HTTPException, Header, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
from typing import Optional
import time
import config

# Initialize FastAPI app
app = FastAPI(
    title="OTP Authentication API",
    description="REST API for Recurrence-Based Time OTP System",
    version="1.0.0"
)

# Enable CORS for Streamlit apps
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for current OTP
class OTPStorage:
    """Simple in-memory storage for current OTP and metadata"""
    def __init__(self):
        self.current_otp: Optional[str] = None
        self.timestamp: Optional[int] = None
        self.time_slice: Optional[int] = None
        self.validity_duration: int = config.time_slice_duration
        
    def update(self, otp: str, timestamp: int, time_slice: int, validity_duration: int = None):
        """Update stored OTP with new values"""
        self.current_otp = otp
        self.timestamp = timestamp
        self.time_slice = time_slice
        if validity_duration is not None:
            self.validity_duration = validity_duration
        
    def verify(self, otp: str) -> bool:
        """Verify if provided OTP matches current valid OTP"""
        if not self.current_otp:
            return False
            
        # Check if OTP has expired using custom validity duration
        current_time = int(time.time())
        if self.timestamp and (current_time - self.timestamp) > self.validity_duration:
            return False
            
        return otp == self.current_otp
        
    def get_current(self) -> dict:
        """Get current OTP data"""
        return {
            "otp": self.current_otp,
            "timestamp": self.timestamp,
            "time_slice": self.time_slice,
            "expired": self._is_expired()
        }
        
    def _is_expired(self) -> bool:
        """Check if current OTP has expired"""
        if not self.timestamp:
            return True
        return (int(time.time()) - self.timestamp) > self.validity_duration

# Initialize storage
otp_storage = OTPStorage()

# Request/Response models
class OTPUpdateRequest(BaseModel):
    """Model for OTP update requests"""
    otp: str
    timestamp: int
    time_slice: int
    validity_duration: Optional[int] = config.time_slice_duration

class OTPVerifyRequest(BaseModel):
    """Model for OTP verification requests"""
    otp: str

class OTPVerifyResponse(BaseModel):
    """Model for OTP verification responses"""
    valid: bool
    message: str

class OTPCurrentResponse(BaseModel):
    """Model for current OTP responses"""
    otp: Optional[str]
    timestamp: Optional[int]
    time_slice: Optional[int]
    expired: bool

# Helper function to verify API key
def verify_api_key(x_api_key: Optional[str] = Header(None)) -> bool:
    """Verify API key in request header"""
    return x_api_key == config.api_key

# API Endpoints
@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "service": "OTP Authentication API",
        "status": "running",
        "endpoints": [
            "POST /otp/update",
            "POST /otp/verify",
            "GET /otp/current"
        ]
    }

@app.post("/otp/update", status_code=status.HTTP_200_OK)
async def update_otp(
    request: OTPUpdateRequest,
    x_api_key: Optional[str] = Header(None)
):
    """
    Update the current OTP
    Requires API key authentication
    """
    # Verify API key
    if not verify_api_key(x_api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )
    
    # Update OTP in storage
    otp_storage.update(
        otp=request.otp,
        timestamp=request.timestamp,
        time_slice=request.time_slice,
        validity_duration=request.validity_duration
    )
    
    return {
        "status": "success",
        "message": "OTP updated successfully",
        "timestamp": request.timestamp
    }

@app.post("/otp/verify", response_model=OTPVerifyResponse)
async def verify_otp(
    request: OTPVerifyRequest,
    x_api_key: Optional[str] = Header(None)
):
    """
    Verify an OTP
    Requires API key authentication
    """
    # Verify API key
    if not verify_api_key(x_api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )
    
    # Verify OTP
    is_valid = otp_storage.verify(request.otp)
    
    return OTPVerifyResponse(
        valid=is_valid,
        message="OTP is valid" if is_valid else "Invalid or expired OTP"
    )

@app.get("/otp/current", response_model=OTPCurrentResponse)
async def get_current_otp():
    """
    Get current OTP (for testing purposes)
    No authentication required for testing
    """
    current_data = otp_storage.get_current()
    
    return OTPCurrentResponse(
        otp=current_data["otp"],
        timestamp=current_data["timestamp"],
        time_slice=current_data["time_slice"],
        expired=current_data["expired"]
    )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": int(time.time())
    }

if __name__ == "__main__":
    import uvicorn
    import socket
    
    # Get local IP address
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    
    print("Starting FastAPI OTP Server...")
    print(f"API Key: {config.api_key}")
    print(f"Server running at:")
    print(f"  - Local: http://localhost:8000")
    print(f"  - Network: http://{local_ip}:8000")
    print(f"Documentation: http://localhost:8000/docs")
    print("\nTo access from other devices on the network:")
    print(f"  Update config.py: api_url = 'http://{local_ip}:8000'")
    
    # Run the server on all interfaces for network access
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=True
    )
