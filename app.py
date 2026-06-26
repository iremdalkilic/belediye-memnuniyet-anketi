import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash
# from flask import web sitesi yapmamızı saglayan kutuphaneler
# render_template sayfaları ekrana basmamızı saglar
# request formdan gelen verileri almamızı saglar
# redirect ve url_for sayfalar arasında geçiş yapmamızı saglar
from dotenv import load_dotenv # .env dosyasını okumamızı saglayan kutuphane

# .env dosyasındaki verileri (şifreleri) içeri yüklüyoruz
load_dotenv()

app = Flask(__name__) # app adında bir web uygulaması oluşturuyoruz
app.secret_key = os.getenv("FLASK_SECRET_KEY", "belediye_anket_gizli_key") # flash mesajları için gizli anahtar belirliyoruz .env dosyasından çekiyoruz

# ====================== SQLITE VERITABANI BAGLANTISI ======================
# SQLite veritabanı yolu (PythonAnywhere için)
DB_PATH = "/home/iremdalkilic/mysite/belediye_anket.db"

def get_db_connection(): # veritabanına bağlanmak için fonksiyon oluşturuyoruz
    # SQLite bağlantısı
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # dictionary gibi sonuç almamızı sağlar
    return conn

# Sütunları ve tabloları otomatik oluşturan fonksiyon (SQLite versiyonu)
def veritabanini_otomatik_kur():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 1. Sorular Tablosu
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sorular ( 
                id INTEGER PRIMARY KEY AUTOINCREMENT, 
                soru_metni TEXT NOT NULL,
                kategori VARCHAR(100) NOT NULL
            )
        ''')

        # 2. Oylar Tablosu
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS oylar (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                soru_id INTEGER,
                puan INTEGER NOT NULL,
                cinsiyet VARCHAR(50),
                yas_grubu VARCHAR(20),
                mahalle VARCHAR(100),
                oy_tarihi DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(soru_id) REFERENCES sorular(id)
            )
        ''')
        
        # Soru var mı kontrol et
        cursor.execute("SELECT COUNT(*) as toplam FROM sorular")
        soru_sayisi = cursor.fetchone()['toplam']
        
        if soru_sayisi == 0:
            print("Veritabanı boş, profesyonel sorular otomatik yükleniyor...")
            ornek_sorular = [
                # --- 1. Vatandaş Anketi Soruları ---
                ("Genel olarak belediye hizmetlerinin kalitesinden memnun musunuz?", "Vatandaş - Genel Memnuniyet"),
                ("Yaşadığınız ilçede/şehirde yaşamaktan mutlu musunuz?", "Vatandaş - Genel Memnuniyet"),
                ("Belediye başkanının ve yönetiminin çalışmalarını yeterli buluyor musunuz?", "Vatandaş - Genel Memnuniyet"),
                
                ("Yol, kaldırım ve asfalt çalışmalarından memnun musunuz?", "Vatandaş - Altyapı ve Çevre"),
                ("İlçenizdeki temizlik hizmetlerini (çöp toplama, sokak süpürme) yeterli buluyor musunuz?", "Vatandaş - Altyapı ve Çevre"),
                ("Kanalizasyon, su ve aydınlatma gibi altyapı hizmetlerinin kalitesi nasıldır?", "Vatandaş - Altyapı ve Çevre"),
                ("Park, bahçe ve yeşil alanların sayısı ile bakımını yeterli buluyor musunuz?", "Vatandaş - Altyapı ve Çevre"),
                
                ("Belediyenin düzenlediği sosyal, kültürel ve sanatsal etkinliklerden memnun musunuz?", "Vatandaş - Sosyal Hizmetler"),
                ("İhtiyaç sahiplerine yönelik yürütülen sosyal yardım ve destek faaliyetlerini yeterli buluyor musunuz?", "Vatandaş - Sosyal Hizmetler"),
                ("Kreşler, spor tesisleri ve eğitim merkezleri gibi projelere ilişkin görüşleriniz nelerdir?", "Vatandaş - Sosyal Hizmetler"),
                
                ("Belediyeye talep ve şikayetlerinizi ilettiğinizde (Beyaz Masa, Çağrı Merkezi) sorunlarınıza hızlı ve etkili çözüm bulunuyor mu?", "Vatandaş - İletişim ve Şeffaflık"),
                ("Belediyenin çalışmaları hakkında yeterince bilgilendirildiğinizi düşünüyor musunuz (şeffaflık)?", "Vatandaş - İletişim ve Şeffaflık"),
                ("e-Belediye uygulamaları ve online işlemlerden (borç sorgulama, başvuru vb.) memnuniyetiniz nedir?", "Vatandaş - İletişim ve Şeffaflık"),
                ("Belediye çalışanlarının vatandaşa yaklaşımı ve ilgisini nasıl değerlendiriyorsunuz?", "Vatandaş - İletişim ve Şeffaflık"),

                # --- 2. Belediye Çalışanları (Personel) Anketi Soruları ---
                ("Yöneticilerinizle iletişim kurma ve sorun iletme süreçlerinde kendinizi rahat hissediyor musunuz?", "Personel - Yönetim"),
                ("Alınan kararlarda ve planlama süreçlerinde çalışanların fikirleri yeterince dikkate alınıyor mu?", "Personel - Yönetim"),
                ("Biriminizdeki iş yükü dağılımının adil and dengeli olduğunu düşünüyor musunuz?", "Personel - Yönetim"),
                ("Kurumun hedef ve vizyonu yönetim tarafından size şeffaf bir şekilde aktarılıyor mu?", "Personel - Yönetim"),
                
                ("Belediyemizin sunduğu fiziki çalışma ortamı (aydınlatma, ısıtma, temizlik vb.) görevlerinizi yerine getirmek için yeterli mi?", "Personel - Çalışma Ortamı"),
                ("Görevinizi yaparken ihtiyaç duyduğunuz araç, gereç ve teknolojik donanım eksiksiz sağlanıyor mu?", "Personel - Çalışma Ortamı"),
                ("Kurumdaki sosyal tesisler, yemekhane ve dinlenme alanlarından memnuniyet düzeyiniz nedir?", "Personel - Çalışma Ortamı"),
                ("İş yerindeki genel güvenlik önlemleri ve çalışma saatleri standartlara uygun mu?", "Personel - Çalışma Ortamı"),
                
                ("Sahip olduğunuz yetenekler, eğitim ve tecrübe kurumumuzda yeterince değerlendiriliyor mu?", "Personel - Gelişim ve Adalet"),
                ("Mesleki bilginizi artırmak veya kariyerinizi geliştirmek için size yeterli eğitim olanakları sunuluyor mu?", "Personel - Gelişim ve Adalet"),
                ("Kurum içi terfi, görevlendirme ve ödüllendirme süreçlerinin adil ve şeffaf olduğunu düşünüyor musunuz?", "Personel - Gelişim ve Adalet"),
                ("Aldığınız inisiyatifler ve gösterdiğiniz başarı yönetim tarafından takdir ediliyor mu?", "Personel - Gelişim ve Adalet"),
                
                ("Yaptığınız işten ve belediyemize sunduğunuz katkıdan genel olarak memnun musunuz?", "Personel - İş Tatmini ve Aidiyet"),
                ("Mesai arkadaşlarınızla olan işbirliği ve iletişim ortamını nasıl değerlendirirsiniz?", "Personel - İş Tatmini ve Aidiyet"),
                ("Belediyemiz personelinin yasal hakları (yıllık izin, müracaat, mazeret) adil şekilde uygulanıyor mu?", "Personel - İş Tatmini ve Aidiyet"),
                ("Kurumumuzda çalışmaktan gurur duyuyor ve kurum kültürüne bağlı hissediyor musunuz?", "Personel - İş Tatmini ve Aidiyet")
            ]
            cursor.executemany("INSERT INTO sorular (soru_metni, kategori) VALUES (?, ?)", ornek_sorular)
            print(f"Toplam {len(ornek_sorular)} yeni profesyonel soru SQLite'a eklendi!")
        
        conn.commit()
        cursor.close()
        conn.close()
        print("✓ SQLite veritabanı ve tablolar başarıyla hazırlandı.")
    except Exception as e:
        print("Veritabanı otomatik kurulum hatası:", e)

