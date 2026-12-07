import pandas as pd
import plotly.express as px


def kategori_dagilim_grafigi(df):
    """Giderlerin kategori bazlı dağılımını halka (donut) grafiği olarak döndürür."""
    gider_df = df[df["Tip"] == "Gider"]
    if gider_df.empty:
        return None

    kategori_grup = (
        gider_df.groupby("Kategori", as_index=False)["Tutar"]
        .sum()
        .sort_values(by="Tutar", ascending=False)
    )

    fig = px.pie(
        kategori_grup,
        values="Tutar",
        names="Kategori",
        title="Kategori Bazlı Gider Dağılımı",
        hole=0.45,
    )
    fig.update_traces(textposition="inside", textinfo="percent")
    fig.update_layout(margin=dict(t=45, b=20, l=20, r=20))
    return fig


def aylik_karsilastirma_grafigi(df):
    """Aylık toplam gelir ve giderleri gruplu sütun grafiği olarak döndürür."""
    if df.empty:
        return None

    gecici_df = df.copy()
    gecici_df["Ay"] = pd.to_datetime(gecici_df["Tarih"]).dt.to_period("M").astype(str)

    aylik_grup = (
        gecici_df.groupby(["Ay", "Tip"], as_index=False)["Tutar"]
        .sum()
        .sort_values(by="Ay")
    )

    fig = px.bar(
        aylik_grup,
        x="Ay",
        y="Tutar",
        color="Tip",
        barmode="group",
        title="Aylık Gelir ve Gider Karşılaştırması",
        color_discrete_map={"Gelir": "#2ecc71", "Gider": "#e74c3c"},
        labels={"Ay": "Dönem (Yıl-Ay)", "Tutar": "Tutar (TL)", "Tip": "İşlem Tipi"},
    )
    fig.update_layout(
        margin=dict(t=45, b=20, l=20, r=20),
        xaxis_type="category",
    )
    return fig