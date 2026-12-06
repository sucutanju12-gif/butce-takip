from datetime import date
import pandas as pd
import streamlit as st
from database import init_db, islem_ekle, islemleri_getir

st.set_page_config(page_title="Kişisel Bütçe Takip", page_icon="💰", layout="centered")

# Veritabanını hazırla
init_db()

st.title("💰 Kişisel Finans ve Bütçe Takip")

# --- 1. YENİ İŞLEM EKLEME FORMU ---
st.subheader("Yeni İşlem Ekle")

with st.form("islem_formu", clear_on_submit=True):
    col1, col2 = st.columns(2)

    with col1:
        tarih = st.date_input("Tarih", value=date.today())
        tip = st.selectbox("İşlem Tipi", ["Gider", "Gelir"])

    with col2:
        kategori = st.selectbox(
            "Kategori",
            ["Yemek", "Ulaşım", "Kira / Faturalar", "Alışveriş", "Eğlence", "Maaş / Burs", "Diğer"]
        )
        tutar = st.number_input("Tutar (TL)", min_value=0.01, step=10.0, format="%.2f")

    aciklama = st.text_input("Açıklama (İsteğe bağlı)", placeholder="Örn: Öğle yemeği, burs ödemesi...")
    kaydet = st.form_submit_button("Kaydet", type="primary")

    if kaydet:
        islem_ekle(str(tarih), tip, kategori, tutar, aciklama)
        st.success(f"{tutar:.2f} TL tutarındaki {tip.lower()} kaydı eklendi!")

st.divider()

# --- 2. ÖZET KARTLARI VE İŞLEM LİSTESİ ---
st.subheader("Bütçe Özeti ve İşlemler")

veriler = islemleri_getir()

if veriler:
    df = pd.DataFrame(veriler, columns=["ID", "Tarih", "Tip", "Kategori", "Tutar", "Açıklama"])

    toplam_gelir = df[df["Tip"] == "Gelir"]["Tutar"].sum()
    toplam_gider = df[df["Tip"] == "Gider"]["Tutar"].sum()
    net_bakiye = toplam_gelir - toplam_gider

    m1, m2, m3 = st.columns(3)
    m1.metric("Toplam Gelir", f"{toplam_gelir:,.2f} TL")
    m2.metric("Toplam Gider", f"{toplam_gider:,.2f} TL")
    m3.metric("Net Bakiye", f"{net_bakiye:,.2f} TL")

    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("Henüz kayıtlı bir işlem yok. Yukarıdaki formdan ilk kaydını ekleyebilirsin.")