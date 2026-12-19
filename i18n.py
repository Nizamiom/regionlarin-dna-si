"""
i18n.py — Regionların DNA-sı üçün tərcümə modulu (AZ / EN).

Qaydalar:
- UI mətnləri T lüğətindədir: açar -> {"az": ..., "en": ...}.  t("açar") cari dildə qaytarır.
- Data DƏYƏRLƏRİ və daxili açarlar (CSV sütunları, CATEGORIES açarları, rayon adları)
  tərcümə olunmur — scoring və data bunlara bağlıdır. Yalnız EKRANDA görünən
  etiketlər tərcümə olunur (feature_label, domain_name, sector_label və s.).
- Məhsul adları və ölçü vahidləri (61 məhsul, 13 vahid) EN üçün tam tərcümə olunub.
"""
import re

import streamlit as st

LANG_OPTIONS = ["AZ", "EN"]
LANG_STATE_KEY = "lang_choice"


def get_lang() -> str:
    return "en" if st.session_state.get(LANG_STATE_KEY, "AZ") == "EN" else "az"


def t(key: str, **kwargs) -> str:
    text = T[key][get_lang()]
    return text.format(**kwargs) if kwargs else text


# =============================================================================
# 1. UI mətnləri
# =============================================================================
T: dict[str, dict[str, str]] = {
    # ---- Başlıq ----
    "app_title": {"az": "Regionların DNA-sı", "en": "Regions' DNA"},
    "credit": {"az": "Data Science layihəsi, Nizami Omarli", "en": "Data Science project by Nizami Omarli"},
    "lang_label": {"az": "Dil", "en": "Language"},

    # ---- Rejim seçici ----
    "mode_score": {"az": "Uyğunluq xalı", "en": "Suitability score"},
    "mode_industry": {"az": "Sənaye profili", "en": "Industry profile"},
    "mode_help": {
        "az": "Uyğunluq xalı prioritetlərinə görə sənə rayon seçməyə kömək edir. Sənaye profili isə hər rayonun hansı sahədə güclü olduğunu göstərir.",
        "en": "Suitability score helps you pick a district based on your priorities. Industry profile shows what each district is strong at.",
    },

    # ---- Uyğunluq xalı ----
    "priorities_header": {"az": "Prioritetlərini seç", "en": "Choose your priorities"},
    "priorities_caption": {
        "az": "Hər sürgünü sənin üçün nə qədər vacib olduğuna görə tənzimlə. 0 vacib deyil, 100 çox vacibdir.",
        "en": "Set each slider by how much it matters to you. 0 means it doesn't, 100 means it matters a lot.",
    },
    "climate_label": {"az": "İqlim (soyuq / isti)", "en": "Climate (cold / hot)"},
    "climate_help": {
        "az": "Mənfi tərəf sərin, dağlıq iqlimi, müsbət tərəf isti iqlimi seçir. 0 olanda iqlim sənin üçün fərq etmir və heç bir rayon üstünlük qazanmır. Sürgü 0-dan nə qədər uzaqdırsa, iqlim sənin üçün o qədər vacibdir.",
        "en": "The negative side picks a cool, mountain climate and the positive side picks a hot one. At 0 climate doesn't matter to you and no district gets an advantage. The further the slider is from 0, the more climate counts.",
    },
    "score_axis": {"az": "Xal", "en": "Score"},
    "score_full": {"az": "Uyğunluq xalı", "en": "Suitability score"},
    "top3_header": {"az": "Ən uyğun 3 rayon", "en": "Top 3 matching districts"},
    "top3_caption": {
        "az": "Yalnız tam məlumatı olan rayonlar sıralanır. İşğaldan azad olunmuş ərazilərin datası natamamdır, ona görə tövsiyəyə düşmür. Xalın yanındakı (?) işarəsinin üstünə gəl, kateqoriyalar üzrə bölgünü görəcəksən.",
        "en": "Only districts with complete data are ranked. Liberated territories have incomplete data, so they are left out of the recommendations. Hover over the (?) next to the score to see the breakdown by category.",
    },
    "liberated_hover": {
        "az": "İşğaldan azad olunmuş ərazi, data natamam ola bilər",
        "en": "Liberated territory, data may be incomplete",
    },
    "cost_disclaimer": {
        "az": "Bu sistem yaşayış xərcini (kirayə, qiymətlər) nəzərə almır, çünki rayon səviyyəsində etibarlı data tapılmayıb.",
        "en": "This system does not account for cost of living (rent, prices), because no reliable district-level data was found.",
    },
    "no_data_hover": {"az": "Data yoxdur", "en": "No data"},

    # ---- Sənaye profili ----
    "jobs_header": {"az": "Hansı rayon nədə güclüdür?", "en": "What is each district good at?"},
    "jobs_caption": {
        "az": "Hansı sahədə iş axtarırsan? Xəritə həmin sahədə ən güclü rayonları göstərəcək.",
        "en": "Which field are you looking for work in? The map will show the strongest districts for it.",
    },
    "field_label": {"az": "Sahə", "en": "Field"},
    "overview_option": {"az": "Əsas sektorlar (ümumi baxış)", "en": "Main sectors (overview)"},
    "intensity_explainer": {
        "az": "İntensivlik nə deməkdir? 0-100 arası rəqəm rayonun bu sahədəki yerini, eyni sahədə istehsalı olan digər rayonlarla müqayisədə göstərir. Mütləq miqdar deyil. Bakı kimi böyük istehsalçılar kiçik rayonları kölgədə qoymasın deyə loqarifmik şkala işlədilib. Dəqiq miqdarı görmək üçün rayonun üstünə gəl.",
        "en": "What does intensity mean? The 0-100 number shows a district's place in this field compared with other districts that produce in the same field. It is not an absolute amount. A logarithmic scale is used so that big producers like Baku don't overshadow small districts. Hover over a district to see exact amounts.",
    },
    "hover_main_sector": {"az": "Əsas sektor", "en": "Main sector"},
    "hover_top_fields": {"az": "Öndə olan sahələr", "en": "Leading fields"},
    "hover_intensity": {"az": "İntensivlik", "en": "Intensity"},
    "intensity_axis": {"az": "İntensivlik", "en": "Intensity"},
    "overview_legend": {
        "az": "Rəng rayonun 2024-cü ildəki dominant sektorunu göstərir. Rayonun üstünə gələndə öndə olan konkret sahələri də görəcəksən.",
        "en": "Color shows each district's dominant sector in 2024. Hover over a district to see its leading specific fields too.",
    },
    "sector_legend": {
        "az": "Rəng nə qədər tünddürsə, rayon '{sector}' sahəsində bir o qədər güclüdür. Boz rayonlarda bu sahədə qeydə alınmış istehsal yoxdur. Məhsulun adı və miqdarı üçün rayonun üstünə gəl.",
        "en": "The darker the color, the stronger the district is in '{sector}'. Gray districts have no recorded production in this field. Hover over a district for product names and amounts.",
    },
    "no_production": {"az": "Bu sahədə qeydə alınmış istehsal yoxdur", "en": "No recorded production in this field"},
    "leading_header": {"az": "'{sector}' sahəsində öndə olan rayonlar", "en": "Leading districts in '{sector}'"},
    "intensity_line": {"az": "İntensivlik: {value:.0f}/100", "en": "Intensity: {value:.0f}/100"},

    # ---- Oxşar rayon ----
    "sim_header": {"az": "Mənə oxşar rayon tap", "en": "Find districts similar to mine"},
    "sim_caption": {
        "az": "Bir rayon seç. Sistem {n} göstəricinin (iqtisadiyyat, səhiyyə, iqlim, turizm və s.) əsasında ona ən çox bənzəyən 3 rayonu tapacaq. Xəritədə isə bütün rayonlar oxşarlığa görə rənglənir.",
        "en": "Pick a district. The system will find the 3 districts most like it based on {n} indicators (economy, healthcare, climate, tourism and more). On the map, every district is shaded by how similar it is.",
    },
    "sim_select": {"az": "Rayon seç", "en": "Select a district"},
    "sim_domains": {"az": "Müqayisədə nəzərə alınan sahələr", "en": "Areas used in the comparison"},
    "sim_domains_help": {
        "az": "Oxşarlığa təsir etməsini istəmədiyin sahələri siyahıdan çıxar. Məsələn, yalnız iqtisadiyyat qalsa, iqtisadi baxımdan oxşar rayonları görərsən.",
        "en": "Remove any area you don't want to affect similarity. For example, if only the economy is left, you will see economically similar districts.",
    },
    "sim_domains_empty": {"az": "Ən azı bir sahə seçməlisən.", "en": "Select at least one area."},
    "sim_card_title": {"az": "{i}. {name}, oxşarlıq {pct:.0f}%", "en": "{i}. {name}, similarity {pct:.0f}%"},
    "sim_closest": {"az": "Ən yaxın: {items}", "en": "Closest on: {items}"},
    "sim_farthest": {"az": "Ən fərqli: {items}", "en": "Most different on: {items}"},
    "sim_pct_note": {
        "az": "Oxşarlıq faizi nisbidir, bütün rayon cütləri arasındakı məsafələrə görə hesablanır. Bakı kimi fərqli rayonlarda ən yaxın qonşunun belə faizi aşağı çıxır.",
        "en": "The similarity percentage is relative and is based on the distances between all pairs of districts. For unusual districts like Baku even the closest neighbor scores low.",
    },
    "sim_axis": {"az": "Oxşarlıq", "en": "Similarity"},
    "sim_selected_hover": {"az": "{name} (seçilmiş)", "en": "{name} (selected)"},
    "sim_legend": {
        "az": "Tünd mavi daha çox oxşar, açıq mavi daha fərqli rayonlardır. Narıncı seçdiyin rayondur. Boz ərazilər müqayisəyə daxil deyil.",
        "en": "Dark blue means more similar, light blue means more different. Orange is the district you picked. Gray areas are not part of the comparison.",
    },

    # ---- Layihə haqqında ----
    "about_header": {"az": "Layihə haqqında", "en": "About the project"},
    "about_pitch": {
        "az": "Bu alət Azərbaycan daxilində köçmək, iş axtarmaq və ya rayonları sadəcə müqayisə etmək istəyənlər üçündür. 67 rayon və şəhəri rəsmi statistikaya əsasən, sənin öz prioritetlərinə görə qiymətləndirir və xəritədə göstərir.",
        "en": "This tool is for anyone who wants to move within Azerbaijan, look for work, or just compare districts. It rates 67 districts and cities using official statistics and your own priorities, and shows them on a map.",
    },
    "how_header": {"az": "Necə işləyir?", "en": "How does it work?"},
    "how_score": {
        "az": "Sürgülərlə sənin üçün nəyin vacib olduğunu seç. Xəritə hər dəyişiklikdə yenilənir: qırmızı aşağı, yaşıl yüksək uyğunluq deməkdir. Ən uyğun 3 rayon xəritənin altında sıralanır.",
        "en": "Use the sliders to pick what matters to you. The map updates with every change: red means a low fit and green a high fit. The 3 best districts are listed under the map.",
    },
    "how_industry": {
        "az": "Sahə seç, xəritə həmin sahədə ən güclü rayonları göstərsin (açıq mavidən tünd mavi). Altda öndə olan rayonlar sıralanır. Ümumi baxışı seçsən, hər rayon 2024-cü ildəki dominant sektoruna görə rənglənir.",
        "en": "Pick a field and the map shows the strongest districts for it (light to dark blue). The leading districts are listed below. If you pick the overview, each district is colored by its dominant sector in 2024.",
    },
    "method_header": {"az": "Metodologiya", "en": "Methodology"},
    "method_score_title": {"az": "Uyğunluq xalı necə hesablanır?", "en": "How is the suitability score calculated?"},
    "method_score_text": {
        "az": "Hər göstərici 58 tam datalı rayon üzərində 0-dan 100-ə qədər şkalaya salınır. İşsizlik, cinayət və çirklənmə kimi 'aşağı olan yaxşıdır' göstəriciləri tərsinə çevrilir. Kateqoriyanın xalı onun göstəricilərinin sadə ortalamasıdır. Yekun xal isə kateqoriya xallarının sənin sürgü çəkilərinə görə çəkili ortalamasıdır. İqlim sürgüsünün işarəsi istiqaməti (soyuq və ya isti), böyüklüyü isə çəkini müəyyən edir. 0 olanda temperatur heç bir rayona üstünlük vermir.",
        "en": "Each indicator is rescaled from 0 to 100 across the 58 districts with complete data. Indicators where lower is better, such as unemployment, crime and pollution, are flipped. A category score is the simple average of its indicators. The final score is the average of the category scores, weighted by your sliders. The sign of the climate slider sets the direction (cold or hot) and its size sets the weight. At 0 temperature favors no district.",
    },
    "method_categories_title": {"az": "Kateqoriyalar və mənbələr", "en": "Categories and sources"},
    "liberated_note": {
        "az": "İşğaldan azad olunmuş ərazilər (Şuşa, Xankəndi və s.) üçün bəzi göstəricilər yoxdur. Çatışmayan kateqoriyalar neytral 50 xal alır, bu ərazilər xəritədə xəbərdarlıq işarəsi ilə göstərilir və tövsiyəyə düşmür.",
        "en": "Some indicators are missing for liberated territories (Shusha, Khankendi and others). Missing categories get a neutral score of 50, these territories carry a warning marker on the map, and they are left out of the recommendations.",
    },
    "method_sim_title": {"az": "Rayon oxşarlığı necə hesablanır?", "en": "How is district similarity calculated?"},
    "method_sim_text": {
        "az": "Oxşarlıq k ən yaxın qonşu (k-NN) üsulu ilə tapılır. Əvvəlcə hər göstərici standartlaşdırılır. Paylanması çox əyri olan göstəricilərə (əməkhaqqı, iqtisadi fəallıq, mehmanxana sayı kimi) əvvəl log çevrilməsi tətbiq olunur ki, bir-iki nəhəng dəyər nəticəni pozmasın.\n\nGöstəricilər 8 sahəyə bölünür: iqtisadiyyat, səhiyyə, yaşayış, təhlükəsizlik, iqlim, rabitə, ekologiya və turizm. Sahənin çəkisi göstərici sayının kvadrat kökü ilə artır. Beləliklə, çox göstəricisi olan sahə hesablamaya hakim kəsilmir, tək göstəricili sahə də həddindən artıq güclənmir. Rabitə və ekologiya yarım çəki alır: mobil abunəçi sayı çox vaxt 100-dən yuxarı çıxır (bir adamda bir neçə SİM kart), çirklənmə isə bir neçə zavoddan asılıdır. İnternet göstəricisi tamamilə çıxarılıb, çünki rayonlar üzrə rəsmi rəqəm yoxdur, iqtisadi region ortalaması isə real fərq göstərmir.\n\nİki rayon arasındakı məsafə çəkili Evklid məsafəsidir. Oxşarlıq faizi bu məsafənin bütün rayon cütləri arasındakı 95-ci faiz məsafəyə nisbətindən çıxır. Yalnız 58 tam datalı rayon müqayisə olunur.",
        "en": "Similarity is found with the k-nearest neighbors (k-NN) method. First, each indicator is standardized. Indicators with a very skewed distribution (wages, economic activity, number of hotels) are log-transformed first so that a couple of huge values don't distort the result.\n\nIndicators are grouped into 8 areas: economy, healthcare, living conditions, safety, climate, connectivity, ecology and tourism. An area's weight grows with the square root of its number of indicators. That way an area with many indicators doesn't dominate, and an area with a single indicator isn't over-weighted. Connectivity and ecology get half weight: mobile subscriptions often exceed 100 per 100 people (one person, several SIM cards), and pollution depends on a handful of factories. The internet indicator is left out entirely, because there is no official district figure and economic-region averages show no real difference.\n\nThe distance between two districts is a weighted Euclidean distance. The similarity percentage compares that distance with the 95th-percentile distance among all pairs of districts. Only the 58 districts with complete data are compared.",
    },
    "method_industry_title": {"az": "Sənaye profili necə qurulub?", "en": "How is the industry profile built?"},
    "method_industry_text": {
        "az": "Rayonun dominant sektoru onun 2024-cü ildəki istehsal dəyərinə görə 6 geniş sektor (sənaye, kənd təsərrüfatı, tikinti, nəqliyyat, informasiya-rabitə, ticarət) arasından seçilir. Kənd təsərrüfatı öndə olanda bitkiçilik və heyvandarlıq fiziki həcmə (ton) görə müqayisə olunur. Neft-qaz, mədənçilik kimi konkret sahələr rayonun istehsal etdiyi məhsulların adlarına görə təsnif edilib və hər məhsul loqarifmik şkalada normallaşdırılıb. Turizm göstəricisi mehmanxana sıxlığı və adambaşı gecələmə sayından hesablanıb.",
        "en": "A district's dominant sector is chosen from 6 broad sectors (industry, agriculture, construction, transport, information and communication, trade) by its 2024 output value. When agriculture leads, crops and livestock are compared by physical volume (tons). Specific fields such as oil and gas or mining are classified by the names of the products a district makes, and each product is normalized on a logarithmic scale. The tourism indicator is built from hotel density and overnight stays per person.",
    },
    "sources_title": {"az": "Data mənbələri", "en": "Data sources"},
    "sources_text": {
        "az": "- Rayon statistikası: Dövlət Statistika Komitəsi (stat.gov.az), 68 rayon və şəhər üzrə statistik portretlər, 2024\n- Temperatur: Open-Meteo, ERA5-Land, 2015-2024 ortalaması, rayon mərkəzinin koordinatları üzrə\n- Qiymət sabitliyi indeksi (CPI): stat.gov.az, rayon səviyyəsində, əvvəlki ilə nisbətən faiz dəyişikliyi\n- İnternet istifadəçiləri: Banker.az və Dövlət Statistika Komitəsinin xəbəri (2025). Bir hissəsi rayon, bir hissəsi iqtisadi region ortalamasıdır\n- Sərhədlər: HDX / GADM",
        "en": "- District statistics: State Statistics Committee (stat.gov.az), statistical portraits of 68 districts and cities, 2024\n- Temperature: Open-Meteo, ERA5-Land, 2015-2024 average at each district center's coordinates\n- Price stability index (CPI): stat.gov.az, district level, % change from the previous year\n- Internet users: Banker.az and a State Statistics Committee news item (2025). Partly district figures, partly economic-region averages\n- Boundaries: HDX / GADM",
    },
    "limits_title": {"az": "Məhdudiyyətlər", "en": "Limitations"},
    "limits_text": {
        "az": "- Kirayə və yaşayış xərci daxil deyil, çünki rayon səviyyəsində etibarlı açıq mənbə tapılmayıb. Xalis miqrasiya balansı üçün də rəsmi data yoxdur.\n- Rayon ortalaması rayonun daxilindəki fərqləri gizlədir.\n- Kiçik rayonlarda adambaşı göstəricilər bir neçə hadisədən çox dəyişə bilər, məsələn cinayət nisbəti.\n- Cinayət göstəricisi qeydə alınmış hadisələrdir, qeydiyyat praktikası rayonlara görə fərqlənə bilər.\n- İqtisadi Fəallıq İndeksi 6 sektorun istehsal dəyərinin cəmidir, tam mənada ÜDM deyil.\n- Temperatur rayon mərkəzinin koordinatı üzrədir. Dağlıq rayonlarda hündürlüyə görə rayon daxilində böyük fərq ola bilər.\n- Min-max şkalası kənar dəyərlərə həssasdır (Bakı, Naftalan).\n- Naxçıvan tək vahid kimi götürülüb, internet göstəricisi üçün ölkə ortalaması işlədilib. Ağdərə məskunlaşmadığı üçün çıxarılıb.\n- Çəkiləri sən seçirsən, yəni nəticə obyektiv qiymət yox, sənin prioritetlərinə görə sıralamadır.\n- Nəticənin 'düzgün cavabı' yoxdur. Ona görə sabitliyi yoxlamaq üçün göstəriciləri bir-bir çıxarıb nəticənin nə qədər dəyişdiyinə baxılıb.",
        "en": "- Rent and cost of living are not included, because no reliable district-level open source was found. There is no official data on net migration either.\n- A district average hides differences inside the district.\n- In small districts per-capita figures can swing on a handful of events, for example the crime rate.\n- Crime means registered incidents, and registration practices may differ between districts.\n- The Economic Activity Index is the sum of output across 6 sectors, not GDP in the strict sense.\n- Temperature is taken at the district center's coordinates. In mountain districts altitude can cause big differences inside the district.\n- Min-max scaling is sensitive to outliers (Baku, Naftalan).\n- Nakhchivan is treated as a single unit and the country average is used for its internet figure. Aghdara is excluded because it is uninhabited.\n- You choose the weights, so the result is a ranking by your priorities, not an objective grade.\n- There is no 'correct answer' to compare against. To check stability, indicators were removed one at a time to see how much the result changes.",
    },

    # ---- Cədvəllər ----
    "data_header": {"az": "İstifadə olunan tam data", "en": "Full data used"},
    "table_score": {"az": "Tövsiyə sistemi datası", "en": "Recommendation system data"},
    "table_industry": {"az": "Sənaye profili datası", "en": "Industry profile data"},
    "table_note": {
        "az": "Rayon adları orijinal Azərbaycan yazılışında qalıb. Məhsul adları və vahidlər seçilmiş dilə tərcümə olunub.",
        "en": "District names keep their original Azerbaijani spelling. Product names and units are translated.",
    },
}

