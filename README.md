# PDF to Text Converter & Summarizer

เว็บแอปแปลงไฟล์ PDF, DOCX, TXT เป็นข้อความ และสรุปเนื้อหาแบบเล่าเรื่อง รองรับภาษาไทยและอังกฤษ

## ✨ คุณสมบัติหลัก

- 📄 **แปลงไฟล์**: PDF, DOCX, TXT → ข้อความล้วน
- 🔍 **OCR**: รองรับไฟล์สแกน (รูปภาพ)
- 🤖 **สรุป AI**: เลือกได้ระหว่าง ChatGPT หรือโมเดลภายในเครื่อง
- 🌏 **ภาษา**: รองรับไทยและอังกฤษ
- 💾 **ดาวน์โหลด**: บันทึกผลลัพธ์เป็นไฟล์ .txt

## 🚀 วิธีติดตั้งและใช้งาน

### ขั้นตอนที่ 1: ติดตั้งโปรแกรม
```powershell
# เปิด PowerShell ในโฟลเดอร์โปรเจกต์
cd C:\Users\praph\Desktop\Pdf___

# สร้างและเปิดใช้งาน virtual environment
python -m venv .venv
. .venv\Scripts\Activate.ps1

# ติดตั้งแพ็กเกจที่จำเป็น
pip install --upgrade pip
pip install -r requirements.txt
```

### ขั้นตอนที่ 2: ตั้งค่า OpenAI (ทางเลือก)
หากต้องการใช้ ChatGPT สรุป:

**วิธีที่ 1: ไฟล์ .env**
```bash
# สร้างไฟล์ .env ในโฟลเดอร์โปรเจกต์
OPENAI_API_KEY=your_openai_api_key_here
```

**วิธีที่ 2: ตั้งค่าชั่วคราว**
```powershell
$env:OPENAI_API_KEY="your_openai_api_key_here"
```

### ขั้นตอนที่ 3: รันแอป
```powershell
python app.py
```

เปิดเบราว์เซอร์ไปที่: `http://localhost:5000`

## 🎯 วิธีใช้งาน

### 1. อัปโหลดไฟล์
- คลิก "เลือกไฟล์" → เลือกไฟล์ PDF, DOCX, หรือ TXT
- กด "แปลงเป็นข้อความ"
- ระบบจะแสดงข้อความที่แปลงได้

### 2. สรุปข้อความ
- เลือก "โมเดล: ChatGPT" (ถ้ามีคีย์) หรือ "โมเดล: ภายในเครื่อง"
- ติ๊ก "สรุปเป็นภาษาไทย" (ถ้าต้องการ)
- กด "สรุปข้อความ"
- ระบบจะแสดงสรุปแบบเล่าเรื่อง

### 3. ดาวน์โหลดผลลัพธ์
- กด "ดาวน์โหลด .txt" เพื่อบันทึกข้อความ
- กด "ดาวน์โหลดสรุป" เพื่อบันทึกสรุป

## 🔧 การแก้ไขปัญหา

### ❌ ปัญหา: ไม่สามารถเรียกใช้ OpenAI ได้
**สาเหตุ**: ไม่มีคีย์หรือคีย์ไม่ถูกต้อง
**แก้ไข**:
1. ตรวจสอบไฟล์ `.env` มี `OPENAI_API_KEY=your_key`
2. ทดสอบ: `python -m Testapi.testapi`
3. ตรวจสอบอินเทอร์เน็ต

### ❌ ปัญหา: OCR ไม่ทำงาน
**สาเหตุ**: ไม่ติดตั้ง Tesseract
**แก้ไข**:
1. ดาวน์โหลด Tesseract OCR
2. เพิ่มลงใน PATH
3. ติดตั้งภาษาไทย

### ❌ ปัญหา: โมเดลไม่โหลด
**สาเหตุ**: RAM ไม่พอ
**แก้ไข**: ใช้ "โมเดล: ภายในเครื่อง" แทน

## 📁 โครงสร้างไฟล์

```
Pdf___/
├── app.py                    # แอปหลัก
├── requirements.txt          # รายการแพ็กเกจ
├── .env                      # คีย์ API (สร้างเอง)
├── apis/                     # API สำหรับ OpenAI
├── extractors/               # แปลงไฟล์เป็นข้อความ
├── summarizers/              # สรุปข้อความด้วย AI
├── templates/                # หน้าเว็บ
├── static/                   # CSS และ JavaScript
└── Testapi/                  # ทดสอบ API
```

## 🧪 ทดสอบระบบ

### ทดสอบ OpenAI API
```powershell
python -m Testapi.testapi
```

**ผลลัพธ์ที่ควรได้**:
```
Testing OpenAI API...
OPENAI_API_KEY set: True
Client ready? True
Summary result: [สรุปข้อความภาษาไทย]
```

### ทดสอบโมเดลภายในเครื่อง
```powershell
python -c "from summarizers.text_summarizer import summarize_text; print(summarize_text('ทดสอบข้อความ', lang='th', provider='local'))"
```

## 📋 แพ็กเกจที่ใช้

### หลัก
- `Flask` - เว็บแอป
- `PyMuPDF` - อ่าน PDF
- `python-docx` - อ่าน DOCX
- `chardet` - ตรวจจับ encoding

### AI/ML
- `transformers` - โมเดล AI
- `torch` - PyTorch
- `openai` - ChatGPT API

### OCR
- `pytesseract` - Tesseract
- `pdf2image` - แปลง PDF เป็นรูป
- `Pillow` - จัดการรูปภาพ

## 🔒 ความปลอดภัย

- คีย์ API เก็บในไฟล์ `.env` (ไม่ขึ้น git)
- ตรวจสอบนามสกุลไฟล์ก่อนอัปโหลด
- ไม่แสดงข้อมูลภายในในข้อความ error

## 💡 เคล็ดลับ

1. **ไฟล์สแกน**: ใช้ OCR อัตโนมัติเมื่อไม่พบข้อความ
2. **ภาษาไทย**: ตรวจจับอัตโนมัติจากตัวอักษรไทย
3. **ข้อความยาว**: สรุปเป็นหลายส่วนอัตโนมัติ
4. **Fallback**: หาก ChatGPT ไม่ทำงาน จะใช้โมเดลภายในเครื่อง

## 🆘 สนับสนุน

หากมีปัญหา:
1. ตรวจสอบ error ในคอนโซล
2. รัน `python -m Testapi.testapi` เพื่อทดสอบ API
3. ตรวจสอบไฟล์ `.env` และคีย์ API
4. ตรวจสอบการเชื่อมต่ออินเทอร์เน็ต

