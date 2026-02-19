import re
import pytesseract
from PIL import Image
import cv2
import numpy as np
import os

class BloodReportParser:
    """
    Utility class to parse blood report images/PDFs using OCR and regex.
    """
    
    def __init__(self, tesseract_path=None):
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        else:
            # Common Windows path for Tesseract
            default_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
            if os.path.exists(default_path):
                pytesseract.pytesseract.tesseract_cmd = default_path
        # If not provided and default doesn't exist, it assumes tesseract is in the system PATH
    
    def preprocess_image(self, image_path):
        """
        Preprocess image for better OCR accuracy.
        """
        # Read image using OpenCV
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not read image at {image_path}")
            
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding to get binary image
        # threshold = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
        
        # Noise removal
        # kernel = np.ones((1, 1), np.uint8)
        # gray = cv2.dilate(gray, kernel, iterations=1)
        # gray = cv2.erode(gray, kernel, iterations=1)
        
        return gray

    def extract_text(self, image_path):
        """
        Extract text from image using pytesseract.
        """
        try:
            # Preprocess image
            processed_img = self.preprocess_image(image_path)
            
            # Convert OpenCV image to PIL image for pytesseract
            pil_img = Image.fromarray(processed_img)
            
            # Run OCR
            text = pytesseract.image_to_string(pil_img)
            return text
        except Exception as e:
            print(f"OCR Error: {str(e)}")
            # Fallback to direct OCR if preprocessing fails
            try:
                return pytesseract.image_to_string(Image.open(image_path))
            except Exception as e2:
                print(f"Fallback OCR Error: {str(e2)}")
                return ""

    def parse_values(self, text):
        """
        Parse relevant health parameters from extracted text using regex.
        """
        results = {
            'glucose': None,
            'hba1c': None,
            'insulin': None,
            'bmi': None,
            'blood_pressure': None,
            'age': None,
            'gender': None
        }
        
        # Regex patterns (case-insensitive)
        patterns = {
            'glucose': [
                r'(?i)(?:glucose|blood\s*sugar|fbs|ppbs|rbs)\s*(?:\([^)]*\))?\s*[:\-]?\s*(\d+(?:\.\d+)?)',
                r'(?i)fasting\s*(?:blood\s*sugar|glucose)\s*[:\-]?\s*(\d+(?:\.\d+)?)',
                r'(?i)post\s*prandial\s*(?:blood\s*sugar|glucose)\s*[:\-]?\s*(\d+(?:\.\d+)?)'
            ],
            'hba1c': [
                r'(?i)hba1c\s*(?:\([^)]*\))?\s*[:\-]?\s*(\d+(?:\.\d+)?)',
                r'(?i)glycated\s*haemoglobin\s*[:\-]?\s*(\d+(?:\.\d+)?)'
            ],
            'insulin': [
                r'(?i)insulin\s*(?:fasting|random)?\s*[:\-]?\s*(\d+(?:\.\d+)?)'
            ],
            'bmi': [
                r'(?i)bmi\s*[:\-]?\s*(\d+(?:\.\d+)?)',
                r'(?i)body\s*mass\s*index\s*[:\-]?\s*(\d+(?:\.\d+)?)'
            ],
            'blood_pressure': [
                r'(?i)bp\s*[:\-]?\s*(\d{2,3}\s*/\s*\d{2,3})',
                r'(?i)blood\s*pressure\s*[:\-]?\s*(\d{2,3}\s*/\s*\d{2,3})',
                r'(?i)systolic\s*/\s*diastolic\s*[:\-]?\s*(\d{2,3}\s*/\s*\d{2,3})'
            ],
            'age': [
                r'(?i)age\s*[:\-]?\s*(\d+)',
                r'(?i)years\s*[:\-]?\s*(\d+)'
            ],
            'gender': [
                r'(?i)gender\s*[:\-]?\s*(male|female|other|m|f)',
                r'(?i)sex\s*[:\-]?\s*(male|female|other|m|f)'
            ]
        }
        
        for key, p_list in patterns.items():
            for pattern in p_list:
                match = re.search(pattern, text)
                if match:
                    val = match.group(1)
                    if key == 'gender':
                        val = val.lower()
                        if val.startswith('m'): val = 'Male'
                        elif val.startswith('f'): val = 'Female'
                        else: val = 'Other'
                    results[key] = val
                    break
                    
        return results

def process_report(image_path):
    """
    Main entry point to process a report.
    """
    parser = BloodReportParser()
    text = parser.extract_text(image_path)
    if not text:
        return {'success': False, 'error': 'No text could be extracted from the image.'}
    
    values = parser.parse_values(text)
    return {
        'success': True,
        'extracted_text': text,
        'values': values
    }
