// تحديث JavaScript للتعامل مع 18 حقلاً
document.addEventListener('DOMContentLoaded', function() {
    loadCertificates();
    
    // إعداد التاريخ الافتراضي
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('issue_date_gregorian').value = today;
    
    // إعداد تاريخ الانتهاء (سنة واحدة من اليوم)
    const nextYear = new Date();
    nextYear.setFullYear(nextYear.getFullYear() + 1);
    document.getElementById('expiry_date_gregorian').value = nextYear.toISOString().split('T')[0];
});

// إصدار شهادة جديدة
document.getElementById('certificateForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const formData = {
        personal_image_path: document.getElementById('personal_image').files[0] ? 'uploaded_image.jpg' : null,
        amanah_name: document.getElementById('amanah_name').value,
        municipality_name: document.getElementById('municipality_name').value,
        full_name: document.getElementById('full_name').value,
        identity_number: document.getElementById('identity_number').value,
        gender: document.getElementById('gender').value,
        nationality: document.getElementById('nationality').value,
        certificate_number: document.getElementById('certificate_number').value,
        profession: document.getElementById('profession').value,
        issue_date_gregorian: document.getElementById('issue_date_gregorian').value,
        issue_date_hijri: document.getElementById('issue_date_hijri').value,
        expiry_date_gregorian: document.getElementById('expiry_date_gregorian').value,
        expiry_date_hijri: document.getElementById('expiry_date_hijri').value,
        training_program_type: document.getElementById('training_program_type').value,
        training_expiry_date_hijri: document.getElementById('training_expiry_date_hijri').value,
        facility_name: document.getElementById('facility_name').value,
        license_number: document.getElementById('license_number').value,
        facility_number: document.getElementById('facility_number').value
    };
    
    try {
        const response = await fetch('/api/certificates', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showModal('تم إصدار الشهادة بنجاح!', `
                <div class="alert alert-success">
                    <h6>تم إنشاء الشهادة بنجاح!</h6>
                    <p><strong>رقم الشهادة:</strong> ${result.certificate_number}</p>
                    <p><strong>الاسم:</strong> ${result.full_name}</p>
                    <p><strong>رقم الهوية:</strong> ${result.identity_number}</p>
                    <div class="mt-3">
                        <a href="/api/certificates/${result.identity_number}/pdf" class="btn btn-success" target="_blank">
                            <i class="fas fa-download"></i> تحميل الشهادة PDF
                        </a>
                    </div>
                </div>
            `);
            
            // إعادة تعيين النموذج
            document.getElementById('certificateForm').reset();
            loadCertificates();
        } else {
            showModal('خطأ في إصدار الشهادة', `
                <div class="alert alert-danger">
                    ${result.error || 'حدث خطأ غير متوقع'}
                </div>
            `);
        }
    } catch (error) {
        showModal('خطأ في الاتصال', `
            <div class="alert alert-danger">
                فشل في الاتصال بالخادم. يرجى المحاولة مرة أخرى.
            </div>
        `);
    }
});

// التحقق برقم الهوية
async function verifyById() {
    const idNumber = document.getElementById('verify_id').value;
    
    if (!idNumber) {
        alert('يرجى إدخال رقم الهوية');
        return;
    }
    
    try {
        const response = await fetch(`/api/certificates/verify/${idNumber}`);
        const result = await response.json();
        
        if (response.ok) {
            showModal('نتيجة التحقق', `
                <div class="alert alert-success">
                    <h6>الشهادة صحيحة ✓</h6>
                    <p><strong>الاسم:</strong> ${result.full_name}</p>
                    <p><strong>رقم الهوية:</strong> ${result.identity_number}</p>
                    <p><strong>رقم الشهادة:</strong> ${result.certificate_number}</p>
                    <p><strong>تاريخ الإصدار:</strong> ${result.issue_date_gregorian}</p>
                    <p><strong>تاريخ الانتهاء:</strong> ${result.expiry_date_gregorian}</p>
                    <p><strong>المهنة:</strong> ${result.profession}</p>
                    <p><strong>الجنسية:</strong> ${result.nationality}</p>
                </div>
            `);
        } else {
            showModal('نتيجة التحقق', `
                <div class="alert alert-danger">
                    <h6>الشهادة غير موجودة ✗</h6>
                    <p>لم يتم العثور على شهادة بهذا الرقم</p>
                </div>
            `);
        }
    } catch (error) {
        showModal('خطأ في التحقق', `
            <div class="alert alert-danger">
                فشل في التحقق من الشهادة. يرجى المحاولة مرة أخرى.
            </div>
        `);
    }
}

// التحقق بواسطة رمز QR
async function verifyByQR() {
    const fileInput = document.getElementById('pdf_file');
    const file = fileInput.files[0];
    
    if (!file) {
        alert('يرجى اختيار ملف PDF');
        return;
    }
    
    const formData = new FormData();
    formData.append('pdf_file', file);
    
    try {
        const response = await fetch('/api/certificates/verify-qr', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showModal('نتيجة التحقق', `
                <div class="alert alert-success">
                    <h6>الشهادة صحيحة ✓</h6>
                    <p><strong>الاسم:</strong> ${result.full_name}</p>
                    <p><strong>رقم الهوية:</strong> ${result.identity_number}</p>
                    <p><strong>رقم الشهادة:</strong> ${result.certificate_number}</p>
                    <p><strong>تاريخ الإصدار:</strong> ${result.issue_date_gregorian}</p>
                    <p><strong>تاريخ الانتهاء:</strong> ${result.expiry_date_gregorian}</p>
                </div>
            `);
        } else {
            showModal('نتيجة التحقق', `
                <div class="alert alert-danger">
                    <h6>فشل في التحقق ✗</h6>
                    <p>${result.error || 'لم يتم العثور على رمز QR صحيح في الملف'}</p>
                </div>
            `);
        }
    } catch (error) {
        showModal('خطأ في التحقق', `
            <div class="alert alert-danger">
                فشل في فحص ملف PDF. يرجى المحاولة مرة أخرى.
            </div>
        `);
    }
}

// تحميل قائمة الشهادات
async function loadCertificates() {
    try {
        const response = await fetch('/api/certificates');
        const certificates = await response.json();
        
        const tbody = document.querySelector('#certificatesTable tbody');
        tbody.innerHTML = '';
        
        certificates.forEach(cert => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${cert.full_name}</td>
                <td>${cert.identity_number}</td>
                <td>${cert.certificate_number}</td>
                <td>${cert.issue_date_gregorian}</td>
                <td>${cert.expiry_date_gregorian}</td>
                <td>
                    <a href="/api/certificates/${cert.identity_number}/pdf" class="btn btn-sm btn-primary" target="_blank">
                        <i class="fas fa-download"></i> تحميل PDF
                    </a>
                </td>
            `;
            tbody.appendChild(row);
        });
    } catch (error) {
        console.error('خطأ في تحميل الشهادات:', error);
    }
}

// عرض النافذة المنبثقة
function showModal(title, content) {
    document.getElementById('modalTitle').textContent = title;
    document.getElementById('modalBody').innerHTML = content;
    
    const modal = new bootstrap.Modal(document.getElementById('resultModal'));
    modal.show();
}

