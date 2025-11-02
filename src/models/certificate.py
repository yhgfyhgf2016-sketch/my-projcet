from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

# Import db from database module
from src.database import db

class Certificate(db.Model):
    __tablename__ = 'certificates'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # الحقول الـ 18 المطلوبة
    personal_image_path = db.Column(db.String(255), nullable=True)  # الصورة الشخصية
    amanah_name = db.Column(db.String(100), nullable=False)  # الأمانة
    municipality_name = db.Column(db.String(100), nullable=False)  # البلدية
    full_name = db.Column(db.String(255), nullable=False)  # الاسم
    identity_number = db.Column(db.String(50), nullable=False, unique=True)  # رقم الهوية
    gender = db.Column(db.String(10), nullable=False)  # الجنس
    nationality = db.Column(db.String(50), nullable=False)  # الجنسية
    certificate_number = db.Column(db.String(50), nullable=False, unique=True)  # رقم الشهادة الصحية
    profession = db.Column(db.String(100), nullable=False)  # المهنة
    issue_date_gregorian = db.Column(db.String(50), nullable=False)  # تاريخ إصدار الشهادة ميلادي
    issue_date_hijri = db.Column(db.String(50), nullable=False)  # تاريخ إصدار الشهادة هجري
    expiry_date_gregorian = db.Column(db.String(50), nullable=False)  # تاريخ نهاية الشهادة ميلادي
    expiry_date_hijri = db.Column(db.String(50), nullable=False)  # تاريخ نهاية الشهادة هجري
    training_program_type = db.Column(db.String(100), nullable=False)  # نوع البرنامج التثقيفي
    training_expiry_date_hijri = db.Column(db.String(50), nullable=False)  # تاريخ انتهاء البرنامج التثقيفي
    facility_name = db.Column(db.String(255), nullable=False)  # اسم المنشأة
    license_number = db.Column(db.String(50), nullable=False)  # رقم الرخصة
    facility_number = db.Column(db.String(50), nullable=False)  # رقم المنشأة
    
    # حقول إضافية للنظام
    qr_code_data = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'personal_image_path': self.personal_image_path,
            'amanah_name': self.amanah_name,
            'municipality_name': self.municipality_name,
            'full_name': self.full_name,
            'identity_number': self.identity_number,
            'gender': self.gender,
            'nationality': self.nationality,
            'certificate_number': self.certificate_number,
            'profession': self.profession,
            'issue_date_gregorian': self.issue_date_gregorian,
            'issue_date_hijri': self.issue_date_hijri,
            'expiry_date_gregorian': self.expiry_date_gregorian,
            'expiry_date_hijri': self.expiry_date_hijri,
            'training_program_type': self.training_program_type,
            'training_expiry_date_hijri': self.training_expiry_date_hijri,
            'facility_name': self.facility_name,
            'license_number': self.license_number,
            'facility_number': self.facility_number,
            'qr_code_data': self.qr_code_data,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

