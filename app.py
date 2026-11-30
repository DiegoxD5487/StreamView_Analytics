"""StreamView Analytics EFT — Dashboard interactivo para exposición ejecutiva.

Ejecutar desde esta carpeta: python -m streamlit run app.py
"""
from __future__ import annotations

from pathlib import Path
import base64
import html
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pycountry
import streamlit as st

from core import load_data, filter_data, portfolio_metrics, genre_aggregates, country_aggregates, valid_ratings
from budget import production_budget
from country_labels import COUNTRY_EN, spanish_country
from analytics import (
    most_common_genre, most_common_country, opportunities,
    comparable_movies, languages_for_chart, genre_evidence,
    genre_decision_matrix, financial_comparison_metrics,
)

BASE = Path(__file__).resolve().parent
DATA = BASE / 'datos' / 'STREAMVIEW_POWERBI.csv'
LOGO = BASE / "recursos" / "logo_streamview.png"
FONDO = BASE / 'recursos' / 'Fondo_streamview.png'
NAVY = '#111827'
NIGHT = '#0E1A77'
PURPLE = '#7C208A'
VIOLET = '#7C3AED'
LAVENDER = '#9071CE'
BLUE = '#3B82F6'
CYAN = '#38BDF8'
GOLD = '#A38600'
INK = '#172033'
MUTED = '#546179'
TITLE_COUNT_LABEL = 'Cantidad de títulos'
POPULARITY_LABEL = 'Popularidad mediana (índice)'

st.set_page_config(page_title='StreamView | Analytics', page_icon='📊', layout='wide',
                   initial_sidebar_state='collapsed')

# El diseño anterior usaba imágenes con botones y cajas dibujadas. Esto causaba
# superposiciones. Ahora todos los paneles son HTML/CSS o widgets reales.
st.markdown('''
<style>
:root { color-scheme: dark; }
.stApp {
  background:
    radial-gradient(ellipse 58% 44% at 98% 0%, rgba(146,52,220,.22), transparent 74%),
    radial-gradient(ellipse 47% 54% at 0% 100%, rgba(35,86,211,.18), transparent 76%),
    linear-gradient(150deg,#10122c 0%,#181246 48%,#321056 100%);
}
header[data-testid="stHeader"] { background:transparent; }
[data-testid="stMainBlockContainer"] {max-width:1510px; padding:1.1rem 1.7rem 2.5rem;}
[data-testid="stSidebar"] {display:none;}
#MainMenu, footer {visibility:hidden;}
[data-testid="stToolbar"] {visibility:hidden;}

.st-key-brand_bar {
 background:linear-gradient(112deg,rgba(18,32,88,.97),rgba(81,33,155,.97) 70%,rgba(123,28,158,.95));
 border:1px solid rgba(210,180,255,.30);border-radius:20px;
 padding:13px 25px 8px;box-shadow:0 12px 35px rgba(4,7,30,.23);
}
.st-key-brand_bar img {max-width:100%; width:100%; height:auto; object-fit:contain; display:block; border-radius:9px;}
.sv-brand-title {color:white;font-size:1.34rem;font-weight:800;line-height:1.2;letter-spacing:.2px;text-align:right}
.sv-brand-sub {color:#E9D5FF;font-size:.82rem;text-align:right;margin-top:5px}

.st-key-nav_shell {display:flex;justify-content:center;margin:.78rem auto 1.08rem;}
.st-key-nav_shell [data-testid="stRadio"] {margin:auto;max-width:100%;}
.st-key-nav_shell [role="radiogroup"] {
 display:flex;justify-content:center;flex-wrap:wrap;gap:.35rem;
 width:fit-content;margin:auto;border:1px solid rgba(192,173,255,.28);
 border-radius:13px;background:rgba(8,18,83,.96);padding:6px 12px;
 box-shadow:0 8px 20px rgba(3,7,23,.17);
}
.st-key-nav_shell [role="radiogroup"] label {padding:4px 8px;border-radius:9px;}
.st-key-nav_shell [role="radiogroup"] label:hover {background:rgba(255,255,255,.07)}
.st-key-nav_shell [role="radiogroup"] p {font-size:.92rem;font-weight:750;color:white!important;}

.sv-section-kicker {color:#C8A7FF; font-size:.72rem;letter-spacing:.11em;font-weight:850;text-transform:uppercase}
.sv-section-title {color:#FFF;font-size:1.55rem;font-weight:800;line-height:1.2;margin:.15rem 0 .2rem;}
.sv-section-desc {color:#D2CFEB;font-size:.90rem;margin:0 0 1rem;max-width:920px;}

.st-key-filters_band {
 background:rgba(14,20,50,.96);border:1px solid rgba(184,156,254,.28);
 border-radius:16px;padding:10px 17px 0px;margin-bottom:1.06rem;
 box-shadow:0 10px 28px rgba(4,7,24,.18);
}
.st-key-filters_band [data-testid="stWidgetLabel"] *,
.st-key-filters_band label {color:#F3EEFF!important;font-weight:650!important;}
.st-key-filters_band [data-baseweb="select"] {background:#fff;border-radius:8px;}
.st-key-filters_band [data-baseweb="select"] * {color:#172033!important;}
.st-key-filters_band [data-testid="stSlider"] * {color:#fff;}
.st-key-filters_band [data-testid="stButton"] button {
 background:#A38600!important;color:white!important;border:0!important;
 border-radius:11px;font-weight:800;min-height:41px;margin-top:11px;
}
.st-key-filters_band [data-testid="stButton"] button:hover {background:#C3A21A!important}
.st-key-filters_band [data-testid="stSliderTickBarMin"],
.st-key-filters_band [data-testid="stSliderTickBarMax"] {color:#fff!important;}

.sv-kpi {min-height:122px; padding:13px 12px 12px;border-radius:12px;
 background:#111B35;border:1px solid #45538E;border-top:3px solid #8B5CF6;
 box-shadow:0 8px 20px rgba(6,5,28,.13);}
.sv-kpi.blue {background:#18375D;border-top-color:#38BDF8;}
.sv-kpi.finance {background:#2B2678;border-top-color:#A78BFA;}
.sv-kpi .label {font-size:.73rem;color:#DBEAFE;min-height:29px;line-height:1.15;}
.sv-kpi .value {font-size:1.35rem;color:#fff;font-weight:820;line-height:1.3;overflow-wrap:anywhere;}
.sv-kpi .suffix {font-size:.71rem;line-height:1.32;color:#CFD4F5;margin-top:6px;min-height:26px;}

[data-testid="stVerticalBlockBorderWrapper"]:has([class*="st-key-chart_"]) {background:#fff;}
.st-key-chart_donut, .st-key-chart_genres, .st-key-chart_countries,
.st-key-chart_popularity, .st-key-chart_map, .st-key-chart_rating,
.st-key-chart_languages, .st-key-chart_scatter, .st-key-chart_priority,
.st-key-chart_financial, .st-key-chart_table {
  background:#FFFFFF!important;border-radius:13px!important;
  border:1px solid rgba(74,85,120,.20)!important;
  padding:7px 9px 4px!important;box-shadow:0 11px 25px rgba(4,7,24,.18);
}
/* Textos de Plotly se fijan explícitamente en los gráficos, evitando ejes blancos. */
.sv-insight {background:#17203B;border:1px solid #3F446A;border-left:4px solid #A38600;
 border-radius:12px;padding:16px 18px;color:#F5F5FC;min-height:115px;line-height:1.55;font-size:.90rem;}
.sv-insight strong {color:#D8B4FE;}
.sv-insight .eyebrow {font-size:.72rem;font-weight:850;letter-spacing:.06em;color:#E9D5FF;margin-bottom:7px;}
.sv-mini {font-size:.83rem;color:#D0CCEC;margin:10px 0;}
.sv-tag {display:inline-flex;color:#F3E8FF;background:#432375;border:1px solid #8058C3;
 border-radius:99px;padding:.28rem .72rem;font-weight:700;font-size:.83rem;}
.sv-table-title {font-size:1.06rem;color:white;font-weight:780;margin:.7rem 0 .4rem;}
.st-key-country_reset [data-testid="stButton"] button {
 color:#F3E8FF;background:#552783;border:1px solid #8A61CC;border-radius:20px;
 padding:.2rem .9rem;min-height:34px;
}
.st-key-country_reset [data-testid="stButton"] button:hover {background:#6B36A6;color:white;}
[data-testid="stExpander"] {background:rgba(20,27,58,.94);border:1px solid #4C477B;border-radius:12px;}
[data-testid="stExpander"] * {color:white!important;}
[data-testid="stDataFrame"] {border-radius:12px;overflow:hidden;}
@media(max-width:960px){
 [data-testid="stMainBlockContainer"] {padding:.55rem .75rem 1.5rem;}
 .sv-brand-title,.sv-brand-sub{text-align:left;}
 .sv-kpi{min-height:78px}.sv-kpi .value{font-size:1.12rem;}
 .sv-section-title{font-size:1.3rem;}
 /* Los títulos SVG de Plotly requieren espacio: apilar solo las filas de gráficos. */
 [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] :is(
   .st-key-chart_genres,.st-key-chart_rating,.st-key-chart_scatter
 )) {flex-direction:column;}
 [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] :is(
   .st-key-chart_genres,.st-key-chart_rating,.st-key-chart_scatter
 )) > [data-testid="stColumn"] {flex:0 0 auto;width:100%;min-width:0;}
}
</style>
''', unsafe_allow_html=True)


