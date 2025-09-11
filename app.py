import os
import sys
import time
from flask import Flask, render_template, request, send_file, abort, make_response, jsonify
from io import BytesIO

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from extractors.file_text_extractor import extract_text_from_upload
from summarizers.text_summarizer import summarize_text

# Load .env if present (for TYPHOON_API_KEY etc.)
try:
	from dotenv import load_dotenv  # type: ignore
	load_dotenv()
except Exception:
	pass


def create_app() -> Flask:
    app = Flask(__name__, static_folder="static", template_folder="templates")

    # Limit upload size to 20MB
    app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024

    @app.errorhandler(413)
    def request_entity_too_large(e):  # type: ignore
        return render_template("index.html", extracted_text=None, filename=None, error_message="ขนาดไฟล์เกิน 20MB กรุณาเลือกไฟล์ที่เล็กกว่า", summary=None), 413

    @app.route("/", methods=["GET"]) 
    def index():
        return render_template("index.html", extracted_text=None, filename=None, error_message=None, summary=None)

    @app.route("/extract", methods=["POST"]) 
    def extract():
        # Accept multiple file types (.pdf, .docx, .txt)
        field_name = "file"
        if field_name not in request.files:
            # Backward compatibility with older field name
            if "pdf_file" in request.files:
                field_name = "pdf_file"
            else:
                return render_template("index.html", extracted_text=None, filename=None, error_message="ไม่พบไฟล์ที่อัปโหลด", summary=None)

        file = request.files[field_name]
        if file.filename == "":
            return render_template("index.html", extracted_text=None, filename=None, error_message="กรุณาเลือกไฟล์ (.pdf, .docx, .txt)", summary=None)

        try:
            file_bytes = file.read()
            if not file_bytes:
                return render_template("index.html", extracted_text=None, filename=None, error_message="ไฟล์ว่างหรือไม่สามารถอ่านได้", summary=None, ocr_used=False)

            extracted_text, ocr_used = extract_text_from_upload(file.filename, file_bytes)

            if request.form.get("download") == "1":
                download_name = os.path.splitext(file.filename)[0] + ".txt"
                output = BytesIO(extracted_text.encode("utf-8"))
                output.seek(0)
                return send_file(
                    output,
                    mimetype="text/plain; charset=utf-8",
                    as_attachment=True,
                    download_name=download_name,
                )

            return render_template("index.html", extracted_text=extracted_text, filename=file.filename, error_message=None, summary=None, ocr_used=ocr_used)
        except ValueError as ve:
            return render_template("index.html", extracted_text=None, filename=None, error_message=str(ve), summary=None)
        except Exception as exc:  # pylint: disable=broad-except
            return render_template("index.html", extracted_text=None, filename=None, error_message=f"เกิดข้อผิดพลาด: {exc}", summary=None)

    @app.route("/summarize", methods=["POST"])
    def summarize():
        try:
            data = request.get_json()
            text = data.get("text", "")
            lang = data.get("lang", "auto")
            provider = data.get("provider", "auto")
            
            if not text:
                return jsonify({"error": "ไม่พบข้อความที่จะสรุป"}), 400
            
            # เริ่มจับเวลาการประมวลผล
            start_time = time.time()
            summary = summarize_text(text, lang=lang, provider=provider)
            end_time = time.time()
            
            # คำนวณเวลาการประมวลผล
            processing_time = end_time - start_time
            
            return jsonify({
                "summary": summary,
                "processing_time": f"{processing_time:.2f} วินาที"
            })
            
        except Exception as exc:
            return jsonify({"error": f"เกิดข้อผิดพลาดในการสรุป: {exc}"}), 500

    @app.route("/download_summary", methods=["POST"])
    def download_summary():
        try:
            data = request.get_json()
            summary = data.get("summary", "")
            filename = data.get("filename", "summary")
            
            if not summary:
                return jsonify({"error": "ไม่พบข้อความที่จะดาวน์โหลด"}), 400
            
            download_name = f"{filename}_summary.txt"
            output = BytesIO(summary.encode("utf-8"))
            output.seek(0)
            return send_file(
                output,
                mimetype="text/plain; charset=utf-8",
                as_attachment=True,
                download_name=download_name,
            )
            
        except Exception as exc:
            return jsonify({"error": f"เกิดข้อผิดพลาดในการดาวน์โหลด: {exc}"}), 500

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)