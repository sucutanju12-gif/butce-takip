from datetime import date
import sqlite3

DB_NAME = "butce.db"


def get_connection():
    """SQLite veritabanına bağlantı açar."""
    return sqlite3.connect(DB_NAME)


def init_db():
    """Veritabanı tablolarını yoksa oluşturur."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS islemler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tarih TEXT NOT NULL,
            tip TEXT NOT NULL,
            kategori TEXT NOT NULL,
            tutar REAL NOT NULL,
            aciklama TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ayarlar (
            anahtar TEXT PRIMARY KEY,
            deger REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def islem_ekle(tarih, tip, kategori, tutar, aciklama):
    """Veritabanına yeni bir gelir veya gider kaydı ekler."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO islemler (tarih, tip, kategori, tutar, aciklama)
        VALUES (?, ?, ?, ?, ?)
        """,
        (tarih, tip, kategori, tutar, aciklama),
    )

    conn.commit()
    conn.close()


def islemleri_getir():
    """Tüm işlemleri en yeniden en eskiye doğru listeler."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, tarih, tip, kategori, tutar, aciklama
        FROM islemler
        ORDER BY tarih DESC, id DESC
    """)
    veriler = cursor.fetchall()

    conn.close()
    return veriler


def islem_sil(islem_id):
    """Verilen ID'ye sahip işlemi veritabanından siler."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM islemler WHERE id = ?", (islem_id,))

    conn.commit()
    conn.close()


def islem_guncelle(islem_id, tarih, tip, kategori, tutar, aciklama):
    """Verilen ID'ye sahip işlemin bilgilerini günceller."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE islemler
        SET tarih = ?, tip = ?, kategori = ?, tutar = ?, aciklama = ?
        WHERE id = ?
        """,
        (tarih, tip, kategori, tutar, aciklama, islem_id),
    )

    conn.commit()
    conn.close()


def aylik_limit_getir():
    """Kayıtlı aylık bütçe limitini döndürür; tanımlı değilse 0.0 döner."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT deger FROM ayarlar WHERE anahtar = 'aylik_limit'")
    sonuc = cursor.fetchone()

    conn.close()
    return float(sonuc[0]) if sonuc else 0.0


def aylik_limit_kaydet(limit_tutar):
    """Aylık bütçe limitini veritabanına kaydeder veya günceller (UPSERT)."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO ayarlar (anahtar, deger)
        VALUES ('aylik_limit', ?)
        ON CONFLICT(anahtar) DO UPDATE SET deger = excluded.deger
        """,
        (limit_tutar,),
    )

    conn.commit()
    conn.close()


def _ay_tarihi(ay_farki, gun):
    """Bugünden geriye doğru belirtilen ay farkı için güvenli YYYY-AA-GG tarihi üretir."""
    bugun = date.today()
    yil = bugun.year
    ay = bugun.month - ay_farki
    while ay <= 0:
        ay += 12
        yil -= 1
    max_gun = bugun.day if ay_farki == 0 else 28
    return date(yil, ay, min(gun, max_gun)).strftime("%Y-%m-%d")


def ornek_veri_yukle():
    """Son 3 aya dağılmış gerçekçi demo kayıtları ve örnek bir bütçe limiti ekler."""
    ornek_kayitlar = [
        # 2 ay önce
        (_ay_tarihi(2, 2), "Gelir", "Maaş / Burs", 18000.0, "Aylık burs ve part-time gelir"),
        (_ay_tarihi(2, 5), "Gider", "Kira / Faturalar", 7500.0, "Ev kirası ve aidat"),
        (_ay_tarihi(2, 12), "Gider", "Yemek", 3200.0, "Market ve yemekhane harcamaları"),
        (_ay_tarihi(2, 19), "Gider", "Ulaşım", 1100.0, "Toplu taşıma abonman"),
        # 1 ay önce
        (_ay_tarihi(1, 2), "Gelir", "Maaş / Burs", 18500.0, "Aylık burs ve freelance proje"),
        (_ay_tarihi(1, 5), "Gider", "Kira / Faturalar", 7800.0, "Kira, elektrik ve internet"),
        (_ay_tarihi(1, 14), "Gider", "Yemek", 3600.0, "Aylık market alışverişi"),
        (_ay_tarihi(1, 20), "Gider", "Alışveriş", 2400.0, "Kışlık giyim"),
        (_ay_tarihi(1, 25), "Gider", "Eğlence", 1200.0, "Sinema ve kafe"),
        # Bu ay
        (_ay_tarihi(0, 1), "Gelir", "Maaş / Burs", 19000.0, "Aylık gelir"),
        (_ay_tarihi(0, 2), "Gider", "Kira / Faturalar", 7900.0, "Kira ve faturalar"),
        (_ay_tarihi(0, 4), "Gider", "Yemek", 3450.0, "Market ve dışarıda yemek"),
        (_ay_tarihi(0, 6), "Gider", "Ulaşım", 1400.0, "Ulaşım ve yakıt"),
    ]

    conn = get_connection()
    cursor = conn.cursor()
    cursor.executemany(
        """
        INSERT INTO islemler (tarih, tip, kategori, tutar, aciklama)
        VALUES (?, ?, ?, ?, ?)
        """,
        ornek_kayitlar,
    )
    conn.commit()
    conn.close()

    if aylik_limit_getir() == 0.0:
        aylik_limit_kaydet(15000.0)


def tum_verileri_temizle():
    """Tüm işlem ve ayar kayıtlarını veritabanından siler."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM islemler")
    cursor.execute("DELETE FROM ayarlar")
    conn.commit()
    conn.close()