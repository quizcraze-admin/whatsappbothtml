"""
QR code utilities for generating base64 encoded QR images
"""
import qrcode
import base64
from io import BytesIO
from typing import Optional

def generate_qr_base64(qr_text: str, size: int = 10, border: int = 5) -> Optional[str]:
    """
    Generate QR code from text and return as base64 encoded image
    
    Args:
        qr_text: Text to encode in QR code
        size: QR code box size
        border: QR code border width
        
    Returns:
        Base64 encoded PNG image string or None if failed
    """
    try:
        # Create QR code
        qr = qrcode.QRCode(version=1, box_size=size, border=border)
        qr.add_data(qr_text)
        qr.make(fit=True)
        
        # Generate image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to base64
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        qr_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        return f"data:image/png;base64,{qr_base64}"
        
    except Exception as e:
        print(f"Error generating QR code: {str(e)}")
        return None

def validate_qr_text(text: str) -> bool:
    """
    Validate if text is suitable for QR code generation
    
    Args:
        text: Text to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not text or len(text.strip()) == 0:
        return False
    
    # Check if text is not too long for QR code
    if len(text) > 1000:
        return False
    
    return True 