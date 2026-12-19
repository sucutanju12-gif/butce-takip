#  Kişisel Finans ve Bütçe Takip Uygulaması

Python, SQLite, Pandas, Plotly ve Streamlit kullanılarak geliştirilmiş; gelir-gider takibi, dinamik filtreleme, interaktif veri görselleştirme ve aylık bütçe limiti kontrolü sunan web tabanlı kişisel finans yönetim uygulaması.

🔗 **Canlı Demo:** [Uygulamayı Tarayıcıda Aç](https://kisisel-butce-takipi.streamlit.app)

![Uygulama Ekran Görüntüsü](assets/dashboard.png)

---

##  Öne Çıkan Özellikler

* **Tam CRUD İşlemleri:** Gelir ve gider kayıtlarını ekleme, listeleme, güncelleme ve silme.
* **İnteraktif Analitik Panel (Dashboard):** Plotly ile kategori bazlı gider dağılımı (donut grafiği) ve aylık gelir-gider karşılaştırması (gruplu sütun grafiği).
* **Aylık Bütçe Limiti ve Uyarı Sistemi:** Bulunulan aya ait harcamaları belirlenen limite göre ilerleme çubuğu ve 3 kademeli (yeşil / sarı / kırmızı) eşik uyarılarıyla takip etme.
* **Anlık KPI Kartları:** Toplam Gelir, Toplam Gider, Net Bakiye ve Tasarruf Oranı metriklerinin seçili filtrelere göre dinamik hesaplanması.
* **Dinamik Filtreleme ve Arama:** Tarih aralığı, işlem tipi, çoklu kategori seçimi ve açıklama/kategori içinde metin araması.
* **Excel Uyumlu CSV Dışa Aktarma:** Filtrelenmiş tabloyu Türkçe karakter desteğiyle (`utf-8-sig`) tek tıkla `.csv` olarak indirme.
* **Tek Tıkla Demo Modu:** Uygulamayı hızlıca incelemek için son 3 aya dağılmış gerçekçi örnek veri yükleme ve onaylı veri sıfırlama.

---

##  Kullanılan Teknolojiler ve Mimari

Uygulama, okunabilirliği ve sürdürülebilirliği artırmak amacıyla modüler bir yapıda kurgulanmıştır:

| Katman / Dosya | Sorumluluk |
|---|---|
| `app.py` | Streamlit arayüzü, kullanıcı etkileşimleri, dinamik filtreleme ve durum yönetimi |
| `database.py` | SQLite veritabanı bağlantısı, tablo tanımları (`islemler`, `ayarlar`), parametreli CRUD ve UPSERT sorguları |
| `grafikler.py` | Plotly Express tabanlı görselleştirme fonksiyonları |
| `.streamlit/config.toml` | Özel uygulama teması ve tipografi ayarları |

**Teknoloji Yığını:** Python 3, Streamlit, SQLite3, Pandas, Plotly, Git / GitHub.

## 🤖 Geliştirme Süreci ve Yapay Zekâ Kullanımı

Bu proje, **yapay zekâ destekli geliştirme (AI-assisted development)** yaklaşımıyla oluşturulmuştur. Geliştirme sürecinde yapay zekâ araçlarından kod taslakları, hata ayıklama (debugging) ve mimari değerlendirme konularında destek alınmış; veritabanı şemasının kurgulanması, iş kurallarının yerel ortamda test edilmesi, arayüz iyileştirmeleri, Git/GitHub sürüm yönetimi ve Streamlit Community Cloud üzerinde canlıya alma süreçleri tarafımdan yürütülmüştür.

---

## Yerel Ortamda Çalıştırma

Projeyi kendi bilgisayarınızda çalıştırmak için:

```bash
# 1. Depoyu klonlayın
git clone [https://github.com/sucutanju12-gif/butce-takip.git](https://github.com/sucutanju12-gif/butce-takip.git)
cd butce-takip

# 2. Sanal ortam oluşturun ve etkinleştirin (Windows)
python -m venv .venv
.venv\Scripts\activate

# 3. Gerekli kütüphaneleri kurun
pip install -r requirements.txt

# 4. Uygulamayı başlatın
streamlit run app.py
