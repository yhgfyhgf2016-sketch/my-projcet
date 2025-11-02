from flask import Blueprint, request, jsonify, send_file
from datetime import datetime
import uuid
import os
import sys
import tempfile

# Add the parent directory to the path to import generate_pdf and verify_qr
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

# Import db from database module
from src.database import db
from src.models.certificate import Certificate

certificate_bp = Blueprint('certificate', __name__)

@certificate_bp.route('/certificates', methods=['POST'])
def create_certificate():
    try:
        data = request.get_json()
        
        # التحقق من الحقول المطلوبة
        required_fields = [
            'full_name', 'identity_number', 'gender', 'nationality', 
            'certificate_number', 'profession', 'issue_date_gregorian', 
            'issue_date_hijri', 'expiry_date_gregorian', 'expiry_date_hijri',
            'training_program_type', 'training_expiry_date_hijri',
            'facility_name', 'license_number', 'facility_number',
            'amanah_name', 'municipality_name'
        ]
        
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # التحقق من وجود رقم الهوية مسبقاً
        existing_cert = Certificate.query.filter_by(identity_number=data['identity_number']).first()
        if existing_cert:
            return jsonify({'error': 'يوجد شهادة مسجلة بهذا الرقم مسبقاً'}), 400
        
        # التحقق من وجود رقم الشهادة مسبقاً
        existing_cert_num = Certificate.query.filter_by(certificate_number=data['certificate_number']).first()
        if existing_cert_num:
            return jsonify({'error': 'يوجد شهادة بهذا الرقم مسبقاً'}), 400
        
        # إنشاء بيانات رمز QR
        qr_data = f"ID:{data['identity_number']},CERT:{data['certificate_number']},NAME:{data['full_name']}"
        
        # إنشاء شهادة جديدة
        certificate = Certificate(
            personal_image_path=data.get('personal_image_path'),
            amanah_name=data['amanah_name'],
            municipality_name=data['municipality_name'],
            full_name=data['full_name'],
            identity_number=data['identity_number'],
            gender=data['gender'],
            nationality=data['nationality'],
            certificate_number=data['certificate_number'],
            profession=data['profession'],
            issue_date_gregorian=data['issue_date_gregorian'],
            issue_date_hijri=data['issue_date_hijri'],
            expiry_date_gregorian=data['expiry_date_gregorian'],
            expiry_date_hijri=data['expiry_date_hijri'],
            training_program_type=data['training_program_type'],
            training_expiry_date_hijri=data['training_expiry_date_hijri'],
            facility_name=data['facility_name'],
            license_number=data['license_number'],
            facility_number=data['facility_number'],
            qr_code_data=qr_data
        )
        
        db.session.add(certificate)
        db.session.commit()
        
        return jsonify(certificate.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@certificate_bp.route('/certificates', methods=['GET'])
def get_certificates():
    try:
        certificates = Certificate.query.all()
        return jsonify([cert.to_dict() for cert in certificates])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@certificate_bp.route('/certificates/verify/<identity_number>', methods=['GET'])
def verify_certificate(identity_number):
    try:
        certificate = Certificate.query.filter_by(identity_number=identity_number).first()
        if certificate:
            return jsonify(certificate.to_dict())
        else:
            return jsonify({'error': 'Certificate not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@certificate_bp.route('/certificates/<identity_number>/pdf', methods=['GET'])
def generate_certificate_pdf(identity_number):
    try:
        certificate = Certificate.query.filter_by(identity_number=identity_number).first()
        if not certificate:
            return jsonify({'error': 'Certificate not found'}), 404
        
        # استيراد دالة إنشاء PDF
        from generate_pdf import create_certificate_pdf
        
        # إنشاء ملف PDF
        pdf_path = create_certificate_pdf(certificate.to_dict())
        
        if os.path.exists(pdf_path):
            return send_file(pdf_path, as_attachment=True, download_name=f'certificate_{identity_number}.pdf')
        else:
            return jsonify({'error': 'Failed to generate PDF'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@certificate_bp.route('/certificates/verify-qr', methods=['POST'])
def verify_qr_code():
    try:
        if 'pdf_file' not in request.files:
            return jsonify({'error': 'No PDF file provided'}), 400
        
        file = request.files['pdf_file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # حفظ الملف مؤقتاً
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            file.save(tmp_file.name)
            temp_path = tmp_file.name
        
        # استيراد دالة فحص رمز QR
        from verify_qr import verify_qr_code as verify_qr_func
        
        # فحص رمز QR
        qr_data = verify_qr_func(temp_path)
        
        # حذف الملف المؤقت
        os.remove(temp_path)
        
        if qr_data:
            # استخراج رقم الهوية من بيانات QR
            if 'ID:' in qr_data:
                identity_number = qr_data.split('ID:')[1].split(',')[0]
                certificate = Certificate.query.filter_by(identity_number=identity_number).first()
                
                if certificate:
                    return jsonify(certificate.to_dict())
                else:
                    return jsonify({'error': 'Certificate not found in database'}), 404
            else:
                return jsonify({'error': 'Invalid QR code format'}), 400
        else:
            return jsonify({'error': 'No QR code found in PDF'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