# Uygulama ayağa kalkarken bu fonksiyonu otomatik çalıştırıyoruz
veritabanini_otomatik_kur()

# 1. Ana Sayfa (Vatandaş mı veya Personel mi Seçim Ekranı)
@app.route('/') # anasayfa için route belirliyoruz route: web sitesinde hangi sayfaya gidileceğini belirten adres
def index(): # index fonksiyonu anasayfa için çalışacak fonksiyon
    return render_template('index.html') # index.html dosyasını ekrana basar

# YENİ ADIM: Vatandaş Butonuna Basınca Önce Demografi (Bilgi) Sayfasını Açar
@app.route('/vatandasin-anketi') # vatandas-anketi sayfası için route belirliyoruz
def vatandas_anketi():
    # Direkt ankete gitmek yerine önce demografi formunu açıyoruz
    return render_template('demografi.html', anket_turu="Vatandaş Anketi")

# YENİ ADIM: Demografi Formu Doldurulup "Sorulara Geç" Denince Çalışacak Kısım
@app.route('/ankete-basla', methods=['POST'])
def ankete_basla():
    # Formdan gelen demografik bilgileri alıyoruz
    anket_turu = request.form.get('anket_turu')
    cinsiyet = request.form.get('cinsiyet')
    yas_grubu = request.form.get('yas_grubu')
    mahalle = request.form.get('mahalle')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Seçilen anket türüne göre soruları veri tabanından çekiyoruz
    if anket_turu == "Vatandaş Anketi":
        cursor.execute("SELECT * FROM sorular WHERE kategori LIKE 'Vatandaş%'")
    else:
        cursor.execute("SELECT * FROM sorular WHERE kategori LIKE 'Personel%'")
        
    sorular = cursor.fetchall()
    cursor.close()
    conn.close()
    
    # Kullanıcının seçtiği demografik verileri gizlice anket sayfasına (formun içine) taşıyoruz
    return render_template('anket.html', 
                           sorular=sorular, 
                           anket_turu=anket_turu,
                           cinsiyet=cinsiyet,
                           yas_grubu=yas_grubu,
                           mahalle=mahalle)