# Fondo decorativo de StreamView
# Se aplica sobre la página, manteniendo intactos los paneles y gráficos.

if FONDO.is_file():
    fondo_b64 = base64.b64encode(FONDO.read_bytes()).decode("ascii")

    st.markdown(
        f"""
        <style>
        .stApp {{
            background:
                linear-gradient(
                    135deg,
                    rgba(10, 10, 37, 0.28),
                    rgba(30, 9, 57, 0.07)
                ),
                url("data:image/png;base64,{fondo_b64}")
                center bottom / cover fixed no-repeat !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

# Estilo exclusivo de la guía de indicadores
st.markdown(
    """
    <style>
    .st-key-kpi_help {
        width: 100%;
        margin-top: 7px;
        margin-bottom: 11px;
    }

    .st-key-kpi_help [data-testid="stExpander"] {
        background: rgba(20, 27, 58, 0.96);
        border: 1px solid #59528A;
        border-radius: 11px;
    }

    .st-key-kpi_help [data-testid="stExpander"] summary {
        padding: 8px 14px !important;
    }

    .st-key-kpi_help [data-testid="stExpander"] summary p {
        font-size: 0.88rem !important;
        font-weight: 700 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

def number(value: int | float) -> str:
    return f'{int(value):,}'.replace(',', '.')


def decimal(value: float | None, digits: int = 2) -> str:
    if value is None or pd.isna(value):
        return '—'
    return f'{value:,.{digits}f}'.replace(',', '|').replace('.', ',').replace('|','.')


def short_amount(value: float | None) -> str:
    if value is None or pd.isna(value):
        return '—'
    if abs(value) >= 1_000_000_000:
        return f'{decimal(value/1_000_000_000, 1)} mil M'
    if abs(value) >= 1_000_000:
        return f'{decimal(value/1_000_000, 1)} M'
    return number(value)


def metric(label: str, val: str, variant: str = '', suffix: str = '') -> None:
    st.markdown(f'<div class="sv-kpi {variant}"><div class="label">{html.escape(label)}</div>'
                f'<div class="value">{html.escape(val)}</div>'
                f'<div class="suffix">{html.escape(suffix)}</div></div>',
                unsafe_allow_html=True)


def section(kicker: str, title: str, description: str) -> None:
    st.markdown(f'<div class="sv-section-kicker">{html.escape(kicker)}</div>'
                f'<div class="sv-section-title">{html.escape(title)}</div>'
                f'<p class="sv-section-desc">{html.escape(description)}</p>',
                unsafe_allow_html=True)


def insight(title: str, text: str) -> None:
    st.markdown(f'<div class="sv-insight"><div class="eyebrow">{html.escape(title)}</div>'
                f'{html.escape(text)}</div>', unsafe_allow_html=True)


def configure(fig: go.Figure, title: str, height: int = 365, l: int = 58,
              r: int = 28, b: int = 50) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, x=.5, y=.97, xanchor='center', yanchor='top',
                   font=dict(color=INK, size=15, family='Arial')),
        margin=dict(l=l, r=r, t=66 if '<br>' in title else 57, b=b),height=height,
        autosize=True, paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF',
        font=dict(color=INK, size=11, family='Arial'),
        hoverlabel=dict(bgcolor=NAVY, font=dict(color='#FFFFFF',size=12)),
        showlegend=False,
    )
    fig.update_xaxes(tickfont=dict(color=MUTED, size=10),title_font=dict(color=MUTED, size=11),
                     gridcolor='#E9EDF4',zeroline=False,automargin=True)
    fig.update_yaxes(tickfont=dict(color=MUTED,size=10),title_font=dict(color=MUTED,size=11),
                     gridcolor='#EDF0F5',zeroline=False,automargin=True)
    return fig


