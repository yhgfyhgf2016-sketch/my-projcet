from fpdf import FPDF
import qrcode
import os

class PDF(FPDF):
    def header(self):
        pass

    def footer(self):
        pass

def create_certificate_pdf(certificate_data):
    """
    إنشاء ملف PDF للشهادة الصحية باستخدام البيانات المحدثة (18 حقل)
    """
    
    # إنشاء مجلد للشهادات إذا لم يكن موجوداً
    certificates_dir = '/home/ubuntu/health_certificate_system/certificates'
    if not os.path.exists(certificates_dir):
        os.makedirs(certificates_dir)
    
    # مسار ملف PDF النهائي
    pdf_path = os.path.join(certificates_dir, f"certificate_{certificate_data['identity_number']}.pdf")
    
    # إنشاء رمز QR
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    
    qr_data = certificate_data.get('qr_code_data', f"ID:{certificate_data['identity_number']},CERT:{certificate_data['certificate_number']},NAME:{certificate_data['full_name']}")
    qr.add_data(qr_data)
    qr.make(fit=True)
    
    qr_img = qr.make_image(fill_color="black", back_color="white")
    qr_path = os.path.join(certificates_dir, f"temp_qr_{certificate_data['identity_number']}.png")
    qr_img.save(qr_path)

    # إنشاء PDF
    pdf = PDF()
    
    # الصفحة الأولى - الشهادة
    pdf.add_page()
    
    # إضافة صورة الخلفية للشهادة
    background_path = '/home/ubuntu/certificate_template-1.png'
    if os.path.exists(background_path):
        pdf.image(background_path, 0, 0, 210, 297)  # A4 size
    
    # إضافة الخط العربي
    font_path = '/home/ubuntu/health_certificate_system/Tajawal-Regular.ttf'
    if os.path.exists(font_path):
        pdf.add_font('Tajawal', '', font_path, uni=True)
        pdf.set_font('Tajawal', '', 12)
    else:
        pdf.set_font('Arial', '', 12)
    
    # إضافة البيانات في المواضع المحددة (تحديث للحقول الـ 18)
    
    # رقم الهوية
    pdf.set_xy(150, 80)
    pdf.cell(0, 10, certificate_data.get('identity_number', ''), 0, 1)
    
    # الجنسية
    pdf.set_xy(80, 80)
    pdf.cell(0, 10, certificate_data.get('nationality', ''), 0, 1)
    
    # رقم الشهادة الصحية
    pdf.set_xy(150, 110)
    pdf.cell(0, 10, certificate_data.get('certificate_number', ''), 0, 1)
    
    # المهنة
    pdf.set_xy(80, 110)
    pdf.cell(0, 10, certificate_data.get('profession', ''), 0, 1)
    
    # تاريخ إصدار الشهادة الصحية (ميلادي)
    pdf.set_xy(150, 140)
    pdf.cell(0, 10, certificate_data.get('issue_date_gregorian', ''), 0, 1)
    
    # تاريخ نهاية الشهادة الصحية (ميلادي)
    pdf.set_xy(80, 140)
    pdf.cell(0, 10, certificate_data.get('expiry_date_gregorian', ''), 0, 1)
    
    # نوع البرنامج التثقيفي
    pdf.set_xy(150, 170)
    pdf.cell(0, 10, certificate_data.get('training_program_type', ''), 0, 1)
    
    # تاريخ انتهاء البرنامج التثقيفي (هجري)
    pdf.set_xy(80, 170)
    pdf.cell(0, 10, certificate_data.get('training_expiry_date_hijri', ''), 0, 1)
    
    # الاسم الكامل
    pdf.set_xy(105, 200)
    pdf.cell(0, 10, certificate_data.get('full_name', ''), 0, 1, 'C')
    
    # الجنس
    pdf.set_xy(150, 230)
    pdf.cell(0, 10, certificate_data.get('gender', ''), 0, 1)
    
    # الأمانة
    pdf.set_xy(80, 230)
    pdf.cell(0, 10, certificate_data.get('amanah_name', ''), 0, 1)
    
    # البلدية
    pdf.set_xy(150, 260)
    pdf.cell(0, 10, certificate_data.get('municipality_name', ''), 0, 1)
    
    # اسم المنشأة
    pdf.set_xy(80, 260)
    pdf.cell(0, 10, certificate_data.get('facility_name', ''), 0, 1)
    
    # وضع رمز QR في الزاوية اليسرى السفلى
    if os.path.exists(qr_path):
        pdf.image(qr_path, 20, 250, 30, 30)

    # الصفحة الثانية - التعليمات
    pdf.add_page()
    
    # إضافة صورة خلفية التعليمات
    instructions_bg_path = '/home/ubuntu/certificate_template-2.png'
    if os.path.exists(instructions_bg_path):
        pdf.image(instructions_bg_path, 0, 0, 210, 297)

    # حفظ ملف PDF
    pdf.output(pdf_path)
    
    # حذف ملف رمز QR المؤقت
    if os.path.exists(qr_path):
        os.remove(qr_path)
    
    return pdf_path

if __name__ == '__main__':
    # بيانات تجريبية للاختبار مع الحقول الـ 18
    test_certificate_data = {
        'personal_image_path': None,
        'amanah_name': 'أمانة الرياض',
        'municipality_name': 'بلدية الرياض',
        'full_name': 'أحمد محمد علي السعودي',
        'identity_number': '1234567890',
        'gender': 'ذكر',
        'nationality': 'سعودي',
        'certificate_number': 'HC000001',
        'profession': 'طباخ',
        'issue_date_gregorian': '2025-10-26',
        'issue_date_hijri': '1447/04/23',
        'expiry_date_gregorian': '2026-10-26',
        'expiry_date_hijri': '1448/04/23',
        'training_program_type': 'برنامج تثقيفي صحي',
        'training_expiry_date_hijri': '1448/04/23',
        'facility_name': 'مطعم الأصالة',
        'license_number': 'L123456',
        'facility_number': 'F789012',
        'qr_code_data': 'ID:1234567890,CERT:HC000001,NAME:أحمد محمد علي السعودي'
    }
    
    pdf_path = create_certificate_pdf(test_certificate_data)
    print(f"تم إنشاء ملف PDF: {pdf_path}")