CATEGORY_DESC_AZ = {
    "İqtisadi imkanlar": "Orta aylıq əməkhaqqı, işsizlik səviyyəsi, yeni iş yerləri, biznes sıxlığı və İqtisadi Fəallıq İndeksi (mənbə: stat.gov.az).",
    "Səhiyyə": "Hər 10 000 nəfərə düşən həkim, orta tibb işçisi və xəstəxana çarpayısı sayı (mənbə: stat.gov.az).",
    "Yaşayış şəraiti": "Adambaşı mənzil sahəsi və təbii artım (mənbə: stat.gov.az). Kirayə və mənzil qiymətləri daxil deyil.",
    "Təhlükəsizlik": "Hər 10 000 nəfərə düşən qeydə alınmış cinayət sayı (mənbə: stat.gov.az). Cinayət nə qədər azdırsa, xal o qədər yüksəkdir.",
    "İqlim": "2015-2024 illik orta temperatur, rayon mərkəzinin koordinatı üzrə (mənbə: ERA5-Land, Open-Meteo).",
    "Rabitə": "Mobil və sabit telefon abunəçi sıxlığı, internet istifadəçiləri (mənbə: stat.gov.az, DSK xəbəri).",
    "Ekologiya": "Adambaşı stasionar mənbələrdən çirkləndirici atım (mənbə: stat.gov.az). Çirklənmə nə qədər azdırsa, xal o qədər yüksəkdir.",
}

