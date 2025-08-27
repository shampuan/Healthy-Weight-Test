#!/usr/bin/env python3

import sys
import os 
import json
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox,
    QTextEdit, QSizePolicy, QMessageBox, QDialog,
    QCheckBox
)
from PyQt5.QtGui import (
    QPainter, QBrush, QColor, QFont, QPixmap, QIcon, 
    QPolygon
)
from PyQt5.QtCore import (
    Qt, QRectF, QPoint
)

class CustomProgressBar(QWidget):
    """
    Kilo durumunu renk geçişli olarak gösteren özel ilerleme çubuğu.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(30)
        self.current_vki = 0.0

    def set_vki(self, vki):
        self.current_vki = vki
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = self.rect()
        width = rect.width()
        height = rect.height()

        min_vki_display = 15.0
        max_vki_display = 45.0
        vki_range = max_vki_display - min_vki_display

        vki_position_ratio = (self.current_vki - min_vki_display) / vki_range
        vki_position_ratio = max(0.0, min(1.0, vki_position_ratio))

        current_x = vki_position_ratio * width

        segments = [
            (min_vki_display, 16.0, QColor(255, 0, 0)),         # Aşırı düşük (Kırmızı)
            (16.0, 17.0, QColor(255, 100, 0)),                  # Ciddi Düşük (Koyu Turuncu)
            (17.0, 18.5, QColor(255, 165, 0)),                  # Düşük (Turuncu)
            (18.5, 20.0, QColor(255, 255, 0)),                  # Fena Sayılmaz (Sarı - Normalin Altı)
            (20.0, 24.9, QColor(0, 170, 0)),                    # Sağlıklı (Yeşil)
            (24.9, 27.5, QColor(255, 255, 0)),                  # Fena Sayılmaz (Sarı - Normalin Üstü)
            (27.5, 30.0, QColor(255, 165, 0)),                  # Fazla Kilolu (Turuncu)
            (30.0, 35.0, QColor(255, 100, 0)),                  # Obez (Koyu Turuncu)
            (35.0, max_vki_display, QColor(255, 0, 0))          # Ciddi Obez (Kırmızı)
        ]

        for start_vki, end_vki, color in segments:
            segment_start_x = ((start_vki - min_vki_display) / vki_range) * width
            segment_end_x = ((end_vki - min_vki_display) / vki_range) * width

            actual_segment_width = max(0.0, segment_end_x - segment_start_x)
            segment_rect = QRectF(segment_start_x, 0, actual_segment_width, height)
            painter.fillRect(segment_rect, color)

        painter.setBrush(QBrush(QColor(0, 0, 0)))
        marker_width = 10
        marker_height = 10
        marker_x = current_x

        points = [
            QPoint(int(marker_x - marker_width / 2), int(height)),
            QPoint(int(marker_x + marker_width / 2), int(height)),
            QPoint(int(current_x), int(height - marker_height))
        ]
        painter.drawConvexPolygon(QPolygon(points))

        painter.setPen(QColor(0, 0, 0))
        font = painter.font()
        font.setPointSize(10)
        painter.setFont(font)
        text_rect = QRectF(current_x - 50, -20, 100, 20)
        painter.drawText(text_rect, Qt.AlignCenter, f"{self.current_vki:.1f}")


class HealthTestApp(QWidget):
    def __init__(self):
        super().__init__()
        self.language = 'tr' # Varsayılan dil Türkçe
        self.translations = self.load_translations()
        
        self.user_data_path = os.path.join(os.path.expanduser('~'), '.HealthyWeight', 'user_data.json')
        self.user_chronic_diseases_list = []
        self.selected_diseases = []
        
        self.load_user_data()
        self.init_ui() # Arayüzü önce oluştur
        self.retranslate_ui() # Sonra dili ayarla ve çevirileri yap
        
        self.setWindowTitle("Healthy Weight Test") # Program adı sabitlendi

    def load_translations(self):
        return {
            'tr': {
                'title': "Healthy Weight Test",
                'about_title': "Hakkında",
                'about_text': """
                <b>Healthy Weight Test</b><br>
                Sürüm: 1.0<br>
                Lisans: GNU GPLv3<br>
                Geliştirici: A. Serhat Kılıçoğlu<br>
                Github: <a href="https://github.com/shampuan">github.com/shampuan</a><br><br>
                Belli verileri alarak size durumunuzu söyler ve tavsiyede bulunur.<br>
                Bu program hiçbir garanti getirmez. Sağlık durumunuzla ilgili her zaman bir profesyonele danışın.
                """,
                'lang_button': "English",
                'lang_button_text': "Language",
                'age_label': "Yaşınızı girin:",
                'gender_label': "Cinsiyetinizi girin:",
                'gender_options': ['Erkek', 'Kadın'],
                'height_label': "Boyunuzu girin (cm):",
                'weight_label': "Kilonuzu girin (kg):",
                'waist_label': "Bel çevreniz (cm):",
                'waist_placeholder': "Bilmiyorsanız boş bırakın.",
                'activity_label': "Aktivite düzeyiniz:",
                'activity_options': [
                    'Hareketsiz (Çok az veya hiç egzersiz)',
                    'Hafif Aktif (Haftada 1-3 gün hafif egzersiz)',
                    'Orta Aktif (Haftada 3-5 gün orta egzersiz)',
                    'Çok Aktif (Haftada 6-7 gün yoğun egzersiz)'
                ],
                'chronic_label': "Kronik hastalıklarınız:",
                'select_button': "Seç",
                'calculate_button': "Hesapla",
                'logo_error': "r2.png bulunamadı!",
                'logo_warning': "Uyarı: r2.png dosyası bulunamadı. Lütfen '{0}' dizinine yerleştirin.",
                'recommendations_header': "Durumunuz ve tavsiyeler:",
                'vki_label': "VKİ'niz:",
                'status_underweight_severe': "Durumunuz: Aşırı Zayıf (Kırmızı Bölge). Sağlığınız için risk taşıyorsunuz. Acilen bir diyetisyene ve doktora danışmanız önerilir.",
                'status_underweight_serious': "Durumunuz: Ciddi Derecede Zayıf (Koyu Turuncu Bölge). Sağlıklı bir kiloya ulaşmak için destek almanız önemlidir. Bir diyetisyene danışın.",
                'status_underweight': "Durumunuz: Zayıf (Turuncu Bölge). Kilonuzu sağlıklı bir aralığa yükseltmeniz önerilir. Beslenme alışkanlıklarınızı gözden geçirmek için bir diyetisyene başvurabilirsiniz.",
                'status_normal_lower': "Durumunuz: Normal Kilolu (Alt Sınır - Sarı Bölge). Kilonuz sağlıklı aralıkta, ancak alt sınıra yakınsınız. Mevcut kilonuzu korumaya veya hafifçe artırmaya özen gösterin.",
                'status_normal': "Durumunuz: Normal Kilolu (Yeşil Bölge). Tebrikler! Sağlıklı bir kilodasınız. Mevcut sağlıklı kilonuzu korumaya devam edin.",
                'status_overweight_upper': "Durumunuz: Fazla Kilolu (Üst Sınır - Sarı Bölge). Kilo vermeniz sağlığınız için faydalı olabilir. Beslenme ve egzersiz alışkanlıklarınızı gözden geçirin.",
                'status_overweight': "Durumunuz: Fazla Kilolu / Obezite Öncesi (Turuncu Bölge). Kilo vermeniz sağlığınız için çok önemlidir. Bir diyetisyene danışmanız önerilir.",
                'status_obese_1': "Durumunuz: Obez (Tip I - Koyu Turuncu Bölge). Ciddi sağlık riskleri taşıyorsunuz. Acilen bir diyetisyene ve doktora danışın.",
                'status_obese_2': "Durumunuz: Obez (Tip II - Kırmızı Bölgeye Yakın). Çok yüksek sağlık riskleri taşıyorsunuz. Mutlaka bir diyetisyene ve doktora danışın.",
                'status_obese_3': "Durumunuz: Morbid Obez (Tip III - Kırmızı Bölge). Hayati risk taşıyorsunuz. Acil tıbbi yardım ve profesyonel destek (diyetisyen, doktor) almanız gerekmektedir.",
                'waist_risk_high_male': "Bel çevreniz (karın yağlanması) çok yüksek riskli durumda. Kalp hastalığı ve diyabet riski artmış olabilir.",
                'waist_risk_moderate_male': "Bel çevreniz (karın yağlanması) riskli durumda. Risklerinizi düşürmek için önlem almanız önerilir.",
                'waist_risk_high_female': "Bel çevreniz (karın yağlanması) çok yüksek riskli durumda. Kalp hastalığı ve diyabet riski artmış olabilir.",
                'waist_risk_moderate_female': "Bel çevreniz (karın yağlanması) riskli durumda. Risklerinizi düşürmek için önlem almanız önerilir.",
                'waist_risk_invalid': "Bel çevresi değeri geçersiz. Lütfen bir sayı girin.",
                'waist_risk_unrealistic': "Girilen bel çevresi değeri gerçekçi değil. Lütfen kontrol edin.",
                'bmr_label': "Tahmini günlük bazal metabolizma hızınız (BMH): {0} kalori.",
                'calorie_need_label': "Tahmini günlük kalori ihtiyacınız: {0} kalori.",
                'chronic_recom_header': "\nSeçilen Kronik Hastalıklara İlişkin Öneriler:",
                'chronic_none': "\nHerhangi bir kronik hastalık belirtilmedi.",
                'recom_diabetes': "- Diyabet hastası olduğunuzu belirttiniz. Sık sık doktora gidin ve ilaçlarınızı düzenli kullanın. Perhizinize dikkat edin. Bir diyetisyenle görüşmeniz şiddetle tavsiye edilir.",
                'recom_hypertension': "- Hipertansiyon hastası olduğunuzu belirttiniz. Tuz tüketiminizi kontrol altında tutun ve doktorunuzun tavsiyelerine uyun. Düzenli kan basıncı ölçümleri yaptırın.",
                'recom_asthma': "- Astım hastası olduğunuzu belirttiniz. Egzersiz öncesi doktorunuza danışın ve nefes açıcılarınızı yanınızda bulundurun. Tetikleyicilerden uzak durun.",
                'recom_celiac': "- Çölyak hastası olduğunuzu belirttiniz. Gluten içeren gıdalardan kesinlikle uzak durun. Bir diyetisyenden detaylı beslenme planı alın.",
                'recom_thyroid': "- Tiroid fonksiyon bozukluğunuz olduğunu belirttiniz. İlaçlarınızı düzenli kullanın ve doktor kontrolünde kalın. Beslenmenize dikkat edin.",
                'recom_heart': "- Kalp hastalığı riskiniz/durumunuz olduğunu belirttiniz. Düzenli doktor kontrolünde olun, beslenmenize dikkat edin (düşük tuzlu, düşük yağlı) ve doktorunuzun izin verdiği ölçüde egzersiz yapın.",
                'recom_kidney': "- Böbrek hastalığınız olduğunu belirttiniz. Doktorunuzun önerdiği özel diyeti uygulayın ve sıvı alımınıza dikkat edin. Düzenli kontrollerinizi aksatmayın.",
                'recom_liver': "- Karaciğer hastalığınız olduğunu belirttiniz. Alkol tüketiminden kaçının ve doktorunuzun tavsiye ettiği beslenme düzenine uyun. İlaçlarınızı düzenli kullanın.",
                'recom_autoimmune': "- Otoimmün hastalığınız olduğunu belirttiniz. Doktorunuzun tedavi planına sıkı sıkıya uyun ve inflamasyonu azaltıcı besinlere yönelin.",
                'recom_custom_disease': "- '{0}' rahatsızlığınız için doktorunuza veya ilgili uzmana danışarak özel öneriler alın.",
                'general_recom_header': "\nGenel Sağlık Önerileri:",
                'general_recom_sedentary': "- Aktivite düzeyiniz yetersiz. Sağlığınız için düzenli fiziksel aktivite çok önemlidir. Her gün en az 30 dakika tempolu yürüyüş yapmayı hedefleyin.",
                'general_recom_light': "- Fiziksel aktivite düzeyinizi artırmanız sağlığınız için faydalı olacaktır. Haftalık egzersiz sürenizi ve yoğunluğunu artırmayı düşünün (örn. haftada 3-5 gün orta yoğunlukta).",
                'general_recom_active': "- Mevcut aktivite düzeyiniz takdire şayan! Sağlığınızı korumak için bu düzeni sürdürün.",
                'disclaimer': "\nUnutmayın: Bu programdaki bilgiler genel tavsiye niteliğindedir. Kişisel sağlık durumunuz için her zaman bir uzmana (doktor, diyetisyen vb.) danışmalısınız.",
                'error_dialog_title': "Hata",
                'error_age': "Lütfen yaşınızı 10-120 arasında girin.",
                'error_height': "Lütfen boyunuzu 100-250 cm arasında girin.",
                'error_weight': "Lütfen kilonuzu 20-300 kg arasında girin.",
                'error_value': "Lütfen tüm alanlara geçerli sayısal değerler girin (yaş, boy, kilo, bel çevresi).",
                'error_unexpected': "Beklenmeyen bir hata oluştu: {0}",
                'disease_dialog_title': "Kronik Hastalıklar",
                'disease_dialog_label': "Lütfen sahip olduğunuz kronik hastalıkları seçin:",
                'disease_dialog_new_label': "Listede olmayan bir hastalık ekleyin:",
                'disease_dialog_add_button': "Ekle",
                'disease_dialog_save_button': "Kaydet ve Kapat",
                'disease_dialog_info_added': "'{0}' eklendi. Seçmek için onay kutusunu işaretleyin ve 'Kaydet ve Kapat'a tıklayın.",
                'disease_dialog_warning_exists': "'{0}' zaten listede var.",
                'disease_dialog_warning_empty': "Lütfen bir hastalık adı girin.",
                'diseases': [
                    "Diyabet (Şeker Hastalığı)",
                    "Hipertansiyon (Yüksek Tansiyon)",
                    "Astım",
                    "Çölyak Hastalığı",
                    "Tiroid Fonksiyon Bozukluğu",
                    "Kalp Hastalığı",
                    "Böbrek Hastalığı",
                    "Karaciğer Hastalığı",
                    "Otoimmün Hastalık (Örn: Lupus, Romatoid Artrit)"
                ]
            },
            'en': {
                'title': "Healthy Weight Test",
                'about_title': "About",
                'about_text': """
                <b>Healthy Weight Test</b><br>
                Version: 1.0<br>
                License: GNU GPLv3<br>
                Developer: A. Serhat Kılıçoğlu<br>
                Github: <a href="https://github.com/shampuan">github.com/shampuan</a><br><br>
                This program provides your status and recommendations based on certain data.<br>
                This program comes with no warranty. Always consult a professional for your health condition.
                """,
                'lang_button': "Türkçe",
                'lang_button_text': "Language",
                'age_label': "Enter your age:",
                'gender_label': "Enter your gender:",
                'gender_options': ['Male', 'Female'],
                'height_label': "Enter your height (cm):",
                'weight_label': "Enter your weight (kg):",
                'waist_label': "Waist circumference (cm):",
                'waist_placeholder': "Leave blank if you don't know.",
                'activity_label': "Your activity level:",
                'activity_options': [
                    'Sedentary (Little or no exercise)',
                    'Lightly Active (Light exercise 1-3 days/week)',
                    'Moderately Active (Moderate exercise 3-5 days/week)',
                    'Very Active (Intense exercise 6-7 days/week)'
                ],
                'chronic_label': "Your chronic diseases:",
                'select_button': "Select",
                'calculate_button': "Calculate",
                'logo_error': "r2.png not found!",
                'logo_warning': "Warning: r2.png file not found. Please place it in the '{0}' directory.",
                'recommendations_header': "Your status and recommendations:",
                'vki_label': "Your BMI:",
                'status_underweight_severe': "Status: Severely Underweight (Red Zone). You are at risk for your health. It is recommended to urgently consult a dietitian and a doctor.",
                'status_underweight_serious': "Status: Seriously Underweight (Dark Orange Zone). It is important to get support to reach a healthy weight. Consult a dietitian.",
                'status_underweight': "Status: Underweight (Orange Zone). It is recommended to increase your weight to a healthy range. You can consult a dietitian to review your eating habits.",
                'status_normal_lower': "Status: Normal Weight (Lower Limit - Yellow Zone). Your weight is within the healthy range, but you are close to the lower limit. Be careful to maintain or slightly increase your current weight.",
                'status_normal': "Status: Normal Weight (Green Zone). Congratulations! You are at a healthy weight. Keep up the good work to maintain your current healthy weight.",
                'status_overweight_upper': "Status: Overweight (Upper Limit - Yellow Zone). Losing weight can be beneficial for your health. Review your diet and exercise habits.",
                'status_overweight': "Status: Overweight / Pre-obese (Orange Zone). Losing weight is very important for your health. It is recommended to consult a dietitian.",
                'status_obese_1': "Status: Obese (Type I - Dark Orange Zone). You carry serious health risks. Urgently consult a dietitian and a doctor.",
                'status_obese_2': "Status: Obese (Type II - Close to Red Zone). You carry very high health risks. You must consult a dietitian and a doctor.",
                'status_obese_3': "Status: Morbidly Obese (Type III - Red Zone). You are at a life-threatening risk. You need to seek immediate medical help and professional support (diyetisyen, doctor).",
                'waist_risk_high_male': "Your waist circumference (abdominal fat) is at a very high-risk level. The risk of heart disease and diabetes may have increased.",
                'waist_risk_moderate_male': "Your waist circumference (abdominal fat) is at a risky level. It is recommended to take precautions to lower your risks.",
                'waist_risk_high_female': "Your waist circumference (abdominal fat) is at a very high-risk level. The risk of heart disease and diabetes may have increased.",
                'waist_risk_moderate_female': "Your waist circumference (abdominal fat) is at a risky level. It is recommended to take precautions to lower your risks.",
                'waist_risk_invalid': "Invalid waist circumference value. Please enter a number.",
                'waist_risk_unrealistic': "The entered waist circumference value is not realistic. Please check it.",
                'bmr_label': "Your estimated daily basal metabolic rate (BMR): {0} calories.",
                'calorie_need_label': "Your estimated daily calorie needs: {0} calories.",
                'chronic_recom_header': "\nRecommendations for Selected Chronic Diseases:",
                'chronic_none': "\nNo chronic diseases were specified.",
                'recom_diabetes': "- You specified that you have diabetes. Go to the doctor frequently and use your medications regularly. Pay attention to your diet. It is highly recommended to consult a dietitian.",
                'recom_hypertension': "- You specified that you have hypertension. Keep your salt intake under control and follow your doctor's recommendations. Have your blood pressure measured regularly.",
                'recom_asthma': "- You specified that you have asthma. Consult your doctor before exercising and keep your inhalers with you. Stay away from triggers.",
                'recom_celiac': "- You specified that you have celiac disease. Absolutely avoid foods containing gluten. Get a detailed nutrition plan from a dietitian.",
                'recom_thyroid': "- You specified that you have a thyroid disorder. Take your medications regularly and stay under a doctor's supervision. Pay attention to your nutrition.",
                'recom_heart': "- You specified that you have a heart disease risk/condition. Be under regular doctor's supervision, pay attention to your diet (low salt, low fat), and exercise as much as your doctor allows.",
                'recom_kidney': "- You specified that you have kidney disease. Follow the special diet recommended by your doctor and pay attention to your fluid intake. Do not neglect your regular check-ups.",
                'recom_liver': "- You specified that you have liver disease. Avoid alcohol consumption and follow the diet recommended by your doctor. Take your medications regularly.",
                'recom_autoimmune': "- You specified that you have an autoimmune disease. Strictly follow your doctor's treatment plan and focus on foods that reduce inflammation.",
                'recom_custom_disease': "- For your '{0}' condition, consult your doctor or a relevant specialist for specific recommendations.",
                'general_recom_header': "\nGeneral Health Recommendations:",
                'general_recom_sedentary': "- Your activity level is insufficient. Regular physical activity is very important for your health. Aim for at least 30 minutes of brisk walking every day.",
                'general_recom_light': "- Increasing your physical activity level will be beneficial for your health. Consider increasing your weekly exercise duration and intensity (e.g., moderate intensity 3-5 days/week).",
                'general_recom_active': "- Your current activity level is commendable! Continue this routine to maintain your health.",
                'disclaimer': "\nRemember: The information in this program is general advice. You should always consult a professional (doctor, dietitian, etc.) for your personal health condition.",
                'error_dialog_title': "Error",
                'error_age': "Please enter your age between 10-120.",
                'error_height': "Please enter your height between 100-250 cm.",
                'error_weight': "Please enter your weight between 20-300 kg.",
                'error_value': "Please enter valid numerical values for all fields (age, height, weight, waist circumference).",
                'error_unexpected': "An unexpected error occurred: {0}",
                'disease_dialog_title': "Chronic Diseases",
                'disease_dialog_label': "Please select the chronic diseases you have:",
                'disease_dialog_new_label': "Add a disease that is not on the list:",
                'disease_dialog_add_button': "Add",
                'disease_dialog_save_button': "Save and Close",
                'disease_dialog_info_added': "'{0}' has been added. Check the box to select it and click 'Save and Close'.",
                'disease_dialog_warning_exists': "'{0}' is already on the list.",
                'disease_dialog_warning_empty': "Please enter a disease name.",
                'diseases': [
                    "Diabetes",
                    "Hypertension",
                    "Asthma",
                    "Celiac Disease",
                    "Thyroid Disorder",
                    "Heart Disease",
                    "Kidney Disease",
                    "Liver Disease",
                    "Autoimmune Disease (e.g., Lupus, Rheumatoid Arthritis)"
                ]
            }
        }
    
    def load_user_data(self):
        if os.path.exists(self.user_data_path):
            try:
                with open(self.user_data_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if 'user_diseases' in data and data['user_diseases']:
                        self.user_chronic_diseases_list = data['user_diseases']
                    if 'selected_diseases' in data and data['selected_diseases']:
                        self.selected_diseases = data['selected_diseases']
            except (IOError, json.JSONDecodeError) as e:
                print(f"Uyarı: Veri dosyası yüklenirken hata oluştu: {e}")
                self.user_chronic_diseases_list = []
                self.selected_diseases = []

    def save_user_data(self):
        user_dir = os.path.dirname(self.user_data_path)
        if not os.path.exists(user_dir):
            os.makedirs(user_dir)
        
        data = {
            'user_diseases': self.user_chronic_diseases_list,
            'selected_diseases': self.selected_diseases
        }
        
        try:
            with open(self.user_data_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except IOError as e:
            print(f"Hata: Veri dosyası kaydedilirken hata oluştu: {e}")
            
    def closeEvent(self, event):
        self.save_user_data()
        event.accept()
    
    def set_language(self, lang):
        self.language = lang
        self.retranslate_ui()

    def retranslate_ui(self):
        tr = self.translations[self.language]
        # self.setWindowTitle(tr['title']) # Bu satır sabit başlık için devre dışı bırakıldı
        self.about_button.setText(tr['about_title'])
        self.lang_button.setText(tr['lang_button']) # Buton metnini diğer dilin adı olarak ayarla
        self.age_label.setText(tr['age_label'])
        self.gender_label.setText(tr['gender_label'])
        self.height_label.setText(tr['height_label'])
        self.weight_label.setText(tr['weight_label'])
        self.waist_label.setText(tr['waist_label'])
        self.waist_input.setPlaceholderText(tr['waist_placeholder'])
        self.activity_label.setText(tr['activity_label'])
        self.chronic_label.setText(tr['chronic_label'])
        self.select_chronic_btn.setText(tr['select_button'])
        self.calculate_btn.setText(tr['calculate_button'])
        self.recommendations_header_label.setText(tr['recommendations_header'])
        
        # Update combo boxes
        self.gender_combo.clear()
        self.gender_combo.addItems(tr['gender_options'])
        self.activity_level_combo.clear()
        self.activity_level_combo.addItems(tr['activity_options'])


    def init_ui(self):
        self.setGeometry(100, 100, 600, 700)
        self.setWindowTitle("Healthy Weight Test") # Program adı sabitlendi

        main_layout = QVBoxLayout()
        form_layout = QHBoxLayout()
        input_fields_layout = QVBoxLayout()
        logo_layout = QVBoxLayout()

        self.input_field_width = 100
        self.button_and_combo_width = 150

        # --- Giriş Alanları ---
        self.age_label = QLabel()
        self.age_input = self._create_input_row_with_label(self.age_label, input_fields_layout, self.input_field_width)
        
        self.gender_label = QLabel()
        self.gender_combo = self._create_combo_row_fixed_width(self.gender_label, [], input_fields_layout, self.input_field_width)
        
        self.height_label = QLabel()
        self.height_input = self._create_input_row_with_label(self.height_label, input_fields_layout, self.input_field_width)
        
        self.weight_label = QLabel()
        self.weight_input = self._create_input_row_with_label(self.weight_label, input_fields_layout, self.input_field_width)
        
        self.waist_label = QLabel()
        self.waist_input = self._create_input_row_with_label(self.waist_label, input_fields_layout, self.input_field_width)
        
        self.activity_label = QLabel()
        self.activity_level_combo = self._create_combo_row_fixed_width(
            self.activity_label, [], input_fields_layout, self.button_and_combo_width
        )

        # Kronik hastalıklar ve butonlar
        chronic_disease_row = QHBoxLayout()
        self.chronic_label = QLabel()
        chronic_disease_row.addWidget(self.chronic_label)
        self.select_chronic_btn = QPushButton()
        self.select_chronic_btn.setFixedWidth(self.button_and_combo_width)
        chronic_disease_row.addStretch(1)
        chronic_disease_row.addWidget(self.select_chronic_btn)
        input_fields_layout.addLayout(chronic_disease_row)
        self.select_chronic_btn.clicked.connect(self.open_chronic_disease_dialog)

        self.calculate_btn = QPushButton()
        input_fields_layout.addWidget(self.calculate_btn)
        self.calculate_btn.clicked.connect(self.calculate_health_status)

        form_layout.addLayout(input_fields_layout)

        self.age_input.returnPressed.connect(self.calculate_health_status)
        self.height_input.returnPressed.connect(self.calculate_health_status)
        self.weight_input.returnPressed.connect(self.calculate_health_status)
        self.waist_input.returnPressed.connect(self.calculate_health_status)

        # --- Logo Alanı (r2.png) ---
        self.logo_label = QLabel()
        script_dir = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(script_dir, "r2.png")

        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            self.logo_label.setPixmap(pixmap.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.logo_label.setAlignment(Qt.AlignCenter)
        else:
            self.logo_label.setText(self.translations[self.language]['logo_error'])
            self.logo_label.setAlignment(Qt.AlignCenter)
            self.logo_label.setStyleSheet("border: 1px solid black; min-width: 150px; min-height: 150px;")
            print(self.translations[self.language]['logo_warning'].format(script_dir))

        logo_layout.addWidget(self.logo_label)
        logo_layout.addStretch(1)

        form_layout.addLayout(logo_layout)
        main_layout.addLayout(form_layout)

        # --- Kilo Miktarı Çubuğu ---
        self.progress_bar = CustomProgressBar()
        main_layout.addWidget(self.progress_bar)

        # --- Durum ve Tavsiyeler ---
        self.recommendations_header_label = QLabel()
        main_layout.addWidget(self.recommendations_header_label)
        self.recommendations_text = QTextEdit()
        self.recommendations_text.setReadOnly(True)
        self.recommendations_text.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        main_layout.addWidget(self.recommendations_text)

        # --- Hakkında ve Dil Butonları ---
        button_row = QHBoxLayout()
        self.about_button = QPushButton()
        self.lang_button = QPushButton()
        
        self.about_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.lang_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        button_row.addWidget(self.about_button)
        button_row.addWidget(self.lang_button)
        main_layout.addLayout(button_row)

        self.about_button.clicked.connect(self.show_about_dialog)
        self.lang_button.clicked.connect(self.toggle_language)

        self.setLayout(main_layout)

    def _create_input_row_with_label(self, label, layout, width, placeholder=None):
        h_layout = QHBoxLayout()
        input_field = QLineEdit()
        input_field.setFixedWidth(width)
        if placeholder:
            input_field.setPlaceholderText(placeholder)
        h_layout.addWidget(label)
        h_layout.addStretch(1)
        h_layout.addWidget(input_field)
        layout.addLayout(h_layout)
        return input_field

    def _create_combo_row_fixed_width(self, label, items, layout, width):
        h_layout = QHBoxLayout()
        combo_box = QComboBox()
        combo_box.addItems(items)
        combo_box.setFixedWidth(width)
        h_layout.addWidget(label)
        h_layout.addStretch(1)
        h_layout.addWidget(combo_box)
        layout.addLayout(h_layout)
        return combo_box

    def toggle_language(self):
        if self.language == 'tr':
            self.set_language('en')
        else:
            self.set_language('tr')
    
    def open_chronic_disease_dialog(self):
        tr = self.translations[self.language]
        dialog = QDialog(self)
        dialog.setWindowTitle(tr['disease_dialog_title'])
        dialog_layout = QVBoxLayout()
        
        # Sadece mevcut dile ait ön tanımlı hastalıkları ve kullanıcı tarafından eklenmiş hastalıkları listele
        current_predefined_diseases = self.translations[self.language]['diseases']
        combined_diseases = current_predefined_diseases + self.user_chronic_diseases_list

        disease_list_label = QLabel(tr['disease_dialog_label'])
        dialog_layout.addWidget(disease_list_label)

        self.disease_checkboxes = {}
        for disease in combined_diseases:
            cb = QCheckBox(disease)
            if disease in self.selected_diseases:
                cb.setChecked(True)
            self.disease_checkboxes[disease] = cb
            dialog_layout.addWidget(cb)

        # Yeni hastalık ekleme bölümü
        new_disease_layout = QHBoxLayout()
        new_disease_label = QLabel(tr['disease_dialog_new_label'])
        self.new_disease_input = QLineEdit()
        self.new_disease_input.setFixedWidth(self.input_field_width)
        add_disease_btn = QPushButton(tr['disease_dialog_add_button'])
        add_disease_btn.clicked.connect(self.add_new_chronic_disease_to_dialog)
        new_disease_layout.addWidget(new_disease_label)
        new_disease_layout.addWidget(self.new_disease_input)
        new_disease_layout.addWidget(add_disease_btn)
        dialog_layout.addLayout(new_disease_layout)

        save_button = QPushButton(tr['disease_dialog_save_button'])
        save_button.clicked.connect(lambda: self.save_chronic_diseases(dialog))
        dialog_layout.addWidget(save_button)

        dialog.setLayout(dialog_layout)
        dialog.exec_()

    def add_new_chronic_disease_to_dialog(self):
        tr = self.translations[self.language]
        new_disease_name = self.new_disease_input.text().strip()
        
        # Önceden tanımlanmış tüm hastalıkları kontrol et
        all_predefined = self.translations['tr']['diseases'] + self.translations['en']['diseases']
        
        if new_disease_name and new_disease_name not in self.user_chronic_diseases_list and new_disease_name not in all_predefined:
            self.user_chronic_diseases_list.append(new_disease_name)
            self.save_user_data() # Save the new disease to the JSON file
            QMessageBox.information(self, tr['disease_dialog_title'], tr['disease_dialog_info_added'].format(new_disease_name))
            self.new_disease_input.clear()
            self.open_chronic_disease_dialog()
        elif new_disease_name and (new_disease_name in self.user_chronic_diseases_list or new_disease_name in all_predefined):
            QMessageBox.warning(self, tr['disease_dialog_title'], tr['disease_dialog_warning_exists'].format(new_disease_name))
        else:
            QMessageBox.warning(self, tr['disease_dialog_title'], tr['disease_dialog_warning_empty'])

    def save_chronic_diseases(self, dialog):
        self.selected_diseases.clear()
        for disease, checkbox in self.disease_checkboxes.items():
            if checkbox.isChecked():
                self.selected_diseases.append(disease)
        self.save_user_data()
        dialog.accept()

    def calculate_health_status(self):
        tr = self.translations[self.language]
        try:
            age = int(self.age_input.text())
            gender = self.gender_combo.currentText()
            height_cm = float(self.height_input.text())
            weight_kg = float(self.weight_input.text())
            activity_level_text = self.activity_level_combo.currentText()

            if not (10 <= age <= 120):
                QMessageBox.warning(self, tr['error_dialog_title'], tr['error_age'])
                return
            if not (100 <= height_cm <= 250):
                QMessageBox.warning(self, tr['error_dialog_title'], tr['error_height'])
                return
            if not (20 <= weight_kg <= 300):
                QMessageBox.warning(self, tr['error_dialog_title'], tr['error_weight'])
                return

            height_m = height_cm / 100
            vki = weight_kg / (height_m * height_m)
            self.progress_bar.set_vki(vki)

            waist_cm_str = self.waist_input.text().strip()
            waist_risk = ""
            if waist_cm_str:
                try:
                    waist_cm = float(waist_cm_str)
                    if not (50 <= waist_cm <= 200):
                        waist_risk = tr['waist_risk_unrealistic']
                    else:
                        if gender == 'Erkek' or gender == 'Male':
                            if waist_cm >= 102:
                                waist_risk = tr['waist_risk_high_male']
                            elif waist_cm >= 94:
                                waist_risk = tr['waist_risk_moderate_male']
                        elif gender == 'Kadın' or gender == 'Female':
                            if waist_cm >= 88:
                                waist_risk = tr['waist_risk_high_female']
                            elif waist_cm >= 80:
                                waist_risk = tr['waist_risk_moderate_female']
                except ValueError:
                    waist_risk = tr['waist_risk_invalid']

            if gender == 'Erkek' or gender == 'Male':
                bmh = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
            else:
                bmh = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161

            activity_factors = {
                'Hareketsiz (Çok az veya hiç egzersiz)': 1.2,
                'Sedentary (Little or no exercise)': 1.2,
                'Hafif Aktif (Haftada 1-3 gün hafif egzersiz)': 1.375,
                'Lightly Active (Light exercise 1-3 days/week)': 1.375,
                'Orta Aktif (Haftada 3-5 gün orta egzersiz)': 1.55,
                'Moderately Active (Moderate exercise 3-5 days/week)': 1.55,
                'Çok Aktif (Haftada 6-7 gün yoğun egzersiz)': 1.725,
                'Very Active (Intense exercise 6-7 days/week)': 1.725
            }
            daily_calorie_need = bmh * activity_factors.get(activity_level_text, 1.2)

            recommendations = []
            recommendations.append(f"{tr['vki_label']} {vki:.2f}")

            if vki < 16.0:
                recommendations.append(tr['status_underweight_severe'])
            elif 16.0 <= vki < 17.0:
                recommendations.append(tr['status_underweight_serious'])
            elif 17.0 <= vki < 18.5:
                recommendations.append(tr['status_underweight'])
            elif 18.5 <= vki < 20.0:
                recommendations.append(tr['status_normal_lower'])
            elif 20.0 <= vki < 24.9:
                recommendations.append(tr['status_normal'])
            elif 24.9 <= vki < 27.5:
                recommendations.append(tr['status_overweight_upper'])
            elif 27.5 <= vki < 30.0:
                recommendations.append(tr['status_overweight'])
            elif 30.0 <= vki < 35.0:
                recommendations.append(tr['status_obese_1'])
            elif 35.0 <= vki < 40.0:
                recommendations.append(tr['status_obese_2'])
            else:
                recommendations.append(tr['status_obese_3'])

            if waist_risk:
                recommendations.append(waist_risk)

            recommendations.append(tr['bmr_label'].format(f"{bmh:.0f}"))
            recommendations.append(tr['calorie_need_label'].format(f"{daily_calorie_need:.0f}"))

            if self.selected_diseases:
                recommendations.append(tr['chronic_recom_header'])
                for disease in self.selected_diseases:
                    if "Diyabet" in disease or "Diabetes" in disease:
                        recommendations.append(tr['recom_diabetes'])
                    elif "Hipertansiyon" in disease or "Hypertension" in disease:
                        recommendations.append(tr['recom_hypertension'])
                    elif "Astım" in disease or "Asthma" in disease:
                        recommendations.append(tr['recom_asthma'])
                    elif "Çölyak" in disease or "Celiac" in disease:
                        recommendations.append(tr['recom_celiac'])
                    elif "Tiroid" in disease or "Thyroid" in disease:
                        recommendations.append(tr['recom_thyroid'])
                    elif "Kalp" in disease or "Heart" in disease:
                        recommendations.append(tr['recom_heart'])
                    elif "Böbrek" in disease or "Kidney" in disease:
                        recommendations.append(tr['recom_kidney'])
                    elif "Karaciğer" in disease or "Liver" in disease:
                        recommendations.append(tr['recom_liver'])
                    elif "Otoimmün" in disease or "Autoimmune" in disease:
                        recommendations.append(tr['recom_autoimmune'])
                    else:
                         recommendations.append(tr['recom_custom_disease'].format(disease))
            else:
                recommendations.append(tr['chronic_none'])

            recommendations.append(tr['general_recom_header'])
            if 'Hareketsiz' in activity_level_text or 'Sedentary' in activity_level_text:
                recommendations.append(tr['general_recom_sedentary'])
            elif 'Hafif Aktif' in activity_level_text or 'Lightly Active' in activity_level_text:
                recommendations.append(tr['general_recom_light'])
            else:
                recommendations.append(tr['general_recom_active'])

            recommendations.append(tr['disclaimer'])

            self.recommendations_text.setText("\n".join(recommendations))

        except ValueError:
            QMessageBox.warning(self, tr['error_dialog_title'], tr['error_value'])
        except Exception as e:
            QMessageBox.critical(self, tr['error_dialog_title'], tr['error_unexpected'].format(e))

    def show_about_dialog(self):
        tr = self.translations[self.language]
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle(tr['about_title'])
        msg_box.setText(tr['about_text'])
        msg_box.setIcon(QMessageBox.Information)
        msg_box.setTextFormat(Qt.RichText)
        msg_box.setStandardButtons(QMessageBox.Ok)
        msg_box.exec_()


def main():
    app = QApplication(sys.argv)
    app.setApplicationDisplayName("Healthy Weight Test")

    script_dir = os.path.dirname(os.path.abspath(__file__))
    icon_path = os.path.join(script_dir, "r1.png")

    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    else:
        print(f"Uyarı: r1.png dosyası bulunamadı. Lütfen '{script_dir}' dizinine yerleştirin. Varsayılan ikon kullanılacak.")

    window = HealthTestApp()
    window.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