def no_data(title: str, height: int = 365) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text='No hay datos para esta selección',x=.5,y=.5,
                       xref='paper',yref='paper',showarrow=False,font=dict(color=MUTED,size=13))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return configure(fig,title,height)


def chart_heading(title: str, detail: str) -> str:
    return f'{title}<br><sup>{html.escape(detail)}</sup>'


def ranking_heading(data: pd.DataFrame, category: str, value: str, purpose: str,
                    unit: str, precision: int = 0) -> str:
    maximum = data[value].max()
    leaders = data.loc[data[value].eq(maximum), category]
    if leaders.empty:
        return purpose
    leader = str(leaders.iloc[0])
    subject = leader if len(leaders) == 1 else f'{number(len(leaders))} categorías empatadas'
    result = decimal(maximum,precision) if precision else number(maximum)
    return chart_heading(purpose, f'{subject} · {result} {unit}')


def bars(data: pd.DataFrame, category: str, value: str, title: str, *,
         category_label: str, value_label: str,
         horizontal: bool = True, height: int = 365, n: int = 10,
         precision: int = 0, active: str | None = None, sample: str | None = None) -> go.Figure:
    top = data.dropna(subset=[value]).nlargest(n, value)
    if top.empty:
        return no_data(title,height)
    sample_hover = '<br>Títulos incluidos: %{customdata:,}' if sample else ''
    colors = [('#A044E8' if active is not None and str(label)==active else
               VIOLET if active is None and i==0 else BLUE if i<5 else '#76B5F8')
              for i,label in enumerate(top[category])]
    if horizontal:
        top = top.iloc[::-1]
        colors = colors[::-1]
        labels = [decimal(x,precision) if precision else number(x) for x in top[value]]
        fig=go.Figure(go.Bar(x=top[value],y=top[category],orientation='h',
                             marker_color=colors,text=labels,textposition='outside',
                             cliponaxis=False,customdata=top[sample] if sample else None,
                             hovertemplate='<b>%{y}</b><br>Valor: %{x:,.2f}'+sample_hover+'<extra></extra>'))
        fig.update_xaxes(rangemode='tozero',title_text=value_label,title_standoff=8)
        fig.update_yaxes(showgrid=False,type='category',title_text=category_label,title_standoff=8)
        return configure(fig,title,height,l=55,r=56,b=62)
    labels=[decimal(x,precision) if precision else number(x) for x in top[value]]
    fig=go.Figure(go.Bar(x=top[category],y=top[value],marker_color=colors,
                         text=labels,textposition='outside',cliponaxis=False,
                         customdata=top[sample] if sample else None,
                         hovertemplate='<b>%{x}</b><br>Valor: %{y:,.2f}'+sample_hover+'<extra></extra>'))
    fig.update_yaxes(rangemode='tozero',title_text=value_label,title_standoff=8)
    fig.update_xaxes(tickangle=-28,type='category',title_text=category_label,title_standoff=8)
    return configure(fig,title,height,l=57,r=30,b=102)


def donut(df: pd.DataFrame) -> go.Figure:
    title='Evaluar el equilibrio de la oferta'
    groups=df.type.value_counts()
    labels=[x for x in ('Movie','TV Show') if groups.get(x,0)>0]
    if not labels:
        return no_data(title,height=385)
    movie_share=100*groups.get('Movie',0)/len(df)
    series_share=100*groups.get('TV Show',0)/len(df)
    title=chart_heading(title,f'Películas {decimal(movie_share,1)} % · Series {decimal(series_share,1)} %')
    fig=go.Figure(go.Pie(labels=labels,values=[int(groups[x]) for x in labels],
                         hole=.67,sort=False,marker=dict(colors=[BLUE if x=='Movie' else VIOLET for x in labels]),
                         textinfo='label+percent',textposition='outside',automargin=True,
                         hovertemplate='%{label}<br>%{value:,} títulos<br>%{percent}<extra></extra>'))
    fig.update_layout(annotations=[dict(x=.5,y=.5,text=number(df.content_id.nunique()),showarrow=False,
                                      font=dict(size=19,color=INK))])
    fig=configure(fig,title,height=385,l=26,r=26,b=25)
    fig.update_layout(showlegend=True,legend=dict(orientation='h',y=-.07,x=.5,xanchor='center',
                                                   font=dict(color=MUTED,size=10)))
    return fig