CATEGORY_DESC_EN = {
    "İqtisadi imkanlar": "Average monthly wage, unemployment rate, new jobs, business density and the Economic Activity Index (source: stat.gov.az).",
    "Səhiyyə": "Doctors, mid-level medical staff and hospital beds per 10,000 people (source: stat.gov.az).",
    "Yaşayış şəraiti": "Housing area per person and natural population growth (source: stat.gov.az). Rent and housing prices are not included.",
    "Təhlükəsizlik": "Registered crimes per 10,000 people (source: stat.gov.az). The fewer crimes, the higher the score.",
    "İqlim": "2015-2024 mean annual temperature at each district center's coordinates (source: ERA5-Land, Open-Meteo).",
    "Rabitə": "Mobile and landline subscription density, internet users (source: stat.gov.az, State Statistics Committee news).",
    "Ekologiya": "Per-capita pollutant emissions from stationary sources (source: stat.gov.az). The less pollution, the higher the score.",
}

# =============================================================================
# 2. Kateqoriya / sahə / sektor adları (ekran tərcüməsi)
# =============================================================================
CATEGORY_NAME_EN = {
    "İqtisadi imkanlar": "Economic opportunity",
    "Səhiyyə": "Healthcare",
    "Yaşayış şəraiti": "Living conditions",
    "Təhlükəsizlik": "Safety",
    "İqlim": "Climate",
    "Rabitə": "Connectivity",
    "Ekologiya": "Ecology",
    "Turizm": "Tourism",
}

