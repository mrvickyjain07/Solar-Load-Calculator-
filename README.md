# Solar Load Calculator

An AI-native tool to extract data from Maharashtra (MSEDCL) electricity bills and auto-populate a solar load calculation Excel template.

## Features

- **Upload** JPEG / PNG / PDF electricity bills
- **Extract** 14+ fields using Google Gemini Vision AI
- **Validate** extracted values with confidence scores
- **Populate** Excel template while preserving all formulas
- **Download** completed solar sizing workbook
<img width="1914" height="1197" alt="Screenshot 2026-06-04 185023" src="https://github.com/user-attachments/assets/e4d91486-000f-4f41-a735-803e0f8de624" />
<img width="1918" height="1184" alt="Screenshot 2026-06-04 185029" src="https://github.com/user-attachments/assets/0adc8885-75e1-4db7-b6fa-7493fe0230d4" />
<img width="1919" height="1199" alt="Screenshot 2026-06-04 185034" src="https://github.com/user-attachments/assets/611591f8-22bd-4cc7-b723-c4d6992a4033" />
<img width="1916" height="1062" alt="image" src="https://github.com/user-attachments/assets/8a542b74-52c7-4b3f-9c06-2a93c9b8d19c" />



## Quick Start

### 1. Clone / download this folder

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set your API key
```bash
cp .env.example .env
# Edit .env and set GEMINI_API_KEY=your_key_here
```

### 4. Run the app
```bash
streamlit run main.py
```

### 5. Open browser
Navigate to `http://localhost:8501`

## Project Structure

```
solar-load-calculator/
├── src/
│   ├── extraction/         # Gemini Vision + schema + OCR fallback
│   ├── preprocessing/      # OpenCV image processing + PDF converter
│   ├── validation/         # Field validators + confidence scoring
│   ├── excel/              # openpyxl template loader + writer
│   ├── ui/                 # Streamlit app + components
│   └── utils/              # Config + logging
├── templates/              # Excel template (template.xlsx)
├── sample_bills/           # Sample MSEDCL bill images
├── output/                 # Generated Excel files
├── tests/                  # Unit + integration tests
├── mapping.json            # Cell address configuration
├── requirements.txt
└── .env.example
```

## Cell Mapping (template.xlsx — Sheet "Pranay HOME")

| Field | Consumer 1 | Consumer 2 |
|-------|-----------|-----------|
| Consumer Name | D1 | H1 |
| Consumer No | D2 | H2 |
| Fixed Charges | D3 | H3 |
| Sanctioned Load | D4 | H4 |
| Connection Type | D5 | H5 |
| Monthly Units (rows 9-20) | D9:D20 | H9:H20 |
| Latest Bill Amount | E20 | I20 |

## Running Tests

```bash
pytest tests/ -v
```

## Tech Stack

- Python 3.10+
- Streamlit (UI)
- Google Gemini Vision (AI extraction)
- OpenCV + pdf2image (preprocessing)
- openpyxl (Excel automation)
- Pydantic (schema validation)