def country_chart(base_df: pd.DataFrame, active: str | None) -> go.Figure:
    # Una selección en estas barras filtra los demás gráficos; este gráfico
    # conserva el conjunto sin país para poder seleccionar otro país.
    countries = country_aggregates(base_df)
    title=ranking_heading(countries,'country_principal','contenidos','Detectar concentración por país','títulos')
    fig=bars(countries,'country_principal','contenidos',title,
             category_label='País principal',value_label=TITLE_COUNT_LABEL,
             height=385,n=10,active=active)
    # Con selección por puntos, el modo de arrastre «select» desactiva la selección con clic.
    for trace in fig.data:
        trace.customdata = [[country] for country in trace.y]
    fig.update_layout(clickmode='event+select',dragmode='pan')
    return fig


def country_iso3(name: str) -> str | None:
    english = COUNTRY_EN.get(name, name)
    aliases={'United States of America':'USA','South Korea':'KOR','Russia':'RUS',
             'Turkey':'TUR','Palestinian Territory':'PSE','Macedonia':'MKD','Cote D\'Ivoire':'CIV',
             'Faeroe Islands':'FRO','St. Kitts and Nevis':'KNA'}
    if english in aliases:
        return aliases[english]
    try:
        return pycountry.countries.lookup(english).alpha_3
    except LookupError:
        return None


def map_chart(base_df: pd.DataFrame, active: str | None) -> go.Figure:
    title='Explorar la oferta por origen'
    countries=country_aggregates(base_df).copy()
    countries['iso']=countries.country_principal.map(country_iso3)
    countries=countries.dropna(subset=['iso'])
    if countries.empty:
        return no_data(title,height=385)
    fig=px.scatter_geo(countries,locations='iso',locationmode='ISO-3',size='contenidos',
                       hover_name='country_principal',custom_data=['country_principal','contenidos'],
                       projection='natural earth',size_max=30,
                       color_discrete_sequence=[BLUE])
    marker_colors=[VIOLET if active and name==active else BLUE for name in countries.country_principal]
    fig.update_traces(marker=dict(color=marker_colors,opacity=.82,line=dict(color=NIGHT,width=.9)),
                      hovertemplate='<b>%{customdata[0]}</b><br>%{customdata[1]:,} títulos<br>'
                                    'Selecciona el país<extra></extra>')
    fig.update_geos(showcoastlines=True,coastlinecolor='#BDD0E8',showcountries=True,
                    countrycolor='#B6CAE1',showland=True,landcolor='#D1E8DD',
                    showocean=True,oceancolor='#A8D3F5',showlakes=False,
                    bgcolor='#FFFFFF',showframe=False)
    title=chart_heading(title,'Selecciona un país para comparar su catálogo')
    fig=configure(fig,title,height=385,l=8,r=8,b=8)
    fig.update_layout(clickmode='event+select')
    return fig


def quadrant(g: pd.DataFrame) -> go.Figure:
    title='Cruzar oferta y popularidad'
    g=g.dropna(subset=['popularidad_mediana'])
    if g.empty:
        return no_data(title,height=365)
    fig=go.Figure(go.Scatter(x=g.contenidos,y=g.popularidad_mediana,mode='markers',
                             text=g.genre_principal,
                             marker=dict(size=12,color=BLUE,line=dict(color='#FFFFFF',width=1)),
                             customdata=g.assign(
                                 valoracion_texto=g.valoracion_mediana.map(decimal)
                             )[['valoracion_texto','votos_medianos','titulos_valorados']].to_numpy(),
                             hovertemplate='<b>%{text}</b><br>Contenidos: %{x:,}'
                                           '<br>Popularidad mediana: %{y:.2f}'
                                           '<br>Valoración mediana: %{customdata[0]}'
                                           '<br>Mediana de votos: %{customdata[1]:,.1f}'
                                           '<br>Títulos valorados: %{customdata[2]:,}<extra></extra>'))
    if len(g) > 1:
        fig.add_hline(y=g.popularidad_mediana.median(),line_dash='dot',line_color='#9B84B5',line_width=1.5)
        fig.add_vline(x=g.contenidos.median(),line_dash='dot',line_color='#9B84B5',line_width=1.5)
    fig.update_xaxes(title=TITLE_COUNT_LABEL,rangemode='tozero')
    fig.update_yaxes(title=POPULARITY_LABEL,rangemode='tozero')
    detail='Poca oferta y alta popularidad orientan qué probar' if len(g)>1 else 'La selección muestra un solo género'
    return configure(fig,chart_heading(title,detail),height=365,l=60,r=25,b=60)


def priority_chart(o: pd.DataFrame) -> go.Figure:
    """Compara una variable observada, no un índice comercial inventado."""
    title='Elegir qué acción evaluar por género'
    o = o.dropna(subset=['Popularidad mediana'])
    if o.empty:
        return no_data(title,height=385)
    top=o.head(8).iloc[::-1]
    categories={
        'Evaluar piloto':VIOLET,
        'Mantener y medir':BLUE,
        'Revisar exposición':'#64748B',
        'Monitorear':'#76B5F8',
    }
    tooltip=top.assign(nota=top['Valoración mediana'].map(decimal))[
        ['Títulos','nota','Votos medianos','Títulos valorados','Foco de revisión']
    ].to_numpy()
    fig=go.Figure(go.Bar(
        y=top['Género'], x=top['Popularidad mediana'],orientation='h',
        marker_color=[categories.get(c,BLUE) for c in top['Foco de revisión']],
        text=top['Foco de revisión'],textposition='outside',cliponaxis=False,
        customdata=tooltip,
        hovertemplate='<b>%{y}</b><br>Popularidad mediana: %{x:.2f}'
                      '<br>Títulos: %{customdata[0]:,}'
                      '<br>Valoración mediana: %{customdata[1]}'
                      '<br>Votos medianos por título: %{customdata[2]:,.1f}'
                      '<br>Títulos valorados: %{customdata[3]:,}'
                      '<br>Foco: %{customdata[4]}<extra></extra>'
    ))
    fig.update_xaxes(title=POPULARITY_LABEL,rangemode='tozero')
    fig.update_yaxes(title='Género principal',showgrid=False)
    return configure(fig,title,height=385,l=150,r=143,b=60)