INDUSTRY_SUB_SECTOR_EN = {
    "Neft-qaz": "Oil & Gas",
    "Mədənçilik/Metallurgiya": "Mining/Metallurgy",
    "Tikinti materialları": "Construction materials",
    "Toxuculuq/Yüngül sənaye": "Textiles/Light industry",
    "Yeyinti sənayesi": "Food industry",
    "Kimya sənayesi": "Chemical industry",
    "Mebel istehsalı": "Furniture manufacturing",
    "Maşınqayırma": "Machine building",
    "Turizm": "Tourism",
}

SECTOR_LABEL_EN = {
    "Sənaye": "Industry",
    "Kənd təsərrüfatı (Bitkiçilik)": "Agriculture (Crops)",
    "Kənd təsərrüfatı (Heyvandarlıq)": "Agriculture (Livestock)",
    "Tikinti": "Construction",
    "Nəqliyyat və anbar": "Transport & storage",
    "İnformasiya və rabitə": "Information & communication",
    "Ticarət": "Trade",
}

# Cədvəllərdəki sütun adları (DISPLAY_LABELS-in EN qarşılığı)
DISPLAY_LABELS_EN = {
    "Rayon_Şəhər": "District / City",
    "Əhalinin_sayı_min": "Population (thousand)",
    "Orta_illik_temperatur_C": "Mean annual temperature (°C)",
    "Gözlənilən_ömür_uzunluğu": "Life expectancy (years)",
    "Orta_aylıq_nominal_əməkhaqqı": "Average monthly wage (manat)",
    "İşsizlik_səviyyəsi_faiz": "Unemployment rate (%)",
    "Həkim_hər10000ə": "Doctors (per 10,000 people)",
    "Tibbişçisi_hər10000ə": "Mid-level medical staff (per 10,000 people)",
    "Xəstəxanaçarpayısı_hər10000ə": "Hospital beds (per 10,000 people)",
    "Adambaşı_mənzil_sahəsi_kvm": "Housing area per person (m²)",
    "Alitəhsilli_hər1000ə": "Higher-educated (per 1,000 people)",
    "Adambaşı_pərakəndə_ticarət_manat": "Retail trade per capita (manat)",
    "Adambaşı_ödənişli_xidmət_manat": "Paid services per capita (manat)",
    "CPI_2024": "Price stability index (CPI, 2024)",
    "İnternet_istifadəçisi_hər100ə_2025": "Internet users (per 100 people)",
    "Mobil_abunəçi_hər100ə": "Mobile subscriptions (per 100 people)",
    "Sabit_telefon_hər100ə": "Landline phones (per 100 people)",
    "Mehmanxana_hər10000ə": "Hotels (per 10,000 people)",
    "Gecələmə_adambaşı": "Overnight stays (per capita)",
    "Yeni_iş_yerləri_hər1000ə": "New jobs (per 1,000 people)",
    "Cinayət_nisbəti_hər10000ə": "Crime rate (per 10,000 people)",
    "Çirklənmə_ton_adambaşı": "Pollution (tons per capita)",
    "Əmək_bazarı_fəallığı_faiz": "Labor market activity (%)",
    "Biznes_sıxlığı_hər1000ə": "Business density (per 1,000 people)",
    "Adambaşı_investisiya_manat": "Investment per capita (manat)",
    "Demoqrafik_dinamika_hər1000ə": "Demographic dynamics (per 1,000 people)",
    "İqtisadi_Fəallıq_İndeksi_adambaşı_manat": "Economic Activity Index (per capita, manat)",
    "İqtisadi_Fəallıq_İndeksi_ümumi_minmanat": "Economic Activity Index (total, thousand manat)",
    "Nominal_gəlirlər_adambaşı_manat": "Nominal income per capita (manat)",
    "Nominal_gəlirlər_ümumi_minmanat": "Total nominal income (thousand manat)",
}

