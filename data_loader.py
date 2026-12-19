"""
Regionların DNA-sı — mərkəzi data modulu.
Bütün səhifələr (xəritə, axtarış, klasterləmə, profil) bu modulu import edir.
"""
import json
import pandas as pd
import streamlit as st

DATA_CSV = "data/master_clean.csv"
DATA_GEOJSON = "data/azerbaijan_regions.geojson"

LIBERATED_TERRITORIES = {
    "Cəbrayıl", "Kəlbəcər", "Laçın", "Qubadlı", "Xankəndi",
    "Xocalı", "Xocavənd", "Zəngilan", "Şuşa",
}

# Xəritədə xəbərdarlıq işarəsi üçün mərkəz koordinatları (inzibati mərkəzin
# faktiki yeri, poliqonun həndəsi mərkəzi deyil — bax: temperatur düzəlişi)
LIBERATED_CENTROIDS = {
    "Cəbrayıl": (39.3986767, 47.0245235),
    "Kəlbəcər": (40.1024329, 46.0364872),
    "Laçın": (39.6383414, 46.5460853),
    "Qubadlı": (39.3452799, 46.5788747),
    "Xankəndi": (39.8263462, 46.7655963),
    "Xocalı": (39.9132553, 46.794305),
    "Xocavənd": (39.7914693, 47.1100814),
    "Zəngilan": (39.0856899, 46.6524728),
    "Şuşa": (39.7577739, 46.7441566),
}

# ---------------------------------------------------------------------------
# Kateqoriya qruplaşdırması — hər kateqoriya bir slaydıra uyğun gəlir.
# "invert": True olan göstəricilər üçün AŞAĞI dəyər YAXŞI deməkdir
# (məs. cinayət, çirklənmə) — normallaşdırma zamanı bunu tərsinə çeviririk.
# ---------------------------------------------------------------------------
CATEGORIES = {
    "İqtisadi imkanlar": {
        "description": "Orta aylıq əməkhaqqı, işsizlik səviyyəsi, yeni iş yerləri, biznes sıxlığı və İqtisadi Fəallıq İndeksi (mənbə: stat.gov.az, rayon statistik portretləri).",
        "features": [
            ("Orta_aylıq_nominal_əməkhaqqı", False),
            ("İşsizlik_səviyyəsi_faiz", True),
            ("Yeni_iş_yerləri_hər1000ə", False),
            ("Biznes_sıxlığı_hər1000ə", False),
            ("İqtisadi_Fəallıq_İndeksi_adambaşı_manat", False),
        ],
    },
    "Səhiyyə": {
        "description": "Hər 10 000 nəfərə düşən həkim, orta tibb işçisi və xəstəxana çarpayısı sayı (mənbə: stat.gov.az).",
        "features": [
            ("Həkim_hər10000ə", False),
            ("Tibbişçisi_hər10000ə", False),
            ("Xəstəxanaçarpayısı_hər10000ə", False),
        ],
    },
    "Yaşayış şəraiti": {
        "description": "Adambaşı mənzil sahəsi və demoqrafik dinamika — təbii artım (mənbə: stat.gov.az). Kirayə/mənzil qiyməti daxil deyil (bax aşağıdakı qeyd).",
        "features": [
            ("Adambaşı_mənzil_sahəsi_kvm", False),
            ("Demoqrafik_dinamika_hər1000ə", False),
        ],
    },
    "Təhlükəsizlik": {
        "description": "Hər 10 000 nəfərə düşən qeydə alınmış cinayət sayı (mənbə: stat.gov.az). Aşağı cinayət nisbəti daha yüksək xal deməkdir.",
        "features": [
            ("Cinayət_nisbəti_hər10000ə", True),
        ],
    },
    "İqlim": {
        "description": "2015–2024 illik orta temperatur, hər rayonun inzibati mərkəzinin koordinatına görə (mənbə: ERA5-Land reanaliz datası, Open-Meteo).",
        "features": [
            ("Orta_illik_temperatur_C", False),
        ],
    },
    "Rabitə": {
        "description": "Mobil və sabit telefon abunəçi sıxlığı, internet istifadəçiləri (mənbə: stat.gov.az, DSK xəbəri).",
        "features": [
            ("Mobil_abunəçi_hər100ə", False),
            ("Sabit_telefon_hər100ə", False),
            ("İnternet_istifadəçisi_hər100ə_2025", False),
        ],
    },
    "Ekologiya": {
        "description": "Adambaşı stasionar mənbələrdən çirkləndirici atım (mənbə: stat.gov.az). Aşağı çirklənmə daha yüksək xal deməkdir.",
        "features": [
            ("Çirklənmə_ton_adambaşı", True),
        ],
    },
}