def financial_chart(fin: pd.DataFrame) -> go.Figure:
    title='Poner la recaudación en contexto'
    if fin.empty:
        return no_data(title,height=385)
    top=fin.sort_values('multiplo',ascending=False).head(8).iloc[::-1]
    fig=go.Figure(go.Bar(y=top.title,x=top.multiplo,orientation='h',
                         marker_color=BLUE,text=[decimal(v,1)+'×' for v in top.multiplo],
                         textposition='outside',cliponaxis=False,
                         hovertemplate='<b>%{y}</b><br>Recaudación / presupuesto: %{x:.2f}×<extra></extra>'))
    fig.update_yaxes(title='Película',showgrid=False)
    fig.update_xaxes(title='Recaudación / presupuesto (×)',rangemode='tozero')
    return configure(fig,chart_heading(title,'Los ocho múltiplos más altos de la muestra'),height=385,l=170,r=52,b=58)


def apply_country_selection(chart_key: str) -> None:
    """Actualiza el selector antes de que Streamlit vuelva a dibujar los filtros."""
    event = st.session_state.get(chart_key, {})
    points = event.get('selection', {}).get('points', [])
    if points:
        countries = points[-1].get('customdata')
        if countries and countries[0] != st.session_state.filters_country:
            st.session_state.filters_country = countries[0]
            reset_country_charts()


@st.cache_data(show_spinner='Cargando catálogo…')
def load_catalog_es() -> pd.DataFrame:
    data = load_data(DATA)
    return data.assign(country_principal=data['country_principal'].map(spanish_country))

if not DATA.exists():
    st.error('No se encontró datos/STREAMVIEW_POWERBI.csv. Abre la carpeta completa del proyecto.')
    st.stop()
try:
    all_data=load_catalog_es()
except (OSError,ValueError,pd.errors.ParserError) as exc:
    st.error(f'Error al abrir el catálogo: {exc}')
    st.stop()

min_year=int(all_data.release_year.dropna().min())
max_year=int(all_data.release_year.dropna().max())
TYPES=['Movie','TV Show']

for key,val in {
    'filters_types':TYPES[:], 'filters_genre':'Todos','filters_country':'Todos',
    'filters_years':(min_year,max_year),
    'country_chart_nonce':0, 'view':'Resumen Ejecutivo',
}.items():
    if key not in st.session_state:
        st.session_state[key]=val


def reset_country_charts():
    st.session_state.country_chart_nonce+=1


def reset_filters():
    st.session_state.filters_types=TYPES[:]
    st.session_state.filters_genre='Todos'
    st.session_state.filters_country='Todos'
    st.session_state.filters_years=(min_year,max_year)
    reset_country_charts()

def clear_country_button():
    st.session_state.filters_country='Todos'
    reset_country_charts()

with st.container(key='brand_bar'):
    logo_col,hero_col=st.columns([.39,.61],gap='medium',vertical_alignment='center')
    with logo_col:
        st.image(str(LOGO),width=360)
    with hero_col:
        st.markdown('<div class="sv-brand-title">STREAMVIEW · INTELIGENCIA DE CONTENIDOS</div>'
                    '<div class="sv-brand-sub">Una mirada ejecutiva para tomar mejores decisiones audiovisuales</div>',
                    unsafe_allow_html=True)

with st.container(key='nav_shell'):
    view=st.radio('Navegación',
                  ['Resumen Ejecutivo','Potencial de contenido','Decisiones estratégicas'],
                  key='view',horizontal=True,label_visibility='collapsed')

PAGE_DESC={
    'Resumen Ejecutivo':('VISIÓN GENERAL','Resumen ejecutivo',
        'Distribución del catálogo, indicadores globales y concentración por género y origen.'),
    'Potencial de contenido':('ANÁLISIS DE CONTENIDOS','Potencial de contenido',
        'Popularidad, valoración, idiomas y oportunidades de exploración editorial.'),
    'Decisiones estratégicas':('GESTIÓN Y RECOMENDACIONES','Decisiones estratégicas',
        'Prioridades, evidencia, limitaciones e impacto esperado para el negocio.'),
}
section(*PAGE_DESC[view])

country_opts=['Todos']+sorted(country_aggregates(all_data).country_principal.astype(str).unique())
genre_opts=['Todos']+sorted(genre_aggregates(all_data).genre_principal.astype(str).unique())

with st.container(key='filters_band'):
    f1,f2,f3,f4,f5=st.columns([1.35,1.35,1.35,1.75,1.5],gap='medium',vertical_alignment='bottom')
    with f1:
        st.multiselect('Tipo de contenido',TYPES,key='filters_types')
    with f2:
        st.selectbox('Género principal',genre_opts,key='filters_genre')
    with f3:
        st.selectbox('País principal',country_opts,key='filters_country',on_change=reset_country_charts)
    with f4:
        st.slider('Periodo de estreno',min_year,max_year,key='filters_years')
    with f5:
        st.button('↺ Reiniciar filtros',on_click=reset_filters,use_container_width=True)

base_df=filter_data(all_data,types=st.session_state.filters_types,
                    years=st.session_state.filters_years,
                    genre=st.session_state.filters_genre)
active_country=st.session_state.filters_country
filtered=filter_data(base_df,country=active_country)
metrics=portfolio_metrics(filtered)

if active_country != 'Todos':
    with st.container(key='country_reset'):
        bleft,bright=st.columns([.85,.15],vertical_alignment='center')
        with bleft:
            st.markdown('<span class="sv-tag">📍 País activo: '+html.escape(active_country)+'</span>',
                        unsafe_allow_html=True)
        with bright:
            st.button('✕ Quitar país',use_container_width=True,
                      on_click=clear_country_button)