# 3. Personel Anketi Sayfası
@app.route('/personel-anketi') # personel-anketi sayfası için route belirliyoruz
def personel_anketi():
    conn = get_db_connection() # veritabanına bağlanmak için fonksiyonu çağırıyoruz
    cursor = conn.cursor() # veri tabanından gelen bilgileri süslü parantez ({}) yapısında almamızı saglar
    cursor.execute("SELECT * FROM sorular WHERE kategori LIKE 'Personel%'") # sorular tablosundan kategori personel ile başlayan soruları seçer
    sorular = cursor.fetchall() # seçilen soruları sorular değişkenine atar ve ekrana basmak için hazır hale getirir
    cursor.close() # imleci kapatır
    conn.close() # veritabanı bağlantısını kapatır
    return render_template('anket.html', sorular=sorular, anket_turu="Personel Anketi") # anket.html dosyasını ekrana basar ve sorular değişkenini ve anket türünü gönderir

# 4. Oyları Veri Tabanına Kaydetme İşlemi
# oylamayı tamamla butonuna basıldığında bu fonksiyon çalışır ve formdan gelen cevapları alır ve veritabanına kaydeder
@app.route('/oy-ver', methods=['POST']) 
def oy_ver():
    cevaplar = request.form
    if not cevaplar:
        return redirect(url_for('index')) # eğer formdan hiç cevap gelmezse anasayfaya yönlendirir
        
    conn = get_db_connection() # veritabanına bağlanmak için fonksiyonu çağırıyoruz
    cursor = conn.cursor() # veritabanı üzerinde işlem yapmak için imleç oluşturuyoruz
    
    # Formun içinden gelen gizli demografik bilgileri yakalıyoruz
    cinsiyet = request.form.get('cinsiyet')
    yas_grubu = request.form.get('yas_grubu')
    mahalle = request.form.get('mahalle')
    
    for soru_id, puani in cevaplar.items(): # formdan gelen cevapları tek tek dolaşıyoruz soru_id and puani değişkenlerine atıyoruz
        # Eğer gelen veri demografik bilgi değilse (yani sadece soru puanı ise) veri tabanına kaydet
        if soru_id not in ['anket_turu', 'cinsiyet', 'yas_grubu', 'mahalle']:
            try:
                cursor.execute(
                    "INSERT INTO oylar (soru_id, puan, cinsiyet, yas_grubu, mahalle) VALUES (?, ?, ?, ?, ?)", 
                    (int(soru_id), int(puani), cinsiyet, yas_grubu, mahalle)
                )
            except (ValueError, TypeError):
                # Sayıya çevrilemeyen verileri (demografik alanlar vs.) es geç
                continue
            except Exception as e:
                print(f"Soru kaydedilirken hata: {e}")
        
    conn.commit()
    cursor.close()
    conn.close()
    
    return render_template('tesekkur.html')