@st.cache_data
def load_master_table() -> pd.DataFrame:
    df = pd.read_csv(DATA_CSV)
    return df


@st.cache_data
def load_geojson() -> dict:
    with open(DATA_GEOJSON, encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_industry_profile() -> pd.DataFrame:
    return pd.read_csv("data/industry_profile.csv")


@st.cache_data
def load_sector_overview_summary() -> dict:
    with open("data/sector_overview_summary.json", encoding="utf-8") as f:
        return json.load(f)


INDUSTRY_SUB_SECTORS = [
    "Neft-qaz", "Mədənçilik/Metallurgiya", "Tikinti materialları", "Toxuculuq/Yüngül sənaye",
    "Yeyinti sənayesi", "Kimya sənayesi", "Mebel istehsalı", "Maşınqayırma", "Turizm",
]


@st.cache_data
def get_normal_districts(df: pd.DataFrame) -> pd.DataFrame:
    """Bərpa olunan ərazilər çıxarılmış cədvəl (scoring/klasterləmə üçün)."""
    return df[~df["Rayon_Şəhər"].isin(LIBERATED_TERRITORIES)].copy()


def all_feature_columns() -> list[str]:
    cols = []
    for cat in CATEGORIES.values():
        cols.extend(f for f, _ in cat["features"])
    return cols


# İnsan-oxunaqlı sütun adları — yalnız cədvəl göstərilməsi üçün (Ana Səhifə).
DISPLAY_LABELS = {
    "Rayon_Şəhər": "Rayon / Şəhər",
    "Əhalinin_sayı_min": "Əhalinin sayı (min nəfər)",
    "Orta_illik_temperatur_C": "Orta illik temperatur (°C)",
    "Gözlənilən_ömür_uzunluğu": "Gözlənilən ömür uzunluğu (yaş)",
    "Orta_aylıq_nominal_əməkhaqqı": "Orta aylıq əməkhaqqı (manat)",
    "İşsizlik_səviyyəsi_faiz": "İşsizlik səviyyəsi (%)",
    "Həkim_hər10000ə": "Həkim (hər 10000 nəfərə)",
    "Tibbişçisi_hər10000ə": "Tibb işçisi (hər 10000 nəfərə)",
    "Xəstəxanaçarpayısı_hər10000ə": "Xəstəxana çarpayısı (hər 10000 nəfərə)",
    "Adambaşı_mənzil_sahəsi_kvm": "Adambaşı mənzil sahəsi (kv.m.)",
    "Alitəhsilli_hər1000ə": "Ali təhsilli (hər 1000 nəfərə)",
    "Adambaşı_pərakəndə_ticarət_manat": "Adambaşı pərakəndə ticarət (manat)",
    "Adambaşı_ödənişli_xidmət_manat": "Adambaşı ödənişli xidmət (manat)",
    "CPI_2024": "Qiymət sabitliyi indeksi (CPI, 2024)",
    "İnternet_istifadəçisi_hər100ə_2025": "İnternet istifadəçisi (hər 100 nəfərə)",
    "Mobil_abunəçi_hər100ə": "Mobil abunəçi (hər 100 nəfərə)",
    "Sabit_telefon_hər100ə": "Sabit telefon (hər 100 nəfərə)",
    "Mehmanxana_hər10000ə": "Mehmanxana sayı (hər 10000 nəfərə)",
    "Gecələmə_adambaşı": "Gecələmə sayı (adambaşı)",
    "Yeni_iş_yerləri_hər1000ə": "Yeni iş yerləri (hər 1000 nəfərə)",
    "Cinayət_nisbəti_hər10000ə": "Cinayət nisbəti (hər 10000 nəfərə)",
    "Çirklənmə_ton_adambaşı": "Çirklənmə (ton/adambaşı)",
    "Əmək_bazarı_fəallığı_faiz": "Əmək bazarı fəallığı (%)",
    "Biznes_sıxlığı_hər1000ə": "Biznes sıxlığı (hər 1000 nəfərə)",
    "Adambaşı_investisiya_manat": "Adambaşı investisiya (manat)",
    "Demoqrafik_dinamika_hər1000ə": "Demoqrafik dinamika (hər 1000 nəfərə)",
    "İqtisadi_Fəallıq_İndeksi_adambaşı_manat": "İqtisadi Fəallıq İndeksi (adambaşı, manat)",
    "İqtisadi_Fəallıq_İndeksi_ümumi_minmanat": "İqtisadi Fəallıq İndeksi (ümumi, min manat)",
    "Nominal_gəlirlər_adambaşı_manat": "Adambaşı nominal gəlir (manat)",
    "Nominal_gəlirlər_ümumi_minmanat": "Ümumi nominal gəlirlər (min manat)",
}