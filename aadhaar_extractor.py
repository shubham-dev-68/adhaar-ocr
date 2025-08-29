import re
import cv2
import numpy as np
from PIL import Image
from paddleocr import PaddleOCR
from pdf2image import convert_from_path
import streamlit as st
from datetime import datetime


class AadhaarExtractor:
    def __init__(self):
        self.ocr = PaddleOCR(use_textline_orientation=True, lang='en')
        
    def preprocess_image(self, image):
        """Preprocess image for better OCR results"""
        if isinstance(image, Image.Image):
            image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply denoising
        denoised = cv2.fastNlMeansDenoising(gray)
        
        # Apply adaptive threshold
        thresh = cv2.adaptiveThreshold(denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
        
        return thresh
    
    def extract_text_from_image(self, image_path):
        """Extract text from image using PaddleOCR"""
        try:
            image = Image.open(image_path)
            image_np = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)  # Convert PIL to OpenCV format (BGR)

            # Optional: You can still preprocess for better OCR
            # processed_image = self.preprocess_image(image)

            # Run OCR directly on the image array (not thresholded version)
            result = self.ocr.ocr(image_np)  # ✅ Correct input
            print(result)

            # Extract text from OCR result
            text_lines = []
            if result and len(result) > 0:
                # New PaddleOCR format with 'rec_texts' key
                if isinstance(result[0], dict) and 'rec_texts' in result[0]:
                    text_lines = result[0]['rec_texts']
                # Legacy format - list of detections
                elif isinstance(result[0], list):
                    for line in result[0]:
                        if len(line) >= 2 and len(line[1]) >= 1:
                            text_lines.append(line[1][0])

            return ' '.join(text_lines)
        except Exception as e:
            st.error(f"Error processing image: {str(e)}")
            return ""

    
    def extract_text_from_pdf(self, pdf_path):
        """Extract text from PDF by converting to images"""
        try:
            pages = convert_from_path(pdf_path, 300)
            all_text = ""
            
            for page in pages:
                processed_image = self.preprocess_image(page)
                result = self.ocr.ocr(np.array(processed_image))
                
                if result and len(result) > 0:
                    # New PaddleOCR format with 'rec_texts' key
                    if isinstance(result[0], dict) and 'rec_texts' in result[0]:
                        all_text += ' '.join(result[0]['rec_texts']) + " "
                    # Legacy format - list of detections
                    elif isinstance(result[0], list):
                        for line in result[0]:
                            if len(line) >= 2 and len(line[1]) >= 1:
                                all_text += line[1][0] + " "
            
            return all_text
        except Exception as e:
            st.error(f"Error processing PDF: {str(e)}")
            return ""
    
    def extract_aadhaar_data(self, text):
        """Extract structured Aadhaar data from OCR text"""
        data = {
            'aadhaar_number': '',
            'name': '',
            'dob': '',
            'gender': '',
            'address': '',
            'father_name': '',
            'mobile': '',
            'email': ''
        }
        
        # Clean text
        text = text.replace('\n', ' ').strip()
        
        # Extract Aadhaar number (12 digits, can be spaced)
        aadhaar_patterns = [
            r'\b\d{4}\s*\d{4}\s*\d{4}\b',  # XXXX XXXX XXXX format
            r'\b\d{12}\b'  # XXXXXXXXXXXX format
        ]
        
        for pattern in aadhaar_patterns:
            match = re.search(pattern, text)
            if match:
                data['aadhaar_number'] = re.sub(r'\s', '', match.group())
                break
        
        # Extract DOB patterns
        dob_patterns = [
            r'DOB[:\s]*(\d{2}[/-]\d{2}[/-]\d{4})',
            r'Date of Birth[:\s]*(\d{2}[/-]\d{2}[/-]\d{4})',
            r'(\d{2}[/-]\d{2}[/-]\d{4})'
        ]
        
        for pattern in dob_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data['dob'] = match.group(1)
                break
        
        # Extract Gender
        gender_match = re.search(r'\b(Male|Female|MALE|FEMALE|M|F)\b', text, re.IGNORECASE)
        if gender_match:
            gender = gender_match.group(1).upper()
            data['gender'] = 'Male' if gender in ['MALE', 'M'] else 'Female'
        
        # Extract Name (usually appears after "Government of India" or before Father's name)
        name_patterns = [
            r'Government of India\s*([A-Za-z\s]+?)(?:S/O|D/O|W/O)',
            r'भारत सरकार\s*([A-Za-z\s]+?)(?:S/O|D/O|W/O)',
            r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s*(?:S/O|D/O|W/O)'
        ]
        
        for pattern in name_patterns:
            match = re.search(pattern, text, re.MULTILINE | re.IGNORECASE)
            if match:
                data['name'] = match.group(1).strip()
                break
        
        # Extract Father's name
        father_patterns = [
            r'(?:S/O|Son of|Father)[:\s]*([A-Za-z\s]+)',
            r'(?:पिता का नाम)[:\s]*([A-Za-z\s]+)'
        ]
        
        for pattern in father_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data['father_name'] = match.group(1).strip()
                break
        
        # Extract Address (usually after PIN code or before mobile)
        address_patterns = [
            r'Address[:\s]*([^0-9]{10,}?)(?:\d{6}|\+91|\d{10})',
            r'पता[:\s]*([^0-9]{10,}?)(?:\d{6}|\+91|\d{10})'
        ]
        
        for pattern in address_patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                data['address'] = match.group(1).strip()
                break
        
        # Extract Mobile number
        mobile_match = re.search(r'(?:\+91[\s-]?)?([6-9]\d{9})', text)
        if mobile_match:
            data['mobile'] = mobile_match.group(1)
        
        # Extract Email
        email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        if email_match:
            data['email'] = email_match.group()
        
        return data
    
    def validate_aadhaar_number(self, aadhaar):
        """Validate Aadhaar number using Verhoeff algorithm"""
        if not aadhaar or len(aadhaar) != 12:
            return False
            
        # Verhoeff algorithm implementation
        d = [
            [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
            [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
            [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
            [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
            [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
            [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
            [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
            [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
            [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
            [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
        ]
        
        p = [
            [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
            [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
            [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
            [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
            [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
            [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
            [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
            [7, 0, 4, 6, 9, 1, 3, 2, 5, 8]
        ]
        
        inv = [0, 4, 3, 2, 1, 5, 6, 7, 8, 9]
        
        c = 0
        myArray = [int(x) for x in reversed(aadhaar)]
        
        for i in range(len(myArray)):
            c = d[c][p[i % 8][myArray[i]]]
        
        return c == 0


def main():
    st.set_page_config(page_title="Aadhaar Data Extractor", layout="wide")
    
    st.title("🔍 Aadhaar Card Data Extractor")
    st.markdown("Upload an image or PDF of an Aadhaar card to extract information")
    
    # Initialize extractor
    if 'extractor' not in st.session_state:
        with st.spinner("Initializing OCR engine..."):
            st.session_state.extractor = AadhaarExtractor()
    
    # File upload
    uploaded_file = st.file_uploader(
        "Choose an Aadhaar card file",
        type=['png', 'jpg', 'jpeg', 'pdf'],
        help="Upload a clear image or PDF of the Aadhaar card"
    )
    
    if uploaded_file is not None:
        # Save uploaded file temporarily
        file_path = f"/tmp/{uploaded_file.name}"
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        # Display uploaded file
        if uploaded_file.type.startswith('image'):
            st.image(uploaded_file, caption="Uploaded Aadhaar Card", width='stretch')
        
        # Extract data
        with st.spinner("Extracting data..."):
            if uploaded_file.type == 'application/pdf':
                raw_text = st.session_state.extractor.extract_text_from_pdf(file_path)
            else:
                raw_text = st.session_state.extractor.extract_text_from_image(file_path)
            
            if raw_text:
                extracted_data = st.session_state.extractor.extract_aadhaar_data(raw_text)
                
                # Display results
                st.success("Data extracted successfully!")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("📋 Extracted Information")
                    
                    # Aadhaar Number with validation
                    aadhaar_num = extracted_data['aadhaar_number']
                    is_valid = st.session_state.extractor.validate_aadhaar_number(aadhaar_num)
                    status_icon = "✅" if is_valid else "❌"
                    st.write(f"**Aadhaar Number:** {aadhaar_num} {status_icon}")
                    
                    st.write(f"**Name:** {extracted_data['name']}")
                    st.write(f"**Date of Birth:** {extracted_data['dob']}")
                    st.write(f"**Gender:** {extracted_data['gender']}")
                    st.write(f"**Father's Name:** {extracted_data['father_name']}")
                    st.write(f"**Mobile:** {extracted_data['mobile']}")
                    st.write(f"**Email:** {extracted_data['email']}")
                    st.write(f"**Address:** {extracted_data['address']}")
                
                with col2:
                    st.subheader("📄 Raw OCR Text")
                    st.text_area("Extracted Text", raw_text, height=400)
                
                # Download extracted data
                st.subheader("💾 Download Data")
                data_str = "\n".join([f"{k}: {v}" for k, v in extracted_data.items() if v])
                st.download_button(
                    label="Download as Text File",
                    data=data_str,
                    file_name=f"aadhaar_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                )
            
            else:
                st.error("Could not extract text from the file. Please ensure the image is clear and readable.")


if __name__ == "__main__":
    main()