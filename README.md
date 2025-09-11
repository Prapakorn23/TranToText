# PDF to Text Converter & Summarizer

เว็บแอปแปลงไฟล์ PDF, DOCX, TXT เป็นข้อความ และสรุปเนื้อหาแบบเล่าเรื่อง รองรับภาษาไทยและอังกฤษ

## ✨ คุณสมบัติหลัก

- 📄 **แปลงไฟล์**: PDF, DOCX, TXT → ข้อความล้วน
- 🖼️ **แปลงรูปภาพ**: JPG, PNG, GIF, BMP, TIFF → ข้อความด้วย OCR
- 🔍 **OCR อัตโนมัติ**: รองรับไฟล์สแกนและรูปภาพ
- 🤖 **สรุป AI**: ใช้ SCB10X/typhoon-7b model ผ่าน FastAPI
- 🌏 **ภาษา**: รองรับไทยและอังกฤษ
- 💾 **ดาวน์โหลด**: บันทึกผลลัพธ์เป็นไฟล์ .txt

## 🚀 วิธีติดตั้งและใช้งาน

### ขั้นตอนที่ 1: ติดตั้งโปรแกรม
```powershell
# เปิด PowerShell ในโฟลเดอร์โปรเจกต์
cd C:\Users\praph\Desktop\pdf2text

# สร้างและเปิดใช้งาน virtual environment
python -m venv .venv
. .venv\Scripts\Activate.ps1

# ติดตั้งแพ็กเกจที่จำเป็น
pip install --upgrade pip
pip install -r requirements.txt
```

### ขั้นตอนที่ 2: รัน Typhoon API Service
```powershell
# รัน Typhoon API service (ใน terminal แรก)
python run_typhoon_api.py
```

หรือใช้ batch script:
```powershell
run_typhoon_api.bat
```

### ขั้นตอนที่ 3: รัน Flask App
```powershell
# รัน Flask app (ใน terminal ที่สอง)
python app.py
```

เปิดเบราว์เซอร์ไปที่: `http://localhost:5000`

## 🎯 วิธีใช้งาน

### 1. อัปโหลดไฟล์
- คลิก "เลือกไฟล์" → เลือกไฟล์ PDF, DOCX, หรือ TXT
- กด "แปลงเป็นข้อความ"
- ระบบจะแสดงข้อความที่แปลงได้

### 2. สรุปข้อความ
- เลือก "โมเดล: Typhoon" (แนะนำ) หรือ "โมเดล: ภายในเครื่อง"
- ติ๊ก "สรุปเป็นภาษาไทย" (ถ้าต้องการ)
- กด "สรุปข้อความ"
- ระบบจะแสดงสรุปแบบเล่าเรื่อง

### 3. ดาวน์โหลดผลลัพธ์
- กด "ดาวน์โหลด .txt" เพื่อบันทึกข้อความ
- กด "ดาวน์โหลดสรุป" เพื่อบันทึกสรุป

## 🔧 การแก้ไขปัญหา

### ❌ ปัญหา: Typhoon API ไม่ทำงาน
**สาเหตุ**: API service ไม่ได้รัน
**แก้ไข**:
1. ตรวจสอบว่า Typhoon API service รันอยู่ที่ port 8000
2. ทดสอบ: `curl http://localhost:8000/health`
3. รันใหม่: `python run_typhoon_api.py`

### ❌ ปัญหา: โมเดลโหลดช้า
**สาเหตุ**: ครั้งแรกจะโหลด model จาก internet (ประมาณ 7B parameters)
**แก้ไข**: รอสักครู่ model จะถูก cache ไว้

### ❌ ปัญหา: OCR ไม่ทำงาน
**สาเหตุ**: ไม่ติดตั้ง Tesseract OCR
**แก้ไข**:

**Windows:**
1. ดาวน์โหลด [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki)
2. ติดตั้งและเพิ่มลง PATH
3. รีสตาร์ท PowerShell/Command Prompt

**macOS:**
```bash
brew install tesseract tesseract-lang
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-tha
```

**การทดสอบ:**
```bash
tesseract --version
```

## 📁 โครงสร้างไฟล์

```
pdf2text/
├── app.py                    # Flask app หลัก
├── run_typhoon_api.py        # Typhoon API service
├── run_typhoon_api.bat       # Batch script สำหรับ Windows
├── test_typhoon_api.py       # Test script สำหรับ Typhoon API
├── requirements.txt          # รายการแพ็กเกจ
├── apis/                     # API services
│   ├── typhoon_summarizer_api.py # FastAPI Typhoon service
│   └── typhoon_client.py     # Typhoon API client
├── extractors/               # แปลงไฟล์เป็นข้อความ
├── summarizers/              # สรุปข้อความด้วย AI
├── templates/                # หน้าเว็บ
└── static/                   # CSS และ JavaScript
```

## 🧪 ทดสอบระบบ

### ทดสอบ Typhoon API
```powershell
# ตรวจสอบ health
curl http://localhost:8000/health

# ทดสอบสรุป
curl -X POST "http://localhost:8000/summarize" -H "Content-Type: application/json" -d "{\"text\":\"ทดสอบข้อความภาษาไทย\"}"

# หรือใช้ test script
python test_typhoon_api.py
```

### ทดสอบโมเดลภายในเครื่อง
```powershell
python -c "from summarizers.text_summarizer import summarize_text; print(summarize_text('ทดสอบข้อความ', lang='th', provider='local'))"
```

## 📋 แพ็กเกจที่ใช้

### หลัก
- `Flask` - เว็บแอป
- `FastAPI` - Typhoon API service
- `PyMuPDF` - อ่าน PDF
- `python-docx` - อ่าน DOCX
- `chardet` - ตรวจจับ encoding

### AI/ML
- `transformers` - Typhoon model
- `torch` - PyTorch
- `accelerate` - Model acceleration
- `bitsandbytes` - Memory optimization
- `requests` - HTTP client

### OCR และ Image Processing
- `pytesseract` - Tesseract OCR engine
- `pdf2image` - แปลง PDF เป็นรูป
- `Pillow` - จัดการรูปภาพ
- `opencv-python` - ประมวลผลภาพขั้นสูง

## 🔒 ความปลอดภัย

- ตรวจสอบนามสกุลไฟล์ก่อนอัปโหลด
- ไม่แสดงข้อมูลภายในในข้อความ error
- API service รันแยกจาก web app

## 💡 เคล็ดลับ

1. **ไฟล์สแกน**: ใช้ OCR อัตโนมัติเมื่อไม่พบข้อความ
2. **ภาษาไทย**: ตรวจจับอัตโนมัติจากตัวอักษรไทย
3. **ข้อความยาว**: สรุปเป็นหลายส่วนอัตโนมัติ
4. **Typhoon Model**: ใช้ SCB10X/typhoon-7b ที่มีประสิทธิภาพสูงและรองรับภาษาไทยได้ดี
5. **API Service**: แยก service ทำให้ระบบเสถียรกว่า

## 🆘 สนับสนุน

หากมีปัญหา:
1. ตรวจสอบ error ในคอนโซล
2. ตรวจสอบว่า Typhoon API service รันอยู่
3. ทดสอบ API: `curl http://localhost:8000/health`
4. ตรวจสอบการเชื่อมต่ออินเทอร์เน็ต