# Sənaye məhsulları (61) və ölçü vahidləri (13)
PRODUCT_EN = {
    "Alkoqolsuz içkilər": "Soft drinks",
    "Araq": "Vodka",
    "Armatur": "Reinforcing steel (rebar)",
    "Asfalt": "Asphalt",
    "Ayaqqabı": "Footwear",
    "Ağac karkas əsaslı oturmaq üçün mebellər": "Wooden-frame seating furniture",
    "Corab məmulatları": "Hosiery",
    "Digər elektrik naqilləri": "Other electric wires",
    "Dondurma": "Ice cream",
    "Duz": "Salt",
    "Döşəklər": "Mattresses",
    "Emal edilməmiş qurğuşun, alüminium, sink, nikel və s.": "Unwrought lead, aluminium, zinc, nickel, etc.",
    "Etil spirti": "Ethyl alcohol",
    "Ferro-ərintilər": "Ferroalloys",
    "Gecələmə": "Overnight stays",
    "Gigiyena və xəstəxana məmulatı, geyim əşyaları və aksesuarları": "Hygiene and hospital products, clothing and accessories",
    "Gips və anhidrit": "Gypsum and anhydrite",
    "Gümüş": "Silver",
    "Hörmə üçün hazır beton qarışığı": "Ready-mix concrete for masonry",
    "Kolbasa məmulatları": "Sausage products",
    "Lak-boya məmulatları": "Paints and varnishes",
    "Makaron məmulatları": "Pasta products",
    "Mehmanxana sıxlığı": "Hotel density",
    "Metaldan konstruksiyalar": "Metal structures",
    "Meyvə şirələri": "Fruit juices",
    "Minik avtomobilləri": "Passenger cars",
    "Mis konsentratı": "Copper concentrate",
    "Mis məftil": "Copper wire",
    "Mərmər": "Marble",
    "Nasoslar": "Pumps",
    "Neft (qaz kondensatı daxil olmaqla)": "Crude oil (incl. gas condensate)",
    "Ofis mebelləri": "Office furniture",
    "Pambıq ipliyi": "Cotton yarn",
    "Pambıq mahlıc": "Cotton lint",
    "Pambıq parçalar": "Cotton fabrics",
    "Pambıq yataq ağları": "Cotton bed linen",
    "Pivə": "Beer",
    "Polad borular": "Steel pipes",
    "Polad tökmə": "Steel castings",
    "Polietilendən kisə və çantalar": "Polyethylene bags and sacks",
    "Qazoyllar (dizel yanacağı)": "Gas oils (diesel fuel)",
    "Qızıl": "Gold",
    "Sabun": "Soap",
    "Sement": "Cement",
    "Sementdən, betondan kərpiclər və oxşar məmulatlar": "Cement and concrete bricks and similar products",
    "Spirt": "Spirits (alcohol)",
    "Sərt plastmasdan borular, borucuqlar, qolçaqlar və şlanqlar": "Rigid plastic pipes, tubes and hoses",
    "Şəkər (qənd)": "Sugar",
    "Tikinti kərpici": "Building bricks",
    "Tikinti qumu": "Construction sand",
    "Tikinti əhəngi": "Construction lime",
    "Tikintidə istifadə etmək üçün gipsdən tavalar və bloklar": "Gypsum boards and blocks for construction",
    "Təbii qaz": "Natural gas",
    "Yapışqanlar və yapışdırıcı maddələr": "Adhesives and glues",
    "Yataq, yemək və qonaq otaqları üçün taxta mebellər": "Wooden furniture for bedrooms, dining rooms and living rooms",
    "Yük avtomobilləri": "Trucks",
    "Çay": "Tea",
    "Çınqıl, qırmadaş, xırda çay daşı və çaxmaq daşı": "Gravel, crushed stone, pebbles and flint",
    "Üst geyim": "Outerwear",
    "İnşaat üçün əhəng daşı": "Limestone for construction",
    "İzolyasiyası olmayan çoxnaqilli məftil, troslar və oxşar məmulatlar": "Uninsulated multi-strand wire, cables and similar products",
}