if filtered.empty:
    st.warning('No hay títulos con los filtros actuales. Prueba reiniciar filtros o ampliar el periodo.')

if view=='Resumen Ejecutivo':
    budget_median, budget_titles = production_budget(filtered)
    entries=[
        ('Total contenidos',number(metrics['total']),'',''),
        ('Total películas',number(metrics['movies']),'',''),
        ('Total series',number(metrics['series']),'',''),
        ('Valoración mediana',decimal(metrics['rating_median']),'blue',
         f'Media {decimal(metrics["rating"])} · {number(metrics["rating_titles"])} títulos valorados'),
        ('Popularidad mediana',decimal(metrics['popularity_median']),'blue',
         f'Media {decimal(metrics["popularity"])} · {number(metrics["popularity_titles"])} títulos'),
        ('Presupuesto mediano',short_amount(budget_median),'finance',
         f'USD · {number(budget_titles)} películas con presupuesto positivo'),
        ('Recaudación / presupuesto',decimal(metrics['revenue_budget_ratio'])+'×' if metrics['revenue_budget_ratio'] else '—','finance',''),
        ('Ingresos − presupuesto',short_amount(metrics['revenue_budget_delta']),'finance',''),
    ]
    with st.container(key='portfolio_kpis'):
        for row in (entries[:4], entries[4:]):
            for c,(label,value,kind,suffix) in zip(st.columns(len(row),gap='small'),row):
                with c: metric(label,value,kind,suffix)

  
    with st.container(key="kpi_help"):
        with st.expander("Guía de lectura de indicadores", expanded=False):
            st.markdown("""
**Composición del catálogo:** los indicadores de contenidos, películas y series representan la cantidad de títulos únicos que cumplen los filtros seleccionados.

**Valoración mediana:** valor central de las notas de 0 a 10 de títulos con más de cero votos. La media y el número de títulos valorados usan la misma muestra.

**Popularidad mediana:** valor central del índice de popularidad de los títulos con datos. La tarjeta también muestra la media y el tamaño de esa muestra.

**Presupuesto mediano:** valor central en USD de las películas de la selección con presupuesto positivo. Se incluyen películas sin recaudación informada y se indica el tamaño de la muestra.

**Recaudación / presupuesto:** relación entre la recaudación acumulada y el presupuesto acumulado de películas con datos financieros válidos. Se expresa como múltiplo.

**Ingresos − presupuesto:** diferencia acumulada entre ambas variables. No representa las ganancias netas de StreamView.
""")

    st.write('')
    a,b,c=st.columns([1,1.15,1],gap='medium')
    with a:
        with st.container(key='chart_donut'):
            st.plotly_chart(donut(filtered),use_container_width=True,config={'displayModeBar':False})
    with b:
        with st.container(key='chart_genres'):
            gg=genre_aggregates(filtered)
            title=ranking_heading(gg,'genre_principal','contenidos','Medir la concentración de la oferta','títulos')
            st.plotly_chart(bars(gg,'genre_principal','contenidos',title,
                                 category_label='Género principal',value_label=TITLE_COUNT_LABEL,
                                 height=385),use_container_width=True,config={'displayModeBar':False})
    with c:
        with st.container(key='chart_countries'):
            # Este gráfico no usa el filtro país para permitir cambiar a otro de un solo clic.
            bar_key=f'country_bar_{st.session_state.country_chart_nonce}'
            st.plotly_chart(country_chart(base_df,active_country if active_country!='Todos' else None),
                            use_container_width=True,config={'displayModeBar':False},key=bar_key,
                            on_select=lambda: apply_country_selection(bar_key),selection_mode='points')
    st.markdown('<div class="sv-mini">Las barras muestran hasta diez géneros y diez países. '
                'El ranking de países usa la selección de tipo, género y periodo. '
                'Haz clic en una barra para aplicar ese país al resto del tablero.</div>',unsafe_allow_html=True)

    genre_name,genre_count=most_common_genre(filtered)
    country_name,country_count=most_common_country(filtered)
    e1,e2=st.columns(2,gap='medium')
    with e1:
        share=genre_count/len(filtered)*100 if len(filtered) else 0
        insight('ESTRUCTURA DE LA OFERTA',
                f'{genre_name} representa {decimal(share,1)} % de la selección '
                f'({number(genre_count)} de {number(len(filtered))} títulos). '
                'Este nivel de concentración justifica comparar presencia con valoración y popularidad '
                'antes de renovar o incorporar contenidos.')
    with e2:
        share=country_count/len(filtered)*100 if len(filtered) else 0
        insight('CONCENTRACIÓN POR ORIGEN',
                f'{country_name} es el origen principal de {number(country_count)} títulos '
                f'({decimal(share,1)} % del total seleccionado). '
                'La gerencia puede usarlo para identificar dependencias del catálogo por país y '
                'evaluar la diversificación geográfica, sin asumir preferencias de suscriptores.')

    with st.expander('Ver detalle de los títulos seleccionados',expanded=False):
        tbl=filtered[['title','type','release_year','genre_principal','country_principal',
                      'popularity','vote_average','vote_count']].copy()
        tbl=tbl.sort_values('popularity',ascending=False).head(50)
        tbl['vote_average']=valid_ratings(tbl)
        tbl.columns=['Título','Tipo','Estreno','Género','País principal','Popularidad','Valoración','Votos']
        st.dataframe(tbl,use_container_width=True,hide_index=True)

