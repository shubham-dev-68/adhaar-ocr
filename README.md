# Aadhaar Card Data Extractor

A Python application that extracts structured data from Aadhaar card images and PDFs using OCR technology.

## Features

- **OCR Processing**: Uses PaddleOCR for high-accuracy text extraction
- **Multi-format Support**: Works with images (PNG, JPG, JPEG) and PDF files
- **Data Extraction**: Extracts key Aadhaar information including:
  - Aadhaar number (with validation)
  - Name
  - Date of Birth
  - Gender
  - Address
  - Father's name
  - Mobile number
  - Email address
- **Web Interface**: Simple Streamlit UI for file upload and data display
- **Data Export**: Download extracted data as text file

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. For PDF processing, you may need to install poppler-utils:
```bash
# On macOS
brew install poppler

# On Ubuntu/Debian
sudo apt-get install poppler-utils

# On Windows
# Download and install from: https://blog.alivate.com.au/poppler-windows/
```

## Usage

1. Run the Streamlit application:
```bash
streamlit run aadhaar_extractor.py
```

2. Open your web browser to the URL shown (typically http://localhost:8501)

3. Upload an Aadhaar card image or PDF file

4. View the extracted data and download if needed

## Technical Details

### OCR Engine
- **PaddleOCR**: Lightweight, high-accuracy OCR with multi-language support
- **Preprocessing**: Image denoising and adaptive thresholding for better accuracy
- **Text Processing**: Regex-based structured data extraction

### Validation
- **Aadhaar Number**: Uses Verhoeff algorithm for checksum validation
- **Data Cleaning**: Removes noise and formats extracted information

## File Structure

```
docscan/
├── aadhaar_extractor.py    # Main application
├── requirements.txt        # Python dependencies
└── README.md              # Documentation
```

## Supported Formats

- **Images**: PNG, JPG, JPEG
- **Documents**: PDF (converted to images for processing)

## Accuracy Tips

For best results:
- Use high-resolution, clear images
- Ensure good lighting and contrast
- Keep the Aadhaar card flat and unfolded
- Avoid blurry or skewed images

## Security Note

This tool is designed for legitimate document processing purposes. Always ensure compliance with data protection regulations and handle Aadhaar data securely.