import os
import sys
import time
from flask import Flask, render_template, request, send_file, abort, make_response, jsonify
from io import BytesIO

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from extractors.file_text_extractor import extract_text_from_upload
from summarizers.text_summarizer import summarize_text, summarize_text_enhanced

# Load .env if present (for OPENAI_API_KEY etc.)
try:
	from dotenv import load_dotenv  # type: ignore
	load_dotenv()
except Exception:
	pass


def create_app() -> Flask:
    app = Flask(__name__, static_folder="static", template_folder="templates")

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
                return render_template("index.html", extracted_text=None, filename=None, error_message="ไฟล์ว่างหรือไม่สามารถอ่านได้", summary=None)

            extracted_text = extract_text_from_upload(file.filename, file_bytes)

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

            return render_template("index.html", extracted_text=extracted_text, filename=file.filename, error_message=None, summary=None)
        except Exception as exc:  # pylint: disable=broad-except
            return render_template("index.html", extracted_text=None, filename=None, error_message=f"เกิดข้อผิดพลาด: {exc}", summary=None)

    @app.route("/summarize", methods=["POST"])
    def summarize():
        try:
            data = request.get_json()
            text = data.get("text", "")
            lang = data.get("lang", "auto")
            provider = data.get("provider", "auto")
            summary_type = data.get("summary_type", "general")
            model_type = data.get("model_type", "auto")
            
            if not text:
                return jsonify({"error": "ไม่พบข้อความที่จะสรุป"}), 400
            
            # เริ่มนับเวลา
            start_time = time.time()
            
            # ใช้ enhanced summarization
            summary = summarize_text_enhanced(
                text, 
                lang=lang, 
                provider=provider, 
                summary_type=summary_type,
                model_type=model_type
            )
            
            # คำนวณเวลาที่ใช้
            elapsed_time = time.time() - start_time
            
            return jsonify({
                "summary": summary,
                "elapsed_time": round(elapsed_time, 2),
                "text_length": len(text),
                "summary_type": summary_type,
                "model_type": model_type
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

