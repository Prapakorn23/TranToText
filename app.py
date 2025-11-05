import os
import sys
import time
import gc
import psutil
from datetime import datetime, timedelta
from flask import Flask, render_template, request, send_file, abort, make_response, jsonify
from io import BytesIO
from sqlalchemy import func

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from extractors.file_text_extractor import extract_text_from_upload
from summarizers.text_summarizer import summarize_text
from database import init_db, db, ExtractionRecord, SummaryRecord

# Load .env if present (for TYPHOON_API_KEY etc.)
try:
	from dotenv import load_dotenv  # type: ignore
	load_dotenv()
except Exception:
	pass


def create_app() -> Flask:
    app = Flask(__name__, static_folder="static", template_folder="templates")
    
    # Initialize database
    init_db(app)
    
    # Add memory management utilities
    def check_memory_usage():
        """Check current memory usage and trigger cleanup if needed."""
        try:
            memory_percent = psutil.virtual_memory().percent
            if memory_percent > 80:
                gc.collect()  # Force garbage collection
                return True  # Indicate cleanup was performed
        except:
            pass
        return False
    
    def optimize_for_large_text(text_length):
        """Optimize system for large text processing."""
        if text_length > 50000:
            gc.collect()  # Clean up memory before processing large text
            return True
        return False

    # Limit upload size to 50MB for better large text handling
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

    @app.errorhandler(413)
    def request_entity_too_large(e):  # type: ignore
        return render_template("index.html", extracted_text=None, filename=None, error_message="ขนาดไฟล์เกิน 50MB กรุณาเลือกไฟล์ที่เล็กกว่า", summary=None), 413
    
    @app.errorhandler(500)
    def internal_server_error(e):  # type: ignore
        return render_template("index.html", extracted_text=None, filename=None, error_message="เกิดข้อผิดพลาดภายในเซิร์ฟเวอร์ กรุณาลองใหม่อีกครั้ง", summary=None), 500
    
    @app.errorhandler(404)
    def not_found_error(e):  # type: ignore
        return render_template("index.html", extracted_text=None, filename=None, error_message="ไม่พบหน้าที่ต้องการ", summary=None), 404
    
    @app.errorhandler(408)
    def timeout_error(e):  # type: ignore
        return render_template("index.html", extracted_text=None, filename=None, error_message="การประมวลผลใช้เวลานานเกินไป กรุณาลองใหม่อีกครั้ง", summary=None), 408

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

            # Save extraction record to database
            try:
                file_ext = os.path.splitext(file.filename)[1][1:].lower() if '.' in file.filename else 'unknown'
                extraction_record = ExtractionRecord(
                    filename=file.filename,
                    file_type=file_ext,
                    file_size=len(file_bytes),
                    extracted_text_length=len(extracted_text),
                    ocr_used=ocr_used,
                    ip_address=request.remote_addr,
                    user_agent=request.headers.get('User-Agent')
                )
                db.session.add(extraction_record)
                db.session.commit()
            except Exception as db_error:
                # Log database error but don't fail the request
                print(f"Database error (non-critical): {db_error}")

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
        except MemoryError:
            return render_template("index.html", extracted_text=None, filename=None, error_message="ไฟล์ใหญ่เกินไป กรุณาเลือกไฟล์ที่เล็กกว่า", summary=None)
        except TimeoutError:
            return render_template("index.html", extracted_text=None, filename=None, error_message="การประมวลผลไฟล์ใช้เวลานานเกินไป กรุณาลองใหม่อีกครั้ง", summary=None)
        except Exception as exc:  # pylint: disable=broad-except
            error_msg = str(exc)
            if "corrupted" in error_msg.lower() or "invalid" in error_msg.lower():
                return render_template("index.html", extracted_text=None, filename=None, error_message="ไฟล์เสียหายหรือไม่ถูกต้อง กรุณาเลือกไฟล์อื่น", summary=None)
            elif "permission" in error_msg.lower() or "access" in error_msg.lower():
                return render_template("index.html", extracted_text=None, filename=None, error_message="ไม่สามารถเข้าถึงไฟล์ได้ กรุณาตรวจสอบสิทธิ์การเข้าถึง", summary=None)
            else:
                return render_template("index.html", extracted_text=None, filename=None, error_message=f"เกิดข้อผิดพลาด: {exc}", summary=None)

    @app.route("/summarize", methods=["POST"])
    def summarize():
        try:
            data = request.get_json()
            text = data.get("text", "")
            lang = data.get("lang", "auto")
            provider = data.get("provider", "auto")
            max_length = data.get("max_length", None)
            min_length = data.get("min_length", None)
            
            if not text:
                return jsonify({"error": "ไม่พบข้อความที่จะสรุป"}), 400
            
            # เริ่มจับเวลาการประมวลผล
            start_time = time.time()
            
            # Check memory and optimize for large text processing
            text_length = len(text)
            check_memory_usage()
            optimize_for_large_text(text_length)
            
            # ใช้พารามิเตอร์ที่ปรับปรุงแล้วสำหรับการสรุปข้อความยาว
            summary = summarize_text(
                text, 
                lang=lang, 
                provider=provider,
                max_length=max_length,
                min_length=min_length
            )
            
            end_time = time.time()
            
            # Clean up memory after processing
            if text_length > 20000:
                gc.collect()
            
            # คำนวณเวลาการประมวลผล
            processing_time = end_time - start_time
            
            # Calculate compression ratio
            compression_ratio = ((len(text) - len(summary)) / len(text) * 100) if len(text) > 0 else 0
            
            # Save summary record to database
            summary_id = None
            try:
                summary_record = SummaryRecord(
                    extraction_id=None,  # Can be linked if extraction_id is provided in request
                    original_text_length=len(text),
                    summary_length=len(summary),
                    compression_ratio=compression_ratio,
                    processing_time=processing_time,
                    language=lang,
                    provider=provider,
                    ip_address=request.remote_addr,
                    user_agent=request.headers.get('User-Agent')
                )
                db.session.add(summary_record)
                db.session.commit()
                summary_id = summary_record.id
            except Exception as db_error:
                # Log database error but don't fail the request
                print(f"Database error (non-critical): {db_error}")
            
            return jsonify({
                "summary": summary,
                "processing_time": f"{processing_time:.2f} วินาที",
                "text_length": len(text),
                "summary_length": len(summary),
                "compression_ratio": f"{compression_ratio:.1f}%",
                "summary_id": summary_id
            })
            
        except Exception as exc:
            # Enhanced error handling with more specific error messages
            error_message = str(exc)
            if "timeout" in error_message.lower() or "timed out" in error_message.lower():
                return jsonify({"error": "การประมวลผลใช้เวลานานเกินไป กรุณาลองใหม่อีกครั้ง"}), 408
            elif "memory" in error_message.lower() or "out of memory" in error_message.lower():
                return jsonify({"error": "ข้อความยาวเกินไป กรุณาลดขนาดข้อความแล้วลองใหม่อีกครั้ง"}), 413
            elif "connection" in error_message.lower() or "network" in error_message.lower():
                return jsonify({"error": "เกิดปัญหาการเชื่อมต่อ กรุณาลองใหม่อีกครั้ง"}), 503
            else:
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
            error_msg = str(exc)
            if "memory" in error_msg.lower() or "out of memory" in error_msg.lower():
                return jsonify({"error": "เนื้อหายาวเกินไป กรุณาลดขนาดข้อความแล้วลองใหม่อีกครั้ง"}), 413
            elif "timeout" in error_msg.lower() or "timed out" in error_msg.lower():
                return jsonify({"error": "การดาวน์โหลดใช้เวลานานเกินไป กรุณาลองใหม่อีกครั้ง"}), 408
            else:
                return jsonify({"error": f"เกิดข้อผิดพลาดในการดาวน์โหลด: {exc}"}), 500

    # ============================================
    # Database API Endpoints
    # ============================================
    
    @app.route("/api/extractions", methods=["GET"])
    def get_extractions():
        """Get all extraction records with pagination."""
        try:
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 20, type=int)
            per_page = min(per_page, 100)  # Limit max per_page
            
            extractions = ExtractionRecord.query.order_by(ExtractionRecord.created_at.desc()).paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            return jsonify({
                'extractions': [ext.to_dict() for ext in extractions.items],
                'total': extractions.total,
                'page': page,
                'per_page': per_page,
                'pages': extractions.pages
            })
        except Exception as exc:
            return jsonify({"error": f"เกิดข้อผิดพลาด: {exc}"}), 500
    
    @app.route("/api/extractions/<int:extraction_id>", methods=["GET"])
    def get_extraction(extraction_id):
        """Get a specific extraction record by ID."""
        try:
            extraction = ExtractionRecord.query.get_or_404(extraction_id)
            return jsonify(extraction.to_dict())
        except Exception as exc:
            return jsonify({"error": f"เกิดข้อผิดพลาด: {exc}"}), 500
    
    @app.route("/api/extractions/<int:extraction_id>", methods=["DELETE"])
    def delete_extraction(extraction_id):
        """Delete an extraction record and its summaries."""
        try:
            extraction = ExtractionRecord.query.get_or_404(extraction_id)
            db.session.delete(extraction)
            db.session.commit()
            return jsonify({"message": "ลบข้อมูลสำเร็จ", "id": extraction_id})
        except Exception as exc:
            db.session.rollback()
            return jsonify({"error": f"เกิดข้อผิดพลาด: {exc}"}), 500
    
    @app.route("/api/summaries", methods=["GET"])
    def get_summaries():
        """Get all summary records with pagination."""
        try:
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 20, type=int)
            per_page = min(per_page, 100)  # Limit max per_page
            
            extraction_id = request.args.get('extraction_id', type=int)
            query = SummaryRecord.query
            
            if extraction_id:
                query = query.filter_by(extraction_id=extraction_id)
            
            summaries = query.order_by(SummaryRecord.created_at.desc()).paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            return jsonify({
                'summaries': [summ.to_dict() for summ in summaries.items],
                'total': summaries.total,
                'page': page,
                'per_page': per_page,
                'pages': summaries.pages
            })
        except Exception as exc:
            return jsonify({"error": f"เกิดข้อผิดพลาด: {exc}"}), 500
    
    @app.route("/api/summaries/<int:summary_id>", methods=["GET"])
    def get_summary(summary_id):
        """Get a specific summary record by ID."""
        try:
            summary = SummaryRecord.query.get_or_404(summary_id)
            return jsonify(summary.to_dict())
        except Exception as exc:
            return jsonify({"error": f"เกิดข้อผิดพลาด: {exc}"}), 500
    
    @app.route("/api/summaries/<int:summary_id>", methods=["DELETE"])
    def delete_summary(summary_id):
        """Delete a summary record."""
        try:
            summary = SummaryRecord.query.get_or_404(summary_id)
            db.session.delete(summary)
            db.session.commit()
            return jsonify({"message": "ลบข้อมูลสำเร็จ", "id": summary_id})
        except Exception as exc:
            db.session.rollback()
            return jsonify({"error": f"เกิดข้อผิดพลาด: {exc}"}), 500
    
    @app.route("/api/stats", methods=["GET"])
    def get_stats():
        """Get statistics about extractions and summaries."""
        try:
            total_extractions = ExtractionRecord.query.count()
            total_summaries = SummaryRecord.query.count()
            total_files_size = db.session.query(func.sum(ExtractionRecord.file_size)).scalar() or 0
            total_text_length = db.session.query(func.sum(ExtractionRecord.extracted_text_length)).scalar() or 0
            
            # Get recent activity (last 24 hours)
            last_24h = datetime.utcnow() - timedelta(hours=24)
            recent_extractions = ExtractionRecord.query.filter(
                ExtractionRecord.created_at >= last_24h
            ).count()
            recent_summaries = SummaryRecord.query.filter(
                SummaryRecord.created_at >= last_24h
            ).count()
            
            # Get file type distribution
            file_types = db.session.query(
                ExtractionRecord.file_type,
                func.count(ExtractionRecord.id)
            ).group_by(ExtractionRecord.file_type).all()
            
            return jsonify({
                'total_extractions': total_extractions,
                'total_summaries': total_summaries,
                'total_files_size': total_files_size,
                'total_text_length': total_text_length,
                'recent_extractions_24h': recent_extractions,
                'recent_summaries_24h': recent_summaries,
                'file_type_distribution': {ft: count for ft, count in file_types}
            })
        except Exception as exc:
            return jsonify({"error": f"เกิดข้อผิดพลาด: {exc}"}), 500
    
    @app.route("/api/health", methods=["GET"])
    def health_check():
        """Health check endpoint."""
        try:
            # Test database connection
            db.session.execute(db.text("SELECT 1"))
            return jsonify({
                "status": "healthy",
                "database": "connected",
                "timestamp": datetime.utcnow().isoformat()
            })
        except Exception as exc:
            return jsonify({
                "status": "unhealthy",
                "database": "disconnected",
                "error": str(exc),
                "timestamp": datetime.utcnow().isoformat()
            }), 503

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)