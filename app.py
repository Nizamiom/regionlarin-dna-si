"""
Regionların DNA-sı — Azərbaycan Rayon Tövsiyə Sistemi (AZ / EN)
Tək-səhifəli Streamlit tətbiqi.

İşə salmaq üçün: streamlit run app.py
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from data_loader import (
    CATEGORIES,
    DISPLAY_LABELS,
    INDUSTRY_SUB_SECTORS,
    LIBERATED_CENTROIDS,
    LIBERATED_TERRITORIES,
    get_normal_districts,
    load_geojson,
    load_industry_profile,
    load_master_table,
    load_sector_overview_summary,
)
from i18n import (
    LANG_OPTIONS,
    LANG_STATE_KEY,
    category_desc,
    display_labels,
    domain_name,
    feature_label,
    get_lang,
    sector_label,
    sub_sector_label,
    t,
    translate_detail,
    translate_overview,
)
from scoring import compute_scores
from similarity import (
    build_space,
    count_features,
    domain_features,
    explain_pair,
    find_similar,
    similarity_to_all,
)

st.set_page_config(page_title="Regionların DNA-sı", layout="wide")

MAP_CENTER = {"lat": 40.15, "lon": 47.69}
OVERVIEW = "__overview__"  # sahə seçicisində "ümumi baxış" üçün daxili açar

# =============================================================================
# 1. Başlıq + dil seçici
# =============================================================================
col_title, col_lang = st.columns([8, 1])
with col_title:
    st.title(t("app_title"))
    st.caption(t("credit"))
with col_lang:
    st.radio(
        t("lang_label"),
        LANG_OPTIONS,
        horizontal=True,
        key=LANG_STATE_KEY,
        label_visibility="collapsed",
    )

# =============================================================================
# 2. Data
# =============================================================================
df_all = load_master_table()
df_normal = get_normal_districts(df_all)
geojson = load_geojson()
industry_df = load_industry_profile()
sector_overview = load_sector_overview_summary()


def add_gray_base(fig):
    """Bütün 67 rayonu açıq boz rənglə fonun altına qoyur — data olmayan rayonlar
    (məs. işğaldan azad olunmuş ərazilər) ağ fonda itmir."""
    base = go.Choroplethmap(
        geojson=geojson,
        locations=list(df_all["Rayon_Şəhər"]),
        z=[0] * len(df_all),
        featureidkey="properties.adm1_name1",
        colorscale=[[0, "#DCE4EA"], [1, "#DCE4EA"]],
        showscale=False,
        marker=dict(opacity=1, line=dict(width=0.5, color="#9AA5B1")),
        hovertext=list(df_all["Rayon_Şəhər"]),
        hovertemplate="%{hovertext}<br>" + t("no_data_hover") + "<extra></extra>",
    )
    fig.add_trace(base)
    fig.data = fig.data[-1:] + fig.data[:-1]  # bazanı ən alta qoy
    return fig


def show_map(fig):
    """Maus təkəri ilə təsadüfən zoom olmasın deyə scrollZoom söndürülüb."""
    st.plotly_chart(fig, width="stretch", config={"scrollZoom": False, "displaylogo": False})


def base_layout(fig, height, zoom=6.3):
    fig.update_layout(
        margin={"r": 0, "t": 0, "l": 0, "b": 0},
        height=height,
        map=dict(style="white-bg", zoom=zoom, center=MAP_CENTER),
    )
    return fig


# =============================================================================
# 3. Rejim seçici + əsas xəritə
# =============================================================================
MODE_SCORE, MODE_INDUSTRY = "score", "industry"
map_mode = st.radio(
    t("mode_score") + " / " + t("mode_industry"),
    options=[MODE_SCORE, MODE_INDUSTRY],
    format_func=lambda m: t("mode_score") if m == MODE_SCORE else t("mode_industry"),
    horizontal=True,
    label_visibility="collapsed",
    help=t("mode_help"),
    key="map_mode",
)

col_main, col_filter = st.columns([3, 1])

if map_mode == MODE_SCORE:
    # ---------------------------- 3a. Uyğunluq xalı ----------------------------
    with col_filter:
        st.subheader(t("priorities_header"))
        st.caption(t("priorities_caption"))

        category_weights: dict[str, float] = {}
        for cat_name, cat_info in CATEGORIES.items():
            if cat_name == "İqlim":
                continue
            category_weights[cat_name] = st.slider(
                domain_name(cat_name),
                0,
                100,
                50,
                key=f"slider_{cat_name}",
                help=category_desc(cat_name),
            )

        climate_value = st.slider(
            t("climate_label"), -100, 100, 0, key="slider_iqlim", help=t("climate_help")
        )
        category_weights["İqlim"] = abs(climate_value)
        temp_preference = "isti" if climate_value > 0 else ("soyuq" if climate_value < 0 else "fərq etməz")

    # Şkala yalnız 58 'normal' rayonla qurulur (reference_df), 67-nin hamısı xal alır
    scored = compute_scores(df_all, category_weights, temp_preference=temp_preference, reference_df=df_normal)
    map_df = scored[["Rayon_Şəhər", "Xal"]].copy()

    with col_main:
        fig = px.choropleth_map(
            map_df,
            geojson=geojson,
            locations="Rayon_Şəhər",
            featureidkey="properties.adm1_name1",
            color="Xal",
            color_continuous_scale="RdYlGn",
            range_color=(0, 100),
            map_style="white-bg",
            opacity=0.85,
            labels={"Xal": t("score_full")},
            hover_name="Rayon_Şəhər",
            hover_data={"Xal": ":.1f", "Rayon_Şəhər": False},
        )
        base_layout(fig, 700)
        fig.update_layout(coloraxis_colorbar=dict(title=t("score_axis")))

        lib_scores = scored.set_index("Rayon_Şəhər")["Xal"]
        lib_names = list(LIBERATED_TERRITORIES)
        fig.add_trace(
            go.Scattermap(
                lat=[LIBERATED_CENTROIDS[n][0] for n in lib_names],
                lon=[LIBERATED_CENTROIDS[n][1] for n in lib_names],
                mode="markers+text",
                marker=dict(size=10, color="#B45309", opacity=0.9),
                text=["!"] * len(lib_names),
                textfont=dict(size=8, color="white"),
                hovertext=[f"{n}: {lib_scores[n]:.1f} / 100<br>{t('liberated_hover')}" for n in lib_names],
                hoverinfo="text",
                showlegend=False,
            )
        )
        show_map(fig)

        st.subheader(t("top3_header"))
        st.caption(t("top3_caption"))
        top3 = scored[~scored["Rayon_Şəhər"].isin(LIBERATED_TERRITORIES)].head(3).reset_index(drop=True)
        for i, col in enumerate(st.columns(3)):
            row = top3.iloc[i]
            with col, st.container(border=True):
                st.markdown(f"**{i + 1}. {row['Rayon_Şəhər']}**")
                lines = [
                    f"{domain_name(cat)}: {row[f'_xal_{cat}']:.0f}/100"
                    for cat in CATEGORIES
                    if pd.notna(row[f"_xal_{cat}"])
                ]
                st.metric(t("score_full"), f"{row['Xal']:.1f} / 100", help="  \n".join(lines))
        st.caption(t("cost_disclaimer"))

else:
    # --------------------------- 3b. Sənaye profili ---------------------------
    with col_filter:
        st.subheader(t("jobs_header"))
        st.caption(t("jobs_caption"))
        sector_choice = st.selectbox(
            t("field_label"),
            options=[OVERVIEW] + INDUSTRY_SUB_SECTORS,
            format_func=lambda k: t("overview_option") if k == OVERVIEW else sub_sector_label(k),
            label_visibility="collapsed",
            key="sector_choice",
        )
        st.divider()
        st.caption(t("intensity_explainer"))

    with col_main:
        hover_df = industry_df.copy()
        if sector_choice == OVERVIEW:
            hover_df["_sektor"] = hover_df["Əsas_sektor"].map(sector_label)
            hover_df["_özət"] = hover_df["Rayon_Şəhər"].map(sector_overview).map(translate_overview)
            fig = px.choropleth_map(
                hover_df,
                geojson=geojson,
                locations="Rayon_Şəhər",
                featureidkey="properties.adm1_name1",
                color="_sektor",
                map_style="white-bg",
                opacity=0.85,
                hover_name="Rayon_Şəhər",
                custom_data=["_sektor", "_özət"],
                labels={"_sektor": t("hover_main_sector")},
            )
            fig.update_traces(
                hovertemplate=(
                    "<b>%{hovertext}</b><br>"
                    + t("hover_main_sector")
                    + ": %{customdata[0]}<br>"
                    + t("hover_top_fields")
                    + ": %{customdata[1]}<extra></extra>"
                )
            )
            legend_note = t("overview_legend")
        else:
            detail_col = f"{sector_choice}_detal"
            hover_df[detail_col] = hover_df[detail_col].fillna(t("no_production"))
            hover_df["_hover"] = hover_df[detail_col].map(translate_detail).str.replace("|", "<br>", regex=False)
            fig = px.choropleth_map(
                hover_df,
                geojson=geojson,
                locations="Rayon_Şəhər",
                featureidkey="properties.adm1_name1",
                color=sector_choice,
                color_continuous_scale="Blues",
                range_color=(0, 100),
                map_style="white-bg",
                opacity=0.85,
                hover_name="Rayon_Şəhər",
                custom_data=[sector_choice, "_hover"],
                labels={sector_choice: t("intensity_axis")},
            )
            fig.update_traces(
                hovertemplate=(
                    "<b>%{hovertext}</b><br>"
                    + t("hover_intensity")
                    + ": %{customdata[0]:.0f}/100<br>%{customdata[1]}<extra></extra>"
                )
            )
            fig.update_layout(coloraxis_colorbar=dict(title=t("intensity_axis")))
            legend_note = t("sector_legend", sector=sub_sector_label(sector_choice))

        add_gray_base(fig)
        base_layout(fig, 700)
        show_map(fig)
        st.caption(legend_note)

        if sector_choice != OVERVIEW:
            st.subheader(t("leading_header", sector=sub_sector_label(sector_choice)))
            ranked = (
                industry_df[["Rayon_Şəhər", sector_choice, detail_col]]
                .dropna(subset=[sector_choice])
                .sort_values(sector_choice, ascending=False)
                .head(8)
                .reset_index(drop=True)
            )
            cols = st.columns(4)
            for i, row in ranked.iterrows():
                with cols[i % 4], st.container(border=True):
                    st.markdown(f"**{i + 1}. {row['Rayon_Şəhər']}**")
                    st.caption(t("intensity_line", value=row[sector_choice]))
                    for line in translate_detail(row[detail_col]).split("|"):
                        st.caption(line)

# =============================================================================
# 4. "Mənə oxşar rayon tap" (k-NN) — hər iki rejimdə
# =============================================================================
st.divider()
st.header(t("sim_header"))
st.caption(t("sim_caption", n=count_features()))

domains = domain_features()
col_sel, col_sim_map = st.columns([1, 2])

with col_sel:
    names = sorted(df_normal["Rayon_Şəhər"])
    chosen = st.selectbox(
        t("sim_select"),
        names,
        index=names.index("Şəki") if "Şəki" in names else 0,
        key="sim_district",
    )
    active = st.multiselect(
        t("sim_domains"),
        options=list(domains.keys()),
        default=list(domains.keys()),
        format_func=domain_name,
        help=t("sim_domains_help"),
        key="sim_domains",
    )

if not active:
    with col_sel:
        st.warning(t("sim_domains_empty"))
else:
    Z, w = build_space(df_normal, active)
    similar = find_similar(Z, w, chosen, k=3)
    label_fn = lambda c: feature_label(c, DISPLAY_LABELS)

    with col_sel:
        for i, row in similar.iterrows():
            closest, farthest = explain_pair(Z, w, chosen, row["Rayon"], label_fn)
            with st.container(border=True):
                st.markdown("**" + t("sim_card_title", i=i + 1, name=row["Rayon"], pct=row["Oxşarlıq"]) + "**")
                st.caption(t("sim_closest", items=", ".join(closest)))
                st.caption(t("sim_farthest", items=", ".join(farthest)))
        st.caption(t("sim_pct_note"))

    with col_sim_map:
        sim_all = similarity_to_all(Z, w, chosen).rename(columns={"Rayon": "Rayon_Şəhər"})
        fig_sim = px.choropleth_map(
            sim_all,
            geojson=geojson,
            locations="Rayon_Şəhər",
            featureidkey="properties.adm1_name1",
            color="Oxşarlıq",
            color_continuous_scale="Blues",
            range_color=(0, 100),
            map_style="white-bg",
            opacity=0.9,
            labels={"Oxşarlıq": t("sim_axis")},
            hover_name="Rayon_Şəhər",
            hover_data={"Oxşarlıq": ":.0f", "Rayon_Şəhər": False},
        )
        add_gray_base(fig_sim)
        fig_sim.add_trace(
            go.Choroplethmap(
                geojson=geojson,
                locations=[chosen],
                z=[1],
                featureidkey="properties.adm1_name1",
                colorscale=[[0, "#B45309"], [1, "#B45309"]],
                showscale=False,
                marker_opacity=0.95,
                hovertext=[t("sim_selected_hover", name=chosen)],
                hoverinfo="text",
            )
        )
        base_layout(fig_sim, 520, zoom=6.0)
        fig_sim.update_layout(coloraxis_colorbar=dict(title=t("sim_axis")))
        show_map(fig_sim)
        st.caption(t("sim_legend"))

# =============================================================================
# 5. Layihə haqqında + metodologiya
# =============================================================================
st.divider()
st.header(t("about_header"))
st.markdown(t("about_pitch"))

st.subheader(t("how_header"))
st.markdown(t("how_score") if map_mode == MODE_SCORE else t("how_industry"))

st.subheader(t("method_header"))
if map_mode == MODE_SCORE:
    st.markdown("#### " + t("method_score_title"))
    st.markdown(t("method_score_text"))
    st.markdown("#### " + t("method_categories_title"))
    for cat_name, cat_info in CATEGORIES.items():
        st.markdown(f"**{domain_name(cat_name)}**: " + category_desc(cat_name))
    st.caption(t("liberated_note"))
else:
    st.markdown("#### " + t("method_industry_title"))
    st.markdown(t("method_industry_text"))

st.markdown("#### " + t("method_sim_title"))
st.markdown(t("method_sim_text"))

st.markdown("#### " + t("sources_title"))
st.markdown(t("sources_text"))

st.markdown("#### " + t("limits_title"))
st.markdown(t("limits_text"))

# =============================================================================
# 6. Tam data cədvəlləri
# =============================================================================
st.divider()
st.header(t("data_header"))
st.caption(t("table_note"))

st.subheader(t("table_score"))
st.dataframe(df_all.rename(columns=display_labels(DISPLAY_LABELS)), width="stretch", hide_index=True)

st.subheader(t("table_industry"))
ind_disp = industry_df.copy()
ind_disp["Əsas_sektor"] = ind_disp["Əsas_sektor"].map(sector_label)
col_rename = {"Əsas_sektor": t("hover_main_sector")}
for c in list(ind_disp.columns):
    if c.endswith("_detal"):
        ind_disp[c] = ind_disp[c].map(translate_detail).str.replace("|", "\n", regex=False)
        col_rename[c] = sub_sector_label(c[: -len("_detal")]) + (" (details)" if get_lang() == "en" else " (detal)")
    elif c in INDUSTRY_SUB_SECTORS:
        col_rename[c] = sub_sector_label(c)
col_rename["Rayon_Şəhər"] = feature_label("Rayon_Şəhər", DISPLAY_LABELS)
st.dataframe(ind_disp.rename(columns=col_rename), width="stretch", hide_index=True)