elif view=='Potencial de contenido':
    g=genre_evidence(filtered,min_titles=1)
    g=g.loc[g['genre_principal'].ne('Unknown')]
    langs=languages_for_chart(filtered,min_titles=1)
    st.markdown('<div class="sv-mini">La popularidad viene del catálogo. Los votos ayudan a interpretar la valoración. '
                f'Categorías informadas en la selección: <strong>{number(len(g))} géneros y '
                f'{number(len(langs))} idiomas</strong>. '
                'Las barras muestran hasta diez por indicador. El detalle completo está debajo de los gráficos.</div>',
                unsafe_allow_html=True)
    one,two,three=st.columns(3,gap='medium')
    with one:
        with st.container(key='chart_popularity'):
            title=ranking_heading(g,'genre_principal','popularidad_mediana','Detectar géneros con visibilidad','de mediana',2)
            st.plotly_chart(bars(g,'genre_principal','popularidad_mediana',title,
                                 category_label='Género principal',value_label=POPULARITY_LABEL,
                                 horizontal=False,precision=1,height=385,sample='titulos_con_popularidad'),
                            use_container_width=True,config={'displayModeBar':False})
    with two:
        with st.container(key='chart_map'):
            map_key=f'country_map_{st.session_state.country_chart_nonce}'
            st.plotly_chart(map_chart(base_df,active_country if active_country!='Todos' else None),
                            use_container_width=True,config={'displayModeBar':False},key=map_key,
                            on_select=lambda: apply_country_selection(map_key),selection_mode='points')
    with three:
        with st.container(key='chart_rating'):
            title=ranking_heading(g,'genre_principal','valoracion_mediana','Comparar la recepción por género','de mediana',2)
            st.plotly_chart(bars(g,'genre_principal','valoracion_mediana',title,
                                 category_label='Género principal',value_label='Valoración mediana (0–10)',
                                 precision=2,height=385,sample='titulos_valorados'),
                            use_container_width=True,config={'displayModeBar':False})

    left,right=st.columns([1.15,1],gap='medium')
    with left:
        with st.container(key='chart_languages'):
            title=ranking_heading(langs,'idioma_etiqueta','popularidad_mediana','Explorar oportunidades por idioma','de mediana',2)
            st.plotly_chart(bars(langs,'idioma_etiqueta','popularidad_mediana',
                                 title,
                                 category_label='Idioma original',value_label=POPULARITY_LABEL,
                                 horizontal=False,precision=1,height=365,sample='titulos_con_popularidad'),
                            use_container_width=True,config={'displayModeBar':False})
    with right:
        with st.container(key='chart_scatter'):
            st.plotly_chart(quadrant(g),use_container_width=True,
                            config={'displayModeBar':False})
    st.markdown('<div class="sv-mini">📍 El tamaño de cada círculo representa la cantidad de títulos '
                'por país principal. Selecciona el país desde el mapa o el filtro superior.</div>',unsafe_allow_html=True)

    with st.expander('Ver todos los géneros e idiomas de la selección',expanded=False):
        st.dataframe(g[['genre_principal','contenidos','popularidad_mediana','valoracion_mediana',
                        'titulos_valorados']].sort_values('contenidos',ascending=False)
                     .set_axis(['Género','Títulos','Popularidad mediana','Valoración mediana',
                                'Títulos valorados'],axis=1),hide_index=True)
        st.dataframe(langs[['idioma_etiqueta','contenidos','popularidad_mediana',
                            'titulos_con_popularidad']].sort_values('contenidos',ascending=False)
                     .set_axis(['Idioma','Títulos','Popularidad mediana','Títulos con popularidad'],axis=1),
                     hide_index=True)

    ic1,ic2=st.columns(2,gap='medium')
    with ic1:
        ranked=g.dropna(subset=['popularidad_mediana']).nlargest(1,'popularidad_mediana')
        if not ranked.empty:
            high=ranked.iloc[0]
            insight('EVIDENCIA PARA PROGRAMACIÓN Y CONTENIDOS',
                    f'Entre los géneros informados de la selección, '
                    f'{high["genre_principal"]} registra la mayor popularidad mediana '
                    f'({decimal(high["popularidad_mediana"],1)}), con {number(high["contenidos"])} títulos '
                    f'y una valoración mediana de {decimal(high["valoracion_mediana"],2)} '
                    f'({number(high["titulos_valorados"])} títulos valorados). '
                    'Se recomienda evaluar el grupo junto con su volumen de votos y costos de adquisición.')
        else:
            insight('EVIDENCIA PARA PROGRAMACIÓN Y CONTENIDOS',
                    'Amplía la selección para ver géneros con datos de popularidad.')
    with ic2:
        insight('ALCANCE Y FIABILIDAD DE LOS RESULTADOS',
                'La popularidad y valoración son atributos de un catálogo de origen externo. '
                'Un género con pocos títulos o valoraciones puede cambiar de posición con pocos registros adicionales. '
                'Para decidir promoción o licencias, contrasta esta señal con exposición, consumo y costos internos.')

    with st.expander('Explorar y comparar títulos',expanded=False):
        t1,t2,t3=st.columns([1.5,1,1])
        with t1: title_query=st.text_input('Buscar título',placeholder='Ej. Inception')
        with t2: min_votes=st.number_input('Votos mínimos',min_value=0,max_value=100000,value=0,step=100)
        with t3: order=st.selectbox('Ordenar por',['Popularidad','Valoración','Votos'])
        table_df=filtered.copy()
        if title_query:
            table_df=table_df[table_df.title.fillna('').str.contains(title_query,case=False,regex=False)]
        table_df=table_df.loc[table_df.vote_count.fillna(0).ge(min_votes)]
        table_df=table_df.assign(vote_average=valid_ratings(table_df))
        order_col={'Popularidad':'popularity','Valoración':'vote_average','Votos':'vote_count'}[order]
        table_df=table_df.sort_values(order_col,ascending=False).head(80)
        view_cols=['title','type','release_year','genre_principal','country_principal',
                   'popularity','vote_average','vote_count']
        table_df=table_df[view_cols]
        table_df.columns=['Título','Tipo','Año','Género','País','Popularidad','Valoración','Votos']
        st.dataframe(table_df,use_container_width=True,hide_index=True)

