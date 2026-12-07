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