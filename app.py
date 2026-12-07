from datetime import date, datetime
import pandas as pd
import streamlit as st
from database import (
    init_db,
    islem_ekle,
    islemleri_getir,
    islem_sil,
    islem_guncelle,
    aylik_limit_getir,
    aylik_limit_kaydet,
    ornek_veri_yukle,
    tum_verileri_temizle,
)
from grafikler import kategori_dagilim_grafigi, aylik_karsilastirma_grafigi

st.set_page_config(page_title="Kişisel Bütçe Takip", page_icon="💰", layout="wide")

# Veritabanını hazırla
init_db()

KATEGORILER = [
    "Yemek",
    "Ulaşım",
    "Kira / Faturalar",
    "Alışveriş",
    "Eğlence",
    "Maaş / Burs",
    "Diğer",
]

st.title("💰 Kişisel Finans ve Bütçe Takip")

# --- 1. YENİ İŞLEM EKLEME FORMU ---
with st.expander("➕ Yeni İşlem Ekle", expanded=False):
    with st.form("islem_formu", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            tarih = st.date_input("Tarih", value=date.today())
            tip = st.selectbox("İşlem Tipi", ["Gider", "Gelir"])

        with col2:
            kategori = st.selectbox("Kategori", KATEGORILER)
            tutar = st.number_input("Tutar (TL)", min_value=0.01, step=10.0, format="%.2f")

        aciklama = st.text_input("Açıklama (İsteğe bağlı)", placeholder="Örn: Öğle yemeği, burs ödemesi...")
        kaydet = st.form_submit_button("Kaydet", type="primary")

        if kaydet:
            islem_ekle(str(tarih), tip, kategori, tutar, aciklama)
            st.success(f"{tutar:.2f} TL tutarındaki {tip.lower()} kaydı eklendi!")

st.divider()

# --- 2. VERİLERİ ÇEK VE SOL MENÜYÜ OLUŞTUR ---
veriler = islemleri_getir()
mevcut_limit = aylik_limit_getir()

st.sidebar.header("🎯 Aylık Bütçe Limiti")
yeni_limit = st.sidebar.number_input(
    "Aylık Gider Limiti (TL)",
    min_value=0.0,
    step=250.0,
    value=mevcut_limit,
    format="%.2f",
    help="0 girerseniz bütçe limiti takibi kapatılır.",
)
if st.sidebar.button("Limiti Kaydet", use_container_width=True):
    aylik_limit_kaydet(yeni_limit)
    st.rerun()

st.sidebar.divider()
st.sidebar.header("🔍 Filtreleme ve Arama")

if veriler:
    df = pd.DataFrame(veriler, columns=["ID", "Tarih", "Tip", "Kategori", "Tutar", "Açıklama"])
    tarih_serisi = pd.to_datetime(df["Tarih"]).dt.date

    arama_metni = st.sidebar.text_input("Açıklama veya Kategori Ara", placeholder="Örn: yemek, kira...")
    secili_tip = st.sidebar.selectbox("İşlem Tipi", ["Tümü", "Gider", "Gelir"])
    secili_kategoriler = st.sidebar.multiselect(
        "Kategoriler",
        options=KATEGORILER,
        placeholder="Tümü (filtrelemek için seçin)",
    )

    st.sidebar.markdown("**Tarih Aralığı**")
    min_tarih = tarih_serisi.min()
    max_tarih = tarih_serisi.max()

    baslangic_tarihi = st.sidebar.date_input("Başlangıç", value=min_tarih)
    bitis_tarihi = st.sidebar.date_input("Bitiş", value=max_tarih)

    filtre_maskesi = pd.Series(True, index=df.index)

    if baslangic_tarihi > bitis_tarihi:
        st.sidebar.error("Başlangıç tarihi, bitiş tarihinden büyük olamaz.")
    else:
        filtre_maskesi &= (tarih_serisi >= baslangic_tarihi) & (tarih_serisi <= bitis_tarihi)

    if secili_tip != "Tümü":
        filtre_maskesi &= df["Tip"] == secili_tip

    if secili_kategoriler:
        filtre_maskesi &= df["Kategori"].isin(secili_kategoriler)

    if arama_metni.strip():
        aranan = arama_metni.strip()
        aciklama_eslesme = df["Açıklama"].fillna("").str.contains(aranan, case=False, regex=False)
        kategori_eslesme = df["Kategori"].fillna("").str.contains(aranan, case=False, regex=False)
        filtre_maskesi &= aciklama_eslesme | kategori_eslesme

    filtreli_df = df[filtre_maskesi]

    # --- 3. AYLIK BÜTÇE LİMİTİ TAKİP ÇUBUĞU ---
    if mevcut_limit > 0:
        bu_ay = date.today().strftime("%Y-%m")
        bu_ay_gider = df[(df["Tip"] == "Gider") & (df["Tarih"].str.startswith(bu_ay))]["Tutar"].sum()
        oran = bu_ay_gider / mevcut_limit
        yuzde = oran * 100

        st.subheader(f"🎯 {bu_ay} Aylık Bütçe Durumu")
        st.progress(min(oran, 1.0))

        if oran >= 1.0:
            asim = bu_ay_gider - mevcut_limit
            st.error(
                f"🚨 Aylık bütçe limitini **{asim:,.2f} TL** aştın! "
                f"(Harcanan: {bu_ay_gider:,.2f} TL / Limit: {mevcut_limit:,.2f} TL — %{yuzde:.1f})"
            )
        elif oran >= 0.8:
            kalan = mevcut_limit - bu_ay_gider
            st.warning(
                f"⚠️ Aylık bütçe limitinin **%{yuzde:.1f}**'ine ulaştın! "
                f"Kalan limit: **{kalan:,.2f} TL** ({bu_ay_gider:,.2f} TL / {mevcut_limit:,.2f} TL)"
            )
        else:
            kalan = mevcut_limit - bu_ay_gider
            st.success(
                f"✅ Bütçe kontrol altında: **{bu_ay_gider:,.2f} TL** / {mevcut_limit:,.2f} TL "
                f"(%{yuzde:.1f} kullanıldı — Kalan: **{kalan:,.2f} TL**)"
            )

        st.divider()

    # --- 4. ÖZET KARTLARI ---
    st.subheader("Bütçe Özeti")
    st.caption(f"Toplam {len(df)} kayıttan {len(filtreli_df)} tanesi gösteriliyor.")

    if not filtreli_df.empty:
        toplam_gelir = filtreli_df[filtreli_df["Tip"] == "Gelir"]["Tutar"].sum()
        toplam_gider = filtreli_df[filtreli_df["Tip"] == "Gider"]["Tutar"].sum()
        net_bakiye = toplam_gelir - toplam_gider
        tasarruf_orani = (net_bakiye / toplam_gelir * 100) if toplam_gelir > 0 else 0.0

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Toplam Gelir", f"{toplam_gelir:,.2f} TL")
        m2.metric("Toplam Gider", f"{toplam_gider:,.2f} TL")
        m3.metric("Net Bakiye", f"{net_bakiye:,.2f} TL")
        m4.metric("Tasarruf Oranı", f"%{tasarruf_orani:.1f}")

        # --- 5. SEKMELİ DASHBOARD ALANI ---
        tab_analiz, tab_liste = st.tabs(["📊 Analiz ve Grafikler", "📋 İşlem Listesi ve Yönetim"])

        with tab_analiz:
            g1, g2 = st.columns(2)

            with g1:
                fig_kategori = kategori_dagilim_grafigi(filtreli_df)
                if fig_kategori is not None:
                    st.plotly_chart(fig_kategori, use_container_width=True, config={"displayModeBar": False},)
                else:
                    st.info("Seçilen filtrede gösterilecek gider kaydı bulunmuyor.")

            with g2:
                fig_aylik = aylik_karsilastirma_grafigi(filtreli_df)
                if fig_aylik is not None:
                    st.plotly_chart(fig_aylik, use_container_width=True, config={"displayModeBar": False},)

        with tab_liste:
            st.dataframe(
                filtreli_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "ID": st.column_config.NumberColumn("ID", format="#%d", width="small"),
                    "Tutar": st.column_config.NumberColumn("Tutar", format="%.2f TL"),
                },
            )

            csv_verisi = filtreli_df.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="📥 Filtrelenmiş Tabloyu CSV Olarak İndir",
                data=csv_verisi,
                file_name=f"butce_raporu_{date.today()}.csv",
                mime="text/csv",
            )

            with st.expander("✏️ İşlem Düzenle veya Sil"):
                secenekler = {
                    row["ID"]: f"#{row['ID']} | {row['Tarih']} | {row['Tip']} | {row['Kategori']} | {row['Tutar']:,.2f} TL"
                    for _, row in filtreli_df.iterrows()
                }

                secili_id = st.selectbox(
                    "İşlem Seç",
                    options=list(secenekler.keys()),
                    format_func=lambda x: secenekler[x],
                )

                secili_kayit = filtreli_df[filtreli_df["ID"] == secili_id].iloc[0]

                tab_guncelle, tab_sil = st.tabs(["✏️ Güncelle", "🗑️ Sil"])

                with tab_guncelle:
                    with st.form("guncelle_formu"):
                        g_col1, g_col2 = st.columns(2)

                        mevcut_tarih = datetime.strptime(secili_kayit["Tarih"], "%Y-%m-%d").date()
                        mevcut_tip_idx = 0 if secili_kayit["Tip"] == "Gider" else 1
                        mevcut_kat_idx = (
                            KATEGORILER.index(secili_kayit["Kategori"])
                            if secili_kayit["Kategori"] in KATEGORILER
                            else 0
                        )

                        with g_col1:
                            yeni_tarih = st.date_input("Tarih", value=mevcut_tarih)
                            yeni_tip = st.selectbox("İşlem Tipi", ["Gider", "Gelir"], index=mevcut_tip_idx)

                        with g_col2:
                            yeni_kategori = st.selectbox("Kategori", KATEGORILER, index=mevcut_kat_idx)
                            yeni_tutar = st.number_input(
                                "Tutar (TL)",
                                min_value=0.01,
                                step=10.0,
                                value=float(secili_kayit["Tutar"]),
                                format="%.2f",
                            )

                        yeni_aciklama = st.text_input("Açıklama", value=secili_kayit["Açıklama"] or "")
                        guncelle_btn = st.form_submit_button("Değişiklikleri Kaydet", type="primary")

                        if guncelle_btn:
                            islem_guncelle(
                                int(secili_id),
                                str(yeni_tarih),
                                yeni_tip,
                                yeni_kategori,
                                yeni_tutar,
                                yeni_aciklama,
                            )
                            st.rerun()

                with tab_sil:
                    st.warning(f"Seçili kayıt kalıcı olarak silinecek: **{secenekler[secili_id]}**")
                    if st.button("Seçili İşlemi Sil", type="primary"):
                        islem_sil(int(secili_id))
                        st.rerun()
    else:
        st.warning("Seçilen filtrelere uygun işlem bulunamadı. Sol menüdeki filtreleri gevşetebilirsin.")
else:
    st.sidebar.info("Filtreleri kullanmak için önce işlem ekleyin veya örnek veri yükleyin.")
    st.info(
        "Henüz kayıtlı bir işlem yok. Yukarıdaki **➕ Yeni İşlem Ekle** bölümünden kendi kaydını girebilir "
        "ya da uygulamayı hemen test etmek için aşağıdaki butonla 3 aylık örnek veri yükleyebilirsin."
    )
    if st.button("🧪 Tek Tıkla Örnek Veri Yükle (Demo)", type="primary"):
        ornek_veri_yukle()
        st.rerun()

# --- 6. SOL MENÜ VERİ YÖNETİMİ (DEMO / SIFIRLAMA) ---
st.sidebar.divider()
st.sidebar.header("⚙️ Veri Yönetimi")

if st.sidebar.button("🧪 Örnek Veri Ekle", use_container_width=True):
    ornek_veri_yukle()
    st.rerun()

sifirla_onay = st.sidebar.checkbox("Tüm verileri silmeyi onayla")
if st.sidebar.button("🗑️ Tüm Verileri Sıfırla", use_container_width=True, disabled=not sifirla_onay):
    tum_verileri_temizle()
    st.rerun()