else:
    editorial=genre_decision_matrix(filtered)
    comparable=editorial.loc[
        editorial['Foco de revisión'].ne('Validar clasificación')
    ].dropna(subset=['Popularidad mediana'])
    population=len(filtered)
    unclassified=int(filtered['genre_principal'].isin(['No informado','Unknown']).sum())
    no_country=int(filtered['country_principal'].eq('No informado').sum())

    if not editorial.empty:
        by_genre=editorial.set_index('Género')
        options=by_genre.index.tolist()
        default=options.index('Sci-Fi & Fantasy') if 'Sci-Fi & Fantasy' in options else 0
        selected=st.selectbox('Género para revisar',options,index=default)
        focus=by_genre.loc[selected]
        action=focus['Foco de revisión']
        steps={
            'Evaluar piloto': 'Prueba primero la promoción de títulos disponibles. Mide reproducciones por impresión frente a un grupo comparable antes de negociar licencias.',
            'Mantener y medir': 'Mantén la oferta actual y mide alcance y reproducciones antes de dedicar más presupuesto al género.',
            'Revisar exposición': 'Revisa impresiones y ubicación en la plataforma antes de cambiar el catálogo. Una señal baja puede deberse a poca exposición.',
            'Monitorear': 'Revisa la señal en la próxima actualización y recopila datos de consumo antes de asignar presupuesto.',
            'Sin comparación': 'Amplía los filtros para comparar el género con otras alternativas.',
            'Validar clasificación': 'Corrige la etiqueta del género antes de recomendar una acción editorial.',
            'Sin dato de popularidad': 'Completa los datos de popularidad antes de usar este género en la comparación.',
        }
        decision,risk=st.columns(2,gap='medium')
        with decision:
            insight(f'{selected} · {action}',steps[action])
        with risk:
            insight('QUÉ RESPALDA ESTA LECTURA',
                    f'{number(focus["Títulos"])} títulos ({decimal(focus["Participación (%)"],2)} % del segmento). '
                    f'Popularidad mediana {decimal(focus["Popularidad mediana"])}. '
                    f'Valoración mediana {decimal(focus["Valoración mediana"])} con '
                    f'{number(focus["Títulos valorados"])} títulos valorados y mediana de '
                    f'{decimal(focus["Votos medianos"],1)} votos por título. '
                    'La valoración aporta contexto. La acción editorial se basa en oferta y popularidad.')
        if selected in ('Sci-Fi & Fantasy','Soap') and {'Sci-Fi & Fantasy','Soap'}.issubset(by_genre.index):
            examples=by_genre.loc[['Sci-Fi & Fantasy','Soap']]
            if examples['Foco de revisión'].eq('Evaluar piloto').all():
                sci_fi,soap=examples['Votos medianos']
                st.caption(f'Ambos géneros ameritan evaluación. Para elegir por dónde empezar, '
                           f'considera el respaldo de la valoración: {decimal(sci_fi,1)} votos medianos por título '
                           f'en Sci-Fi & Fantasy y {decimal(soap,1)} en Soap. Revisa primero el consumo interno disponible.')
    else:
        st.info('Amplía los filtros para revisar géneros del catálogo.')

    st.markdown('#### Riesgos antes de decidir')
    bias,coverage,impact=st.columns(3,gap='medium')
    with bias:
        insight('VISIBILIDAD Y CONSUMO',
                'La popularidad puede reflejar visibilidad previa. El catálogo carece de impresiones y reproducciones de StreamView. Usa un piloto con exposición comparable.')
    with coverage:
        insight('COBERTURA Y CLASIFICACIÓN',
                f'{number(unclassified)} títulos sin género principal utilizable y {number(no_country)} sin país principal informado de {number(population)} títulos. '
                'Revisa etiquetas y tamaños de grupo antes de comparar categorías.')
    with impact:
        insight('COSTO DE UNA DECISIÓN',
                'Una licencia compromete presupuesto. Mide primero reproducciones por impresión en títulos disponibles y revisa costos y margen esperado antes de ampliar.')

    if len(comparable) > 1:
        title_reference=float(comparable['Títulos'].median())
        st.caption(f'Referencias con los filtros activos. Mediana entre géneros comparables: '
                   f'{decimal(title_reference,0 if title_reference.is_integer() else 1)} títulos '
                   f'y {decimal(comparable["Popularidad mediana"].median())} de popularidad. '
                   'Estas referencias orientan la revisión de la oferta; cambiarán con los filtros.')
    st.plotly_chart(priority_chart(editorial),use_container_width=True,config={'displayModeBar':False})
    st.dataframe(editorial,use_container_width=True,hide_index=True,
                 column_config={'Participación (%)':st.column_config.NumberColumn(format='%.2f'),
                                'Popularidad mediana':st.column_config.NumberColumn(format='%.2f'),
                                'Valoración mediana':st.column_config.NumberColumn(format='%.2f'),
                                'Cobertura de valoración (%)':st.column_config.NumberColumn(format='%.1f'),
                                'Votos medianos':st.column_config.NumberColumn(format='%.1f')})

    with st.expander('Contexto financiero de películas'):
        fin=comparable_movies(filtered,min_votes=0)
        fin_kpi=financial_comparison_metrics(filtered,min_votes=0)
        if fin_kpi['eligible']:
            st.markdown(f'Películas con datos financieros válidos, presupuesto de al menos 1 millón y recaudación positiva. '
                        f'Cubren **{number(fin_kpi["eligible"])} de {number(fin_kpi["total_films"])} películas** '
                        f'({decimal(fin_kpi["coverage"]*100,1)} %). '
                        f'Múltiplo agregado **{decimal(fin_kpi["gross_multiple"])}×** y mediano '
                        f'**{decimal(fin_kpi["median_multiple"])}×**. La recaudación es cinematográfica.')
            st.plotly_chart(financial_chart(fin),use_container_width=True,config={'displayModeBar':False})
        else:
            st.info('La selección no contiene películas con información financiera comparable.')
