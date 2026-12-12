import csv
import io
import sqlite3
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, Response

app = Flask(__name__)
app.secret_key = "kutuphane_super_gizli_anahtar_2026"
DB_NAME = "kutuphane.db"

ADMIN_USER = "admin"
ADMIN_PASS = "1234"
GUNLUK_CEZA_TL = 5

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            flash("Devam etmek için lütfen yönetici girişi yapın.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS kitaplar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            baslik TEXT NOT NULL,
            yazar TEXT NOT NULL,
            kategori TEXT NOT NULL,
            isbn TEXT UNIQUE NOT NULL,
            stok INTEGER NOT NULL DEFAULT 1
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS uyeler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ad_soyad TEXT NOT NULL,
            eposta TEXT UNIQUE NOT NULL,
            telefon TEXT,
            kayit_tarihi TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS odunc_islemleri (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kitap_id INTEGER NOT NULL,
            uye_id INTEGER NOT NULL,
            alis_tarihi TEXT NOT NULL,
            son_teslim_tarihi TEXT NOT NULL,
            teslim_tarihi TEXT,
            durum TEXT NOT NULL DEFAULT 'Ödünçte',
            FOREIGN KEY (kitap_id) REFERENCES kitaplar (id),
            FOREIGN KEY (uye_id) REFERENCES uyeler (id)
        )
    ''')
    
    cursor.execute("SELECT COUNT(*) FROM kitaplar")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO kitaplar (baslik, yazar, kategori, isbn, stok) VALUES (?, ?, ?, ?, ?)",
            [
                ("Dune", "Frank Herbert", "Bilim Kurgu", "978-6053754794", 3),
                ("Suç ve Ceza", "Fyodor Dostoyevski", "Klasik", "978-9754589023", 2),
                ("Clean Code", "Robert C. Martin", "Yazılım", "978-0132350884", 2),
                ("1984", "George Orwell", "Distopya", "978-9750718533", 4)
            ]
        )
        bugun = datetime.now().strftime("%Y-%m-%d")
        cursor.executemany(
            "INSERT INTO uyeler (ad_soyad, eposta, telefon, kayit_tarihi) VALUES (?, ?, ?, ?)",
            [
                ("Ahmet Yılmaz", "ahmet@ornek.com", "0555 111 2233", bugun),
                ("Zeynep Kaya", "zeynep@ornek.com", "0555 444 5566", bugun)
            ]
        )
        
    conn.commit()
    conn.close()

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        kullanici = request.form['username']
        sifre = request.form['password']
        if kullanici == ADMIN_USER and sifre == ADMIN_PASS:
            session['logged_in'] = True
            session['username'] = kullanici
            flash("Hoş geldiniz! Yönetici girişi başarılı.", "success")
            return redirect(url_for('index'))
        else:
            flash("Hatalı kullanıcı adı veya şifre!", "danger")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("Sistemden güvenli çıkış yapıldı.", "info")
    return redirect(url_for('login'))

@app.route('/', methods=['GET'])
@login_required
def index():
    arama = request.args.get('arama', '').strip()
    conn = get_db_connection()
    
    if arama:
        kitaplar = conn.execute(
            "SELECT * FROM kitaplar WHERE baslik LIKE ? OR yazar LIKE ? OR isbn LIKE ? OR kategori LIKE ?",
            (f'%{arama}%', f'%{arama}%', f'%{arama}%', f'%{arama}%')
        ).fetchall()
    else:
        kitaplar = conn.execute("SELECT * FROM kitaplar ORDER BY id DESC").fetchall()
        
    uyeler = conn.execute("SELECT * FROM uyeler ORDER BY ad_soyad ASC").fetchall()
    
    ham_odunc = conn.execute('''
        SELECT o.id, k.baslik, u.ad_soyad, o.alis_tarihi, o.son_teslim_tarihi, o.durum 
        FROM odunc_islemleri o
        JOIN kitaplar k ON o.kitap_id = k.id
        JOIN uyeler u ON o.uye_id = u.id
        WHERE o.durum = 'Ödünçte'
        ORDER BY o.son_teslim_tarihi ASC
    ''').fetchall()
    
    odunc_listesi = []
    bugun = datetime.now().date()
    for islem in ham_odunc:
        son_tarih = datetime.strptime(islem['son_teslim_tarihi'], "%Y-%m-%d").date()
        gecikme_gun = (bugun - son_tarih).days
        ceza = gecikme_gun * GUNLUK_CEZA_TL if gecikme_gun > 0 else 0
        odunc_listesi.append({
            'id': islem['id'],
            'baslik': islem['baslik'],
            'ad_soyad': islem['ad_soyad'],
            'alis_tarihi': islem['alis_tarihi'],
            'son_teslim_tarihi': islem['son_teslim_tarihi'],
            'gecikme_gun': gecikme_gun if gecikme_gun > 0 else 0,
            'ceza': ceza
        })

    gecmis_islemler = conn.execute('''
        SELECT k.baslik, u.ad_soyad, o.alis_tarihi, o.teslim_tarihi 
        FROM odunc_islemleri o
        JOIN kitaplar k ON o.kitap_id = k.id
        JOIN uyeler u ON o.uye_id = u.id
        WHERE o.durum = 'İade Edildi'
        ORDER BY o.id DESC LIMIT 10
    ''').fetchall()

    toplam_kitap_cesidi = conn.execute("SELECT COUNT(*) FROM kitaplar").fetchone()[0]
    toplam_stok = conn.execute("SELECT COALESCE(SUM(stok), 0) FROM kitaplar").fetchone()[0]
    toplam_uye = conn.execute("SELECT COUNT(*) FROM uyeler").fetchone()[0]
    oduncteki_sayisi = len(odunc_listesi)
    
    conn.close()
    return render_template(
        'index.html',
        kitaplar=kitaplar,
        uyeler=uyeler,
        odunc_listesi=odunc_listesi,
        gecmis_islemler=gecmis_islemler,
        arama=arama,
        stats={
            'cesit': toplam_kitap_cesidi,
            'stok': toplam_stok,
            'uye': toplam_uye,
            'odunc': oduncteki_sayisi
        }
    )

@app.route('/rapor_indir')
@login_required
def rapor_indir():
    conn = get_db_connection()
    kitaplar = conn.execute("SELECT id, baslik, yazar, kategori, isbn, stok FROM kitaplar ORDER BY id ASC").fetchall()
    conn.close()

    output = io.StringIO()
    output.write('\ufeff')  # Excel Türkçe karakter desteği (UTF-8 BOM)
    writer = csv.writer(output, delimiter=';')
    writer.writerow(['ID', 'Kitap Adı', 'Yazar', 'Kategori', 'ISBN', 'Mevcut Stok'])
    
    for k in kitaplar:
        writer.writerow([k['id'], k['baslik'], k['yazar'], k['kategori'], k['isbn'], k['stok']])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=kutuphane_envanter_raporu.csv"}
    )

@app.route('/kitap_ekle', methods=['POST'])
@login_required
def kitap_ekle():
    baslik = request.form['baslik']
    yazar = request.form['yazar']
    kategori = request.form['kategori']
    isbn = request.form['isbn']
    stok = int(request.form['stok'])
    
    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO kitaplar (baslik, yazar, kategori, isbn, stok) VALUES (?, ?, ?, ?, ?)",
            (baslik, yazar, kategori, isbn, stok)
        )
        conn.commit()
        flash("Kitap başarıyla kataloğa eklendi.", "success")
    except sqlite3.IntegrityError:
        flash("Bu ISBN numarasına sahip bir kitap zaten mevcut!", "danger")
    finally:
        conn.close()
    return redirect(url_for('index'))

@app.route('/kitap_guncelle/<int:id>', methods=['POST'])
@login_required
def kitap_guncelle(id):
    baslik = request.form['baslik']
    yazar = request.form['yazar']
    kategori = request.form['kategori']
    stok = int(request.form['stok'])
    
    conn = get_db_connection()
    conn.execute(
        "UPDATE kitaplar SET baslik = ?, yazar = ?, kategori = ?, stok = ? WHERE id = ?",
        (baslik, yazar, kategori, stok, id)
    )
    conn.commit()
    conn.close()
    flash("Kitap bilgileri güncellendi.", "info")
    return redirect(url_for('index'))

@app.route('/kitap_sil/<int:id>')
@login_required
def kitap_sil(id):
    conn = get_db_connection()
    aktif = conn.execute("SELECT COUNT(*) FROM odunc_islemleri WHERE kitap_id = ? AND durum = 'Ödünçte'", (id,)).fetchone()[0]
    if aktif > 0:
        flash("Bu kitap şu an bir üyede ödünçte olduğu için silinemez!", "danger")
    else:
        conn.execute("DELETE FROM kitaplar WHERE id = ?", (id,))
        conn.commit()
        flash("Kitap katalogdan silindi.", "warning")
    conn.close()
    return redirect(url_for('index'))

@app.route('/uye_ekle', methods=['POST'])
@login_required
def uye_ekle():
    ad_soyad = request.form['ad_soyad']
    eposta = request.form['eposta']
    telefon = request.form.get('telefon', '-')
    tarih = datetime.now().strftime("%Y-%m-%d")
    
    conn = get_db_connection()
    try:
        conn.execute("INSERT INTO uyeler (ad_soyad, eposta, telefon, kayit_tarihi) VALUES (?, ?, ?, ?)", (ad_soyad, eposta, telefon, tarih))
        conn.commit()
        flash("Yeni üye başarıyla kaydedildi.", "success")
    except sqlite3.IntegrityError:
        flash("Bu e-posta adresi zaten kayıtlı!", "danger")
    finally:
        conn.close()
    return redirect(url_for('index'))

@app.route('/uye_sil/<int:id>')
@login_required
def uye_sil(id):
    conn = get_db_connection()
    aktif = conn.execute("SELECT COUNT(*) FROM odunc_islemleri WHERE uye_id = ? AND durum = 'Ödünçte'", (id,)).fetchone()[0]
    if aktif > 0:
        flash("Üzerinde teslim edilmemiş kitap bulunan üye silinemez!", "danger")
    else:
        conn.execute("DELETE FROM uyeler WHERE id = ?", (id,))
        conn.commit()
        flash("Üye kaydı silindi.", "warning")
    conn.close()
    return redirect(url_for('index'))

@app.route('/odunc_ver', methods=['POST'])
@login_required
def odunc_ver():
    kitap_id = request.form['kitap_id']
    uye_id = request.form['uye_id']
    gun_sayisi = int(request.form.get('gun_sayisi', 14))
    
    alis_tarihi = datetime.now().strftime("%Y-%m-%d")
    son_teslim = (datetime.now() + timedelta(days=gun_sayisi)).strftime("%Y-%m-%d")
    
    conn = get_db_connection()
    kitap = conn.execute("SELECT stok FROM kitaplar WHERE id = ?", (kitap_id,)).fetchone()
    
    if kitap and kitap['stok'] > 0:
        conn.execute(
            "INSERT INTO odunc_islemleri (kitap_id, uye_id, alis_tarihi, son_teslim_tarihi) VALUES (?, ?, ?, ?)",
            (kitap_id, uye_id, alis_tarihi, son_teslim)
        )
        conn.execute("UPDATE kitaplar SET stok = stok - 1 WHERE id = ?", (kitap_id,))
        conn.commit()
        flash(f"Kitap ödünç verildi. Son teslim tarihi: {son_teslim}", "success")
    else:
        flash("Seçilen kitabın stoğu tükenmiş!", "danger")
        
    conn.close()
    return redirect(url_for('index'))

@app.route('/iade_al/<int:odunc_id>')
@login_required
def iade_al(odunc_id):
    conn = get_db_connection()
    islem = conn.execute("SELECT kitap_id, son_teslim_tarihi FROM odunc_islemleri WHERE id = ?", (odunc_id,)).fetchone()
    
    if islem:
        bugun = datetime.now().date()
        son_tarih = datetime.strptime(islem['son_teslim_tarihi'], "%Y-%m-%d").date()
        gecikme = (bugun - son_tarih).days
        
        tarih_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn.execute("UPDATE odunc_islemleri SET durum = 'İade Edildi', teslim_tarihi = ? WHERE id = ?", (tarih_str, odunc_id))
        conn.execute("UPDATE kitaplar SET stok = stok + 1 WHERE id = ?", (islem['kitap_id'],))
        conn.commit()
        
        if gecikme > 0:
            flash(f"Kitap iade alındı. {gecikme} gün gecikme nedeniyle {gecikme * GUNLUK_CEZA_TL} TL gecikme ücreti tahsil edildi.", "warning")
        else:
            flash("Kitap zamanında iade alındı ve stoğa eklendi.", "info")
        
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)