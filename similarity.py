"""
similarity.py — "Mənə oxşar rayon tap" (k-nearest neighbors, çəkili Evklid məsafəsi).

Dizayn qərarları (hamısı həssaslıq analizi ilə yoxlanıb):
- Göstəricilər 8 SAHƏyə bölünür; sahə çəkisi göstərici sayının kvadrat kökü ilə
  mütənasibdir (sublinear) — çox göstəricili sahə üstünlük qazanmır, tək
  göstəricili sahə də həddindən artıq güclənmir.
- Rabitə və Ekologiya YARIM çəki alır (mobil abunəçi >100/100 SIM-kart effekti,
  çirklənmə bir neçə nöqtə mənbədən asılıdır).
- İnternet göstəricisi çıxarılıb: rayon üzrə rəsmi rəqəm yoxdur, iqtisadi region
  ortalaması işlədilib, real fərq yaratmır (std ≈ 1.2).
"""
# =============================================================================
# 1. Import-lar
# =============================================================================
import numpy as np
import pandas as pd
from sklearn.metrics import pairwise_distances
from sklearn.preprocessing import StandardScaler

from data_loader import CATEGORIES

# =============================================================================
# 2. Sahələr, çəkilər, çıxarılan göstəricilər
# =============================================================================
TOURISM_FEATURES = ["Mehmanxana_hər10000ə", "Gecələmə_adambaşı"]
EXCLUDED_FEATURES = {"İnternet_istifadəçisi_hər100ə_2025"}
DOMAIN_WEIGHTS = {
    "İqtisadi imkanlar": 1.0,
    "Səhiyyə": 1.0,
    "Yaşayış şəraiti": 1.0,
    "Təhlükəsizlik": 1.0,
    "İqlim": 1.0,
    "Rabitə": 0.5,
    "Ekologiya": 0.5,
    "Turizm": 1.0,
}
SKEW_THRESHOLD = 1.5  # bundan çox əyri göstəricilərə log1p tətbiq olunur


def domain_features() -> dict[str, list[str]]:
    """Sahə -> göstərici siyahısı (çıxarılanlar nəzərə alınmadan)."""
    dom = {
        cat: [f for f, _ in info["features"] if f not in EXCLUDED_FEATURES]
        for cat, info in CATEGORIES.items()
    }
    dom["Turizm"] = list(TOURISM_FEATURES)
    return {k: v for k, v in dom.items() if v}


def count_features(active_domains=None) -> int:
    dom = domain_features()
    keys = active_domains if active_domains is not None else dom.keys()
    return sum(len(dom[k]) for k in keys if k in dom)


# =============================================================================
# 3. Fəza qurulması: median ilə doldur → log (əyri olanlar) → standartlaşdır
# =============================================================================
def build_space(df_normal: pd.DataFrame, active_domains=None):
    """(Z, w) qaytarır: Z — standartlaşdırılmış göstəricilər (rayon × göstərici),
    w — hər göstəricinin məsafədəki çəkisi."""
    dom = domain_features()
    if active_domains is None:
        active_domains = list(dom.keys())
    weights = {}
    for k in active_domains:
        cols = dom[k]
        for c in cols:
            weights[c] = DOMAIN_WEIGHTS[k] / np.sqrt(len(cols))
    cols = list(weights.keys())
    X = df_normal[cols].copy()
    X = X.fillna(X.median())
    skewed = X.skew().abs()[lambda s: s > SKEW_THRESHOLD].index
    X[skewed] = np.log1p(X[skewed].clip(lower=0))
    Z = pd.DataFrame(
        StandardScaler().fit_transform(X), index=df_normal["Rayon_Şəhər"].values, columns=cols
    )
    return Z, pd.Series(weights)


def _weighted(Z: pd.DataFrame, w: pd.Series) -> np.ndarray:
    return Z[w.index].values * np.sqrt(w.values)


# =============================================================================
# 4. Seçilmiş rayonun BÜTÜN digər rayonlara oxşarlığı (0-100)
# =============================================================================
def similarity_to_all(Z: pd.DataFrame, w: pd.Series, district: str) -> pd.DataFrame:
    """Oxşarlıq: məsafə bütün rayon cütlərinin 95-ci faiz məsafəsi ilə müqayisə olunur."""
    X = _weighted(Z, w)
    D = pairwise_distances(X)
    ref = np.percentile(D[np.triu_indices_from(D, 1)], 95)
    pos = list(Z.index).index(district)
    out = pd.DataFrame({"Rayon": Z.index, "Məsafə": D[pos]})
    out["Oxşarlıq"] = (100 * (1 - out["Məsafə"] / ref)).clip(0, 100).round(0)
    return out[out["Rayon"] != district].reset_index(drop=True)


# =============================================================================
# 5. Ən oxşar k rayon
# =============================================================================
def find_similar(Z: pd.DataFrame, w: pd.Series, district: str, k: int = 3) -> pd.DataFrame:
    return similarity_to_all(Z, w, district).nsmallest(k, "Məsafə").reset_index(drop=True)


# =============================================================================
# 6. İzah: iki rayonun ən yaxın və ən fərqli göstəriciləri (çəkili töhfəyə görə)
# =============================================================================
def explain_pair(Z: pd.DataFrame, w: pd.Series, a: str, b: str, label_fn, n: int = 2):
    contrib = (w * (Z.loc[a, w.index] - Z.loc[b, w.index]) ** 2).sort_values()
    closest = [label_fn(c) for c in contrib.index[:n]]
    farthest = [label_fn(c) for c in contrib.index[-n:][::-1]]
    return closest, farthest
