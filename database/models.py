"""Database models for PDF2Text application."""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class ExtractionRecord(db.Model):
    """Model for storing file extraction records."""
    __tablename__ = 'extraction_records'
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(10), nullable=False)  # pdf, docx, txt, etc.
    file_size = db.Column(db.Integer, nullable=False)  # in bytes
    extracted_text_length = db.Column(db.Integer, nullable=False)
    ocr_used = db.Column(db.Boolean, default=False, nullable=False)
    ip_address = db.Column(db.String(45))  # IPv4 or IPv6
    user_agent = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationship to summaries
    summaries = db.relationship('SummaryRecord', backref='extraction', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert record to dictionary."""
        return {
            'id': self.id,
            'filename': self.filename,
            'file_type': self.file_type,
            'file_size': self.file_size,
            'extracted_text_length': self.extracted_text_length,
            'ocr_used': self.ocr_used,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'summary_count': len(self.summaries)
        }


class SummaryRecord(db.Model):
    """Model for storing summary records."""
    __tablename__ = 'summary_records'
    
    id = db.Column(db.Integer, primary_key=True)
    extraction_id = db.Column(db.Integer, db.ForeignKey('extraction_records.id'), nullable=True)
    original_text_length = db.Column(db.Integer, nullable=False)
    summary_length = db.Column(db.Integer, nullable=False)
    compression_ratio = db.Column(db.Float, nullable=False)
    processing_time = db.Column(db.Float, nullable=False)  # in seconds
    language = db.Column(db.String(10), default='auto')
    provider = db.Column(db.String(50), default='auto')  # typhoon, local, etc.
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def to_dict(self):
        """Convert record to dictionary."""
        return {
            'id': self.id,
            'extraction_id': self.extraction_id,
            'original_text_length': self.original_text_length,
            'summary_length': self.summary_length,
            'compression_ratio': self.compression_ratio,
            'processing_time': self.processing_time,
            'language': self.language,
            'provider': self.provider,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