# 5. Yönetici Paneli Giriş ve Raporlama İşlemleri
@app.route('/admin', methods=['GET', 'POST'])
def admin_paneli():
    ADMIN_SIFRE = "kozan123" # Giriş şifremiz
    
    if request.method == 'POST':
        girilen_sifre = request.form.get('sifre')
        if girilen_sifre == ADMIN_SIFRE:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # A) Toplam kullanılan oy sayısı
            cursor.execute("SELECT COUNT(id) as toplam FROM oylar")
            row = cursor.fetchone()
            toplam_oy = row['toplam'] if row and row['toplam'] is not None else 0
            
            # B) Genel puan ortalaması
            cursor.execute("SELECT ROUND(AVG(puan), 2) as ortalama FROM oylar")
            row = cursor.fetchone()
            genel_ortalama = row['ortalama'] if row and row['ortalama'] is not None else 0.0
            
            # C) Cinsiyet dağılımı (DISTINCT id ile tekil oyları sayar, şişirmeyi önler)
            cursor.execute("""
                SELECT cinsiyet, COUNT(id) as toplam 
                FROM oylar 
                GROUP BY cinsiyet 
                ORDER BY toplam DESC
            """)
            cinsiyet_verileri = cursor.fetchall()
            
            # D) Yaş grubu dağılımı (DISTINCT id ile tekil oyları sayar)
            cursor.execute("""
                SELECT yas_grubu, COUNT(id) as toplam 
                FROM oylar 
                GROUP BY yas_grubu 
                ORDER BY toplam DESC
            """)
            yas_verileri = cursor.fetchall()
            
            # E) Mahalle bazlı analiz
            cursor.execute("""
                SELECT 
                    mahalle,
                    COUNT(id) as toplam_oy,
                    ROUND(AVG(puan), 2) as ortalama_puan
                FROM oylar 
                GROUP BY mahalle 
                ORDER BY ortalama_puan DESC, toplam_oy DESC
            """)
            mahalle_verileri = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            # Template'e tüm temizlenmiş verileri gönderiyoruz
            return render_template('admin_panel.html',
                                   toplam_oy=toplam_oy,
                                   genel_ortalama=genel_ortalama,
                                   cinsiyet_verileri=cinsiyet_verileri,
                                   yas_verileri=yas_verileri,
                                   mahalle_verileri=mahalle_verileri)
        else:
            flash('Hatalı şifre! Tekrar deneyin.', 'danger')
            return redirect(url_for('admin_paneli'))
    
    # GET isteği (sayfa ilk açıldığında giriş formunu açar)
    return render_template('admin_giris.html')
    # Güvenli Çıkış Rotası
@app.route('/admin-cikis')
def admin_cikis():
    # İleride session (oturum) yönetimi eklendiğinde burada logout işlemi yapılacak
    # Şimdilik ana sayfaya yönlendiriyoruz
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)