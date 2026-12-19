"""
Scoring mühərriki — slaydır dəyərlərini (kateqoriya çəkiləri) alıb
hər rayon üçün 0-100 uyğunluq xalı hesablayır.

İstifadə (app.py-də):
    from data_loader import load_master_table, get_normal_districts, CATEGORIES
    from scoring import compute_scores

    df = get_normal_districts(load_master_table())
    weights = {"İqtisadi imkanlar": 80, "Səhiyyə": 50, ...}  # slaydırlardan, 0-100
    scored = compute_scores(df, weights, temp_preference="isti")
    top3 = scored.head(3)
"""
import pandas as pd

from data_loader import CATEGORIES

TEMP_COLUMN = "Orta_illik_temperatur_C"


def normalize_column(
    series: pd.Series, invert: bool = False, fit_min: float | None = None, fit_max: float | None = None
) -> pd.Series:
    """Min-max normallaşdırma → 0-100. NaN olan xanalar NaN olaraq qalır
    (kateqoriya ortalaması hesablanarkən avtomatik nəzərə alınmır).

    fit_min/fit_max verilibsə, şkala HƏMİN dəyərlər üzərində qurulur (məs. yalnız
    'normal' 58 rayonun min-max aralığı), sonra bu şkala BÜTÜN seriyaya (bərpa
    olunan ərazilər daxil) tətbiq olunur. Bu, natamam/kənar dəyərlərin əsas
    şkalanı korlamasının qarşısını alır — nəticə 0-100 aralığına sıxılır (clip)."""
    lo = fit_min if fit_min is not None else series.min()
    hi = fit_max if fit_max is not None else series.max()
    if hi == lo:
        return pd.Series(50.0, index=series.index)
    scaled = ((series - lo) / (hi - lo) * 100).clip(lower=0, upper=100)
    return 100 - scaled if invert else scaled


def compute_category_score(
    df: pd.DataFrame,
    category_name: str,
    temp_preference: str = "isti",
    reference_df: pd.DataFrame | None = None,
) -> pd.Series:
    """Bir kateqoriyanın alt-göstəricilərini normallaşdırıb ortalamasını qaytarır.
    NaN dəyərlər (bərpa olunan ərazilərdə tez-tez) o alt-göstəricini həmin
    rayon üçün ortalamadan kənarlaşdırır, bütün kateqoriyanı bloklamır.

    reference_df verilibsə, min-max şkalası ONUN üzərində qurulur (fit), df-in
    özü isə sadəcə transform olunur — beləliklə 'df' bərpa olunan əraziləri də
    əhatə edə bilər, referans şkala isə yalnız etibarlı datadan qurulur."""
    if reference_df is None:
        reference_df = df
    features = CATEGORIES[category_name]["features"]
    normed = {}
    for col, invert in features:
        if col == TEMP_COLUMN:
            if temp_preference == "fərq etməz":
                # istifadəçi üçün iqlim istiqaməti önəmli deyil — bu göstərici
                # heç bir rayonu üstünləşdirmir, hamısı neytral (50) alır
                normed[col] = pd.Series(50.0, index=df.index)
                continue
            invert = temp_preference == "soyuq"
        lo, hi = reference_df[col].min(), reference_df[col].max()
        normed[col] = normalize_column(df[col], invert=invert, fit_min=lo, fit_max=hi)
    normed_df = pd.DataFrame(normed, index=df.index)
    return normed_df.mean(axis=1, skipna=True)


def compute_scores(
    df: pd.DataFrame,
    category_weights: dict[str, float],
    temp_preference: str = "isti",
    reference_df: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Hər kateqoriya üçün 0-100 xal hesablayır, sonra slaydır çəkilərinə görə
    (avtomatik cəmi 1-ə normallaşdırılmış) birləşdirib yekun 'Xal' sütununu əlavə edir.
    Nəticə 'Xal' azalan sıra ilə sıralanmış qaytarılır.

    reference_df verilibsə (məs. yalnız 58 'normal' rayon), min-max şkalası onun
    üzərində qurulur, 'df' isə bütün 67 rayonu ehtiva edə bilər (bərpa olunan
    ərazilər üçün natamam datadan mövcud olanı istifadə edilir, çatışmayan
    kateqoriyalar neytral 50 xal alır)."""
    out = df.copy()
    total_weight = sum(category_weights.values())
    if total_weight == 0:
        category_weights = {k: 1 for k in category_weights}
        total_weight = len(category_weights)

    weighted_sum = pd.Series(0.0, index=df.index)
    for cat_name, weight in category_weights.items():
        cat_score = compute_category_score(df, cat_name, temp_preference, reference_df=reference_df)
        out[f"_xal_{cat_name}"] = cat_score
        weighted_sum += cat_score.fillna(50) * (weight / total_weight)

    out["Xal"] = weighted_sum.round(1)
    return out.sort_values("Xal", ascending=False)


def get_top_n(scored_df: pd.DataFrame, n: int = 3) -> pd.DataFrame:
    return scored_df.head(n)