UNIT_EN = {
    "/10000 nəfər": "per 10,000 people",
    "/nəfər": "per person",
    "kq": "kg",
    "kub metr": "m³",
    "min cüt": "thousand pairs",
    "min dkl": "thousand dal",
    "min kv. metr": "thousand m²",
    "min kv.m.": "thousand m²",
    "min ton": "thousand tons",
    "mln. kub m": "million m³",
    "mln.kub m": "million m³",
    "ton": "tons",
    "ədəd": "pcs",
}


# =============================================================================
# 3. Ekran etiketi köməkçiləri
# =============================================================================
def _is_en() -> bool:
    return get_lang() == "en"


def domain_name(key: str) -> str:
    return CATEGORY_NAME_EN.get(key, key) if _is_en() else key


def category_desc(key: str, az_text: str = "") -> str:
    d = CATEGORY_DESC_EN if _is_en() else CATEGORY_DESC_AZ
    return d.get(key, az_text)


def sub_sector_label(key: str) -> str:
    return INDUSTRY_SUB_SECTOR_EN.get(key, key) if _is_en() else key


def sector_label(value):
    if _is_en() and isinstance(value, str):
        return SECTOR_LABEL_EN.get(value, value)
    return value


def feature_label(col: str, az_labels: dict) -> str:
    return (DISPLAY_LABELS_EN if _is_en() else az_labels).get(col, col)


def display_labels(az_labels: dict) -> dict:
    return DISPLAY_LABELS_EN if _is_en() else az_labels


def translate_detail(text):
    """'Məhsul: 123 ton|Məhsul2: 4 min dkl' formatını EN-ə çevirir."""
    if not _is_en() or not isinstance(text, str):
        return text
    out = []
    for part in text.split("|"):
        if ": " not in part:
            out.append(PRODUCT_EN.get(part, part))
            continue
        name, rest = part.split(": ", 1)
        m = re.match(r"^([\d\s.,]+)(.*)$", rest)
        qty, unit = (m.group(1).strip(), m.group(2).strip()) if m else (rest, "")
        unit = UNIT_EN.get(unit, unit)
        out.append(f"{PRODUCT_EN.get(name, name)}: {qty} {unit}".strip())
    return "|".join(out)


def translate_overview(text):
    """'Maşınqayırma (78), Turizm (28)' kimi xülasədəki sahə adlarını çevirir."""
    if not _is_en() or not isinstance(text, str):
        return text
    for az in sorted(INDUSTRY_SUB_SECTOR_EN, key=len, reverse=True):
        text = text.replace(az, INDUSTRY_SUB_SECTOR_EN[az])
    return text
