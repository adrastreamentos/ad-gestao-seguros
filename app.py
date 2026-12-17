import os
import re
import io
import base64
import calendar
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from datetime import datetime, date, timedelta
import requests
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from pypdf import PdfReader
from supabase import create_client, Client

# ==============================================================================
# CONFIGURAÇÃO DA PÁGINA & DESIGN METÁLICO PROFISSIONAL — AD GESTÃO DE SEGUROS
# ==============================================================================
st.set_page_config(
    page_title="AD Gestão de Seguros | AD Rastreamento Veicular",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    :root {
        --bg: #EEF1F7;
        --surface: #FFFFFF;
        --surface-soft: #F6F7FB;
        --border: #DCE2EE;
        --text: #181D2B;
        --muted: #5E687E;
        --input-bg: #F9FAFD;
        --purple: #6D1B9E;
        --purple-hover: #581482;
        --purple-grad: linear-gradient(135deg, #4B1275 0%, #7C1FB5 48%, #9B2CE0 100%);
        --purple-grad-hover: linear-gradient(135deg, #3D0E61 0%, #68179B 50%, #8322C2 100%);
        --hero-cta-grad: linear-gradient(135deg, #4E1278 0%, #891A78 52%, #D41136 100%);
        --hero-cta-hover: linear-gradient(135deg, #3E0D61 0%, #731465 52%, #B50D2D 100%);
        --header-grad: linear-gradient(135deg, #420D6B 0%, #76198D 52%, #CE1135 100%);
        --purple-soft-bg: #F3E8FF;
        --purple-soft-text: #581482;
        --purple-soft-border: #D8B4FE;
        --red: #D41136;
        --red-hover: #B00D2C;
        --red-grad: linear-gradient(135deg, #9F0B28 0%, #D41136 52%, #F0244D 100%);
        --red-grad-hover: linear-gradient(135deg, #840820 0%, #B40E2D 52%, #D41136 100%);
        --red-soft-bg: #FFE4EA;
        --red-soft-text: #B80F30;
        --late-card-bg: #FFF0F3;
        --late-card-border: #E11D48;
        --late-card-text: #881337;
        --late-card-sub: #9F1239;
        --green: #19B357;
        --green-hover: #139447;
        --green-grad: linear-gradient(135deg, #138F44 0%, #22C55E 52%, #16A34A 100%);
        --green-grad-hover: linear-gradient(135deg, #0F7537 0%, #19A94E 52%, #12853C 100%);
        --green-card-bg: #EAFBF0;
        --green-card-border: #9AE6B4;
        --green-card-text: #065F46;
        --green-badge-bg: #D1FAE5;
        --green-badge-text: #047857;
        --amber-bg: #FEF3C7;
        --amber-text: #92400E;
        --confirm-bg: #FFFBEB;
        --confirm-border: #F59E0B;
        --confirm-text: #78350F;
        --blue: #0284C7;
        --blue-grad: linear-gradient(135deg, #0369A1 0%, #0284C7 52%, #38BDF8 100%);
        --slate-tile-bg: #E2E8F0;
        --slate-tile-text: #334155;
        --sec-btn-bg: #FFFFFF;
        --sec-btn-text: #2D3548;
        --sec-btn-border: #CBD5E1;
        --shadow: 0 4px 16px rgba(32, 16, 60, 0.08);
    }

    @keyframes cvPulseRed {
        0%   { box-shadow: 0 0 0 0 rgba(225, 29, 72, 0.55); }
        70%  { box-shadow: 0 0 0 10px rgba(225, 29, 72, 0); }
        100% { box-shadow: 0 0 0 0 rgba(225, 29, 72, 0); }
    }

    @keyframes cvPulseAmber {
        0%   { box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.48); }
        70%  { box-shadow: 0 0 0 9px rgba(245, 158, 11, 0); }
        100% { box-shadow: 0 0 0 0 rgba(245, 158, 11, 0); }
    }

    .stApp, [data-testid="stAppViewContainer"] {
        background-color: var(--bg) !important;
        color: var(--text) !important;
    }

    [data-testid="stHeader"] {
        background-color: transparent !important;
    }

    [data-testid="stHeaderActionElements"],
    a.header-anchor {
        display: none !important;
    }

    .block-container {
        padding-top: 1.3rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1440px;
    }

    h1, h2, h3, h4, h5, h6,
    .stMarkdown p, .stMarkdown li,
    label, [data-testid="stWidgetLabel"] p,
    [data-testid="stCheckbox"] label p,
    [data-testid="stRadio"] label p {
        color: var(--text) !important;
    }
    .stCaption, [data-testid="stCaptionContainer"] p {
        color: var(--muted) !important;
    }

    /* Modais Flutuantes (@st.dialog) no Padrão Metálico */
    [data-testid="stDialog"],
    div[data-baseweb="modal"] > div:first-child {
        background-color: rgba(24, 16, 48, 0.58) !important;
        backdrop-filter: blur(8px) !important;
        -webkit-backdrop-filter: blur(8px) !important;
    }
    [data-testid="stDialog"] [role="dialog"],
    div[data-baseweb="modal"] [role="dialog"] {
        background-color: var(--surface) !important;
        color: var(--text) !important;
        border-radius: 20px !important;
        border: 1.5px solid var(--border) !important;
        border-top: 5px solid var(--purple) !important;
        box-shadow: 0 22px 60px rgba(15, 10, 35, 0.45) !important;
        padding: 10px 14px !important;
    }

    /* Cabeçalho Metálico Vibrante (Padrão Vistorias) */
    .ad-header {
        background: var(--header-grad);
        padding: 18px 26px;
        border-radius: 18px;
        color: #FFFFFF;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 14px;
        box-shadow: 0 10px 26px rgba(91, 23, 138, 0.34), inset 0 1px 0 rgba(255, 255, 255, 0.25);
        margin-bottom: 16px;
        border: 1px solid rgba(255, 255, 255, 0.18);
        position: relative;
        overflow: hidden;
    }
    .ad-logo-box { display: flex; align-items: center; gap: 16px; }
    .ad-logo-wrap {
        background: rgba(24, 14, 44, 0.42);
        padding: 6px 12px;
        border-radius: 14px;
        border: 1px solid rgba(255, 255, 255, 0.28);
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25), inset 0 1px 0 rgba(255, 255, 255, 0.22);
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .ad-brand-title {
        font-size: 22px;
        font-weight: 800;
        letter-spacing: -0.3px;
        line-height: 1.15;
        color: #FFFFFF;
        text-shadow: 0 1px 4px rgba(0, 0, 0, 0.28);
    }
    .ad-brand-sub {
        font-size: 13px;
        color: rgba(255, 255, 255, 0.90);
        font-weight: 600;
        margin-top: 3px;
    }
    .ad-brand-glow-line {
        width: 180px;
        height: 2px;
        margin-top: 6px;
        background: linear-gradient(90deg, rgba(255, 255, 255, 0.85) 0%, rgba(255, 255, 255, 0.20) 75%, transparent 100%);
    }
    .ad-header-pills { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .hdr-pill {
        background: rgba(255, 255, 255, 0.15);
        padding: 7px 13px;
        border-radius: 10px;
        border: 1px solid rgba(255, 255, 255, 0.35);
        font-size: 12px;
        font-weight: 700;
        color: #FFFFFF;
        backdrop-filter: blur(6px);
    }
    .hdr-pill-green {
        background: rgba(25, 179, 87, 0.28);
        border-color: rgba(154, 230, 180, 0.70);
        color: #FFFFFF;
    }
    .dot-online {
        display: inline-block;
        width: 8px; height: 8px;
        border-radius: 50%;
        background: #4ADE80;
        margin-right: 6px;
        box-shadow: 0 0 8px #4ADE80;
    }

    /* Alertas Pulsantes no Topo */
    .alert-banner-urgente {
        background: var(--red-grad);
        color: #FFFFFF;
        padding: 13px 20px;
        border-radius: 14px;
        border: 1.5px solid #FF8FA3;
        margin-bottom: 14px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        box-shadow: 0 4px 14px rgba(212, 17, 54, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.24);
        animation: cvPulseRed 1.9s infinite;
    }
    .alert-banner-title {
        font-size: 14px;
        font-weight: 800;
        letter-spacing: -0.1px;
        text-transform: uppercase;
    }
    .alert-banner-desc {
        font-size: 12.5px;
        color: rgba(255, 255, 255, 0.94);
        font-weight: 500;
        margin-top: 2px;
    }
    .alert-banner-renov {
        background: var(--confirm-bg);
        color: var(--confirm-text);
        padding: 11px 18px;
        border-radius: 13px;
        border: 1.5px solid var(--confirm-border);
        border-left: 5px solid var(--confirm-border);
        margin-bottom: 14px;
        font-size: 13px;
        font-weight: 700;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: var(--shadow);
    }

    /* Abas Metálicas */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: var(--surface);
        padding: 6px;
        border-radius: 14px;
        border: 1px solid var(--border);
        box-shadow: var(--shadow);
        margin-bottom: 16px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 9px 18px;
        font-weight: 700;
        font-size: 13.5px;
        color: var(--muted);
        background: transparent;
        border: 1px solid transparent;
        transition: all 0.18s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background: var(--purple-soft-bg);
        color: var(--purple-soft-text);
    }
    .stTabs [aria-selected="true"] {
        background: var(--hero-cta-grad) !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 14px rgba(180, 17, 74, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.28) !important;
        border: 1px solid rgba(255, 255, 255, 0.22) !important;
    }
    .stTabs [data-baseweb="tab-highlight"] { display: none !important; }

    /* Cartões KPI Interativos (Painel Executivo + Renovações) */
    .st-key-kpi_btn_faturamento button,
    .st-key-kpi_btn_repasses button,
    .st-key-kpi_btn_repasses_urg button,
    .st-key-kpi_btn_receita button,
    .st-key-kpi_btn_ituran button,
    .st-key-kpi_btn_renovacoes button,
    .st-key-kpi_btn_renovacoes_urg button,
    .st-key-ren_kpi_vencidas button,
    .st-key-ren_kpi_vencidas_urg button,
    .st-key-ren_kpi_30d button,
    .st-key-ren_kpi_30d_urg button {
        width: 100% !important;
        min-height: 124px !important;
        padding: 16px 18px !important;
        border-radius: 16px !important;
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        box-shadow: var(--shadow) !important;
        text-align: left !important;
        display: flex !important;
        align-items: flex-start !important;
        justify-content: flex-start !important;
        transition: transform 0.20s ease, box-shadow 0.20s ease, border-color 0.20s ease, background 0.20s ease !important;
        cursor: pointer !important;
    }
    .st-key-kpi_btn_faturamento button { border-top: 5px solid var(--purple) !important; }
    .st-key-kpi_btn_repasses button    { border-top: 5px solid var(--confirm-border) !important; }
    .st-key-kpi_btn_receita button     { border-top: 5px solid var(--green) !important; }
    .st-key-kpi_btn_ituran button      { border-top: 5px solid var(--blue) !important; }
    .st-key-kpi_btn_renovacoes button  { border-top: 5px solid var(--purple) !important; }
    .st-key-ren_kpi_vencidas button    { border-top: 5px solid var(--red) !important; }
    .st-key-ren_kpi_30d button         { border-top: 5px solid var(--confirm-border) !important; }

    .st-key-kpi_btn_repasses_urg button,
    .st-key-ren_kpi_vencidas_urg button {
        background: var(--late-card-bg) !important;
        border: 1.5px solid var(--late-card-border) !important;
        border-top: 5px solid var(--red) !important;
        animation: cvPulseRed 1.9s infinite !important;
    }
    .st-key-kpi_btn_renovacoes_urg button,
    .st-key-ren_kpi_30d_urg button {
        background: var(--confirm-bg) !important;
        border: 1.5px solid var(--confirm-border) !important;
        border-top: 5px solid #D97706 !important;
        animation: cvPulseAmber 2.3s infinite !important;
    }

    .st-key-kpi_btn_faturamento button:hover {
        transform: translateY(-3px) !important;
        background: var(--purple-soft-bg) !important;
        border-color: var(--purple) !important;
        box-shadow: 0 10px 24px rgba(109, 27, 158, 0.20) !important;
    }
    .st-key-kpi_btn_repasses button:hover,
    .st-key-kpi_btn_repasses_urg button:hover,
    .st-key-ren_kpi_vencidas button:hover,
    .st-key-ren_kpi_vencidas_urg button:hover {
        transform: translateY(-3px) !important;
        background: var(--red-soft-bg) !important;
        border-color: var(--red) !important;
        box-shadow: 0 10px 24px rgba(212, 17, 54, 0.25) !important;
    }
    .st-key-kpi_btn_receita button:hover {
        transform: translateY(-3px) !important;
        background: var(--green-card-bg) !important;
        border-color: var(--green) !important;
        box-shadow: 0 10px 24px rgba(25, 179, 87, 0.22) !important;
    }
    .st-key-kpi_btn_ituran button:hover {
        transform: translateY(-3px) !important;
        background: #E0F2FE !important;
        border-color: var(--blue) !important;
        box-shadow: 0 10px 24px rgba(2, 132, 199, 0.22) !important;
    }
    .st-key-kpi_btn_renovacoes button:hover,
    .st-key-kpi_btn_renovacoes_urg button:hover,
    .st-key-ren_kpi_30d button:hover,
    .st-key-ren_kpi_30d_urg button:hover {
        transform: translateY(-3px) !important;
        background: var(--amber-bg) !important;
        border-color: var(--confirm-border) !important;
        box-shadow: 0 10px 24px rgba(245, 158, 11, 0.22) !important;
    }

    .st-key-kpi_btn_faturamento button p,
    .st-key-kpi_btn_repasses button p,
    .st-key-kpi_btn_repasses_urg button p,
    .st-key-kpi_btn_receita button p,
    .st-key-kpi_btn_ituran button p,
    .st-key-kpi_btn_renovacoes button p,
    .st-key-kpi_btn_renovacoes_urg button p,
    .st-key-ren_kpi_vencidas button p,
    .st-key-ren_kpi_vencidas_urg button p,
    .st-key-ren_kpi_30d button p,
    .st-key-ren_kpi_30d_urg button p {
        white-space: pre-line !important;
        text-align: left !important;
        width: 100% !important;
        font-size: 11.5px !important;
        font-weight: 800 !important;
        letter-spacing: 0.4px !important;
        color: var(--muted) !important;
        line-height: 1.4 !important;
        margin: 0 !important;
    }
    .st-key-kpi_btn_repasses_urg button p,
    .st-key-ren_kpi_vencidas_urg button p { color: var(--late-card-text) !important; }
    .st-key-kpi_btn_renovacoes_urg button p,
    .st-key-ren_kpi_30d_urg button p      { color: var(--amber-text) !important; }

    .st-key-kpi_btn_faturamento button p strong,
    .st-key-kpi_btn_repasses button p strong,
    .st-key-kpi_btn_repasses_urg button p strong,
    .st-key-kpi_btn_receita button p strong,
    .st-key-kpi_btn_ituran button p strong,
    .st-key-kpi_btn_renovacoes button p strong,
    .st-key-kpi_btn_renovacoes_urg button p strong,
    .st-key-ren_kpi_vencidas button p strong,
    .st-key-ren_kpi_vencidas_urg button p strong,
    .st-key-ren_kpi_30d button p strong,
    .st-key-ren_kpi_30d_urg button p strong {
        display: block !important;
        font-size: 24px !important;
        font-weight: 800 !important;
        letter-spacing: -0.5px !important;
        margin: 8px 0 6px 0 !important;
        line-height: 1.1 !important;
    }
    .st-key-kpi_btn_faturamento button p strong    { color: var(--purple) !important; }
    .st-key-kpi_btn_repasses button p strong       { color: #D97706 !important; }
    .st-key-kpi_btn_repasses_urg button p strong   { color: var(--red) !important; }
    .st-key-kpi_btn_receita button p strong        { color: var(--green-badge-text) !important; }
    .st-key-kpi_btn_ituran button p strong         { color: var(--blue) !important; }
    .st-key-kpi_btn_renovacoes button p strong     { color: var(--purple-soft-text) !important; }
    .st-key-kpi_btn_renovacoes_urg button p strong { color: #B45309 !important; }
    .st-key-ren_kpi_vencidas button p strong,
    .st-key-ren_kpi_vencidas_urg button p strong   { color: var(--red) !important; }
    .st-key-ren_kpi_30d button p strong,
    .st-key-ren_kpi_30d_urg button p strong        { color: #B45309 !important; }

    .st-key-kpi_btn_faturamento button p em,
    .st-key-kpi_btn_repasses button p em,
    .st-key-kpi_btn_repasses_urg button p em,
    .st-key-kpi_btn_receita button p em,
    .st-key-kpi_btn_ituran button p em,
    .st-key-kpi_btn_renovacoes button p em,
    .st-key-kpi_btn_renovacoes_urg button p em,
    .st-key-ren_kpi_vencidas button p em,
    .st-key-ren_kpi_vencidas_urg button p em,
    .st-key-ren_kpi_30d button p em,
    .st-key-ren_kpi_30d_urg button p em {
        display: block !important;
        font-style: normal !important;
        font-size: 11.5px !important;
        font-weight: 700 !important;
        color: var(--muted) !important;
    }
    .st-key-kpi_btn_repasses_urg button p em,
    .st-key-ren_kpi_vencidas_urg button p em { color: var(--late-card-sub) !important; }
    .st-key-kpi_btn_renovacoes_urg button p em,
    .st-key-ren_kpi_30d_urg button p em      { color: var(--amber-text) !important; }
    .st-key-kpi_btn_ituran button p em       { color: var(--blue) !important; }

    /* Cartões Clicáveis de Clientes (Padrão Vistorias) */
    [class*="st-key-cli_card_ok_"] button,
    [class*="st-key-cli_card_urg_"] button,
    [class*="st-key-fin_card_ok_"] button,
    [class*="st-key-fin_card_urg_"] button,
    [class*="st-key-cart_card_"] button,
    [class*="st-key-ren_card_"] button,
    .st-key-btn_demo_modal button {
        width: 100% !important;
        min-height: 70px !important;
        padding: 13px 16px !important;
        border-radius: 15px !important;
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-left: 5px solid var(--purple) !important;
        box-shadow: var(--shadow) !important;
        text-align: left !important;
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease, background 0.18s ease !important;
        cursor: pointer !important;
    }
    [class*="st-key-cli_card_urg_"] button,
    [class*="st-key-fin_card_urg_"] button {
        background: var(--late-card-bg) !important;
        border: 1.5px solid var(--late-card-border) !important;
        border-left: 6px solid var(--red) !important;
        animation: cvPulseRed 2.1s infinite !important;
    }
    [class*="st-key-ren_card_"] button {
        border-left: 5px solid var(--confirm-border) !important;
        background: var(--confirm-bg) !important;
        border-color: #FCD34D !important;
    }
    .st-key-btn_demo_modal button {
        min-height: 56px !important;
        border-left: 5px solid var(--purple) !important;
        background: linear-gradient(135deg, #FFFFFF 0%, #F3E8FF 62%, #FFF0F3 100%) !important;
        border-color: var(--purple-soft-border) !important;
    }

    [class*="st-key-cli_card_ok_"] button:hover,
    [class*="st-key-fin_card_ok_"] button:hover,
    [class*="st-key-cart_card_"] button:hover,
    [class*="st-key-ren_card_"] button:hover,
    .st-key-btn_demo_modal button:hover {
        transform: translateY(-2px) !important;
        background: var(--purple-soft-bg) !important;
        border-color: var(--purple) !important;
        box-shadow: 0 8px 22px rgba(109, 27, 158, 0.18) !important;
    }
    [class*="st-key-cli_card_urg_"] button:hover,
    [class*="st-key-fin_card_urg_"] button:hover {
        transform: translateY(-2px) !important;
        background: var(--red-soft-bg) !important;
        border-color: var(--red) !important;
        box-shadow: 0 10px 24px rgba(212, 17, 54, 0.28) !important;
    }

    [class*="st-key-cli_card_"] button p,
    [class*="st-key-fin_card_"] button p,
    [class*="st-key-cart_card_"] button p,
    [class*="st-key-ren_card_"] button p,
    .st-key-btn_demo_modal button p {
        white-space: pre-line !important;
        text-align: left !important;
        width: 100% !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        color: var(--text) !important;
        line-height: 1.5 !important;
        margin: 0 !important;
    }
    [class*="st-key-cli_card_urg_"] button p,
    [class*="st-key-fin_card_urg_"] button p { color: var(--late-card-text) !important; }

    [class*="st-key-cli_card_"] button p strong,
    [class*="st-key-fin_card_"] button p strong,
    [class*="st-key-cart_card_"] button p strong,
    [class*="st-key-ren_card_"] button p strong,
    .st-key-btn_demo_modal button p strong {
        font-size: 15px !important;
        font-weight: 800 !important;
        color: var(--text) !important;
    }
    [class*="st-key-cli_card_urg_"] button p strong,
    [class*="st-key-fin_card_urg_"] button p strong { color: var(--late-card-text) !important; }

    [class*="st-key-cli_card_"] button p code,
    [class*="st-key-fin_card_"] button p code,
    [class*="st-key-cart_card_"] button p code,
    [class*="st-key-ren_card_"] button p code {
        background: var(--purple-soft-bg) !important;
        color: var(--purple-soft-text) !important;
        padding: 2px 8px !important;
        border-radius: 999px !important;
        font-size: 11.5px !important;
        font-weight: 800 !important;
        border: 1px solid var(--purple-soft-border) !important;
    }
    [class*="st-key-cli_card_urg_"] button p code,
    [class*="st-key-fin_card_urg_"] button p code {
        background: var(--red-grad) !important;
        color: #FFFFFF !important;
        border-color: var(--red) !important;
    }

    [class*="st-key-cli_card_"] button p em,
    [class*="st-key-fin_card_"] button p em,
    [class*="st-key-cart_card_"] button p em,
    [class*="st-key-ren_card_"] button p em,
    .st-key-btn_demo_modal button p em {
        font-style: normal !important;
        font-size: 12.5px !important;
        font-weight: 600 !important;
        color: var(--muted) !important;
    }
    [class*="st-key-cli_card_urg_"] button p em,
    [class*="st-key-fin_card_urg_"] button p em {
        color: var(--late-card-sub) !important;
        font-weight: 700 !important;
    }

    /* Mini-Calendário Mensal Metálico */
    .cal-box {
        background: linear-gradient(145deg, #2E094D 0%, #4B1275 55%, #731443 100%);
        border: 1px solid rgba(216, 180, 254, 0.35);
        border-radius: 16px;
        padding: 14px 16px;
        color: #FFFFFF;
        box-shadow: 0 8px 24px rgba(66, 13, 107, 0.25), inset 0 1px 0 rgba(255, 255, 255, 0.22);
    }
    .cal-head-title {
        font-size: 13px;
        font-weight: 800;
        letter-spacing: 0.3px;
        text-transform: uppercase;
        color: #FFFFFF;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
    }
    .cal-grid {
        display: grid;
        grid-template-columns: repeat(7, 1fr);
        gap: 5px;
        text-align: center;
    }
    .cal-dow {
        font-size: 10.5px;
        font-weight: 800;
        color: rgba(255, 255, 255, 0.72);
        text-transform: uppercase;
        padding-bottom: 4px;
    }
    .cal-day {
        padding: 6px 2px;
        border-radius: 9px;
        font-size: 12px;
        font-weight: 700;
        background: rgba(255, 255, 255, 0.09);
        color: rgba(255, 255, 255, 0.90);
        border: 1px solid rgba(255, 255, 255, 0.10);
        position: relative;
    }
    .cal-day-empty { background: transparent; border: none; }
    .cal-day-hoje  { box-shadow: inset 0 0 0 2px #FFFFFF; color: #FFFFFF; }
    .cal-day-urg {
        background: var(--red-grad);
        color: #FFFFFF;
        border-color: #FF8FA3;
        box-shadow: 0 2px 10px rgba(212, 17, 54, 0.45);
    }
    .cal-day-pend {
        background: var(--purple-grad);
        color: #FFFFFF;
        border-color: var(--purple-soft-border);
        box-shadow: 0 2px 10px rgba(109, 27, 158, 0.40);
    }
    .cal-day-ok {
        background: var(--green-grad);
        color: #FFFFFF;
        border-color: var(--green-card-border);
    }
    .cal-badge-cnt { display: block; font-size: 9px; font-weight: 800; opacity: 0.94; margin-top: 1px; }
    .cal-legend {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-top: 10px;
        font-size: 10.5px;
        color: rgba(255, 255, 255, 0.88);
        font-weight: 600;
    }
    .cal-dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 4px; }

    /* KPIs Estáticos e Seções */
    .kpi-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: var(--shadow);
    }
    .kpi-accent-purple  { border-top: 5px solid var(--purple); }
    .kpi-accent-amber   { border-top: 5px solid var(--confirm-border); }
    .kpi-accent-crimson { border-top: 5px solid var(--red); }
    .kpi-accent-emerald { border-top: 5px solid var(--green); }
    .kpi-accent-blue    { border-top: 5px solid var(--blue); }
    .kpi-label { font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.5px; color: var(--muted); margin-bottom: 6px; }
    .kpi-value { font-size: 25px; font-weight: 800; letter-spacing: -0.5px; color: var(--text); line-height: 1.15; }
    .kpi-value-purple  { color: var(--purple); }
    .kpi-value-amber   { color: #D97706; }
    .kpi-value-crimson { color: var(--red); }
    .kpi-value-emerald { color: var(--green-badge-text); }
    .kpi-value-blue    { color: var(--blue); }
    .kpi-meta { font-size: 12px; font-weight: 500; color: var(--muted); margin-top: 5px; }

    .sec-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        border-left: 5px solid var(--purple);
        padding: 4px 0 4px 14px;
        margin: 8px 0 14px 0;
    }
    .sec-header-crimson { border-left-color: var(--red); }
    .sec-header-amber   { border-left-color: var(--confirm-border); }
    .sec-header-blue    { border-left-color: var(--blue); }
    .sec-title { font-size: 16.5px; font-weight: 800; color: var(--text); letter-spacing: -0.2px; margin: 0; }
    .sec-sub   { font-size: 12.5px; color: var(--muted); font-weight: 500; margin-top: 2px; }

    /* Selos / Badges Metálicos */
    .pill {
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.2px;
        text-transform: uppercase;
        display: inline-block;
        vertical-align: middle;
    }
    .pill-parcela   { background: var(--purple-soft-bg); color: var(--purple-soft-text); border: 1px solid var(--purple-soft-border); }
    .pill-danger    { background: var(--red-grad); color: #FFFFFF; box-shadow: 0 2px 6px rgba(212, 17, 54, 0.24); }
    .pill-warn      { background: var(--amber-bg); color: var(--amber-text); border: 1px solid var(--confirm-border); }
    .pill-info      { background: #E0F2FE; color: var(--blue); border: 1px solid #7DD3FC; }
    .pill-success   { background: var(--green-badge-bg); color: var(--green-badge-text); border: 1px solid var(--green-card-border); }
    .pill-concluida { background: var(--slate-tile-bg); color: var(--slate-tile-text); border: 1px solid #CBD5E1; }

    /* Cartões da Janela de Confirmação de Renovação */
    .ren-alert-box {
        background: var(--confirm-bg);
        border: 1.5px solid var(--confirm-border);
        border-left: 5px solid var(--confirm-border);
        border-radius: 13px;
        padding: 10px 14px;
        margin: 10px 0 14px 0;
        color: var(--confirm-text);
        font-size: 13px;
        font-weight: 600;
    }
    .ren-opt-box {
        background: var(--surface-soft);
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 14px 16px;
        margin-bottom: 10px;
        min-height: 220px;
    }
    .ren-opt-box-purple { border-top: 4px solid var(--purple); }
    .ren-opt-box-blue   { border-top: 4px solid var(--blue); }
    .ren-opt-badge-purple {
        background: var(--purple-grad);
        color: #FFFFFF;
        font-weight: 800;
        font-size: 11px;
        padding: 3px 10px;
        border-radius: 999px;
        display: inline-block;
        margin-right: 6px;
    }
    .ren-opt-badge-blue {
        background: var(--blue-grad);
        color: #FFFFFF;
        font-weight: 800;
        font-size: 11px;
        padding: 3px 10px;
        border-radius: 999px;
        display: inline-block;
        margin-right: 6px;
    }
    .ren-opt-title {
        font-size: 15px;
        font-weight: 800;
        color: var(--text);
        display: inline;
    }
    .ren-opt-desc {
        font-size: 12.5px;
        color: var(--muted);
        margin: 8px 0 10px 0;
        line-height: 1.45;
    }
    .ren-opt-list {
        margin: 0;
        padding-left: 18px;
        font-size: 12.5px;
        color: var(--text);
        line-height: 1.65;
    }

    /* Quadros de Resumo Metálicos (Nova Apólice) */
    .resumo-executivo {
        background: var(--header-grad);
        color: #FFFFFF;
        padding: 20px 22px;
        border-radius: 18px;
        box-shadow: 0 10px 26px rgba(91, 23, 138, 0.34), inset 0 1px 0 rgba(255, 255, 255, 0.24);
        border: 1px solid rgba(255, 255, 255, 0.18);
        margin-top: 12px;
    }
    .resumo-ituran {
        background: linear-gradient(135deg, #1E1B4B 0%, #0369A1 52%, #0284C7 100%);
        color: #FFFFFF;
        padding: 20px 22px;
        border-radius: 18px;
        box-shadow: 0 10px 26px rgba(2, 132, 199, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.24);
        border: 1px solid rgba(255, 255, 255, 0.18);
        margin-top: 12px;
    }
    .resumo-kicker { font-size: 11px; text-transform: uppercase; letter-spacing: 0.7px; font-weight: 700; color: rgba(255, 255, 255, 0.88); }
    .resumo-total  { font-size: 30px; font-weight: 800; margin: 4px 0 10px 0; letter-spacing: -0.5px; color: #FFFFFF; }
    .resumo-grid   { background: rgba(20, 10, 40, 0.28); padding: 12px 14px; border-radius: 12px; border: 1px solid rgba(255, 255, 255, 0.20); font-size: 12.5px; line-height: 1.75; color: #FFFFFF; }

    .strip-acumulado {
        background: var(--surface-soft);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 12px 16px;
        margin: 10px 0 14px 0;
        display: flex;
        flex-wrap: wrap;
        gap: 14px;
        justify-content: space-between;
        font-size: 12px;
        color: var(--text);
    }
    .strip-item-label { font-size: 10.5px; text-transform: uppercase; font-weight: 700; color: var(--muted); letter-spacing: 0.3px; }
    .strip-item-val   { font-size: 14.5px; font-weight: 800; color: var(--text); }

    .cpf-multi-bar {
        background: var(--purple-soft-bg);
        border: 1px solid var(--purple-soft-border);
        border-left: 5px solid var(--purple);
        border-radius: 12px;
        padding: 10px 14px;
        margin-bottom: 12px;
        font-size: 12.5px;
        font-weight: 800;
        color: var(--purple-soft-text);
    }

    /* Containers, Botões e Inputs no Padrão Metálico Vistorias */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 16px !important;
        box-shadow: var(--shadow) !important;
        padding: 6px 8px;
    }

    div.stButton > button[kind="primary"],
    div.stFormSubmitButton > button[kind="primary"],
    div.stDownloadButton > button[kind="primary"] {
        background: var(--hero-cta-grad) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(255, 255, 255, 0.26) !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 14px rgba(180, 17, 74, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.26) !important;
        transition: all 0.18s ease !important;
    }
    div.stButton > button[kind="primary"] p,
    div.stFormSubmitButton > button[kind="primary"] p,
    div.stDownloadButton > button[kind="primary"] p {
        color: #FFFFFF !important;
    }
    div.stButton > button[kind="primary"]:hover,
    div.stFormSubmitButton > button[kind="primary"]:hover,
    div.stDownloadButton > button[kind="primary"]:hover {
        background: var(--hero-cta-hover) !important;
        transform: translateY(-1px);
    }

    div.stButton > button[kind="secondary"],
    div.stFormSubmitButton > button[kind="secondary"],
    div.stDownloadButton > button[kind="secondary"] {
        background-color: var(--sec-btn-bg) !important;
        color: var(--sec-btn-text) !important;
        border: 1px solid var(--sec-btn-border) !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        transition: all 0.18s ease !important;
    }
    div.stButton > button[kind="secondary"] p,
    div.stFormSubmitButton > button[kind="secondary"] p,
    div.stDownloadButton > button[kind="secondary"] p {
        color: var(--sec-btn-text) !important;
    }
    div.stButton > button[kind="secondary"]:hover {
        border-color: var(--purple) !important;
        color: var(--purple-soft-text) !important;
    }

    [data-baseweb="input"],
    [data-baseweb="base-input"],
    [data-baseweb="select"] > div,
    [data-testid="stFileUploader"] section,
    textarea {
        background-color: var(--input-bg) !important;
        border-color: var(--border) !important;
        border-radius: 11px !important;
        color: var(--text) !important;
    }
    input, textarea, [data-baseweb="select"] span {
        color: var(--text) !important;
    }

    .empty-state {
        background: var(--surface-soft);
        border: 1px dashed var(--border);
        border-radius: 13px;
        padding: 26px 20px;
        text-align: center;
        color: var(--muted);
        font-size: 13.5px;
        font-weight: 600;
    }
    .ad-footer {
        margin-top: 24px;
        padding-top: 14px;
        border-top: 1px solid var(--border);
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 10px;
        font-size: 12px;
        font-weight: 600;
        color: var(--muted);
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# LOGO OFICIAL AD RASTREAMENTO (AUTO-IMAGEM OU VETOR METÁLICO 3D FIEL)
# ==============================================================================
def gerar_logo_ad_html() -> str:
    for nome_arq in ["logo_ad.png", "logo_ad.jpg", "logo_ad.jpeg", "assets/logo_ad.png"]:
        if os.path.exists(nome_arq):
            with open(nome_arq, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            mime = "image/png" if nome_arq.endswith(".png") else "image/jpeg"
            return f'<img src="data:{mime};base64,{b64}" style="height:56px; width:auto; border-radius:8px; display:block;" />'

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 185 110" width="96" height="56" style="display:block;">'
        '<defs>'
        '<linearGradient id="gradA" x1="0%" y1="0%" x2="100%" y2="100%">'
        '<stop offset="0%" stop-color="#9B2CE0"/><stop offset="48%" stop-color="#7C1FB5"/><stop offset="100%" stop-color="#4B1275"/>'
        '</linearGradient>'
        '<linearGradient id="gradD" x1="0%" y1="0%" x2="100%" y2="100%">'
        '<stop offset="0%" stop-color="#F0244D"/><stop offset="52%" stop-color="#D41136"/><stop offset="100%" stop-color="#9F0B28"/>'
        '</linearGradient>'
        '<linearGradient id="chromeEdge" x1="0%" y1="0%" x2="0%" y2="100%">'
        '<stop offset="0%" stop-color="#FFFFFF"/><stop offset="50%" stop-color="#CBD5E1"/><stop offset="100%" stop-color="#E2E8F0"/>'
        '</linearGradient>'
        '<linearGradient id="glossTop" x1="0%" y1="0%" x2="0%" y2="100%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.45"/><stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '</linearGradient>'
        '</defs>'
        '<path d="M 10,98 L 46,12 L 70,12 L 96,76 L 122,76 C 145,76 156,64 156,48 C 156,31 143,23 122,23 L 92,23 L 99,70 L 82,70 L 72,12 L 126,12 C 160,12 178,28 178,52 C 178,80 156,98 122,98 L 78,98 L 70,74 L 38,74 L 29,98 Z M 45,56 L 63,56 L 56,33 Z" fill="url(#gradA)" stroke="url(#chromeEdge)" stroke-width="3.2" stroke-linejoin="round"/>'
        '<path d="M 76,12 L 126,12 C 160,12 178,28 178,52 C 178,80 156,98 122,98 L 86,98 L 86,78 L 121,78 C 144,78 156,66 156,50 C 156,33 143,25 121,25 L 95,25 L 103,69 L 85,69 Z" fill="url(#gradD)" stroke="url(#chromeEdge)" stroke-width="3.2" stroke-linejoin="round"/>'
        '<path d="M 48,15 L 68,15 L 82,50 L 32,50 Z" fill="url(#glossTop)"/>'
        '<path d="M 80,15 L 126,15 C 154,15 170,26 173,44 L 154,44 C 150,31 139,24 121,24 L 93,24 L 97,44 L 83,44 Z" fill="url(#glossTop)"/>'
        '</svg>'
    )

# ==============================================================================
# CONEXÃO SUPABASE
# ==============================================================================
@st.cache_resource
def init_supabase() -> Client:
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

supabase = init_supabase()

# ==============================================================================
# ARITMÉTICA FINANCEIRA EXATA EM CENTAVOS (DECIMAL — ZERO ERRO DE 1 CENTAVO)
# ==============================================================================
CENT = Decimal("0.01")

MESES_PT = {
    1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
    5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
    9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"
}

def to_dec(valor) -> Decimal:
    if valor is None or valor == "":
        return Decimal("0.00")
    if isinstance(valor, Decimal):
        return valor.quantize(CENT, rounding=ROUND_HALF_UP)
    try:
        if pd.isna(valor):
            return Decimal("0.00")
    except Exception:
        pass
    try:
        return Decimal(str(valor).strip()).quantize(CENT, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        return Decimal("0.00")

def soma_brl(a, b) -> float:
    return float((to_dec(a) + to_dec(b)).quantize(CENT, rounding=ROUND_HALF_UP))

def sub_brl(a, b, nao_negativo: bool = False) -> float:
    res = (to_dec(a) - to_dec(b)).quantize(CENT, rounding=ROUND_HALF_UP)
    if nao_negativo and res < Decimal("0.00"):
        return 0.0
    return float(res)

def mult_pct_brl(valor, pct) -> float:
    return float((to_dec(valor) * to_dec(pct) / Decimal("100")).quantize(CENT, rounding=ROUND_HALF_UP))

def soma_serie_brl(serie) -> float:
    total = Decimal("0.00")
    for x in serie:
        total += to_dec(x)
    return float(total.quantize(CENT, rounding=ROUND_HALF_UP))

def brl(valor) -> str:
    d = to_dec(valor)
    return f"R$ {d:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def parse_brl_float(texto: str) -> float:
    if not texto:
        return 0.0
    limpo = re.sub(r"[^\d,.-]", "", str(texto)).replace(".", "").replace(",", ".")
    return float(to_dec(limpo))

def parse_date_safe(val) -> date:
    if isinstance(val, date) and not isinstance(val, datetime):
        return val
    if isinstance(val, datetime):
        return val.date()
    try:
        return datetime.strptime(str(val)[:10], "%Y-%m-%d").date()
    except Exception:
        return date.today()

def add_months(origem: date, meses: int, dia_fixo: int = None) -> date:
    ano = origem.year + (origem.month - 1 + meses) // 12
    mes = (origem.month - 1 + meses) % 12 + 1
    ultimo_dia = calendar.monthrange(ano, mes)[1]
    dia = min(dia_fixo or origem.day, ultimo_dia)
    return date(ano, mes, dia)

def deslocar_mes_ano(mes: int, ano: int, delta: int) -> tuple:
    total = (ano * 12 + (mes - 1)) + delta
    return (total % 12) + 1, total // 12

def gerar_mini_calendario_html(ano: int, mes: int, df_mes_cal: pd.DataFrame) -> str:
    mapa_dias = {}
    if not df_mes_cal.empty:
        for _, r in df_mes_cal.iterrows():
            dt = parse_date_safe(r["data_vencimento"])
            if dt.year != ano or dt.month != mes:
                continue
            d = dt.day
            if d not in mapa_dias:
                mapa_dias[d] = {"qtd": 0, "abertas": 0, "urg": False, "total": Decimal("0.00")}
            mapa_dias[d]["qtd"] += 1
            mapa_dias[d]["total"] += to_dec(r["valor_total_cliente"])
            quitado = bool(r["cliente_pagou"] and r["repasse_seguradora_pago"])
            if not quitado:
                mapa_dias[d]["abertas"] += 1
                if (dt - hoje).days <= 2:
                    mapa_dias[d]["urg"] = True

    cal = calendar.Calendar(firstweekday=6)
    semanas = cal.monthdayscalendar(ano, mes)

    celulas = [
        '<div class="cal-dow">Dom</div><div class="cal-dow">Seg</div><div class="cal-dow">Ter</div>'
        '<div class="cal-dow">Qua</div><div class="cal-dow">Qui</div><div class="cal-dow">Sex</div><div class="cal-dow">Sáb</div>'
    ]
    for sem in semanas:
        for dia in sem:
            if dia == 0:
                celulas.append('<div class="cal-day cal-day-empty"></div>')
                continue
            cls = ["cal-day"]
            if ano == hoje.year and mes == hoje.month and dia == hoje.day:
                cls.append("cal-day-hoje")
            info = mapa_dias.get(dia)
            badge = ""
            tip = f"{dia:02d}/{mes:02d}/{ano}"
            if info:
                if info["urg"]:
                    cls.append("cal-day-urg")
                elif info["abertas"] > 0:
                    cls.append("cal-day-pend")
                else:
                    cls.append("cal-day-ok")
                badge = f'<span class="cal-badge-cnt">{info["qtd"]}x</span>'
                tip = f"{dia:02d}/{mes:02d}/{ano}: {info['qtd']} boleto(s) • Total {brl(info['total'])}"
            celulas.append(f'<div class="{" ".join(cls)}" title="{tip}">{dia}{badge}</div>')

    return (
        f'<div class="cal-box">'
        f'<div class="cal-head-title"><span>Calendário • {MESES_PT[mes]} / {ano}</span><span style="color:#E9D5FF; font-size:11px;">Boletos AD</span></div>'
        f'<div class="cal-grid">{"".join(celulas)}</div>'
        f'<div class="cal-legend">'
        f'<span><span class="cal-dot" style="background:#D41136;"></span>Urgente/Vencido</span>'
        f'<span><span class="cal-dot" style="background:#9B2CE0;"></span>A Vencer</span>'
        f'<span><span class="cal-dot" style="background:#19B357;"></span>Quitado</span>'
        f'<span><span class="cal-dot" style="background:#FFFFFF;"></span>Hoje</span>'
        f'</div></div>'
    )

def limpar_cpf(cpf: str) -> str:
    return re.sub(r"\D", "", str(cpf or ""))

def eh_ituran(seguradora: str) -> bool:
    return "ITURAN" in str(seguradora or "").upper()

def eh_renovada(ap_row) -> bool:
    return str(ap_row.get("status_contrato") or "Ativo").strip().lower() == "renovada"

def parse_cobertura_franquia(ap_row) -> tuple:
    cob_raw = str(ap_row.get("cobertura_tipo") or "").strip()
    franq_col = str(ap_row.get("franquia") or "").strip() if "franquia" in ap_row else ""
    if "| Franquia:" in cob_raw:
        partes = cob_raw.split("| Franquia:", 1)
        return partes[0].strip(), (partes[1].strip() or "N/A")
    return cob_raw, (franq_col if franq_col else "N/A")

def pack_cobertura_franquia(cobertura: str, franquia_str: str) -> str:
    cob_clean = str(cobertura or "").split("| Franquia:")[0].strip()
    fr_clean = str(franquia_str or "N/A").strip() or "N/A"
    return f"{cob_clean} | Franquia: {fr_clean}"

def normalizar_codigo_fipe(codigo: str) -> str:
    digitos = re.sub(r"\D", "", str(codigo or ""))
    if len(digitos) == 7:
        return f"{digitos[:6]}-{digitos[6]}"
    return str(codigo or "").strip()

def extrair_ano_modelo_texto(modelo_texto: str) -> str:
    anos = re.findall(r"(?:19|20)\d{2}", str(modelo_texto or ""))
    return anos[-1] if anos else ""

def consultar_fipe_por_codigo(codigo_fipe: str, ano_modelo: str = "") -> dict:
    resultado = {"valor": 0.0, "modelo": "", "ano": "", "fonte": ""}
    cod_fmt = normalizar_codigo_fipe(codigo_fipe)
    if not cod_fmt:
        return resultado

    headers = {"User-Agent": "AD-Gestao-Seguros/5.2"}
    if cod_fmt.startswith("8"):
        tipos = ["motorcycles", "cars", "trucks"]
    elif cod_fmt.startswith("5"):
        tipos = ["trucks", "cars", "motorcycles"]
    else:
        tipos = ["cars", "motorcycles", "trucks"]

    for tipo in tipos:
        try:
            r = requests.get(f"https://fipe.parallelum.com.br/api/v2/{tipo}/{cod_fmt}/years", headers=headers, timeout=8)
            if r.status_code == 200:
                anos = r.json()
                if isinstance(anos, list) and anos:
                    alvo = None
                    if ano_modelo:
                        for item in anos:
                            if str(ano_modelo) in str(item.get("name", "")) or str(ano_modelo) in str(item.get("code", "")):
                                alvo = item["code"]
                                break
                    if not alvo:
                        nao_zero = [a for a in anos if not str(a.get("code", "")).startswith("32000")]
                        alvo = (nao_zero[0] if nao_zero else anos[0])["code"]

                    r2 = requests.get(f"https://fipe.parallelum.com.br/api/v2/{tipo}/{cod_fmt}/years/{alvo}", headers=headers, timeout=8)
                    if r2.status_code == 200:
                        info = r2.json()
                        val = parse_brl_float(info.get("price", ""))
                        if val > 0:
                            resultado["valor"] = val
                            resultado["modelo"] = f"{info.get('brand', '')} {info.get('model', '')} - {info.get('modelYear', '')}".strip()
                            resultado["ano"] = str(info.get("modelYear", ""))
                            resultado["fonte"] = "Parallelum FIPE"
                            return resultado
        except Exception:
            continue

    try:
        rb = requests.get(f"https://brasilapi.com.br/api/fipe/preco/v1/{cod_fmt}", headers=headers, timeout=8)
        if rb.status_code == 200:
            itens = rb.json()
            if isinstance(itens, list) and itens:
                escolhido = None
                if ano_modelo:
                    for it in itens:
                        if str(ano_modelo) == str(it.get("anoModelo", "")):
                            escolhido = it
                            break
                if not escolhido:
                    nao_zero = [it for it in itens if str(it.get("anoModelo", "")) != "32000"]
                    escolhido = nao_zero[0] if nao_zero else itens[0]
                val = parse_brl_float(escolhido.get("valor", ""))
                if val > 0:
                    resultado["valor"] = val
                    resultado["modelo"] = f"{escolhido.get('marca', '')} {escolhido.get('modelo', '')} - {escolhido.get('anoModelo', '')}".strip()
                    resultado["ano"] = str(escolhido.get("anoModelo", ""))
                    resultado["fonte"] = "BrasilAPI FIPE"
                    return resultado
    except Exception:
        pass
    return resultado

def extrair_dados_apolice_pdf(arquivo_bytes: bytes) -> dict:
    reader = PdfReader(io.BytesIO(arquivo_bytes))
    texto = "\n".join(page.extract_text() or "" for page in reader.pages)

    seg_detectada = "Outra Seguradora"
    if "SUHAI" in texto.upper():
        seg_detectada = "Suhai Seguradora"
    elif "ITURAN" in texto.upper():
        seg_detectada = "Ituran Brasil"
    elif "TOKIO" in texto.upper():
        seg_detectada = "Tokio Marine"
    elif "PORTO" in texto.upper():
        seg_detectada = "Porto Seguro"

    dados = {
        "seguradora": seg_detectada,
        "numero_apolice": "", "numero_proposta": "",
        "cliente_nome": "", "cliente_cpf": "", "cliente_telefone": "", "cliente_endereco": "",
        "veiculo_modelo": "", "veiculo_placa": "", "veiculo_chassi": "",
        "codigo_fipe": "", "percentual_fipe": 100.0, "cobertura_tipo": "Exclusiva Roubo/Furto",
        "franquia_tem": False, "franquia_valor": 0.0,
        "vigencia_inicio": date.today(), "vigencia_fim": date.today() + timedelta(days=365),
        "premio_liquido": 0.0, "premio_total": 0.0, "qtd_parcelas": 12,
        "valor_seguro_mensal": 0.0, "dia_vencimento_real": 15,
        "parcelas_extraidas": [], "aviso_parcelas": ""
    }

    m_apol = re.search(r"AP[ÓO]LICE\s*N[°º]?:\s*([0-9.-]+)", texto, re.I)
    if m_apol:
        dados["numero_apolice"] = m_apol.group(1).strip()

    m_prop = re.search(r"Proposta:\s*([0-9.-]+)", texto, re.I)
    if m_prop:
        dados["numero_proposta"] = m_prop.group(1).strip()

    m_vig = re.search(r"Data de Vig[êe]ncia:.*?(\d{2}/\d{2}/\d{4})\s*at[ée].*?(\d{2}/\d{2}/\d{4})", texto, re.I | re.S)
    if m_vig:
        dados["vigencia_inicio"] = datetime.strptime(m_vig.group(1), "%d/%m/%Y").date()
        dados["vigencia_fim"] = datetime.strptime(m_vig.group(2), "%d/%m/%Y").date()

    m_nome = re.search(r"PROPONENTE.*?Nome:\s*([A-ZÀ-Ú\s]+?)\n", texto, re.S) or re.search(r"ESTIPULANTE.*?Nome:\s*([A-ZÀ-Ú\s]+?)\n", texto, re.S)
    if m_nome:
        dados["cliente_nome"] = m_nome.group(1).strip().title()

    m_cpf = re.search(r"CPF/CNP[J]?\s*[:.]?\s*(\d{3}\.\d{3}\.\d{3}-\d{2}|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})", texto)
    if m_cpf:
        dados["cliente_cpf"] = m_cpf.group(1).strip()

    m_tel = re.search(r"Tel\.\s*Celular:\s*([0-9()\s-]+)", texto)
    if m_tel:
        dados["cliente_telefone"] = m_tel.group(1).strip()

    m_end = re.search(r"Endere[çc]o:\s*([^\n]+)", texto)
    if m_end:
        dados["cliente_endereco"] = m_end.group(1).strip()

    m_mod = re.search(r"Marca,\s*Ano de Fabrica[çc][ãa]o/Modelo:\s*([^\n]+)", texto)
    if m_mod:
        dados["veiculo_modelo"] = m_mod.group(1).strip()

    m_placa = re.search(r"Placa:\s*([A-Z0-9-]{7,8})", texto, re.I)
    if m_placa:
        dados["veiculo_placa"] = m_placa.group(1).strip().upper()

    m_chassi = re.search(r"Chassi:\s*([A-Z0-9]{17})", texto, re.I)
    if m_chassi:
        dados["veiculo_chassi"] = m_chassi.group(1).strip().upper()

    m_fipe = re.search(r"C[óo]digo FIPE:\s*([0-9-]+)", texto, re.I)
    if m_fipe:
        dados["codigo_fipe"] = normalizar_codigo_fipe(m_fipe.group(1).strip())

    m_pct = re.search(r"(\d{2,3})%\s*do valor da tabela FIPE", texto, re.I)
    if m_pct:
        dados["percentual_fipe"] = float(m_pct.group(1))

    if "COMPREENSIV" in texto.upper():
        dados["cobertura_tipo"] = "Compreensiva (Total)"
    elif "ROUBO" in texto.upper() and "ASSIST" in texto.upper():
        dados["cobertura_tipo"] = "Roubo/Furto + Assistência 24h"
    elif "ROUBO" in texto.upper():
        dados["cobertura_tipo"] = "Exclusiva Roubo/Furto"

    m_franq = re.search(r"Franquia(?:\s+Casco|\s+Obrigat[óo]ria|\s+Reduzida|\s+Normal)?\s*[:\-]?\s*R\$\s*([\d.,]+)", texto, re.I)
    if m_franq:
        v_fr = parse_brl_float(m_franq.group(1))
        if v_fr > 0:
            dados["franquia_tem"] = True
            dados["franquia_valor"] = v_fr

    m_pliq = re.search(r"Pr[êe]mio L[íi]quido Total\s*R\$\s*([\d.,]+)", texto, re.I)
    if m_pliq:
        dados["premio_liquido"] = parse_brl_float(m_pliq.group(1))

    m_ptot = re.search(r"Pr[êe]mio Total:\s*R\$\s*([\d.,]+)", texto, re.I)
    if m_ptot:
        dados["premio_total"] = parse_brl_float(m_ptot.group(1))

    m_qtd_doc = re.search(r"N[°º]\s*de\s*parcelas:\s*(\d+)", texto, re.I)
    qtd_doc = int(m_qtd_doc.group(1)) if m_qtd_doc else 0

    texto_norm = re.sub(r"[ \t]+", " ", texto)
    padrao_a = re.findall(r"(\d{1,2})\s*[aª°º]?\s*parcela\s*:?\s*R\$\s*([\d.,]+)[\s|\-–—]*(\d{2}/\d{2}/\d{4})", texto_norm, re.I | re.S)
    padrao_b = re.findall(r"(\d{1,2})\s*[aª°º]?\s*parcela\s*:?\s*(\d{2}/\d{2}/\d{4})[\s|\-–—]*R\$\s*([\d.,]+)", texto_norm, re.I | re.S)

    mapa_p = {}
    for n, v, d in padrao_a:
        num = int(n)
        if 1 <= num <= 36 and num not in mapa_p:
            mapa_p[num] = {"numero": num, "valor": parse_brl_float(v), "vencimento": datetime.strptime(d, "%d/%m/%Y").date().isoformat()}
    for n, d, v in padrao_b:
        num = int(n)
        if 1 <= num <= 36 and num not in mapa_p:
            mapa_p[num] = {"numero": num, "valor": parse_brl_float(v), "vencimento": datetime.strptime(d, "%d/%m/%Y").date().isoformat()}

    if mapa_p:
        total_esperado = max(qtd_doc, max(mapa_p.keys()), len(mapa_p))
        valores_lista = [p["valor"] for p in mapa_p.values()]
        val_comum = max(set(valores_lista), key=valores_lista.count)

        menor_n = min(mapa_p.keys())
        dt_ref = parse_date_safe(mapa_p[menor_n]["vencimento"])
        dia_base = dt_ref.day
        dt_p1 = add_months(dt_ref, -(menor_n - 1), dia_base)

        faltantes, lista_completa = [], []
        for num in range(1, total_esperado + 1):
            if num in mapa_p:
                lista_completa.append(mapa_p[num])
            else:
                dt_calc = add_months(dt_p1, num - 1, dia_base)
                lista_completa.append({"numero": num, "valor": val_comum, "vencimento": dt_calc.isoformat()})
                faltantes.append(f"{num}ª ({dt_calc.strftime('%d/%m/%Y')})")

        if len(faltantes) == 1 and dados["premio_total"] > 0:
            soma_conhecidas = soma_serie_brl([p["valor"] for p in mapa_p.values()])
            dif_exata = sub_brl(dados["premio_total"], soma_conhecidas, nao_negativo=True)
            if dif_exata > 0:
                for p in lista_completa:
                    if p["numero"] not in mapa_p:
                        p["valor"] = dif_exata

        dados["parcelas_extraidas"] = lista_completa
        dados["qtd_parcelas"] = len(lista_completa)
        dados["valor_seguro_mensal"] = val_comum
        dados["dia_vencimento_real"] = dia_base
        if faltantes:
            dados["aviso_parcelas"] = f"Parcela(s) reconstruída(s) automaticamente pela sequência mensal: {', '.join(faltantes)}. Confira a tabela abaixo."
    else:
        if qtd_doc > 0:
            dados["qtd_parcelas"] = qtd_doc
        if dados["premio_total"] > 0 and dados["qtd_parcelas"] > 0:
            dados["valor_seguro_mensal"] = float((to_dec(dados["premio_total"]) / Decimal(dados["qtd_parcelas"])).quantize(CENT, rounding=ROUND_HALF_UP))

    return dados

def gerar_cronograma_parcelas(
    vigencia_inicio: date, qtd_parcelas: int, dia_vencimento: int,
    valor_seguro: float, tipo_cobranca: str, valor_informado: float,
    parcelas_extraidas: list = None, parcelas_pagas_manual: int = 0
) -> list:
    cronograma = []
    usar_pdf = bool(parcelas_extraidas) and len(parcelas_extraidas) == int(qtd_parcelas)

    for i in range(int(qtd_parcelas)):
        if usar_pdf:
            p = parcelas_extraidas[i]
            num_p = int(p["numero"])
            v_seg = to_dec(p["valor"])
            venc_str = parse_date_safe(p["vencimento"]).isoformat()
        else:
            num_p = i + 1
            v_seg = to_dec(valor_seguro)
            venc_str = add_months(vigencia_inicio, i, int(dia_vencimento)).isoformat()

        if tipo_cobranca == "rastreador_total_boleto":
            v_tot = to_dec(valor_informado)
            v_rastr = (v_tot - v_seg).quantize(CENT, rounding=ROUND_HALF_UP)
            if v_rastr < Decimal("0.00"):
                v_rastr = Decimal("0.00")
                v_tot = v_seg
        elif tipo_cobranca == "rastreador_fixo":
            v_rastr = to_dec(valor_informado)
            v_tot = (v_seg + v_rastr).quantize(CENT, rounding=ROUND_HALF_UP)
        else:
            v_rastr = Decimal("0.00")
            v_tot = v_seg

        ja_paga = (i < int(parcelas_pagas_manual))
        cronograma.append({
            "numero_parcela": num_p, "total_parcelas": int(qtd_parcelas),
            "data_vencimento": venc_str, "valor_seguro_real": float(v_seg),
            "valor_rastreador": float(v_rastr), "valor_total_cliente": float(v_tot),
            "cliente_pagou": ja_paga, "data_pagamento_cliente": venc_str if ja_paga else None,
            "repasse_seguradora_pago": ja_paga, "data_repasse_seguradora": venc_str if ja_paga else None,
        })
    return cronograma

def calcular_resumo_apolice(ap_row, df_pa: pd.DataFrame) -> dict:
    p_ap = df_pa[df_pa["apolice_id"] == ap_row["id"]] if not df_pa.empty else pd.DataFrame()
    tot_parc = len(p_ap) if not p_ap.empty else int(ap_row.get("qtd_parcelas") or 0)
    pagas_cli = p_ap[p_ap["cliente_pagou"]] if not p_ap.empty else pd.DataFrame()
    pendentes_cli = p_ap[~p_ap["cliente_pagou"]] if not p_ap.empty else pd.DataFrame()
    repassadas = p_ap[p_ap["repasse_seguradora_pago"]] if not p_ap.empty else pd.DataFrame()

    return {
        "qtd_pagas": len(pagas_cli),
        "tot_parc": tot_parc,
        "recebido_cliente": soma_serie_brl(pagas_cli["valor_total_cliente"]) if not pagas_cli.empty else 0.0,
        "repassado_seg": soma_serie_brl(repassadas["valor_seguro_real"]) if not repassadas.empty else 0.0,
        "rastreador_recebido": soma_serie_brl(pagas_cli["valor_rastreador"]) if not pagas_cli.empty else 0.0,
        "rastreador_previsto": soma_serie_brl(p_ap["valor_rastreador"]) if not p_ap.empty else 0.0,
        "falta_receber": soma_serie_brl(pendentes_cli["valor_total_cliente"]) if not pendentes_cli.empty else 0.0,
    }

def resetar_formulario_cadastro(mensagem_sucesso: str = "", manter_cliente: dict = None, ultimo_cliente_salvo: dict = None):
    ver_atual = int(st.session_state.get("cad_form_ver", 0))
    for k in list(st.session_state.keys()):
        if k.startswith("cad_") or k.startswith("pdf_apolice_upload_") or k in ["ultimo_pdf_nome", "parcelas_pdf_atual", "aviso_pdf_atual"]:
            del st.session_state[k]
    novo_ver = ver_atual + 1
    st.session_state["cad_form_ver"] = novo_ver
    if manter_cliente:
        st.session_state[f"cad_cliente_nome_{novo_ver}"] = manter_cliente.get("nome", "")
        st.session_state[f"cad_cliente_cpf_{novo_ver}"] = manter_cliente.get("cpf", "")
        st.session_state[f"cad_cliente_telefone_{novo_ver}"] = manter_cliente.get("telefone", "")
        st.session_state[f"cad_cliente_endereco_{novo_ver}"] = manter_cliente.get("endereco", "")
    if ultimo_cliente_salvo:
        st.session_state["ultimo_cli_para_mais_veiculo"] = ultimo_cliente_salvo
    elif not manter_cliente:
        st.session_state.pop("ultimo_cli_para_mais_veiculo", None)
    if mensagem_sucesso:
        st.session_state["cad_flash_ok"] = mensagem_sucesso

def status_vencimento_texto(dt_v: date, quitado: bool) -> str:
    if quitado:
        return "Quitado"
    diff = (dt_v - hoje).days
    if diff < 0:
        return f"VENCIDO HÁ {abs(diff)} DIA(S)"
    if diff == 0:
        return "VENCE HOJE"
    if diff == 1:
        return "FALTA 1 DIA PARA VENCER"
    if diff == 2:
        return "FALTAM 2 DIAS PARA VENCER"
    return f"Vence {dt_v.strftime('%d/%m/%Y')}"

def eh_parcela_urgente(dt_v: date, quitado: bool) -> bool:
    return (not quitado) and ((dt_v - hoje).days <= 2)

# ==============================================================================
# CARREGAMENTO DE DADOS DO SUPABASE & FUNÇÕES DE RENOVAÇÃO SEGURA
# ==============================================================================
@st.cache_data(ttl=15, show_spinner=False)
def carregar_dados():
    res_ap = supabase.table("seguros_apolices").select("*").order("created_at", desc=True).execute()
    res_pa = supabase.table("seguros_parcelas").select("*").order("data_vencimento", desc=False).execute()
    df_ap = pd.DataFrame(res_ap.data or [])
    df_pa = pd.DataFrame(res_pa.data or [])
    if not df_pa.empty:
        df_pa["dt_venc"] = pd.to_datetime(df_pa["data_vencimento"])
    return df_ap, df_pa

def limpar_cache():
    carregar_dados.clear()

def _executar_renovacao_12m(ap):
    """Opção 1: Renova nos mesmos termos por +12 meses (reiniciando parcelas em 01/12) e marca a antiga como Renovada."""
    dt_fim = parse_date_safe(ap["vigencia_fim"])
    is_it = eh_ituran(ap["seguradora"])
    nova_vig_ini = dt_fim
    nova_vig_fim = dt_fim + timedelta(days=365)
    qtd_p = 0 if is_it else int(ap["qtd_parcelas"] or 12)
    nova_ap = {
        "cliente_nome": ap["cliente_nome"],
        "cliente_cpf": ap["cliente_cpf"],
        "cliente_telefone": ap["cliente_telefone"],
        "cliente_endereco": ap["cliente_endereco"],
        "veiculo_modelo": ap["veiculo_modelo"],
        "veiculo_placa": ap["veiculo_placa"],
        "veiculo_chassi": ap["veiculo_chassi"],
        "codigo_fipe": ap["codigo_fipe"],
        "valor_fipe": float(to_dec(ap["valor_fipe"])),
        "percentual_fipe": float(to_dec(ap["percentual_fipe"] or 100)),
        "seguradora": ap["seguradora"],
        "numero_apolice": f"REN-{ap['numero_apolice'] or ''}",
        "numero_proposta": "",
        "cobertura_tipo": ap["cobertura_tipo"],
        "vigencia_inicio": nova_vig_ini.isoformat(),
        "vigencia_fim": nova_vig_fim.isoformat(),
        "premio_liquido": float(to_dec(ap["premio_liquido"])),
        "premio_total": float(to_dec(ap["premio_total"])),
        "qtd_parcelas": qtd_p,
        "valor_seguro_mensal": 0.0 if is_it else float(to_dec(ap["valor_seguro_mensal"])),
        "inclui_rastreador": False if is_it else bool(ap["inclui_rastreador"]),
        "valor_rastreador_mensal": 0.0 if is_it else float(to_dec(ap["valor_rastreador_mensal"])),
        "valor_total_cliente": 0.0 if is_it else float(to_dec(ap["valor_total_cliente"])),
        "dia_vencimento_real": int(ap["dia_vencimento_real"] or 15),
        "comissao_pct": float(to_dec(ap.get("comissao_pct"))) if is_it else 0.0,
        "comissao_valor": float(to_dec(ap.get("comissao_valor"))) if is_it else 0.0,
        "comissao_recebida": False,
        "status_contrato": "Ativo"
    }
    r_new = supabase.table("seguros_apolices").insert(nova_ap).execute()
    if r_new.data:
        cid = r_new.data[0]["id"]
        if not is_it:
            tp_cob = "rastreador_total_boleto" if bool(ap["inclui_rastreador"]) else "so_seguro_controle"
            cron = gerar_cronograma_parcelas(
                vigencia_inicio=nova_vig_ini,
                qtd_parcelas=qtd_p,
                dia_vencimento=int(ap["dia_vencimento_real"] or 15),
                valor_seguro=float(to_dec(ap["valor_seguro_mensal"])),
                tipo_cobranca=tp_cob,
                valor_informado=float(to_dec(ap["valor_total_cliente"])) if bool(ap["inclui_rastreador"]) else 0.0,
                parcelas_extraidas=None,
                parcelas_pagas_manual=0
            )
            for cp in cron:
                cp["apolice_id"] = cid
            supabase.table("seguros_parcelas").insert(cron).execute()
        supabase.table("seguros_apolices").update({"status_contrato": "Renovada"}).eq("id", ap["id"]).execute()
        limpar_cache()
        return True
    return False

def _encerrar_para_nova_apolice(ap):
    """Opção 2: Encerra o ciclo antigo como Renovada/Concluída (preservando 100% do histórico) e pré-carrega Nova Apólice."""
    supabase.table("seguros_apolices").update({"status_contrato": "Renovada"}).eq("id", ap["id"]).execute()
    limpar_cache()
    resetar_formulario_cadastro(
        mensagem_sucesso=(
            f"Ciclo anterior de {ap['cliente_nome']} ({ap['veiculo_placa']}) encerrado como Renovada / Concluída "
            f"(histórico preservado). Envie o PDF novo ou preencha abaixo para iniciar o novo ciclo a partir da parcela 01."
        ),
        manter_cliente={
            "nome": ap.get("cliente_nome") or "",
            "cpf": ap.get("cliente_cpf") or "",
            "telefone": ap.get("cliente_telefone") or "",
            "endereco": ap.get("cliente_endereco") or "",
        }
    )

df_apolices, df_parcelas = carregar_dados()
hoje = date.today()

ids_boleto_ad = set()
df_ituran = pd.DataFrame()
if not df_apolices.empty:
    mask_ituran = df_apolices["seguradora"].apply(eh_ituran)
    df_ituran = df_apolices[mask_ituran].copy()
    mask_ad_boleto = (~mask_ituran) & (df_apolices["inclui_rastreador"] == True)
    ids_boleto_ad = set(df_apolices[mask_ad_boleto]["id"].tolist())

df_parcelas_ad = df_parcelas[df_parcelas["apolice_id"].isin(ids_boleto_ad)].copy() if not df_parcelas.empty else pd.DataFrame()

alertas_vencidos, alertas_hoje, alertas_2dias = [], [], []
if not df_parcelas_ad.empty and not df_apolices.empty:
    df_merge_alertas = df_parcelas_ad.merge(df_apolices, left_on="apolice_id", right_on="id", suffixes=("", "_ap"))
    for _, row in df_merge_alertas.iterrows():
        if row["repasse_seguradora_pago"]:
            continue
        diff = (parse_date_safe(row["data_vencimento"]) - hoje).days
        if diff < 0:
            alertas_vencidos.append(row)
        elif diff == 0:
            alertas_hoje.append(row)
        elif 1 <= diff <= 2:
            alertas_2dias.append(row)

lista_urgentes = alertas_vencidos + alertas_hoje + alertas_2dias
tem_urgencia_parcela = len(lista_urgentes) > 0

renovacoes_30d = []
if not df_apolices.empty:
    for _, ap_r in df_apolices.iterrows():
        if eh_renovada(ap_r):
            continue
        if (parse_date_safe(ap_r["vigencia_fim"]) - hoje).days <= 30:
            renovacoes_30d.append(ap_r)

if tem_urgencia_parcela and not st.session_state.get("toast_alerta_exibido"):
    st.session_state["toast_alerta_exibido"] = True
    st.toast(f"ATENÇÃO: {len(lista_urgentes)} parcela(s) de boleto AD vencida(s), vencendo hoje ou nos próximos 2 dias!")

# === FIM DA PARTE 1 ===
# ==============================================================================
# JANELAS SOBREPOSTAS (@st.dialog) — INCLUINDO CONFIRMAÇÃO DE RENOVAÇÃO
# ==============================================================================
@st.dialog("Renovação de Apólice — Confirmar", width="medium")
def modal_confirmar_renovacao(ap_id):
    if df_apolices.empty or ap_id not in df_apolices["id"].values:
        st.warning("Apólice não localizada.")
        return

    ap = df_apolices[df_apolices["id"] == ap_id].iloc[0]
    dt_fim = parse_date_safe(ap["vigencia_fim"])
    dias_rest = (dt_fim - hoje).days

    st.markdown(
        f"**Cliente:** {ap['cliente_nome']}  \n"
        f"**Veículo:** {ap['veiculo_modelo'] or 'Veículo'} • Placa `{ap['veiculo_placa']}` • {ap['seguradora']}"
    )

    if dias_rest > 0:
        st.warning(
            f"**Contrato ainda vigente** (vence em **{dt_fim.strftime('%d/%m/%Y')}**, faltam {dias_rest} dia(s)). "
            "Deseja encerrar este contrato e cadastrar uma nova apólice?"
        )
    elif dias_rest == 0:
        st.warning(
            f"**Contrato vence hoje** ({dt_fim.strftime('%d/%m/%Y')}). "
            "Deseja encerrar este contrato e cadastrar uma nova apólice?"
        )
    else:
        st.error(
            f"**Contrato vencido** em **{dt_fim.strftime('%d/%m/%Y')}** (há {abs(dias_rest)} dia(s)). "
            "Deseja encerrar este contrato e cadastrar uma nova apólice?"
        )

    st.caption(
        "Ao confirmar, esta apólice antiga será marcada como **Renovada / Concluída** (preservando todo o histórico pago) "
        "e os dados do cliente já ficarão prontos na aba **Nova Apólice** para você subir o PDF novo."
    )

    c_sim, c_nao = st.columns([2.4, 1.0])
    with c_sim:
        if st.button("Sim, encerrar e adicionar nova apólice", key=f"btn_conf_ren_op2_{ap_id}", type="primary", use_container_width=True):
            _encerrar_para_nova_apolice(ap)
            st.session_state["ren_flash_ok"] = (
                f"Contrato de {ap['cliente_nome']} ({ap['veiculo_placa']}) marcado como Renovada / Concluída. "
                "Vá na aba 'Nova Apólice' — os dados do cliente já estão preenchidos para você subir o novo PDF."
            )
            st.rerun()
    with c_nao:
        if st.button("Cancelar", key=f"btn_conf_ren_cancel_{ap_id}", use_container_width=True):
            st.rerun()

@st.dialog("Central de Alertas Urgentes — Boletos AD", width="large")
def modal_alertas_urgentes():
    st.caption("Parcelas de contratos com boleto na AD vencidas, vencendo hoje ou faltando até 2 dias")
    if not lista_urgentes:
        st.success("Nenhuma parcela urgente no momento. Todos os vencimentos próximos estão em dia.")
        return

    m1, m2, m3 = st.columns(3)
    m1.metric("Vencidas", f"{len(alertas_vencidos)}")
    m2.metric("Vencendo Hoje", f"{len(alertas_hoje)}")
    m3.metric("Faltam 1 a 2 dias", f"{len(alertas_2dias)}")

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    for item in sorted(lista_urgentes, key=lambda x: str(x["data_vencimento"])):
        dt_v = parse_date_safe(item["data_vencimento"])
        diff = (dt_v - hoje).days
        if diff < 0:
            pill = f'<span class="pill pill-danger">Vencido há {abs(diff)}d ({dt_v.strftime("%d/%m")})</span>'
        elif diff == 0:
            pill = f'<span class="pill pill-danger">VENCE HOJE ({dt_v.strftime("%d/%m")})</span>'
        else:
            pill = f'<span class="pill pill-warn">Falta(m) {diff} dia(s) ({dt_v.strftime("%d/%m")})</span>'

        c1, c2, c3 = st.columns([3.3, 2.2, 1.7])
        with c1:
            st.markdown(
                f"**{item['cliente_nome']}** (`{item['veiculo_placa']}`) • {item['seguradora']}<br>"
                f"<small>Parcela {int(item['numero_parcela']):02d}/{int(item['total_parcelas']):02d} • Repasse: {brl(item['valor_seguro_real'])} | Total: {brl(item['valor_total_cliente'])}</small>",
                unsafe_allow_html=True
            )
        with c2:
            st.markdown(pill, unsafe_allow_html=True)
        with c3:
            if st.button("Confirmar Pagamento", key=f"al_urg_pay_{item['id']}", type="primary", use_container_width=True):
                supabase.table("seguros_parcelas").update({
                    "cliente_pagou": True,
                    "data_pagamento_cliente": hoje.isoformat(),
                    "repasse_seguradora_pago": True,
                    "data_repasse_seguradora": hoje.isoformat()
                }).eq("id", item["id"]).execute()
                limpar_cache()
                st.rerun()
        st.markdown("<hr style='margin:6px 0; border:none; border-top:1px solid #FECDD3;'>", unsafe_allow_html=True)

@st.dialog("Detalhamento — Faturamento Mensal (Boletos AD)", width="large")
def modal_faturamento_mensal():
    mes_m = int(st.session_state.get("agenda_mes", hoje.month))
    ano_m = int(st.session_state.get("agenda_ano", hoje.year))
    st.caption(f"Cobranças com boleto na AD Rastreamento previstas para {MESES_PT[mes_m]}/{ano_m}")
    if df_parcelas_ad.empty or df_apolices.empty:
        st.info(f"Nenhum lançamento de boleto AD registrado para {MESES_PT[mes_m]}/{ano_m}.")
        return

    df_m = df_parcelas_ad[
        (df_parcelas_ad["dt_venc"].dt.month == mes_m) &
        (df_parcelas_ad["dt_venc"].dt.year == ano_m)
    ].merge(df_apolices, left_on="apolice_id", right_on="id", suffixes=("", "_ap")).sort_values("data_vencimento")

    tot_prev = soma_serie_brl(df_m["valor_total_cliente"])
    tot_rec = soma_serie_brl(df_m[df_m["cliente_pagou"]]["valor_total_cliente"])
    tot_ab = soma_serie_brl(df_m[~df_m["cliente_pagou"]]["valor_total_cliente"])

    m1, m2, m3 = st.columns(3)
    m1.metric("Previsto no Mês", brl(tot_prev))
    m2.metric("Já Recebido", brl(tot_rec))
    m3.metric("Em Aberto", brl(tot_ab))

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    if df_m.empty:
        st.info(f"Nenhuma parcela de boleto AD com vencimento em {MESES_PT[mes_m]}/{ano_m}.")
    else:
        tab = pd.DataFrame({
            "Cliente": df_m["cliente_nome"],
            "Placa": df_m["veiculo_placa"],
            "Seguradora": df_m["seguradora"],
            "Parcela": df_m.apply(lambda r: f"{int(r['numero_parcela']):02d}/{int(r['total_parcelas']):02d}", axis=1),
            "Vencimento": df_m["data_vencimento"].apply(lambda d: parse_date_safe(d).strftime("%d/%m/%Y")),
            "Seguro Líquido": df_m["valor_seguro_real"].apply(brl),
            "Rastreador AD": df_m["valor_rastreador"].apply(brl),
            "Total Boleto": df_m["valor_total_cliente"].apply(brl),
            "Situação": df_m["cliente_pagou"].apply(lambda p: "Quitado" if p else "Pendente")
        })
        st.dataframe(tab, use_container_width=True, hide_index=True)

@st.dialog("Detalhamento — Repasses em Aberto (Seguradoras)", width="large")
def modal_repasses_abertos():
    mes_m = int(st.session_state.get("agenda_mes", hoje.month))
    ano_m = int(st.session_state.get("agenda_ano", hoje.year))
    eh_mes_atual_m = (mes_m == hoje.month and ano_m == hoje.year)
    st.caption(f"Boletos líquidos de seguro sob gestão da AD pendentes • Calendário em {MESES_PT[mes_m]}/{ano_m}")
    if df_parcelas_ad.empty or df_apolices.empty:
        st.info("Nenhum repasse pendente no momento.")
        return

    opcoes_rep = [
        "Mês Selecionado no Calendário",
        "Urgentes (Vencidos / Hoje / 2 dias)",
        "Mês Atual + Vencidos",
        "Todos em Aberto"
    ]
    escopo = st.radio(
        "Escopo de visualização",
        opcoes_rep,
        index=1 if (eh_mes_atual_m and tem_urgencia_parcela) else 0,
        horizontal=True,
        key=f"rad_modal_rep_{ano_m}_{mes_m}"
    )
    df_r = df_parcelas_ad[~df_parcelas_ad["repasse_seguradora_pago"]].merge(
        df_apolices, left_on="apolice_id", right_on="id", suffixes=("", "_ap")
    ).sort_values("data_vencimento")

    if escopo == "Mês Selecionado no Calendário":
        df_r = df_r[(df_r["dt_venc"].dt.month == mes_m) & (df_r["dt_venc"].dt.year == ano_m)]
    elif escopo == "Urgentes (Vencidos / Hoje / 2 dias)":
        df_r = df_r[df_r["dt_venc"].dt.date <= (hoje + timedelta(days=2))]
    elif escopo == "Mês Atual + Vencidos":
        ultimo_dia_mes = date(hoje.year, hoje.month, calendar.monthrange(hoje.year, hoje.month)[1])
        df_r = df_r[df_r["dt_venc"].dt.date <= ultimo_dia_mes]

    tot_rep = soma_serie_brl(df_r["valor_seguro_real"])
    qtd_venc = int((df_r["dt_venc"].dt.date < hoje).sum()) if not df_r.empty else 0
    qtd_2d = int(((df_r["dt_venc"].dt.date >= hoje) & (df_r["dt_venc"].dt.date <= hoje + timedelta(days=2))).sum()) if not df_r.empty else 0

    r1, r2, r3 = st.columns(3)
    r1.metric("Líquido a Repassar", brl(tot_rep))
    r2.metric("Parcelas Vencidas", f"{qtd_venc}")
    r3.metric("Hoje ou Próximos 2 dias", f"{qtd_2d}")

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    if df_r.empty:
        st.success("Todos os repasses deste filtro estão liquidados.")
    else:
        for _, item in df_r.iterrows():
            dt_v = parse_date_safe(item["data_vencimento"])
            diff = (dt_v - hoje).days
            if diff < 0:
                st_txt = f'<span class="pill pill-danger">Vencido ({abs(diff)}d)</span>'
            elif diff == 0:
                st_txt = '<span class="pill pill-danger">Vence Hoje</span>'
            elif diff <= 2:
                st_txt = f'<span class="pill pill-warn">Falta(m) {diff} dia(s)</span>'
            else:
                st_txt = f'<span class="pill pill-success">{dt_v.strftime("%d/%m/%Y")}</span>'

            c_i, c_v, c_b = st.columns([3.2, 2.3, 1.7])
            with c_i:
                st.markdown(
                    f"**{item['cliente_nome']}** (`{item['veiculo_placa']}`) • {item['seguradora']}<br>"
                    f"<small>Parcela {int(item['numero_parcela']):02d}/{int(item['total_parcelas']):02d} • Total Boleto: {brl(item['valor_total_cliente'])}</small>",
                    unsafe_allow_html=True
                )
            with c_v:
                st.markdown(f"Líquido: **{brl(item['valor_seguro_real'])}**<br>{st_txt}", unsafe_allow_html=True)
            with c_b:
                if st.button("Confirmar Pagamento", key=f"mod_rep_btn_{item['id']}", type="primary", use_container_width=True):
                    supabase.table("seguros_parcelas").update({
                        "repasse_seguradora_pago": True,
                        "data_repasse_seguradora": hoje.isoformat(),
                        "cliente_pagou": True,
                        "data_pagamento_cliente": hoje.isoformat()
                    }).eq("id", item["id"]).execute()
                    limpar_cache()
                    st.rerun()
            st.markdown("<hr style='margin:6px 0; border:none; border-top:1px solid #DCE2EE;'>", unsafe_allow_html=True)

@st.dialog("Detalhamento — Receita Recorrente AD (Rastreador)", width="large")
def modal_receita_ad():
    st.caption("Contratos com mensalidade de rastreamento AD agregada ao seguro (Suhai e Outras)")
    if df_apolices.empty:
        st.info("Nenhuma apólice cadastrada.")
        return

    df_com_rastr = df_apolices[(df_apolices["inclui_rastreador"] == True) & (~df_apolices["seguradora"].apply(eh_ituran))]
    if df_com_rastr.empty:
        st.info("Nenhum contrato ativo com rastreador agregado no momento.")
        return

    mensal_rec = soma_serie_brl(df_com_rastr[~df_com_rastr.apply(eh_renovada, axis=1)]["valor_rastreador_mensal"])
    tot_ja_rec = soma_serie_brl(df_parcelas_ad[df_parcelas_ad["cliente_pagou"]]["valor_rastreador"]) if not df_parcelas_ad.empty else 0.0
    tot_contrato = soma_serie_brl(df_parcelas_ad["valor_rastreador"]) if not df_parcelas_ad.empty else 0.0

    a1, a2, a3 = st.columns(3)
    a1.metric("Recorrência Mensal AD", brl(mensal_rec))
    a2.metric("Já Recebido (Rastreador)", brl(tot_ja_rec))
    a3.metric("Total Previsto nos Contratos", brl(tot_contrato))

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    linhas = []
    for _, ap in df_com_rastr.iterrows():
        rs = calcular_resumo_apolice(ap, df_parcelas)
        linhas.append({
            "Cliente": ap["cliente_nome"],
            "Placa": ap["veiculo_placa"],
            "Seguradora": ap["seguradora"],
            "Status": "Renovada / Concluída" if eh_renovada(ap) else "Ativo",
            "Mensal Rastreador": brl(ap["valor_rastreador_mensal"]),
            "Parcelas Pagas": f"{rs['qtd_pagas']:02d}/{rs['tot_parc']:02d}",
            "Já Recebido AD": brl(rs["rastreador_recebido"]),
            "Previsto Total AD": brl(rs["rastreador_previsto"])
        })
    st.dataframe(pd.DataFrame(linhas), use_container_width=True, hide_index=True)

@st.dialog("Parceria Ituran Brasil — Vendas e Comissões", width="large")
def modal_ituran_comissoes():
    st.caption("Controle exclusivo das vendas de seguro Ituran Brasil (recebimento por comissão)")
    if df_ituran.empty:
        st.info("Nenhuma venda da Ituran Brasil cadastrada ainda. Selecione 'Ituran Brasil' na aba Nova Apólice.")
        return

    tot_vendido = soma_serie_brl(df_ituran["premio_total"])
    tot_com_geral = soma_serie_brl(df_ituran["comissao_valor"])
    tot_a_receber = soma_serie_brl(df_ituran[~df_ituran["comissao_recebida"].fillna(False)]["comissao_valor"])
    tot_recebida = soma_serie_brl(df_ituran[df_ituran["comissao_recebida"].fillna(False)]["comissao_valor"])

    i1, i2, i3, i4 = st.columns(4)
    i1.metric("Total Vendido Ituran", brl(tot_vendido))
    i2.metric("Comissão Total", brl(tot_com_geral))
    i3.metric("A Receber", brl(tot_a_receber))
    i4.metric("Já Recebida", brl(tot_recebida))

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    filt_it = st.radio("Filtrar vendas Ituran", ["Todas", "A Receber", "Recebidas"], horizontal=True, key="rad_modal_ituran")

    df_it_show = df_ituran.copy()
    if filt_it == "A Receber":
        df_it_show = df_it_show[~df_it_show["comissao_recebida"].fillna(False)]
    elif filt_it == "Recebidas":
        df_it_show = df_it_show[df_it_show["comissao_recebida"].fillna(False)]

    if df_it_show.empty:
        st.info("Nenhuma venda Ituran encontrada para este filtro.")
        return

    for _, row in df_it_show.iterrows():
        cob_limpa, franq_str = parse_cobertura_franquia(row)
        recebida = bool(row.get("comissao_recebida"))
        pill_st = '<span class="pill pill-success">Comissão Recebida</span>' if recebida else '<span class="pill pill-warn">A Receber</span>'
        pct_c = float(to_dec(row.get("comissao_pct")))
        val_seg = float(to_dec(row.get("premio_total")))
        val_com = float(to_dec(row.get("comissao_valor")))

        c_a, c_b, c_c = st.columns([3.0, 2.5, 1.7], vertical_alignment="center")
        with c_a:
            st.markdown(
                f"**{row['cliente_nome']}** &nbsp; `{row['veiculo_placa']}`<br>"
                f"<small>Veículo: **{row['veiculo_modelo'] or 'N/I'}** • Franquia: **{franq_str}**</small>",
                unsafe_allow_html=True
            )
        with c_b:
            st.markdown(
                f"Seguro: **{brl(val_seg)}** • Comissão: **{pct_c:.2f}%**<br>"
                f"Valor a Receber: <b style='color:#0284C7;'>{brl(val_com)}</b> &nbsp;{pill_st}",
                unsafe_allow_html=True
            )
        with c_c:
            if recebida:
                if st.button("Estornar", key=f"it_unrec_{row['id']}", use_container_width=True):
                    supabase.table("seguros_apolices").update({"comissao_recebida": False}).eq("id", row["id"]).execute()
                    limpar_cache()
                    st.rerun()
            else:
                if st.button("Marcar Recebida", key=f"it_rec_{row['id']}", type="primary", use_container_width=True):
                    supabase.table("seguros_apolices").update({"comissao_recebida": True}).eq("id", row["id"]).execute()
                    limpar_cache()
                    st.rerun()

        with st.expander(f"Detalhes completos — {row['cliente_nome']} ({row['veiculo_placa']})"):
            st.markdown(
                f"**CPF / CNPJ:** {row['cliente_cpf'] or '-'}  |  **Telefone:** {row['cliente_telefone'] or '-'}  \n"
                f"**Apólice:** {row['numero_apolice'] or 'N/I'}  |  **Proposta:** {row['numero_proposta'] or 'N/I'}  \n"
                f"**Cobertura:** {cob_limpa or '-'}  |  **Franquia:** {franq_str}  \n"
                f"**Vigência:** {parse_date_safe(row['vigencia_inicio']).strftime('%d/%m/%Y')} a {parse_date_safe(row['vigencia_fim']).strftime('%d/%m/%Y')}  \n"
                f"**Valor Total do Seguro:** {brl(val_seg)}  |  **Percentual:** {pct_c:.2f}%  |  **Comissão AD:** **{brl(val_com)}**"
            )
            e1, e2, e3 = st.columns([1.4, 1.2, 1.4])
            with e1:
                novo_v_seg = st.number_input("Valor Total Seguro (R$)", min_value=0.0, value=val_seg, step=0.01, format="%.2f", key=f"it_ed_seg_{row['id']}")
            with e2:
                nova_pct = st.number_input("Comissão (%)", min_value=0.0, max_value=100.0, value=pct_c, step=0.5, format="%.2f", key=f"it_ed_pct_{row['id']}")
            with e3:
                novo_v_com = mult_pct_brl(novo_v_seg, nova_pct)
                st.markdown(f"<div style='padding-top:26px; font-weight:800; color:#0284C7;'>Novo a receber: {brl(novo_v_com)}</div>", unsafe_allow_html=True)
            if st.button("Salvar Ajuste Ituran", key=f"it_save_ed_{row['id']}", use_container_width=True):
                supabase.table("seguros_apolices").update({
                    "premio_total": float(to_dec(novo_v_seg)),
                    "comissao_pct": float(to_dec(nova_pct)),
                    "comissao_valor": novo_v_com
                }).eq("id", row["id"]).execute()
                limpar_cache()
                st.rerun()
        st.markdown("<hr style='margin:6px 0; border:none; border-top:1px solid #DCE2EE;'>", unsafe_allow_html=True)

@st.dialog("Renovações Próximas — Vigências de 12 Meses", width="large")
def modal_renovacoes_proximas():
    mes_m = int(st.session_state.get("agenda_mes", hoje.month))
    ano_m = int(st.session_state.get("agenda_ano", hoje.year))
    eh_mes_atual_m = (mes_m == hoje.month and ano_m == hoje.year)

    if eh_mes_atual_m:
        lista_ren_m = renovacoes_30d
        st.caption("Apólices vencidas ou a vencer nos próximos 30 dias (clique em Renovar... para encerrar e cadastrar a nova)")
        msg_vazio = "Nenhuma apólice com vigência vencendo nos próximos 30 dias."
    else:
        lista_ren_m = []
        if not df_apolices.empty:
            for _, ap_r in df_apolices.iterrows():
                if eh_renovada(ap_r):
                    continue
                dt_f = parse_date_safe(ap_r["vigencia_fim"])
                if dt_f.month == mes_m and dt_f.year == ano_m:
                    lista_ren_m.append(ap_r)
        st.caption(f"Apólices com vigência encerrando em {MESES_PT[mes_m]}/{ano_m} (clique em Renovar... para encerrar e cadastrar a nova)")
        msg_vazio = f"Nenhuma apólice com vencimento de vigência em {MESES_PT[mes_m]}/{ano_m}."

    if not lista_ren_m:
        st.success(msg_vazio)
        return

    for ap in sorted(lista_ren_m, key=lambda x: str(x["vigencia_fim"])):
        dt_fim = parse_date_safe(ap["vigencia_fim"])
        dias = (dt_fim - hoje).days
        if dias < 0:
            pill = f'<span class="pill pill-danger">Vigência Vencida há {abs(dias)}d</span>'
        elif dias == 0:
            pill = '<span class="pill pill-danger">Vigência Vence Hoje</span>'
        else:
            pill = f'<span class="pill pill-warn">Vence em {dias} dia(s) ({dt_fim.strftime("%d/%m/%Y")})</span>'

        is_it = eh_ituran(ap["seguradora"])
        sub_val = f"Seguro: {brl(ap['premio_total'])} (Comissão {float(to_dec(ap.get('comissao_pct'))):.1f}%)" if is_it else f"Mensalidade: {brl(ap['valor_total_cliente'])}"

        c1, c2, c3 = st.columns([3.3, 2.2, 1.5])
        with c1:
            st.markdown(
                f"**{ap['cliente_nome']}** (`{ap['veiculo_placa']}`) • {ap['seguradora']}<br>"
                f"<small>{ap['veiculo_modelo'] or 'Veículo'} • {sub_val}</small>",
                unsafe_allow_html=True
            )
        with c2:
            st.markdown(pill, unsafe_allow_html=True)
        with c3:
            if st.button("Renovar...", key=f"mod_ren_fast_{ap['id']}", type="primary", use_container_width=True):
                st.session_state["abrir_modal_renovacao_id"] = ap["id"]
                st.rerun()
        st.markdown("<hr style='margin:6px 0; border:none; border-top:1px solid #DCE2EE;'>", unsafe_allow_html=True)

@st.dialog("Demonstrativo Acumulado por Cliente", width="large")
def modal_demonstrativo_clientes():
    st.caption("Posição consolidada por modalidade: Boleto AD com Rastreador, Somente Seguro (Controle) ou Ituran (Comissão)")
    if df_apolices.empty:
        st.info("Nenhuma apólice cadastrada.")
        return

    filt_mod = st.radio(
        "Filtrar por modalidade",
        ["Todos os Clientes", "Boleto AD + Rastreador", "Somente Seguro (Controle)", "Ituran (Comissão)"],
        horizontal=True,
        key="rad_demo_mod"
    )
    df_base = df_apolices.copy()
    if filt_mod == "Boleto AD + Rastreador":
        df_base = df_base[(~df_base["seguradora"].apply(eh_ituran)) & (df_base["inclui_rastreador"] == True)]
    elif filt_mod == "Somente Seguro (Controle)":
        df_base = df_base[(~df_base["seguradora"].apply(eh_ituran)) & (df_base["inclui_rastreador"] == False)]
    elif filt_mod == "Ituran (Comissão)":
        df_base = df_base[df_base["seguradora"].apply(eh_ituran)]

    linhas = []
    tot_rec, tot_rep, tot_rastr, tot_it_com = 0.0, 0.0, 0.0, 0.0
    for _, ap_r in df_base.iterrows():
        _, franq_s = parse_cobertura_franquia(ap_r)
        st_ciclo = "Renovada / Concluída" if eh_renovada(ap_r) else "Ativo"
        if eh_ituran(ap_r["seguradora"]):
            v_com = float(to_dec(ap_r.get("comissao_valor")))
            tot_it_com = soma_brl(tot_it_com, v_com)
            linhas.append({
                "Cliente": ap_r["cliente_nome"],
                "Placa": ap_r["veiculo_placa"],
                "Seguradora": ap_r["seguradora"],
                "Ciclo": st_ciclo,
                "Modalidade": "Ituran (Comissão)",
                "Franquia": franq_s,
                "Andamento": "Recebida" if ap_r.get("comissao_recebida") else "A Receber",
                "Recebido AD / Boleto": "-",
                "Repassado Seguradora": "-",
                "Receita AD / Comissão": brl(v_com)
            })
        elif bool(ap_r["inclui_rastreador"]):
            rs = calcular_resumo_apolice(ap_r, df_parcelas)
            tot_rec = soma_brl(tot_rec, rs["recebido_cliente"])
            tot_rep = soma_brl(tot_rep, rs["repassado_seg"])
            tot_rastr = soma_brl(tot_rastr, rs["rastreador_recebido"])
            linhas.append({
                "Cliente": ap_r["cliente_nome"],
                "Placa": ap_r["veiculo_placa"],
                "Seguradora": ap_r["seguradora"],
                "Ciclo": st_ciclo,
                "Modalidade": "Boleto AD + Rastreador",
                "Franquia": franq_s,
                "Andamento": f"{rs['qtd_pagas']:02d}/{rs['tot_parc']:02d}",
                "Recebido AD / Boleto": brl(rs["recebido_cliente"]),
                "Repassado Seguradora": brl(rs["repassado_seg"]),
                "Receita AD / Comissão": brl(rs["rastreador_recebido"])
            })
        else:
            rs = calcular_resumo_apolice(ap_r, df_parcelas)
            linhas.append({
                "Cliente": ap_r["cliente_nome"],
                "Placa": ap_r["veiculo_placa"],
                "Seguradora": ap_r["seguradora"],
                "Ciclo": st_ciclo,
                "Modalidade": "Somente Seguro (Controle)",
                "Franquia": franq_s,
                "Andamento": f"{rs['qtd_pagas']:02d}/{rs['tot_parc']:02d} (Direto)",
                "Recebido AD / Boleto": "Pago à Seguradora",
                "Repassado Seguradora": "Controle Interno",
                "Receita AD / Comissão": brl(0.0)
            })

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Recebido Boletos AD", brl(tot_rec))
    m2.metric("Repassado Seguradoras", brl(tot_rep))
    m3.metric("Rastreador AD Recebido", brl(tot_rastr))
    m4.metric("Comissões Ituran", brl(tot_it_com))

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    if linhas:
        st.dataframe(pd.DataFrame(linhas), use_container_width=True, hide_index=True)
    else:
        st.info("Nenhum cliente encontrado para esta modalidade.")

@st.dialog("Painel do Cliente — Veículos, Ciclos e Prontuário", width="large")
def modal_cliente_completo(ap_id):
    if df_apolices.empty or ap_id not in df_apolices["id"].values:
        st.warning("Apólice não localizada.")
        return

    ap_inicial = df_apolices[df_apolices["id"] == ap_id].iloc[0]
    cpf_dig = limpar_cpf(ap_inicial.get("cliente_cpf"))
    placa_ini = str(ap_inicial.get("veiculo_placa") or "").strip().upper()

    ap_id_ativo = ap_id
    if cpf_dig:
        mesmo_grupo = df_apolices[df_apolices["cliente_cpf"].apply(limpar_cpf) == cpf_dig].copy()
        titulo_grupo = f"Cliente com {len(mesmo_grupo)} contrato(s)/ciclo(s) neste CPF ({ap_inicial['cliente_cpf']}) — selecione abaixo:"
    elif placa_ini:
        mesmo_grupo = df_apolices[df_apolices["veiculo_placa"].fillna("").str.strip().str.upper() == placa_ini].copy()
        titulo_grupo = f"Veículo {placa_ini} com {len(mesmo_grupo)} ciclo(s) registrado(s) — selecione abaixo:"
    else:
        mesmo_grupo = pd.DataFrame()
        titulo_grupo = ""

    if len(mesmo_grupo) > 1:
        mesmo_grupo["_ord_ren"] = mesmo_grupo.apply(lambda r: 1 if eh_renovada(r) else 0, axis=1)
        mesmo_grupo = mesmo_grupo.sort_values(["_ord_ren", "vigencia_fim"], ascending=[True, False])
        st.markdown(f'<div class="cpf-multi-bar">{titulo_grupo}</div>', unsafe_allow_html=True)
        opcoes_veic = {}
        for _, v_row in mesmo_grupo.iterrows():
            ini_y = parse_date_safe(v_row["vigencia_inicio"]).year
            fim_y = parse_date_safe(v_row["vigencia_fim"]).year
            st_tag = "Renovada / Concluída" if eh_renovada(v_row) else "Ativo"
            opcoes_veic[v_row["id"]] = f"{v_row['veiculo_placa']} • {ini_y}-{fim_y} ({st_tag}) • {v_row['seguradora']}"
        ids_v = list(opcoes_veic.keys())
        idx_v = ids_v.index(ap_id) if ap_id in ids_v else 0
        ap_id_ativo = st.radio(
            "Contratos / Ciclos",
            ids_v,
            index=idx_v,
            format_func=lambda vid: opcoes_veic[vid],
            horizontal=True,
            key=f"sw_cpf_veic_{ap_id}",
            label_visibility="collapsed"
        )

    ap_sel = df_apolices[df_apolices["id"] == ap_id_ativo].iloc[0]
    cob_limpa, franq_str = parse_cobertura_franquia(ap_sel)
    is_it = eh_ituran(ap_sel["seguradora"])
    e_boleto_ad = (not is_it) and bool(ap_sel["inclui_rastreador"])
    esta_renovada = eh_renovada(ap_sel)
    parc_sel = df_parcelas[df_parcelas["apolice_id"] == ap_id_ativo].sort_values(["data_vencimento", "numero_parcela"]) if not df_parcelas.empty else pd.DataFrame()
    res_ficha = calcular_resumo_apolice(ap_sel, df_parcelas)

    if is_it:
        tag_mod = '<span class="pill pill-info">Parceria Ituran • Comissão</span>'
    elif e_boleto_ad:
        tag_mod = '<span class="pill pill-parcela">Boleto AD + Rastreador</span>'
    else:
        tag_mod = '<span class="pill pill-success">Somente Seguro • Controle</span>'

    tag_ciclo = (
        '<span class="pill pill-concluida">Renovada / Concluída</span>'
        if esta_renovada
        else '<span class="pill pill-success">Ciclo Ativo</span>'
    )

    st.markdown(f"""
    <div class="sec-header sec-header-crimson" style="margin-top:0;">
        <div>
            <div class="sec-title">{ap_sel['cliente_nome']} &nbsp;{tag_ciclo} &nbsp;{tag_mod}</div>
            <div class="sec-sub">{ap_sel['veiculo_modelo'] or 'Veículo'} • Placa {ap_sel['veiculo_placa']} • {ap_sel['seguradora']} • Franquia: <b>{franq_str}</b></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if esta_renovada:
        st.info("Ciclo anterior encerrado (Renovada / Concluída). O histórico financeiro está preservado para consulta; use o seletor acima para abrir o ciclo Ativo.")

    if is_it:
        val_seg_it = float(to_dec(ap_sel.get("premio_total")))
        pct_com_it = float(to_dec(ap_sel.get("comissao_pct")))
        val_com_it = float(to_dec(ap_sel.get("comissao_valor")))
        rec_it = bool(ap_sel.get("comissao_recebida"))

        st.markdown(f"""
        <div class="strip-acumulado">
            <div><div class="strip-item-label">Valor Total do Seguro</div><div class="strip-item-val" style="color:#6D1B9E;">{brl(val_seg_it)}</div></div>
            <div><div class="strip-item-label">Veículo / Placa</div><div class="strip-item-val">{ap_sel['veiculo_placa']}</div></div>
            <div><div class="strip-item-label">Porcentagem Comissão</div><div class="strip-item-val">{pct_com_it:.2f}%</div></div>
            <div><div class="strip-item-label">Valor a Receber (AD)</div><div class="strip-item-val" style="color:#0284C7;">{brl(val_com_it)}</div></div>
            <div><div class="strip-item-label">Status Comissão</div><div class="strip-item-val" style="color:{'#047857' if rec_it else '#D97706'};">{'Recebida' if rec_it else 'A Receber'}</div></div>
        </div>
        """, unsafe_allow_html=True)

        bi1, bi2 = st.columns(2)
        with bi1:
            if rec_it:
                if st.button("Estornar Recebimento da Comissão", key=f"mc_it_unrec_{ap_id_ativo}", use_container_width=True):
                    supabase.table("seguros_apolices").update({"comissao_recebida": False}).eq("id", ap_id_ativo).execute()
                    limpar_cache()
                    st.rerun()
            else:
                if st.button(f"Confirmar Recebimento da Comissão ({brl(val_com_it)})", key=f"mc_it_rec_{ap_id_ativo}", type="primary", use_container_width=True):
                    supabase.table("seguros_apolices").update({"comissao_recebida": True}).eq("id", ap_id_ativo).execute()
                    limpar_cache()
                    st.rerun()
        with bi2:
            if st.button("+ Adicionar outra apólice para este mesmo cliente", key=f"mc_add_outro_{ap_id_ativo}", use_container_width=True):
                resetar_formulario_cadastro(
                    mensagem_sucesso=f"Dados de {ap_sel['cliente_nome']} carregados. Vá para a aba Nova Apólice e envie o PDF do próximo veículo.",
                    manter_cliente={
                        "nome": ap_sel["cliente_nome"] or "",
                        "cpf": ap_sel["cliente_cpf"] or "",
                        "telefone": ap_sel["cliente_telefone"] or "",
                        "endereco": ap_sel["cliente_endereco"] or "",
                    }
                )
                st.rerun()

        st.markdown("<hr style='margin:12px 0; border:none; border-top:1px solid #DCE2EE;'>", unsafe_allow_html=True)
        d1, d2, d3 = st.columns(3)
        with d1:
            st.markdown(
                f"**CPF / CNPJ:** {ap_sel['cliente_cpf'] or '-'}  \n"
                f"**Telefone:** {ap_sel['cliente_telefone'] or '-'}  \n"
                f"**Endereço:** {ap_sel['cliente_endereco'] or '-'}"
            )
        with d2:
            st.markdown(
                f"**Veículo:** {ap_sel['veiculo_modelo'] or '-'}  \n"
                f"**Placa:** `{ap_sel['veiculo_placa']}` | **Chassi:** `{ap_sel['veiculo_chassi'] or '-'}`  \n"
                f"**Franquia:** **{franq_str}**"
            )
        with d3:
            st.markdown(
                f"**Apólice:** {ap_sel['numero_apolice'] or 'N/I'} | **Proposta:** {ap_sel['numero_proposta'] or 'N/I'}  \n"
                f"**Cobertura:** {cob_limpa or '-'}  \n"
                f"**Vigência:** {parse_date_safe(ap_sel['vigencia_inicio']).strftime('%d/%m/%Y')} a {parse_date_safe(ap_sel['vigencia_fim']).strftime('%d/%m/%Y')}"
            )

        with st.expander("Editar Comissão / Franquia / Excluir Venda Ituran"):
            ei1, ei2, ei3 = st.columns(3)
            with ei1:
                ed_it_seg = st.number_input("Valor Total do Seguro (R$)", min_value=0.0, value=val_seg_it, step=0.01, format="%.2f", key=f"mc_it_vseg_{ap_id_ativo}")
            with ei2:
                ed_it_pct = st.number_input("Comissão (%)", min_value=0.0, max_value=100.0, value=pct_com_it, step=0.5, format="%.2f", key=f"mc_it_vpct_{ap_id_ativo}")
            with ei3:
                ed_it_fr = st.text_input("Franquia (ou N/A)", value=franq_str, key=f"mc_it_vfr_{ap_id_ativo}")
            c_sv, c_dl = st.columns(2)
            with c_sv:
                if st.button("Salvar Alterações Ituran", key=f"mc_it_save_{ap_id_ativo}", type="primary", use_container_width=True):
                    supabase.table("seguros_apolices").update({
                        "premio_total": float(to_dec(ed_it_seg)),
                        "comissao_pct": float(to_dec(ed_it_pct)),
                        "comissao_valor": mult_pct_brl(ed_it_seg, ed_it_pct),
                        "cobertura_tipo": pack_cobertura_franquia(cob_limpa, ed_it_fr)
                    }).eq("id", ap_id_ativo).execute()
                    limpar_cache()
                    st.rerun()
            with c_dl:
                if st.button("Excluir Venda Ituran", key=f"mc_it_del_{ap_id_ativo}", use_container_width=True):
                    supabase.table("seguros_apolices").delete().eq("id", ap_id_ativo).execute()
                    limpar_cache()
                    st.rerun()
        return

    if e_boleto_ad:
        st.markdown(f"""
        <div class="strip-acumulado">
            <div><div class="strip-item-label">Em Andamento</div><div class="strip-item-val">{res_ficha['qtd_pagas']:02d}/{res_ficha['tot_parc']:02d} pagas</div></div>
            <div><div class="strip-item-label">Já Recebido Cliente</div><div class="strip-item-val" style="color:#6D1B9E;">{brl(res_ficha['recebido_cliente'])}</div></div>
            <div><div class="strip-item-label">Repassado Seguradora</div><div class="strip-item-val">{brl(res_ficha['repassado_seg'])}</div></div>
            <div><div class="strip-item-label">Receita AD (Rastreador)</div><div class="strip-item-val" style="color:#047857;">{brl(res_ficha['rastreador_recebido'])}</div></div>
            <div><div class="strip-item-label">Saldo Restante</div><div class="strip-item-val" style="color:#D97706;">{brl(res_ficha['falta_receber'])}</div></div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="strip-acumulado">
            <div><div class="strip-item-label">Modalidade</div><div class="strip-item-val" style="color:#047857;">Somente Seguro (Controle Interno)</div></div>
            <div><div class="strip-item-label">Pagamento</div><div class="strip-item-val">Direto para {ap_sel['seguradora']}</div></div>
            <div><div class="strip-item-label">Parcelas Registradas</div><div class="strip-item-val">{res_ficha['tot_parc']:02d}x de {brl(ap_sel['valor_seguro_mensal'])}</div></div>
            <div><div class="strip-item-label">Franquia</div><div class="strip-item-val">{franq_str}</div></div>
        </div>
        """, unsafe_allow_html=True)

    mtab_abertas, mtab_quitadas, mtab_corrigir, mtab_dados = st.tabs([
        "Vencimentos em Aberto",
        "Parcelas Quitadas",
        "Corrigir Parcelas",
        "Dados da Apólice & Gestão"
    ])

    with mtab_abertas:
        if not e_boleto_ad:
            st.info(f"Contrato Somente Seguro (sem rastreador): as parcelas abaixo são apenas para acompanhamento interno — o pagamento é feito diretamente pelo cliente à {ap_sel['seguradora']}.")
        if parc_sel.empty:
            st.info("Nenhuma parcela vinculada.")
        else:
            df_ab = parc_sel[~parc_sel["repasse_seguradora_pago"]]
            if df_ab.empty:
                st.success("Todas as parcelas desta apólice estão marcadas como quitadas.")
            else:
                for _, p in df_ab.iterrows():
                    dt_p = parse_date_safe(p["data_vencimento"])
                    st_lbl = status_vencimento_texto(dt_p, False)
                    urg = e_boleto_ad and eh_parcela_urgente(dt_p, False)
                    pill_cls = "pill-danger" if urg else "pill-parcela"
                    c1, c2, c3, c4 = st.columns([1.3, 1.9, 3.2, 1.8])
                    with c1:
                        st.markdown(f"<span class='pill {pill_cls}'>Parc. {int(p['numero_parcela']):02d}/{int(p['total_parcelas']):02d}</span>", unsafe_allow_html=True)
                    with c2:
                        cor_dt = "#D41136" if urg else "#181D2B"
                        st.markdown(f"<span style='color:{cor_dt}; font-weight:800;'>{dt_p.strftime('%d/%m/%Y')}</span><br><small style='color:{cor_dt};'>{st_lbl}</small>", unsafe_allow_html=True)
                    with c3:
                        if e_boleto_ad:
                            st.markdown(
                                f"Total: **{brl(p['valor_total_cliente'])}**<br>"
                                f"<small>Repasse {ap_sel['seguradora']}: {brl(p['valor_seguro_real'])} | AD: {brl(p['valor_rastreador'])}</small>",
                                unsafe_allow_html=True
                            )
                        else:
                            st.markdown(
                                f"Parcela Seguradora: **{brl(p['valor_seguro_real'])}**<br>"
                                f"<small>Direto para {ap_sel['seguradora']} (Sem caixa AD)</small>",
                                unsafe_allow_html=True
                            )
                    with c4:
                        lbl_btn = "Confirmar Pagamento" if e_boleto_ad else "Marcar Paga"
                        if st.button(lbl_btn, key=f"mod_cli_pay_{p['id']}", type="primary" if e_boleto_ad else "secondary", use_container_width=True):
                            supabase.table("seguros_parcelas").update({
                                "cliente_pagou": True,
                                "data_pagamento_cliente": hoje.isoformat(),
                                "repasse_seguradora_pago": True,
                                "data_repasse_seguradora": hoje.isoformat()
                            }).eq("id", p["id"]).execute()
                            limpar_cache()
                            st.rerun()
                    st.markdown("<hr style='margin:6px 0; border:none; border-top:1px solid #DCE2EE;'>", unsafe_allow_html=True)

    with mtab_quitadas:
        if parc_sel.empty:
            st.info("Nenhuma parcela vinculada.")
        else:
            df_qt = parc_sel[parc_sel["repasse_seguradora_pago"]]
            if df_qt.empty:
                st.info("Ainda não existem parcelas quitadas para este contrato.")
            else:
                for _, p in df_qt.iterrows():
                    dt_p = parse_date_safe(p["data_vencimento"])
                    c1, c2, c3, c4 = st.columns([1.3, 1.8, 3.3, 1.6])
                    with c1:
                        st.markdown(f"<span class='pill pill-success'>Parc. {int(p['numero_parcela']):02d}/{int(p['total_parcelas']):02d}</span>", unsafe_allow_html=True)
                    with c2:
                        st.markdown(f"**{dt_p.strftime('%d/%m/%Y')}**<br><small>Liquidada</small>", unsafe_allow_html=True)
                    with c3:
                        st.markdown(
                            f"Total: **{brl(p['valor_total_cliente'])}**<br>"
                            f"<small>Seguradora: {brl(p['valor_seguro_real'])} | Rastreador AD: {brl(p['valor_rastreador'])}</small>",
                            unsafe_allow_html=True
                        )
                    with c4:
                        if st.button("Estornar", key=f"mod_cli_unpay_{p['id']}", use_container_width=True):
                            supabase.table("seguros_parcelas").update({
                                "cliente_pagou": False,
                                "data_pagamento_cliente": None,
                                "repasse_seguradora_pago": False,
                                "data_repasse_seguradora": None
                            }).eq("id", p["id"]).execute()
                            limpar_cache()
                            st.rerun()
                    st.markdown("<hr style='margin:6px 0; border:none; border-top:1px solid #DCE2EE;'>", unsafe_allow_html=True)

    with mtab_corrigir:
        st.caption("Aqui aparecem todas as parcelas (em aberto e já quitadas). Corrija datas, valores ou marque/desmarque Quitada diretamente na tabela e clique em Salvar.")
        parc_ver = int(st.session_state.get(f"parc_ver_{ap_id_ativo}", 0))
        if not parc_sel.empty:
            df_edit_base = pd.DataFrame({
                "id": parc_sel["id"].tolist(),
                "numero_parcela": [int(x) for x in parc_sel["numero_parcela"]],
                "data_vencimento": [parse_date_safe(x) for x in parc_sel["data_vencimento"]],
                "valor_seguro_real": [float(to_dec(x)) for x in parc_sel["valor_seguro_real"]],
                "valor_rastreador": [float(to_dec(x)) for x in parc_sel["valor_rastreador"]],
                "valor_total_cliente": [float(to_dec(x)) for x in parc_sel["valor_total_cliente"]],
                "cliente_pagou": [bool(x) for x in parc_sel["cliente_pagou"]],
            })

            regra_recalc = st.radio(
                "Regra ao salvar correções",
                [
                    "Recalcular Total (Seguro + Rastreador)",
                    "Manter Total do Boleto (Rastreador = Total - Seguro)",
                    "Salvar exatamente os 3 valores digitados"
                ],
                horizontal=True,
                key=f"regra_ed_parc_{ap_id_ativo}"
            )

            df_editado = st.data_editor(
                df_edit_base,
                key=f"editor_parc_{ap_id_ativo}_{parc_ver}",
                use_container_width=True,
                hide_index=True,
                column_config={
                    "id": None,
                    "numero_parcela": st.column_config.NumberColumn("Parc.", min_value=1, max_value=36, step=1, format="%d"),
                    "data_vencimento": st.column_config.DateColumn("Vencimento", format="DD/MM/YYYY"),
                    "valor_seguro_real": st.column_config.NumberColumn("Seguro (R$)", min_value=0.0, step=0.01, format="%.2f"),
                    "valor_rastreador": st.column_config.NumberColumn("Rastreador AD (R$)", min_value=0.0, step=0.01, format="%.2f"),
                    "valor_total_cliente": st.column_config.NumberColumn("Total Boleto (R$)", min_value=0.0, step=0.01, format="%.2f"),
                    "cliente_pagou": st.column_config.CheckboxColumn("Quitada"),
                }
            )

            if st.button("Salvar Correções das Parcelas", key=f"btn_save_parc_{ap_id_ativo}", type="primary", use_container_width=True):
                tot_n = len(df_editado)
                for _, row_e in df_editado.iterrows():
                    v_seg = float(to_dec(row_e["valor_seguro_real"]))
                    v_rastr = float(to_dec(row_e["valor_rastreador"]))
                    v_tot = float(to_dec(row_e["valor_total_cliente"]))

                    if regra_recalc == "Recalcular Total (Seguro + Rastreador)":
                        v_tot = soma_brl(v_seg, v_rastr)
                    elif regra_recalc == "Manter Total do Boleto (Rastreador = Total - Seguro)":
                        v_rastr = sub_brl(v_tot, v_seg, nao_negativo=True)

                    dt_iso = parse_date_safe(row_e["data_vencimento"]).isoformat()
                    pago = bool(row_e["cliente_pagou"])
                    supabase.table("seguros_parcelas").update({
                        "numero_parcela": int(row_e["numero_parcela"]),
                        "total_parcelas": tot_n,
                        "data_vencimento": dt_iso,
                        "valor_seguro_real": v_seg,
                        "valor_rastreador": v_rastr,
                        "valor_total_cliente": v_tot,
                        "cliente_pagou": pago,
                        "data_pagamento_cliente": dt_iso if pago else None,
                        "repasse_seguradora_pago": pago,
                        "data_repasse_seguradora": dt_iso if pago else None,
                    }).eq("id", row_e["id"]).execute()

                st.session_state[f"parc_ver_{ap_id_ativo}"] = parc_ver + 1
                limpar_cache()
                st.success("Parcelas atualizadas com valores exatos.")
                st.rerun()

        with st.expander("Adicionar Parcela Faltante"):
            prox_num = (int(parc_sel["numero_parcela"].max()) + 1) if not parc_sel.empty else 1
            ad1, ad2, ad3, ad4 = st.columns(4)
            with ad1:
                add_num = st.number_input("Nº Parcela", min_value=1, max_value=36, value=prox_num, step=1, key=f"add_n_{ap_id_ativo}_{parc_ver}")
            with ad2:
                add_dt = st.date_input("Data Vencimento", value=hoje, key=f"add_dt_{ap_id_ativo}_{parc_ver}")
            with ad3:
                add_seg = st.number_input("Seguro (R$)", min_value=0.0, value=float(to_dec(ap_sel["valor_seguro_mensal"])), step=0.01, format="%.2f", key=f"add_seg_{ap_id_ativo}_{parc_ver}")
            with ad4:
                add_tot = st.number_input("Total Boleto (R$)", min_value=0.0, value=float(to_dec(ap_sel["valor_total_cliente"])), step=0.01, format="%.2f", key=f"add_tot_{ap_id_ativo}_{parc_ver}")
            add_rastr_calc = sub_brl(add_tot, add_seg, nao_negativo=True)
            add_paga = st.checkbox(f"Marcar como já quitada (Rastreador AD: {brl(add_rastr_calc)})", value=False, key=f"add_pg_{ap_id_ativo}_{parc_ver}")
            if st.button("Inserir Parcela no Cronograma", key=f"btn_add_p_{ap_id_ativo}_{parc_ver}", use_container_width=True):
                novo_tot_p = len(parc_sel) + 1
                dt_ins = add_dt.isoformat()
                supabase.table("seguros_parcelas").insert({
                    "apolice_id": ap_id_ativo,
                    "numero_parcela": int(add_num),
                    "total_parcelas": novo_tot_p,
                    "data_vencimento": dt_ins,
                    "valor_seguro_real": float(to_dec(add_seg)),
                    "valor_rastreador": add_rastr_calc,
                    "valor_total_cliente": float(to_dec(add_tot)),
                    "cliente_pagou": bool(add_paga),
                    "data_pagamento_cliente": dt_ins if add_paga else None,
                    "repasse_seguradora_pago": bool(add_paga),
                    "data_repasse_seguradora": dt_ins if add_paga else None,
                }).execute()
                supabase.table("seguros_parcelas").update({"total_parcelas": novo_tot_p}).eq("apolice_id", ap_id_ativo).execute()
                supabase.table("seguros_apolices").update({"qtd_parcelas": novo_tot_p}).eq("id", ap_id_ativo).execute()
                st.session_state[f"parc_ver_{ap_id_ativo}"] = parc_ver + 1
                limpar_cache()
                st.rerun()

        if not parc_sel.empty:
            with st.expander("Excluir Parcela do Cronograma"):
                st.caption("Use esta opção se alguma mensalidade foi lançada a mais ou duplicada por engano.")
                opcoes_del_p = {}
                for _, p_del in parc_sel.iterrows():
                    dt_d = parse_date_safe(p_del["data_vencimento"]).strftime("%d/%m/%Y")
                    st_d = "Quitada" if bool(p_del["cliente_pagou"]) else "Em Aberto"
                    opcoes_del_p[p_del["id"]] = (
                        f"Parc. {int(p_del['numero_parcela']):02d}/{int(p_del['total_parcelas']):02d} • "
                        f"Venc. {dt_d} • Seguro {brl(p_del['valor_seguro_real'])} | "
                        f"Rastr. {brl(p_del['valor_rastreador'])} | Total {brl(p_del['valor_total_cliente'])} ({st_d})"
                    )
                id_parc_del = st.selectbox(
                    "Selecione a parcela para excluir",
                    list(opcoes_del_p.keys()),
                    format_func=lambda pid: opcoes_del_p[pid],
                    key=f"sel_del_p_{ap_id_ativo}_{parc_ver}"
                )
                renumerar_auto = st.checkbox(
                    "Renumerar automaticamente as parcelas restantes (01, 02, 03...)",
                    value=True,
                    key=f"chk_renum_p_{ap_id_ativo}_{parc_ver}"
                )
                conf_del_p = st.checkbox(
                    "Confirmo que desejo excluir permanentemente a parcela selecionada",
                    value=False,
                    key=f"chk_del_p_{ap_id_ativo}_{parc_ver}"
                )
                if st.button(
                    "Excluir Parcela Selecionada",
                    disabled=not conf_del_p,
                    key=f"btn_del_p_{ap_id_ativo}_{parc_ver}",
                    type="primary",
                    use_container_width=True
                ):
                    supabase.table("seguros_parcelas").delete().eq("id", id_parc_del).execute()
                    restantes = parc_sel[parc_sel["id"] != id_parc_del].sort_values(["data_vencimento", "numero_parcela"])
                    novo_tot_p = len(restantes)
                    for idx_r, (_, row_r) in enumerate(restantes.iterrows(), start=1):
                        upd_r = {"total_parcelas": novo_tot_p}
                        if renumerar_auto:
                            upd_r["numero_parcela"] = idx_r
                        supabase.table("seguros_parcelas").update(upd_r).eq("id", row_r["id"]).execute()
                    supabase.table("seguros_apolices").update({"qtd_parcelas": novo_tot_p}).eq("id", ap_id_ativo).execute()
                    st.session_state[f"parc_ver_{ap_id_ativo}"] = parc_ver + 1
                    limpar_cache()
                    st.rerun()

    with mtab_dados:
        d1, d2, d3 = st.columns(3)
        with d1:
            st.markdown(
                f"**CPF / CNPJ:** {ap_sel['cliente_cpf'] or '-'}  \n"
                f"**Telefone:** {ap_sel['cliente_telefone'] or '-'}  \n"
                f"**Endereço:** {ap_sel['cliente_endereco'] or '-'}"
            )
        with d2:
            val_cob_f = mult_pct_brl(ap_sel["valor_fipe"], ap_sel["percentual_fipe"] or 100)
            st.markdown(
                f"**Veículo:** {ap_sel['veiculo_modelo']}  \n"
                f"**Placa:** `{ap_sel['veiculo_placa']}` | **Chassi:** `{ap_sel['veiculo_chassi'] or '-'}`  \n"
                f"**FIPE:** {brl(ap_sel['valor_fipe'])} ({float(ap_sel['percentual_fipe'] or 100):.0f}% = **{brl(val_cob_f)}**)"
            )
        with d3:
            st.markdown(
                f"**Vigência:** {parse_date_safe(ap_sel['vigencia_inicio']).strftime('%d/%m/%Y')} a {parse_date_safe(ap_sel['vigencia_fim']).strftime('%d/%m/%Y')}  \n"
                f"**Cobertura:** {cob_limpa or '-'} | **Franquia:** **{franq_str}**  \n"
                f"**Seguro/Mês:** {brl(ap_sel['valor_seguro_mensal'])} | **Rastr. AD:** {brl(ap_sel['valor_rastreador_mensal'])}"
            )

        if st.button("+ Adicionar outra apólice para este mesmo cliente", key=f"mc_add_v_{ap_id_ativo}", use_container_width=True):
            resetar_formulario_cadastro(
                mensagem_sucesso=f"Dados pessoais de {ap_sel['cliente_nome']} pré-carregados. Abra a aba Nova Apólice e suba o PDF do próximo veículo.",
                manter_cliente={
                    "nome": ap_sel["cliente_nome"] or "",
                    "cpf": ap_sel["cliente_cpf"] or "",
                    "telefone": ap_sel["cliente_telefone"] or "",
                    "endereco": ap_sel["cliente_endereco"] or "",
                }
            )
            st.rerun()

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        exp_ed, exp_ren, exp_del = st.columns(3)
        with exp_ed:
            with st.expander("Editar Contato, Franquia e Mensalidade"):
                novo_tel = st.text_input("Telefone", value=ap_sel["cliente_telefone"] or "", key=f"ed_tel_{ap_id_ativo}")
                nova_franq = st.text_input("Franquia (valor ou N/A)", value=franq_str, key=f"ed_franq_{ap_id_ativo}")
                modo_ed_v = st.radio(
                    "Ajuste nas parcelas em aberto",
                    ["Definir Total do Boleto", "Definir Rastreador Fixo"],
                    key=f"ed_modo_{ap_id_ativo}"
                )
                if modo_ed_v == "Definir Total do Boleto":
                    novo_tot_b = st.number_input("Total Boleto Cliente (R$)", min_value=0.0, value=float(to_dec(ap_sel["valor_total_cliente"])), step=0.01, format="%.2f", key=f"ed_totb_{ap_id_ativo}")
                    novo_rastr_ref = sub_brl(novo_tot_b, ap_sel["valor_seguro_mensal"], nao_negativo=True)
                else:
                    novo_rastr_ref = st.number_input("Rastreador AD (R$)", min_value=0.0, value=float(to_dec(ap_sel["valor_rastreador_mensal"])), step=0.01, format="%.2f", key=f"ed_rastr_{ap_id_ativo}")
                    novo_tot_b = soma_brl(ap_sel["valor_seguro_mensal"], novo_rastr_ref)

                if st.button("Salvar Alterações", key=f"btn_save_ed_{ap_id_ativo}", type="primary", use_container_width=True):
                    supabase.table("seguros_apolices").update({
                        "cliente_telefone": novo_tel,
                        "cobertura_tipo": pack_cobertura_franquia(cob_limpa, nova_franq),
                        "inclui_rastreador": novo_rastr_ref > 0,
                        "valor_rastreador_mensal": novo_rastr_ref,
                        "valor_total_cliente": novo_tot_b
                    }).eq("id", ap_id_ativo).execute()

                    if not parc_sel.empty:
                        for _, p_ab in parc_sel[~parc_sel["repasse_seguradora_pago"]].iterrows():
                            v_seg_p = float(to_dec(p_ab["valor_seguro_real"]))
                            if modo_ed_v == "Definir Total do Boleto":
                                v_tot_p = float(to_dec(novo_tot_b))
                                v_rastr_p = sub_brl(v_tot_p, v_seg_p, nao_negativo=True)
                            else:
                                v_rastr_p = float(to_dec(novo_rastr_ref))
                                v_tot_p = soma_brl(v_seg_p, v_rastr_p)
                            supabase.table("seguros_parcelas").update({
                                "valor_rastreador": v_rastr_p,
                                "valor_total_cliente": v_tot_p
                            }).eq("id", p_ab["id"]).execute()
                    limpar_cache()
                    st.rerun()

        with exp_ren:
            with st.expander("Renovar / Substituir Apólice"):
                if esta_renovada:
                    st.caption("Este ciclo já está marcado como Renovada / Concluída.")
                else:
                    if st.button("Encerrar e Substituir por Nova Apólice", key=f"btn_subst_ficha_{ap_id_ativo}", use_container_width=True):
                        _encerrar_para_nova_apolice(ap_sel)
                        st.session_state["ren_flash_ok"] = (
                            f"Apólice antiga de {ap_sel['cliente_nome']} ({ap_sel['veiculo_placa']}) encerrada como Renovada / Concluída. "
                            f"Abra a aba 'Nova Apólice' para cadastrar a nova apólice."
                        )
                        st.rerun()
                    st.markdown("<hr style='margin:8px 0; border:none; border-top:1px solid #DCE2EE;'>", unsafe_allow_html=True)
                    nova_vig_ini = st.date_input("Novo Início", value=parse_date_safe(ap_sel["vigencia_fim"]), key=f"ren_ini_{ap_id_ativo}")
                    nova_vig_fim = st.date_input("Novo Término", value=parse_date_safe(ap_sel["vigencia_fim"]) + timedelta(days=365), key=f"ren_fim_{ap_id_ativo}")
                    novo_seg_m = st.number_input("Nova Parcela Seguro (R$)", min_value=0.0, value=float(to_dec(ap_sel["valor_seguro_mensal"])), step=0.01, format="%.2f", key=f"ren_seg_{ap_id_ativo}")
                    if st.button("Efetivar Renovação (+12m)", key=f"btn_ren_ok_{ap_id_ativo}", type="primary", use_container_width=True):
                        novo_tot_ren = soma_brl(novo_seg_m, ap_sel["valor_rastreador_mensal"])
                        nova_ap = {
                            "cliente_nome": ap_sel["cliente_nome"],
                            "cliente_cpf": ap_sel["cliente_cpf"],
                            "cliente_telefone": ap_sel["cliente_telefone"],
                            "cliente_endereco": ap_sel["cliente_endereco"],
                            "veiculo_modelo": ap_sel["veiculo_modelo"],
                            "veiculo_placa": ap_sel["veiculo_placa"],
                            "veiculo_chassi": ap_sel["veiculo_chassi"],
                            "codigo_fipe": ap_sel["codigo_fipe"],
                            "valor_fipe": float(to_dec(ap_sel["valor_fipe"])),
                            "percentual_fipe": float(to_dec(ap_sel["percentual_fipe"] or 100)),
                            "seguradora": ap_sel["seguradora"],
                            "numero_apolice": f"REN-{ap_sel['numero_apolice'] or ''}",
                            "numero_proposta": "",
                            "cobertura_tipo": ap_sel["cobertura_tipo"],
                            "vigencia_inicio": nova_vig_ini.isoformat(),
                            "vigencia_fim": nova_vig_fim.isoformat(),
                            "premio_liquido": 0.0,
                            "premio_total": float((to_dec(novo_seg_m) * Decimal(12)).quantize(CENT, rounding=ROUND_HALF_UP)),
                            "qtd_parcelas": 12,
                            "valor_seguro_mensal": float(to_dec(novo_seg_m)),
                            "inclui_rastreador": bool(ap_sel["inclui_rastreador"]),
                            "valor_rastreador_mensal": float(to_dec(ap_sel["valor_rastreador_mensal"])),
                            "valor_total_cliente": novo_tot_ren,
                            "dia_vencimento_real": int(ap_sel["dia_vencimento_real"] or 15),
                            "comissao_pct": 0.0,
                            "comissao_valor": 0.0,
                            "comissao_recebida": False,
                            "status_contrato": "Ativo"
                        }
                        r_new = supabase.table("seguros_apolices").insert(nova_ap).execute()
                        if r_new.data:
                            cid = r_new.data[0]["id"]
                            tp_cob = "rastreador_fixo" if bool(ap_sel["inclui_rastreador"]) else "so_seguro_controle"
                            cron = gerar_cronograma_parcelas(
                                vigencia_inicio=nova_vig_ini,
                                qtd_parcelas=12,
                                dia_vencimento=int(ap_sel["dia_vencimento_real"] or 15),
                                valor_seguro=float(to_dec(novo_seg_m)),
                                tipo_cobranca=tp_cob,
                                valor_informado=float(to_dec(ap_sel["valor_rastreador_mensal"])),
                                parcelas_extraidas=None,
                                parcelas_pagas_manual=0
                            )
                            for cp in cron:
                                cp["apolice_id"] = cid
                            supabase.table("seguros_parcelas").insert(cron).execute()
                            supabase.table("seguros_apolices").update({"status_contrato": "Renovada"}).eq("id", ap_id_ativo).execute()
                            limpar_cache()
                            st.session_state["ren_flash_ok"] = f"Apólice de {ap_sel['cliente_nome']} renovada com novo ciclo (01/12 a 12/12)."
                            st.rerun()

        with exp_del:
            with st.expander("Excluir Registro"):
                conf_del = st.checkbox("Confirmo a exclusão permanente desta apólice", key=f"chk_del_ap_{ap_id_ativo}")
                if st.button("Excluir Definitivamente", disabled=not conf_del, key=f"btn_del_ap_{ap_id_ativo}", use_container_width=True):
                    supabase.table("seguros_apolices").delete().eq("id", ap_id_ativo).execute()
                    limpar_cache()
                    st.rerun()

# ==============================================================================
# CABEÇALHO CORPORATIVO METÁLICO & BANNER DE ALERTAS
# ==============================================================================
logo_ad_svg = gerar_logo_ad_html()

st.markdown(f"""
<div class="ad-header">
    <div class="ad-logo-box">
        <div class="ad-logo-wrap">{logo_ad_svg}</div>
        <div>
            <div class="ad-brand-title">AD RASTREAMENTO VEICULAR</div>
            <div class="ad-brand-sub">Gestão de Seguros • O caminho é seu, a responsabilidade é nossa</div>
            <div class="ad-brand-glow-line"></div>
        </div>
    </div>
    <div class="ad-header-pills">
        <div class="hdr-pill">@ad.rastreamentos • (84) 99930-5771</div>
        <div class="hdr-pill">0800 150 0209</div>
        <div class="hdr-pill hdr-pill-green"><span class="dot-online"></span>Supabase Online</div>
        <div class="hdr-pill">{hoje.strftime('%d/%m/%Y')}</div>
    </div>
</div>
""", unsafe_allow_html=True)

if "ren_flash_ok" in st.session_state:
    st.success(st.session_state.pop("ren_flash_ok"))

if st.session_state.get("abrir_modal_renovacao_id"):
    ap_id_abrir = st.session_state.pop("abrir_modal_renovacao_id")
    modal_confirmar_renovacao(ap_id_abrir)

if tem_urgencia_parcela:
    partes_msg = []
    if alertas_vencidos:
        partes_msg.append(f"{len(alertas_vencidos)} vencida(s)")
    if alertas_hoje:
        partes_msg.append(f"{len(alertas_hoje)} vencendo HOJE")
    if alertas_2dias:
        partes_msg.append(f"{len(alertas_2dias)} faltando 1 a 2 dias")
    resumo_urg = " • ".join(partes_msg)

    col_al_txt, col_al_btn = st.columns([4.4, 1.4], vertical_alignment="center")
    with col_al_txt:
        st.markdown(f"""
        <div class="alert-banner-urgente">
            <div>
                <div class="alert-banner-title">ALERTA DE VENCIMENTO DE SEGURO — AÇÃO NECESSÁRIA</div>
                <div class="alert-banner-desc">{resumo_urg}. Não deixe de efetuar o pagamento à seguradora.</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with col_al_btn:
        if st.button(f"Ver Alertas ({len(lista_urgentes)})", key="btn_abrir_central_alertas", type="primary", use_container_width=True):
            modal_alertas_urgentes()

if renovacoes_30d:
    st.markdown(
        f'<div class="alert-banner-renov">'
        f'<span>RENOVAÇÕES PRÓXIMAS: {len(renovacoes_30d)} apólice(s) com vigência anual vencendo nos próximos 30 dias ou encerrada(s).</span>'
        f'<span>Acesse o cartão ou a aba Renovações Próximas</span></div>',
        unsafe_allow_html=True
    )

# ==============================================================================
# NAVEGAÇÃO PRINCIPAL (6 ABAS EXECUTIVAS)
# ==============================================================================
tab_painel, tab_cadastro, tab_mensal, tab_renovacoes, tab_carteira, tab_backup = st.tabs([
    "Painel Executivo",
    "Nova Apólice",
    "Financeiro & Repasses",
    "Renovações Próximas",
    "Carteira de Apólices",
    "Backup & Sistema"
])

# ==============================================================================
# ABA 1: PAINEL EXECUTIVO (5 CARTÕES + GRÁFICOS METÁLICOS + CALENDÁRIO NAVEGÁVEL)
# ==============================================================================
with tab_painel:
    if "agenda_mes" not in st.session_state:
        st.session_state["agenda_mes"] = hoje.month
    if "agenda_ano" not in st.session_state:
        st.session_state["agenda_ano"] = hoje.year

    mes_ref = int(st.session_state["agenda_mes"])
    ano_ref = int(st.session_state["agenda_ano"])
    eh_mes_atual_kpi = (mes_ref == hoje.month and ano_ref == hoje.year)
    tag_mes_ref = f"{MESES_PT[mes_ref][:3]}/{ano_ref}"

    total_cobrado_mes = 0.0
    total_repasse_pendente = 0.0
    receita_rastreador_mes = 0.0
    receita_rastreador_paga = 0.0
    qtd_rep_mes_ab = 0
    qtd_urg_mes = 0

    if not df_parcelas_ad.empty:
        parc_mes = df_parcelas_ad[
            (df_parcelas_ad["dt_venc"].dt.month == mes_ref) &
            (df_parcelas_ad["dt_venc"].dt.year == ano_ref)
        ]
        if not parc_mes.empty:
            parc_mes_ab = parc_mes[~parc_mes["repasse_seguradora_pago"]]
            total_cobrado_mes = soma_serie_brl(parc_mes["valor_total_cliente"])
            total_repasse_pendente = soma_serie_brl(parc_mes_ab["valor_seguro_real"])
            receita_rastreador_mes = soma_serie_brl(parc_mes["valor_rastreador"])
            receita_rastreador_paga = soma_serie_brl(parc_mes[parc_mes["cliente_pagou"]]["valor_rastreador"])
            qtd_rep_mes_ab = len(parc_mes_ab)
            qtd_urg_mes = int((parc_mes_ab["dt_venc"].dt.date <= hoje + timedelta(days=2)).sum()) if not parc_mes_ab.empty else 0

    ituran_mes = pd.DataFrame()
    if not df_ituran.empty:
        dt_it_ini = df_ituran["vigencia_inicio"].apply(parse_date_safe)
        ituran_mes = df_ituran[
            (dt_it_ini.apply(lambda d: d.month) == mes_ref) &
            (dt_it_ini.apply(lambda d: d.year) == ano_ref)
        ]
    ituran_val_mes = soma_serie_brl(ituran_mes["comissao_valor"]) if not ituran_mes.empty else 0.0
    qtd_ituran_mes = len(ituran_mes)

    if eh_mes_atual_kpi:
        renovacoes_kpi = renovacoes_30d
        titulo_ren_kpi = "RENOVAÇÕES PRÓXIMAS"
        sub_ren = "Vigências em 30 dias" if len(renovacoes_kpi) > 0 else "Nenhuma vencendo em 30d"
    else:
        renovacoes_kpi = []
        if not df_apolices.empty:
            for _, ap_r in df_apolices.iterrows():
                if eh_renovada(ap_r):
                    continue
                dt_f = parse_date_safe(ap_r["vigencia_fim"])
                if dt_f.month == mes_ref and dt_f.year == ano_ref:
                    renovacoes_kpi.append(ap_r)
        titulo_ren_kpi = f"RENOVAÇÕES ({tag_mes_ref.upper()})"
        sub_ren = f"Vigências em {tag_mes_ref}" if len(renovacoes_kpi) > 0 else f"Nenhuma em {tag_mes_ref}"

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        if st.button(
            f"FATURAMENTO MENSAL\n**{brl(total_cobrado_mes)}**\n*Boletos AD • {tag_mes_ref}*",
            key="kpi_btn_faturamento",
            use_container_width=True
        ):
            modal_faturamento_mensal()
    with c2:
        if eh_mes_atual_kpi:
            chave_rep = "kpi_btn_repasses_urg" if tem_urgencia_parcela else "kpi_btn_repasses"
            sub_rep = f"ATENÇÃO: {len(lista_urgentes)} urgente(s)" if tem_urgencia_parcela else f"Em aberto • {tag_mes_ref}"
        else:
            chave_rep = "kpi_btn_repasses_urg" if qtd_urg_mes > 0 else "kpi_btn_repasses"
            sub_rep = f"ATENÇÃO: {qtd_urg_mes} urgente(s)" if qtd_urg_mes > 0 else f"{qtd_rep_mes_ab} boleto(s) • {tag_mes_ref}"
        if st.button(
            f"REPASSES EM ABERTO\n**{brl(total_repasse_pendente)}**\n*{sub_rep}*",
            key=chave_rep,
            use_container_width=True
        ):
            modal_repasses_abertos()
    with c3:
        if st.button(
            f"RECEITA RECORRENTE AD\n**{brl(receita_rastreador_mes)}**\n*Recebido: {brl(receita_rastreador_paga)} ({tag_mes_ref})*",
            key="kpi_btn_receita",
            use_container_width=True
        ):
            modal_receita_ad()
    with c4:
        sub_it = f"{qtd_ituran_mes} venda(s) • {tag_mes_ref}" if qtd_ituran_mes > 0 else f"Sem vendas em {tag_mes_ref}"
        if st.button(
            f"ITURAN (COMISSÕES)\n**{brl(ituran_val_mes)}**\n*{sub_it}*",
            key="kpi_btn_ituran",
            use_container_width=True
        ):
            modal_ituran_comissoes()
    with c5:
        qtd_ren = len(renovacoes_kpi)
        chave_ren = "kpi_btn_renovacoes_urg" if qtd_ren > 0 else "kpi_btn_renovacoes"
        if st.button(
            f"{titulo_ren_kpi}\n**{qtd_ren} apólice(s)**\n*{sub_ren}*",
            key=chave_ren,
            use_container_width=True
        ):
            modal_renovacoes_proximas()

    st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)

    g1, g2 = st.columns(2)
    with g1:
        with st.container(border=True):
            st.markdown("""
            <div class="sec-header">
                <div>
                    <div class="sec-title">Demonstrativo Financeiro Mensal</div>
                    <div class="sec-sub">Repasses às seguradoras vs. receita de rastreador AD (Contratos com boleto na AD)</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            if not df_parcelas_ad.empty:
                df_g = df_parcelas_ad.copy()
                df_g["MesRef"] = df_g["dt_venc"].dt.strftime("%m/%Y")
                df_g["MesOrd"] = df_g["dt_venc"].dt.strftime("%Y-%m")
                resumo_m = df_g.groupby(["MesOrd", "MesRef"], as_index=False).agg({
                    "valor_seguro_real": soma_serie_brl,
                    "valor_rastreador": soma_serie_brl
                }).sort_values("MesOrd").tail(6)

                fig1 = go.Figure(data=[
                    go.Bar(
                        name="Repasse Seguradoras",
                        x=resumo_m["MesRef"],
                        y=resumo_m["valor_seguro_real"],
                        marker=dict(color="#6D1B9E", line=dict(color="#4B1275", width=1.2)),
                        text=[brl(v) for v in resumo_m["valor_seguro_real"]],
                        textposition="outside"
                    ),
                    go.Bar(
                        name="Receita Própria AD",
                        x=resumo_m["MesRef"],
                        y=resumo_m["valor_rastreador"],
                        marker=dict(color="#D41136", line=dict(color="#9F0B28", width=1.2)),
                        text=[brl(v) for v in resumo_m["valor_rastreador"]],
                        textposition="outside"
                    )
                ])
                fig1.update_layout(
                    barmode="group",
                    height=315,
                    margin=dict(l=12, r=12, t=30, b=16),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(size=12, color="#181D2B"),
                    yaxis=dict(gridcolor="#DCE2EE", zeroline=False),
                    xaxis=dict(showgrid=False),
                    legend=dict(orientation="h", y=1.14, x=0)
                )
                st.plotly_chart(fig1, use_container_width=True)
            else:
                st.markdown('<div class="empty-state">Cadastre a primeira apólice com rastreador AD para gerar o demonstrativo financeiro mensal.</div>', unsafe_allow_html=True)

    with g2:
        with st.container(border=True):
            st.markdown("""
            <div class="sec-header sec-header-crimson">
                <div>
                    <div class="sec-title">Vendas por Seguradora</div>
                    <div class="sec-sub">Volume total de seguros vendidos por seguradora parceira (Suhai, Ituran e Outras)</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            if not df_apolices.empty:
                df_vendas_seg = df_apolices.copy()
                soma_real_ap = df_parcelas.groupby("apolice_id")["valor_seguro_real"].apply(soma_serie_brl).to_dict() if not df_parcelas.empty else {}
                df_vendas_seg["volume_seguro"] = df_vendas_seg.apply(
                    lambda r: float(to_dec(r["premio_total"])) if eh_ituran(r["seguradora"]) else (
                        soma_real_ap.get(r["id"], 0.0) if soma_real_ap.get(r["id"], 0.0) > 0 else float(to_dec(r["premio_total"]))
                    ),
                    axis=1
                )

                resumo_vendas = df_vendas_seg.groupby("seguradora", as_index=False).agg(
                    qtd_vendas=("id", "count"),
                    volume_liquido=("volume_seguro", soma_serie_brl)
                ).sort_values("volume_liquido", ascending=False)

                paleta_vendas = ["#6D1B9E", "#D41136", "#0284C7", "#4B1275", "#9F0B28", "#19B357"]
                cores_bar = [paleta_vendas[i % len(paleta_vendas)] for i in range(len(resumo_vendas))]
                rotulos_bar = [
                    f"{brl(row['volume_liquido'])} ({int(row['qtd_vendas'])})"
                    for _, row in resumo_vendas.iterrows()
                ]

                fig2 = go.Figure(data=[
                    go.Bar(
                        name="Vendas por Seguradora",
                        x=resumo_vendas["seguradora"],
                        y=resumo_vendas["volume_liquido"],
                        marker=dict(color=cores_bar, line=dict(color="#181D2B", width=1)),
                        text=rotulos_bar,
                        textposition="outside",
                        width=0.48
                    )
                ])
                fig2.update_layout(
                    height=315,
                    margin=dict(l=12, r=12, t=30, b=16),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(size=12, color="#181D2B"),
                    yaxis=dict(gridcolor="#DCE2EE", zeroline=False),
                    xaxis=dict(showgrid=False),
                    showlegend=False
                )
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.markdown('<div class="empty-state">Nenhuma venda registrada até o momento.</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

    # ==========================================================================
    # AGENDA INTERATIVA COM CALENDÁRIO VISUAL E SETAS MÊS A MÊS
    # ==========================================================================
    if "agenda_mes" not in st.session_state:
        st.session_state["agenda_mes"] = hoje.month
    if "agenda_ano" not in st.session_state:
        st.session_state["agenda_ano"] = hoje.year

    def _cb_mes_anterior():
        nm, na = deslocar_mes_ano(int(st.session_state["agenda_mes"]), int(st.session_state["agenda_ano"]), -1)
        st.session_state["agenda_mes"] = nm
        st.session_state["agenda_ano"] = na

    def _cb_proximo_mes():
        nm, na = deslocar_mes_ano(int(st.session_state["agenda_mes"]), int(st.session_state["agenda_ano"]), 1)
        st.session_state["agenda_mes"] = nm
        st.session_state["agenda_ano"] = na

    def _cb_mes_hoje():
        st.session_state["agenda_mes"] = hoje.month
        st.session_state["agenda_ano"] = hoje.year

    anos_base_ag = set(range(hoje.year - 2, hoje.year + 4))
    if not df_parcelas_ad.empty:
        anos_base_ag.update(df_parcelas_ad["dt_venc"].dt.year.tolist())
    anos_base_ag.add(int(st.session_state["agenda_ano"]))
    anos_agenda_lista = sorted(list(anos_base_ag))

    with st.container(border=True):
        mes_ag = int(st.session_state["agenda_mes"])
        ano_ag = int(st.session_state["agenda_ano"])
        eh_mes_corrente = (mes_ag == hoje.month and ano_ag == hoje.year)

        st.markdown(f"""
        <div class="sec-header">
            <div>
                <div class="sec-title">Agenda & Calendário de Vencimentos — {MESES_PT[mes_ag]} / {ano_ag}</div>
                <div class="sec-sub">Inicia no mês atual, mas você pode avançar ou voltar quantos meses quiser com as setas ou pelo calendário</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        nv1, nv2, nv3, nv4, nv5, nv6, nv7 = st.columns([0.95, 1.35, 0.90, 0.95, 0.95, 1.25, 1.65], vertical_alignment="center")
        with nv1:
            st.button("◀ Anterior", key="btn_ag_prev", on_click=_cb_mes_anterior, use_container_width=True)
        with nv2:
            st.selectbox(
                "Mês",
                list(MESES_PT.keys()),
                format_func=lambda m: MESES_PT[m],
                key="agenda_mes",
                label_visibility="collapsed"
            )
        with nv3:
            st.selectbox(
                "Ano",
                anos_agenda_lista,
                key="agenda_ano",
                label_visibility="collapsed"
            )
        with nv4:
            st.button("Próximo ▶", key="btn_ag_next", on_click=_cb_proximo_mes, use_container_width=True)
        with nv5:
            st.button("Mês Atual", key="btn_ag_hoje", on_click=_cb_mes_hoje, disabled=eh_mes_corrente, use_container_width=True)
        with nv6:
            filtro_ag_st = st.selectbox(
                "Status",
                ["Em Aberto", "Todos do Mês", "Quitados"],
                key="filt_st_agenda_painel",
                label_visibility="collapsed"
            )
        with nv7:
            busca_ag = st.text_input(
                "Filtrar cliente ou placa",
                key="busca_agenda_painel",
                label_visibility="collapsed",
                placeholder="Pesquisar cliente ou placa..."
            ).strip().lower()

        mes_ag = int(st.session_state["agenda_mes"])
        ano_ag = int(st.session_state["agenda_ano"])
        eh_mes_corrente = (mes_ag == hoje.month and ano_ag == hoje.year)

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

        if not df_parcelas_ad.empty and not df_apolices.empty:
            df_mes_full = df_parcelas_ad[
                (df_parcelas_ad["dt_venc"].dt.month == mes_ag) &
                (df_parcelas_ad["dt_venc"].dt.year == ano_ag)
            ].merge(df_apolices, left_on="apolice_id", right_on="id", suffixes=("", "_ap")).sort_values("data_vencimento")

            df_atraso_ant = pd.DataFrame()
            if eh_mes_corrente and filtro_ag_st != "Quitados":
                primeiro_dia_mes = date(ano_ag, mes_ag, 1)
                df_atraso_ant = df_parcelas_ad[
                    (~df_parcelas_ad["repasse_seguradora_pago"]) &
                    (df_parcelas_ad["dt_venc"].dt.date < primeiro_dia_mes)
                ].merge(df_apolices, left_on="apolice_id", right_on="id", suffixes=("", "_ap")).sort_values("data_vencimento")
        else:
            df_mes_full = pd.DataFrame()
            df_atraso_ant = pd.DataFrame()

        col_cal_esq, col_lista_dir = st.columns([1.25, 2.55], vertical_alignment="top")

        with col_cal_esq:
            st.markdown(gerar_mini_calendario_html(ano_ag, mes_ag, df_mes_full), unsafe_allow_html=True)
            tot_m_cal = soma_serie_brl(df_mes_full["valor_total_cliente"]) if not df_mes_full.empty else 0.0
            ab_m_cal = soma_serie_brl(df_mes_full[~df_mes_full["repasse_seguradora_pago"]]["valor_total_cliente"]) if not df_mes_full.empty else 0.0
            qt_m_cal = soma_serie_brl(df_mes_full[df_mes_full["repasse_seguradora_pago"]]["valor_total_cliente"]) if not df_mes_full.empty else 0.0
            st.markdown(f"""
            <div class="strip-acumulado" style="margin-top:10px; padding:10px 12px;">
                <div><div class="strip-item-label">Total {MESES_PT[mes_ag][:3]}/{ano_ag}</div><div class="strip-item-val" style="color:#6D1B9E;">{brl(tot_m_cal)}</div></div>
                <div><div class="strip-item-label">Em Aberto</div><div class="strip-item-val" style="color:#D41136;">{brl(ab_m_cal)}</div></div>
                <div><div class="strip-item-label">Quitado</div><div class="strip-item-val" style="color:#047857;">{brl(qt_m_cal)}</div></div>
            </div>
            """, unsafe_allow_html=True)

        with col_lista_dir:
            df_lista = pd.concat([df_atraso_ant, df_mes_full], ignore_index=True) if not df_atraso_ant.empty else df_mes_full.copy()

            if not df_lista.empty:
                if filtro_ag_st == "Em Aberto":
                    df_lista = df_lista[~df_lista["repasse_seguradora_pago"]]
                elif filtro_ag_st == "Quitados":
                    df_lista = df_lista[df_lista["repasse_seguradora_pago"]]

                if busca_ag:
                    df_lista = df_lista[
                        df_lista["cliente_nome"].str.lower().str.contains(busca_ag, na=False) |
                        df_lista["veiculo_placa"].str.lower().str.contains(busca_ag, na=False) |
                        df_lista["seguradora"].str.lower().str.contains(busca_ag, na=False)
                    ]

            if df_lista.empty:
                st.markdown(
                    f'<div class="empty-state">Nenhum boleto AD ({filtro_ag_st.lower()}) encontrado para {MESES_PT[mes_ag]}/{ano_ag}. Use as setas acima para consultar outros meses.</div>',
                    unsafe_allow_html=True
                )
            else:
                for _, item_p in df_lista.iterrows():
                    dt_v = parse_date_safe(item_p["data_vencimento"])
                    quitado = bool(item_p["cliente_pagou"] and item_p["repasse_seguradora_pago"])
                    st_lbl = status_vencimento_texto(dt_v, quitado)
                    urg = eh_parcela_urgente(dt_v, quitado)
                    prefixo_key = "cli_card_urg_" if urg else "cli_card_ok_"

                    col_card, col_btn = st.columns([4.1, 1.5], vertical_alignment="center")
                    with col_card:
                        label_card = (
                            f"**{item_p['cliente_nome']}**   `{item_p['veiculo_placa']}`   •   {item_p['seguradora']}\n"
                            f"*Parcela {int(item_p['numero_parcela']):02d}/{int(item_p['total_parcelas']):02d}  •  {st_lbl}  •  Total: {brl(item_p['valor_total_cliente'])}  •  Clique para abrir*"
                        )
                        if st.button(label_card, key=f"{prefixo_key}{item_p['id']}", use_container_width=True):
                            modal_cliente_completo(item_p["apolice_id"])
                    with col_btn:
                        if quitado:
                            if st.button("Quitado • Desfazer", key=f"cli_unquit_{item_p['id']}", use_container_width=True):
                                supabase.table("seguros_parcelas").update({
                                    "repasse_seguradora_pago": False,
                                    "data_repasse_seguradora": None,
                                    "cliente_pagou": False,
                                    "data_pagamento_cliente": None
                                }).eq("id", item_p["id"]).execute()
                                limpar_cache()
                                st.rerun()
                        else:
                            if st.button(f"Quitar • {brl(item_p['valor_total_cliente'])}", key=f"cli_quit_{item_p['id']}", type="primary", use_container_width=True):
                                supabase.table("seguros_parcelas").update({
                                    "repasse_seguradora_pago": True,
                                    "data_repasse_seguradora": hoje.isoformat(),
                                    "cliente_pagou": True,
                                    "data_pagamento_cliente": hoje.isoformat()
                                }).eq("id", item_p["id"]).execute()
                                limpar_cache()
                                st.rerun()

# === FIM DA PARTE 2 ===
# ==============================================================================
# ABA 2: NOVA APÓLICE (PDF + FRANQUIA N/A + ITURAN COMISSÃO + MULTI-VEÍCULOS)
# ==============================================================================
with tab_cadastro:
    ver = int(st.session_state.get("cad_form_ver", 0))

    if "cad_flash_ok" in st.session_state:
        msg_ok = st.session_state.pop("cad_flash_ok")
        st.success(msg_ok)

    ult_cli = st.session_state.get("ultimo_cli_para_mais_veiculo")
    if ult_cli:
        col_mc_txt, col_mc_btn = st.columns([3.6, 1.8], vertical_alignment="center")
        with col_mc_txt:
            st.info(f"Deseja cadastrar outro veículo/apólice para **{ult_cli.get('nome')}** (CPF: {ult_cli.get('cpf') or 'N/I'})?")
        with col_mc_btn:
            if st.button("+ Adicionar outra apólice para este cliente", key=f"btn_add_mesmo_cli_{ver}", type="primary", use_container_width=True):
                resetar_formulario_cadastro(
                    mensagem_sucesso=f"Dados pessoais de {ult_cli.get('nome')} mantidos. Suba o PDF ou preencha os dados do próximo veículo.",
                    manter_cliente=ult_cli
                )
                st.rerun()

    segs_padrao = ["Suhai Seguradora", "Ituran Brasil", "Tokio Marine", "Porto Seguro"]
    segs_banco = sorted([
        s for s in (df_apolices["seguradora"].dropna().unique().tolist() if not df_apolices.empty else [])
        if s not in segs_padrao and s != "Outra Seguradora"
    ])
    lista_segs = segs_padrao + segs_banco + ["Outra Seguradora"]

    defaults_cad = {
        f"cad_cliente_nome_{ver}": "",
        f"cad_cliente_cpf_{ver}": "",
        f"cad_cliente_telefone_{ver}": "",
        f"cad_cliente_endereco_{ver}": "",
        f"cad_veiculo_placa_{ver}": "",
        f"cad_veiculo_modelo_{ver}": "",
        f"cad_veiculo_chassi_{ver}": "",
        f"cad_codigo_fipe_{ver}": "",
        f"cad_valor_fipe_{ver}": 0.0,
        f"cad_percentual_fipe_{ver}": 100.0,
        f"cad_seguradora_{ver}": "Suhai Seguradora",
        f"cad_numero_apolice_{ver}": "",
        f"cad_numero_proposta_{ver}": "",
        f"cad_cobertura_tipo_{ver}": "Exclusiva Roubo/Furto",
        f"cad_franquia_modo_{ver}": "N/A (Não se aplica)",
        f"cad_franquia_val_{ver}": 0.0,
        f"cad_vigencia_inicio_{ver}": hoje,
        f"cad_vigencia_fim_{ver}": hoje + timedelta(days=365),
        f"cad_premio_liquido_{ver}": 0.0,
        f"cad_premio_total_{ver}": 0.0,
        f"cad_qtd_parcelas_{ver}": 12,
        f"cad_valor_seguro_mensal_{ver}": 0.0,
        f"cad_dia_vencimento_{ver}": 15,
        f"cad_ituran_pct_{ver}": 20.0,
        f"cad_ituran_rec_{ver}": False,
    }
    for k, v in defaults_cad.items():
        if k not in st.session_state:
            st.session_state[k] = v
    if "parcelas_pdf_atual" not in st.session_state:
        st.session_state["parcelas_pdf_atual"] = []
    if "aviso_pdf_atual" not in st.session_state:
        st.session_state["aviso_pdf_atual"] = ""

    with st.container(border=True):
        st.markdown("""
        <div class="sec-header">
            <div>
                <div class="sec-title">Importação Inteligente de Apólice (PDF) & Cliente Existente</div>
                <div class="sec-sub">Puxe um cliente já cadastrado para adicionar outro veículo no mesmo CPF ou envie o PDF da apólice</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if not df_apolices.empty:
            clientes_unicos = {}
            for _, r_cl in df_apolices.iterrows():
                chave_c = limpar_cpf(r_cl.get("cliente_cpf")) or str(r_cl.get("cliente_nome") or "").strip().lower()
                if chave_c and chave_c not in clientes_unicos:
                    clientes_unicos[chave_c] = {
                        "nome": r_cl.get("cliente_nome") or "",
                        "cpf": r_cl.get("cliente_cpf") or "",
                        "telefone": r_cl.get("cliente_telefone") or "",
                        "endereco": r_cl.get("cliente_endereco") or "",
                    }
            opcoes_exist = {"__NOVO__": "Novo cliente (digitar ou puxar do PDF)"}
            for ch, inf in clientes_unicos.items():
                opcoes_exist[ch] = f"{inf['nome']} • CPF: {inf['cpf'] or 'N/I'}"

            col_ex_sel, col_ex_btn = st.columns([3.8, 1.4], vertical_alignment="center")
            with col_ex_sel:
                cli_esc = st.selectbox(
                    "Vincular a cliente já cadastrado (múltiplos veículos no mesmo CPF)",
                    list(opcoes_exist.keys()),
                    format_func=lambda k: opcoes_exist[k],
                    key=f"cad_sel_exist_{ver}"
                )
            with col_ex_btn:
                st.markdown("<div style='height:26px;'></div>", unsafe_allow_html=True)
                if st.button("Puxar Dados do Cliente", key=f"btn_puxar_cli_{ver}", disabled=(cli_esc == "__NOVO__"), use_container_width=True):
                    inf_sel = clientes_unicos[cli_esc]
                    resetar_formulario_cadastro(
                        mensagem_sucesso=f"Cliente {inf_sel['nome']} selecionado. Agora suba o PDF ou preencha o novo veículo.",
                        manter_cliente=inf_sel
                    )
                    st.rerun()

        col_up, col_reset = st.columns([4.2, 1.0])
        with col_up:
            pdf_file = st.file_uploader(
                "Selecionar documento PDF da apólice",
                type=["pdf"],
                key=f"pdf_apolice_upload_{ver}",
                label_visibility="collapsed"
            )
        with col_reset:
            if st.button("Limpar Formulário", key=f"btn_limpar_form_{ver}", use_container_width=True):
                resetar_formulario_cadastro("Formulário limpo e pronto para um novo cadastro.")
                st.rerun()

    if pdf_file is not None and st.session_state.get("ultimo_pdf_nome") != f"{ver}_{pdf_file.name}":
        with st.spinner("Processando apólice, verificando franquia, parcelas e FIPE..."):
            extraido = extrair_dados_apolice_pdf(pdf_file.read())
            if extraido["cliente_nome"]:
                st.session_state[f"cad_cliente_nome_{ver}"] = extraido["cliente_nome"]
            if extraido["cliente_cpf"]:
                st.session_state[f"cad_cliente_cpf_{ver}"] = extraido["cliente_cpf"]
            if extraido["cliente_telefone"]:
                st.session_state[f"cad_cliente_telefone_{ver}"] = extraido["cliente_telefone"]
            if extraido["cliente_endereco"]:
                st.session_state[f"cad_cliente_endereco_{ver}"] = extraido["cliente_endereco"]

            st.session_state[f"cad_veiculo_placa_{ver}"] = extraido["veiculo_placa"]
            st.session_state[f"cad_veiculo_modelo_{ver}"] = extraido["veiculo_modelo"]
            st.session_state[f"cad_veiculo_chassi_{ver}"] = extraido["veiculo_chassi"]
            st.session_state[f"cad_codigo_fipe_{ver}"] = extraido["codigo_fipe"]
            st.session_state[f"cad_percentual_fipe_{ver}"] = extraido["percentual_fipe"]
            st.session_state[f"cad_seguradora_{ver}"] = extraido["seguradora"]
            st.session_state[f"cad_numero_apolice_{ver}"] = extraido["numero_apolice"]
            st.session_state[f"cad_numero_proposta_{ver}"] = extraido["numero_proposta"]
            st.session_state[f"cad_cobertura_tipo_{ver}"] = extraido["cobertura_tipo"]
            st.session_state[f"cad_vigencia_inicio_{ver}"] = extraido["vigencia_inicio"]
            st.session_state[f"cad_vigencia_fim_{ver}"] = extraido["vigencia_fim"]
            st.session_state[f"cad_premio_liquido_{ver}"] = extraido["premio_liquido"]
            st.session_state[f"cad_premio_total_{ver}"] = extraido["premio_total"]
            st.session_state[f"cad_qtd_parcelas_{ver}"] = extraido["qtd_parcelas"]
            st.session_state[f"cad_valor_seguro_mensal_{ver}"] = extraido["valor_seguro_mensal"]
            st.session_state[f"cad_dia_vencimento_{ver}"] = extraido["dia_vencimento_real"]
            st.session_state["parcelas_pdf_atual"] = extraido["parcelas_extraidas"]
            st.session_state["aviso_pdf_atual"] = extraido.get("aviso_parcelas", "")

            st.session_state[f"cad_toggle_rastr_{ver}"] = False
            st.session_state.pop(f"cad_tot_cli_{ver}", None)
            st.session_state.pop(f"cad_val_rastr_{ver}", None)
            st.session_state.pop(f"cad_prev_modo_rastr_{ver}", None)

            if extraido.get("franquia_tem") and extraido.get("franquia_valor", 0) > 0:
                st.session_state[f"cad_franquia_modo_{ver}"] = "Informar Valor (R$)"
                st.session_state[f"cad_franquia_val_{ver}"] = extraido["franquia_valor"]
            else:
                st.session_state[f"cad_franquia_modo_{ver}"] = "N/A (Não se aplica)"
                st.session_state[f"cad_franquia_val_{ver}"] = 0.0

            st.session_state[f"cad_sel_seg_{ver}"] = extraido["seguradora"] if extraido["seguradora"] in lista_segs else "Outra Seguradora"

            opcoes_pct_init = ["100%", "90%", "80%", "70%", "60%", "50%", "Outro (Digitar)"]
            pct_str_init = f"{int(extraido['percentual_fipe'])}%"
            st.session_state[f"cad_sel_pct_{ver}"] = pct_str_init if pct_str_init in opcoes_pct_init else "Outro (Digitar)"

            if extraido["parcelas_extraidas"] and len(extraido["parcelas_extraidas"]) == int(extraido["qtd_parcelas"]):
                sug_p = sum(1 for p in extraido["parcelas_extraidas"] if parse_date_safe(p["vencimento"]) < hoje)
            else:
                sug_p = sum(
                    1 for i in range(int(extraido["qtd_parcelas"]))
                    if add_months(extraido["vigencia_inicio"], i, int(extraido["dia_vencimento_real"])) < hoje
                )
            st.session_state[f"cad_parc_pagas_{ver}"] = min(int(sug_p), int(extraido["qtd_parcelas"]))

            if extraido["codigo_fipe"] and not eh_ituran(extraido["seguradora"]):
                ano_str = extrair_ano_modelo_texto(extraido["veiculo_modelo"])
                fipe_res = consultar_fipe_por_codigo(extraido["codigo_fipe"], ano_str)
                if fipe_res["valor"] > 0:
                    st.session_state[f"cad_valor_fipe_{ver}"] = fipe_res["valor"]

            st.session_state["ultimo_pdf_nome"] = f"{ver}_{pdf_file.name}"
            st.toast("Dados da apólice extraídos com sucesso. Revise os campos abaixo.")
            st.rerun()

    if st.session_state.get("aviso_pdf_atual"):
        st.warning(st.session_state["aviso_pdf_atual"])

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    col_esq, col_dir = st.columns([1.22, 1.0])

    with col_esq:
        with st.container(border=True):
            st.markdown("""
            <div class="sec-header">
                <div>
                    <div class="sec-title">Identificação do Segurado, Veículo e Apólice</div>
                    <div class="sec-sub">Dados cadastrais, seguradora, franquia e cobertura</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            s1, s2 = st.columns(2)
            with s1:
                seg_atual = st.session_state.get(f"cad_seguradora_{ver}", "Suhai Seguradora")
                if f"cad_sel_seg_{ver}" not in st.session_state or st.session_state[f"cad_sel_seg_{ver}"] not in lista_segs:
                    st.session_state[f"cad_sel_seg_{ver}"] = seg_atual if seg_atual in lista_segs else "Outra Seguradora"
                seg_sel = st.selectbox("Seguradora *", lista_segs, key=f"cad_sel_seg_{ver}")
            with s2:
                cobertura_tipo = st.text_input("Modalidade de Cobertura", key=f"cad_cobertura_tipo_{ver}")

            if seg_sel == "Outra Seguradora":
                seguradora = st.text_input(
                    "Nome da Nova Seguradora *",
                    placeholder="Digite o nome da seguradora",
                    key=f"cad_seg_custom_{ver}"
                ).strip()
            else:
                seguradora = seg_sel

            is_ituran_cad = eh_ituran(seguradora)

            fr1, fr2 = st.columns([1.2, 1.0])
            with fr1:
                franquia_modo = st.selectbox(
                    "Franquia",
                    ["N/A (Não se aplica)", "Informar Valor (R$)"],
                    key=f"cad_franquia_modo_{ver}"
                )
            with fr2:
                if franquia_modo == "Informar Valor (R$)":
                    franquia_val = st.number_input(
                        "Valor da Franquia (R$)",
                        min_value=0.0,
                        step=100.0,
                        format="%.2f",
                        key=f"cad_franquia_val_{ver}"
                    )
                    franquia_str = brl(franquia_val) if franquia_val > 0 else "N/A"
                else:
                    franquia_val = 0.0
                    franquia_str = "N/A"
                    st.markdown("""
                    <div style="background:#F6F7FB; border:1px solid #DCE2EE; border-radius:11px; padding:9px 14px; margin-top:28px; font-weight:800; color:#5E687E; font-size:13px;">
                        Franquia: N/A (Não se aplica)
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown("<hr style='margin:14px 0; border:none; border-top:1px solid #DCE2EE;'>", unsafe_allow_html=True)

            cliente_nome = st.text_input("Nome Completo do Segurado *", key=f"cad_cliente_nome_{ver}")
            c_cpf, c_tel = st.columns(2)
            with c_cpf:
                cliente_cpf = st.text_input("CPF / CNPJ", key=f"cad_cliente_cpf_{ver}")
            with c_tel:
                cliente_telefone = st.text_input("Telefone / WhatsApp", key=f"cad_cliente_telefone_{ver}")
            cliente_endereco = st.text_input("Endereço Residencial / Comercial", key=f"cad_cliente_endereco_{ver}")

            st.markdown("<hr style='margin:14px 0; border:none; border-top:1px solid #DCE2EE;'>", unsafe_allow_html=True)

            if is_ituran_cad:
                v1, v2 = st.columns([1.0, 1.6])
                with v1:
                    veiculo_placa = st.text_input("Placa do Veículo *", key=f"cad_veiculo_placa_{ver}").upper()
                with v2:
                    veiculo_modelo = st.text_input("Marca / Modelo / Ano", key=f"cad_veiculo_modelo_{ver}")
                veiculo_chassi = st.text_input("Chassi", key=f"cad_veiculo_chassi_{ver}")
                codigo_fipe = ""
                valor_fipe = 0.0
                percentual_fipe = 100.0
            else:
                v1, v2, v3 = st.columns([1.1, 1.1, 1.0])
                with v1:
                    veiculo_placa = st.text_input("Placa do Veículo *", key=f"cad_veiculo_placa_{ver}").upper()
                with v2:
                    codigo_fipe = st.text_input("Código FIPE", key=f"cad_codigo_fipe_{ver}")
                with v3:
                    st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
                    if st.button("Consultar FIPE", key=f"btn_fipe_{ver}", use_container_width=True):
                        if codigo_fipe.strip():
                            with st.spinner("Consultando tabela FIPE..."):
                                ano_m = extrair_ano_modelo_texto(st.session_state.get(f"cad_veiculo_modelo_{ver}", ""))
                                res_f = consultar_fipe_por_codigo(codigo_fipe, ano_m)
                            if res_f["valor"] > 0:
                                st.session_state[f"cad_valor_fipe_{ver}"] = res_f["valor"]
                                if not st.session_state.get(f"cad_veiculo_modelo_{ver}") and res_f["modelo"]:
                                    st.session_state[f"cad_veiculo_modelo_{ver}"] = res_f["modelo"]
                                st.toast(f"FIPE localizada ({res_f['modelo']}): {brl(res_f['valor'])}")
                                st.rerun()
                            else:
                                st.warning("Código FIPE não encontrado nas bases públicas. Confira o número ou informe o valor manualmente.")
                        else:
                            st.warning("Informe o Código FIPE antes de consultar.")

                m1, m2 = st.columns([1.6, 1.0])
                with m1:
                    veiculo_modelo = st.text_input("Marca / Modelo / Ano", key=f"cad_veiculo_modelo_{ver}")
                with m2:
                    veiculo_chassi = st.text_input("Chassi", key=f"cad_veiculo_chassi_{ver}")

                f1, f2, f3 = st.columns(3)
                with f1:
                    valor_fipe = st.number_input("Valor Tabela FIPE (R$)", min_value=0.0, step=500.0, format="%.2f", key=f"cad_valor_fipe_{ver}")
                with f2:
                    opcoes_pct = ["100%", "90%", "80%", "70%", "60%", "50%", "Outro (Digitar)"]
                    pct_atual = float(st.session_state.get(f"cad_percentual_fipe_{ver}", 100.0))
                    if f"cad_sel_pct_{ver}" not in st.session_state:
                        st.session_state[f"cad_sel_pct_{ver}"] = f"{int(pct_atual)}%" if f"{int(pct_atual)}%" in opcoes_pct else "Outro (Digitar)"
                    escolha_pct = st.selectbox("Percentual FIPE", opcoes_pct, key=f"cad_sel_pct_{ver}")
                    if escolha_pct == "Outro (Digitar)":
                        percentual_fipe = st.number_input("Percentual Personalizado (%)", min_value=1.0, max_value=150.0, value=pct_atual, step=1.0, key=f"cad_pct_custom_{ver}")
                    else:
                        percentual_fipe = float(escolha_pct.replace("%", ""))
                with f3:
                    valor_coberto = mult_pct_brl(valor_fipe, percentual_fipe)
                    st.markdown(f"""
                    <div style="background:#F6F7FB; border:1px solid #DCE2EE; border-radius:11px; padding:10px 14px; margin-top:4px;">
                        <div style="font-size:11px; font-weight:700; text-transform:uppercase; color:#5E687E;">Valor Indenizado</div>
                        <div style="font-size:18px; font-weight:800; color:#6D1B9E; margin-top:2px;">{brl(valor_coberto)}</div>
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown("<hr style='margin:14px 0; border:none; border-top:1px solid #DCE2EE;'>", unsafe_allow_html=True)

            ap1, ap2 = st.columns(2)
            with ap1:
                numero_apolice = st.text_input("Número da Apólice", key=f"cad_numero_apolice_{ver}")
            with ap2:
                numero_proposta = st.text_input("Número da Proposta", key=f"cad_numero_proposta_{ver}")

            vg1, vg2 = st.columns(2)
            with vg1:
                vigencia_inicio = st.date_input("Início da Vigência", key=f"cad_vigencia_inicio_{ver}")
            with vg2:
                vigencia_fim = st.date_input("Término da Vigência", key=f"cad_vigencia_fim_{ver}")

    with col_dir:
        if is_ituran_cad:
            with st.container(border=True):
                st.markdown("""
                <div class="sec-header sec-header-blue">
                    <div>
                        <div class="sec-title">Parceria Ituran Brasil — Comissão</div>
                        <div class="sec-sub">Registro exclusivo de venda e comissão a receber (sem rastreador e sem boleto AD)</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                premio_total_it = st.number_input(
                    "Valor Total do Seguro Ituran (R$) *",
                    min_value=0.0,
                    step=10.0,
                    format="%.2f",
                    key=f"cad_premio_total_{ver}"
                )
                comissao_pct_it = st.number_input(
                    "Porcentagem da Comissão AD (%)",
                    min_value=0.0,
                    max_value=100.0,
                    step=0.5,
                    format="%.2f",
                    key=f"cad_ituran_pct_{ver}"
                )
                comissao_valor_it = mult_pct_brl(premio_total_it, comissao_pct_it)
                comissao_rec_it = st.checkbox("Comissão já foi recebida", key=f"cad_ituran_rec_{ver}")

                st.markdown(f"""
                <div class="resumo-ituran">
                    <div class="resumo-kicker">Resumo da Venda Ituran — Comissão a Receber</div>
                    <div class="resumo-total">{brl(comissao_valor_it)}</div>
                    <div class="resumo-grid">
                        <b>Valor Total do Seguro:</b> {brl(premio_total_it)}<br>
                        <b>Veículo:</b> {veiculo_modelo or 'Não informado'} &nbsp;|&nbsp; <b>Placa:</b> {veiculo_placa or '-'}<br>
                        <b>Franquia:</b> {franquia_str} &nbsp;|&nbsp; <b>Comissão:</b> {comissao_pct_it:.2f}%<br>
                        <b>Status:</b> {'Recebida' if comissao_rec_it else 'A Receber (aparece no quadro Ituran do Painel Executivo)'}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
                if st.button("Registrar Venda Ituran (Comissão)", key=f"btn_salvar_ituran_{ver}", type="primary", use_container_width=True):
                    if not cliente_nome.strip() or not veiculo_placa.strip():
                        st.error("Informe obrigatoriamente o Nome do Segurado e a Placa do Veículo.")
                    elif premio_total_it <= 0:
                        st.error("Informe o Valor Total do Seguro Ituran maior que R$ 0,00.")
                    else:
                        payload_it = {
                            "cliente_nome": cliente_nome.strip(),
                            "cliente_cpf": cliente_cpf.strip(),
                            "cliente_telefone": cliente_telefone.strip(),
                            "cliente_endereco": cliente_endereco.strip(),
                            "veiculo_modelo": veiculo_modelo.strip(),
                            "veiculo_placa": veiculo_placa.strip().upper(),
                            "veiculo_chassi": veiculo_chassi.strip().upper(),
                            "codigo_fipe": "",
                            "valor_fipe": 0.0,
                            "percentual_fipe": 100.0,
                            "seguradora": "Ituran Brasil",
                            "numero_apolice": numero_apolice.strip(),
                            "numero_proposta": numero_proposta.strip(),
                            "cobertura_tipo": pack_cobertura_franquia(cobertura_tipo, franquia_str),
                            "vigencia_inicio": vigencia_inicio.isoformat(),
                            "vigencia_fim": vigencia_fim.isoformat(),
                            "premio_liquido": 0.0,
                            "premio_total": float(to_dec(premio_total_it)),
                            "qtd_parcelas": 0,
                            "valor_seguro_mensal": 0.0,
                            "inclui_rastreador": False,
                            "valor_rastreador_mensal": 0.0,
                            "valor_total_cliente": 0.0,
                            "dia_vencimento_real": 15,
                            "comissao_pct": float(to_dec(comissao_pct_it)),
                            "comissao_valor": comissao_valor_it,
                            "comissao_recebida": bool(comissao_rec_it),
                            "status_contrato": "Ativo"
                        }
                        res_it = supabase.table("seguros_apolices").insert(payload_it).execute()
                        if res_it.data:
                            limpar_cache()
                            resetar_formulario_cadastro(
                                mensagem_sucesso=f"Venda Ituran de {cliente_nome.strip()} ({veiculo_placa.strip().upper()}) registrada com comissão de {brl(comissao_valor_it)} ({comissao_pct_it:.2f}%).",
                                ultimo_cliente_salvo={
                                    "nome": cliente_nome.strip(),
                                    "cpf": cliente_cpf.strip(),
                                    "telefone": cliente_telefone.strip(),
                                    "endereco": cliente_endereco.strip(),
                                }
                            )
                            st.rerun()
        else:
            with st.container(border=True):
                st.markdown("""
                <div class="sec-header sec-header-crimson">
                    <div>
                        <div class="sec-title">Estrutura Financeira do Contrato</div>
                        <div class="sec-sub">Com rastreador AD (boleto na AD) ou Somente Seguro (cliente paga direto à seguradora)</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                p1, p2 = st.columns(2)
                with p1:
                    premio_total = st.number_input("Prêmio Total (R$)", min_value=0.0, step=0.01, format="%.2f", key=f"cad_premio_total_{ver}")
                with p2:
                    premio_liquido = st.number_input("Prêmio Líquido (R$)", min_value=0.0, step=0.01, format="%.2f", key=f"cad_premio_liquido_{ver}")

                q1, q2, q3 = st.columns(3)
                with q1:
                    qtd_parcelas = st.number_input("Parcelas", min_value=1, max_value=36, step=1, key=f"cad_qtd_parcelas_{ver}")
                with q2:
                    valor_seguro_mensal = st.number_input("Parcela Seguro (R$)", min_value=0.0, step=0.01, format="%.2f", key=f"cad_valor_seguro_mensal_{ver}")
                with q3:
                    dia_vencimento_real = st.number_input("Dia Venc.", min_value=1, max_value=31, step=1, key=f"cad_dia_vencimento_{ver}")

                parcelas_pdf = st.session_state.get("parcelas_pdf_atual", [])
                if f"cad_parc_pagas_{ver}" not in st.session_state:
                    if parcelas_pdf and len(parcelas_pdf) == int(qtd_parcelas):
                        sugestao_pagas = sum(1 for p in parcelas_pdf if parse_date_safe(p["vencimento"]) < hoje)
                    else:
                        sugestao_pagas = sum(
                            1 for i in range(int(qtd_parcelas))
                            if add_months(vigencia_inicio, i, int(dia_vencimento_real)) < hoje
                        )
                    st.session_state[f"cad_parc_pagas_{ver}"] = min(int(sugestao_pagas), int(qtd_parcelas))
                elif st.session_state[f"cad_parc_pagas_{ver}"] > int(qtd_parcelas):
                    st.session_state[f"cad_parc_pagas_{ver}"] = int(qtd_parcelas)

                parcelas_ja_pagas = st.number_input(
                    "Parcelas já liquidadas (contratos em andamento)",
                    min_value=0,
                    max_value=int(qtd_parcelas),
                    step=1,
                    key=f"cad_parc_pagas_{ver}"
                )

                st.markdown("<hr style='margin:14px 0; border:none; border-top:1px solid #DCE2EE;'>", unsafe_allow_html=True)
                st.markdown("<div style='font-weight:700; font-size:13px; color:#181D2B; margin-bottom:4px;'>Serviço de Rastreamento AD</div>", unsafe_allow_html=True)
                inclui_rastreador = st.toggle("Incluir rastreador AD neste contrato (boleto vem para a AD)", value=False, key=f"cad_toggle_rastr_{ver}")

                k_tot_cli = f"cad_tot_cli_{ver}"
                k_val_rastr = f"cad_val_rastr_{ver}"
                k_prev_modo = f"cad_prev_modo_rastr_{ver}"

                if inclui_rastreador:
                    modo_rastr = st.radio(
                        "Definição do valor mensal",
                        ["Informar Valor Total do Boleto", "Informar Valor Fixo do Rastreador"],
                        horizontal=True,
                        key=f"cad_radio_rastr_{ver}",
                        label_visibility="collapsed"
                    )
                    if st.session_state.get(k_prev_modo) != modo_rastr:
                        st.session_state[k_prev_modo] = modo_rastr
                        st.session_state[k_tot_cli] = 0.0
                        st.session_state[k_val_rastr] = 0.0

                    if modo_rastr == "Informar Valor Total do Boleto":
                        tipo_cobranca = "rastreador_total_boleto"
                        if k_tot_cli not in st.session_state:
                            st.session_state[k_tot_cli] = 0.0
                        valor_total_cliente = st.number_input(
                            "Valor Total do Boleto do Cliente (R$)",
                            min_value=0.0,
                            step=0.01,
                            format="%.2f",
                            key=k_tot_cli
                        )
                        valor_informado_calc = float(to_dec(valor_total_cliente))
                        if valor_informado_calc == 0.0:
                            valor_rastreador_mensal = 0.0
                            st.caption("Digite acima o valor total do boleto cobrado do cliente para calcular a parte do rastreador AD.")
                        else:
                            if to_dec(valor_total_cliente) < to_dec(valor_seguro_mensal):
                                st.warning(f"O valor do boleto ({brl(valor_total_cliente)}) está menor que a parcela da seguradora ({brl(valor_seguro_mensal)}).")
                            valor_rastreador_mensal = sub_brl(valor_total_cliente, valor_seguro_mensal, nao_negativo=True)
                            st.caption(f"Descontando a seguradora ({brl(valor_seguro_mensal)}), a receita do rastreador AD fica em {brl(valor_rastreador_mensal)}/mês.")
                    else:
                        tipo_cobranca = "rastreador_fixo"
                        if k_val_rastr not in st.session_state:
                            st.session_state[k_val_rastr] = 0.0
                        valor_rastreador_mensal = st.number_input(
                            "Mensalidade Fixa do Rastreador AD (R$)",
                            min_value=0.0,
                            step=0.01,
                            format="%.2f",
                            key=k_val_rastr
                        )
                        valor_informado_calc = float(to_dec(valor_rastreador_mensal))
                        if valor_informado_calc == 0.0:
                            valor_total_cliente = 0.0
                            st.caption("Digite acima a mensalidade do rastreador AD para calcular o valor total do boleto.")
                        else:
                            valor_total_cliente = soma_brl(valor_seguro_mensal, valor_rastreador_mensal)
                            st.caption(f"Somando seguro ({brl(valor_seguro_mensal)}) + rastreador ({brl(valor_rastreador_mensal)}), o total fica em {brl(valor_total_cliente)}/mês.")
                else:
                    st.session_state.pop(k_tot_cli, None)
                    st.session_state.pop(k_val_rastr, None)
                    st.session_state.pop(k_prev_modo, None)
                    tipo_cobranca = "so_seguro_controle"
                    valor_rastreador_mensal = 0.0
                    valor_total_cliente = float(to_dec(valor_seguro_mensal))
                    valor_informado_calc = 0.0
                    st.info("Somente Seguro (Controle Interno): o cliente paga diretamente à seguradora. Não entra no faturamento AD, receita de rastreador nem alertas de repasse.")

                cronograma_base = gerar_cronograma_parcelas(
                    vigencia_inicio=vigencia_inicio,
                    qtd_parcelas=int(qtd_parcelas),
                    dia_vencimento=int(dia_vencimento_real),
                    valor_seguro=float(to_dec(valor_seguro_mensal)),
                    tipo_cobranca=tipo_cobranca,
                    valor_informado=float(to_dec(valor_informado_calc)),
                    parcelas_extraidas=parcelas_pdf,
                    parcelas_pagas_manual=int(parcelas_ja_pagas)
                )

                sig_prev = (
                    f"{ver}_{vigencia_inicio}_{int(qtd_parcelas)}_{int(dia_vencimento_real)}_"
                    f"{to_dec(valor_seguro_mensal)}_{tipo_cobranca}_"
                    f"{to_dec(valor_informado_calc)}_{int(parcelas_ja_pagas)}_{len(parcelas_pdf)}"
                )
                df_prev_in = pd.DataFrame([
                    {
                        "numero_parcela": int(p["numero_parcela"]),
                        "data_vencimento": parse_date_safe(p["data_vencimento"]),
                        "valor_seguro_real": float(to_dec(p["valor_seguro_real"])),
                        "valor_rastreador": float(to_dec(p["valor_rastreador"])),
                        "valor_total_cliente": float(to_dec(p["valor_total_cliente"])),
                        "cliente_pagou": bool(p["cliente_pagou"]),
                    }
                    for p in cronograma_base
                ])

                with st.expander(f"Conferir / Ajustar Cronograma Exato ({len(df_prev_in)} parcelas)", expanded=bool(parcelas_pdf)):
                    st.caption("Datas e centavos fiéis à apólice. Edite qualquer linha antes de salvar, se necessário.")
                    df_prev_ed = st.data_editor(
                        df_prev_in,
                        key=f"cad_prev_editor_{sig_prev}",
                        use_container_width=True,
                        hide_index=True,
                        column_config={
                            "numero_parcela": st.column_config.NumberColumn("Parc.", min_value=1, max_value=36, step=1, format="%d"),
                            "data_vencimento": st.column_config.DateColumn("Vencimento", format="DD/MM/YYYY"),
                            "valor_seguro_real": st.column_config.NumberColumn("Seguro (R$)", min_value=0.0, step=0.01, format="%.2f"),
                            "valor_rastreador": st.column_config.NumberColumn("Rastreador AD (R$)", min_value=0.0, step=0.01, format="%.2f"),
                            "valor_total_cliente": st.column_config.NumberColumn("Total Boleto (R$)", min_value=0.0, step=0.01, format="%.2f"),
                            "cliente_pagou": st.column_config.CheckboxColumn("Quitada"),
                        }
                    )

                cronograma_final = []
                for _, row_p in df_prev_ed.iterrows():
                    v_seg_f = float(to_dec(row_p["valor_seguro_real"]))
                    v_rastr_f = float(to_dec(row_p["valor_rastreador"])) if inclui_rastreador else 0.0
                    v_tot_f = float(to_dec(row_p["valor_total_cliente"])) if inclui_rastreador else v_seg_f

                    if inclui_rastreador and valor_informado_calc > 0 and soma_brl(v_seg_f, v_rastr_f) != v_tot_f:
                        if tipo_cobranca == "rastreador_total_boleto":
                            v_rastr_f = sub_brl(v_tot_f, v_seg_f, nao_negativo=True)
                            if to_dec(v_tot_f) < to_dec(v_seg_f):
                                v_tot_f = v_seg_f
                        else:
                            v_tot_f = soma_brl(v_seg_f, v_rastr_f)

                    dt_iso = parse_date_safe(row_p["data_vencimento"]).isoformat()
                    ja_pg = bool(row_p["cliente_pagou"])
                    cronograma_final.append({
                        "numero_parcela": int(row_p["numero_parcela"]),
                        "total_parcelas": len(df_prev_ed),
                        "data_vencimento": dt_iso,
                        "valor_seguro_real": v_seg_f,
                        "valor_rastreador": v_rastr_f,
                        "valor_total_cliente": v_tot_f,
                        "cliente_pagou": ja_pg,
                        "data_pagamento_cliente": dt_iso if ja_pg else None,
                        "repasse_seguradora_pago": ja_pg,
                        "data_repasse_seguradora": dt_iso if ja_pg else None,
                    })

                pagas_fin = [p for p in cronograma_final if p["cliente_pagou"]]
                abertas_fin = [p for p in cronograma_final if not p["cliente_pagou"]]
                ja_recebido_cli = soma_serie_brl([p["valor_total_cliente"] for p in pagas_fin])
                ja_repassado_seg = soma_serie_brl([p["valor_seguro_real"] for p in pagas_fin])
                ganho_rastr_ate_hoje = soma_serie_brl([p["valor_rastreador"] for p in pagas_fin])
                falta_receber_cli = soma_serie_brl([p["valor_total_cliente"] for p in abertas_fin])
                soma_seg_contrato = soma_serie_brl([p["valor_seguro_real"] for p in cronograma_final])
                nome_seg_exib = seguradora if seguradora else "Seguradora"

                if inclui_rastreador:
                    if valor_informado_calc <= 0:
                        st.markdown(f"""
                        <div class="resumo-executivo">
                            <div class="resumo-kicker">Boleto AD + Rastreador • Aguardando Valor</div>
                            <div class="resumo-total">R$ 0,00 <span style="font-size:14px; font-weight:600; opacity:0.8;">/ mês</span></div>
                            <div class="resumo-grid">
                                <b>Informe acima</b> o valor total do boleto ou a mensalidade do rastreador AD para calcular o resumo.<br>
                                <b>Parcela Seguro ({nome_seg_exib}):</b> {brl(valor_seguro_mensal)} &nbsp;|&nbsp; <b>Franquia:</b> {franquia_str}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div class="resumo-executivo">
                            <div class="resumo-kicker">Boleto AD + Rastreador • Mensalidade Consolidada</div>
                            <div class="resumo-total">{brl(valor_total_cliente)} <span style="font-size:14px; font-weight:600; opacity:0.8;">/ mês</span></div>
                            <div class="resumo-grid">
                                <b>Repasse Líquido:</b> {brl(valor_seguro_mensal)} para {nome_seg_exib} (Dia {int(dia_vencimento_real)} • Soma: {brl(soma_seg_contrato)})<br>
                                <b>Rastreador AD:</b> {brl(valor_rastreador_mensal)}/mês &nbsp;|&nbsp; <b>Franquia:</b> {franquia_str}<br>
                                <b>Já Pago ({len(pagas_fin):02d}/{len(cronograma_final):02d}):</b> Cliente {brl(ja_recebido_cli)} • Repassado {brl(ja_repassado_seg)}<br>
                                <b>Receita AD Recebida:</b> {brl(ganho_rastr_ate_hoje)} &nbsp;|&nbsp; <b>Restante ({len(abertas_fin)}x):</b> {brl(falta_receber_cli)}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="resumo-executivo">
                        <div class="resumo-kicker">Somente Seguro • Controle Interno (Direto na Seguradora)</div>
                        <div class="resumo-total">{brl(valor_seguro_mensal)} <span style="font-size:14px; font-weight:600; opacity:0.8;">/ mês</span></div>
                        <div class="resumo-grid">
                            <b>Destino:</b> Cliente paga direto para {nome_seg_exib} (Dia {int(dia_vencimento_real)} • Soma: {brl(soma_seg_contrato)})<br>
                            <b>Franquia:</b> {franquia_str} &nbsp;|&nbsp; <b>Caixa AD:</b> R$ 0,00 (apenas controle de apólice e renovação)
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
                if st.button("Registrar Apólice e Gerar Cronograma", key=f"btn_salvar_ap_{ver}", type="primary", use_container_width=True):
                    if not cliente_nome.strip() or not veiculo_placa.strip():
                        st.error("Informe obrigatoriamente o Nome do Segurado e a Placa do Veículo.")
                    elif seg_sel == "Outra Seguradora" and not seguradora:
                        st.error("Digite o nome da nova seguradora antes de salvar.")
                    elif soma_seg_contrato <= 0:
                        st.error("Informe o valor da Parcela do Seguro maior que R$ 0,00.")
                    elif inclui_rastreador and valor_informado_calc <= 0:
                        st.error("Você ativou o rastreador AD: informe o Valor Total do Boleto ou a Mensalidade do Rastreador maior que R$ 0,00.")
                    elif inclui_rastreador and tipo_cobranca == "rastreador_total_boleto" and to_dec(valor_total_cliente) < to_dec(valor_seguro_mensal):
                        st.error(f"O Valor Total do Boleto ({brl(valor_total_cliente)}) não pode ser menor que a parcela da seguradora ({brl(valor_seguro_mensal)}).")
                    else:
                        payload_ap = {
                            "cliente_nome": cliente_nome.strip(),
                            "cliente_cpf": cliente_cpf.strip(),
                            "cliente_telefone": cliente_telefone.strip(),
                            "cliente_endereco": cliente_endereco.strip(),
                            "veiculo_modelo": veiculo_modelo.strip(),
                            "veiculo_placa": veiculo_placa.strip().upper(),
                            "veiculo_chassi": veiculo_chassi.strip().upper(),
                            "codigo_fipe": normalizar_codigo_fipe(codigo_fipe),
                            "valor_fipe": float(to_dec(valor_fipe)),
                            "percentual_fipe": float(to_dec(percentual_fipe)),
                            "seguradora": seguradora.strip(),
                            "numero_apolice": numero_apolice.strip(),
                            "numero_proposta": numero_proposta.strip(),
                            "cobertura_tipo": pack_cobertura_franquia(cobertura_tipo, franquia_str),
                            "vigencia_inicio": vigencia_inicio.isoformat(),
                            "vigencia_fim": vigencia_fim.isoformat(),
                            "premio_liquido": float(to_dec(premio_liquido)),
                            "premio_total": float(to_dec(premio_total)) if premio_total > 0 else soma_seg_contrato,
                            "qtd_parcelas": len(cronograma_final),
                            "valor_seguro_mensal": float(to_dec(valor_seguro_mensal)),
                            "inclui_rastreador": bool(inclui_rastreador),
                            "valor_rastreador_mensal": float(to_dec(valor_rastreador_mensal)),
                            "valor_total_cliente": float(to_dec(valor_total_cliente)),
                            "dia_vencimento_real": int(dia_vencimento_real),
                            "comissao_pct": 0.0,
                            "comissao_valor": 0.0,
                            "comissao_recebida": False,
                            "status_contrato": "Ativo"
                        }
                        res_ins = supabase.table("seguros_apolices").insert(payload_ap).execute()
                        if res_ins.data:
                            novo_id = res_ins.data[0]["id"]
                            for item_p in cronograma_final:
                                item_p["apolice_id"] = novo_id
                            supabase.table("seguros_parcelas").insert(cronograma_final).execute()

                            limpar_cache()
                            mod_salva = "Boleto AD + Rastreador" if inclui_rastreador else "Somente Seguro (Controle Interno)"
                            resetar_formulario_cadastro(
                                mensagem_sucesso=f"Apólice de {cliente_nome.strip()} ({veiculo_placa.strip().upper()}) registrada em {mod_salva} com {len(cronograma_final)} parcelas (ciclo 01/{len(cronograma_final):02d} a {len(cronograma_final):02d}/{len(cronograma_final):02d}).",
                                ultimo_cliente_salvo={
                                    "nome": cliente_nome.strip(),
                                    "cpf": cliente_cpf.strip(),
                                    "telefone": cliente_telefone.strip(),
                                    "endereco": cliente_endereco.strip(),
                                }
                            )
                            st.rerun()

# ==============================================================================
# ABA 3: FINANCEIRO & REPASSES (EXCLUSIVO CONTRATOS COM BOLETO NA AD)
# ==============================================================================
with tab_mensal:
    if df_parcelas_ad.empty or df_apolices.empty:
        st.markdown('<div class="empty-state">Nenhum contrato com boleto AD + Rastreador registrado ainda. (Contratos Somente Seguro e Ituran não entram em repasses AD.)</div>', unsafe_allow_html=True)
        if not df_apolices.empty:
            st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
            if st.button(
                "**Demonstrativo Acumulado por Cliente (Todas as Modalidades)**\n*Clique para visualizar Boleto AD, Somente Seguro e Ituran*",
                key="btn_demo_modal",
                use_container_width=True
            ):
                modal_demonstrativo_clientes()
    else:
        df_ap_ad = df_apolices[df_apolices["id"].isin(ids_boleto_ad)]

        pf_esq, pf_dir = st.columns([2.6, 1.8], vertical_alignment="center")
        with pf_esq:
            st.markdown("""
            <div class="sec-header sec-header-crimson" style="margin-top:0;">
                <div>
                    <div class="sec-title">Posição Financeira Acumulada (Boletos AD)</div>
                    <div class="sec-sub">Contratos com rastreador AD — separação exata entre repasse às seguradoras e receita própria</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        with pf_dir:
            opcoes_cli_pos = {"__TODOS__": "Todos os Contratos AD (Geral)"}
            for _, ap_o in df_ap_ad.iterrows():
                tag_o = " [Renovada]" if eh_renovada(ap_o) else ""
                opcoes_cli_pos[ap_o["id"]] = f"{ap_o['cliente_nome']} • {ap_o['veiculo_placa']}{tag_o}"
            esc_pos_id = st.selectbox(
                "Escopo da posição acumulada",
                list(opcoes_cli_pos.keys()),
                format_func=lambda cid: opcoes_cli_pos[cid],
                key="sel_pos_cliente",
                label_visibility="collapsed"
            )

        df_p_pos = df_parcelas_ad if esc_pos_id == "__TODOS__" else df_parcelas_ad[df_parcelas_ad["apolice_id"] == esc_pos_id]
        tot_recebido_geral = soma_serie_brl(df_p_pos[df_p_pos["cliente_pagou"]]["valor_total_cliente"])
        tot_repassado_geral = soma_serie_brl(df_p_pos[df_p_pos["repasse_seguradora_pago"]]["valor_seguro_real"])
        tot_rastr_recebido = soma_serie_brl(df_p_pos[df_p_pos["cliente_pagou"]]["valor_rastreador"])
        tot_falta_receber = soma_serie_brl(df_p_pos[~df_p_pos["cliente_pagou"]]["valor_total_cliente"])

        ga1, ga2, ga3, ga4 = st.columns(4)
        with ga1:
            st.markdown(f"""
            <div class="kpi-card kpi-accent-purple">
                <div class="kpi-label">Já Recebido de Clientes</div>
                <div class="kpi-value kpi-value-purple">{brl(tot_recebido_geral)}</div>
                <div class="kpi-meta">Boletos AD já liquidados</div>
            </div>
            """, unsafe_allow_html=True)
        with ga2:
            st.markdown(f"""
            <div class="kpi-card kpi-accent-amber">
                <div class="kpi-label">Repassado Seguradoras</div>
                <div class="kpi-value kpi-value-amber">{brl(tot_repassado_geral)}</div>
                <div class="kpi-meta">Valor líquido já repassado</div>
            </div>
            """, unsafe_allow_html=True)
        with ga3:
            st.markdown(f"""
            <div class="kpi-card kpi-accent-emerald">
                <div class="kpi-label">Receita Rastreador AD</div>
                <div class="kpi-value kpi-value-emerald">{brl(tot_rastr_recebido)}</div>
                <div class="kpi-meta">Receita própria acumulada</div>
            </div>
            """, unsafe_allow_html=True)
        with ga4:
            st.markdown(f"""
            <div class="kpi-card kpi-accent-crimson">
                <div class="kpi-label">Saldo Futuro a Receber</div>
                <div class="kpi-value kpi-value-crimson">{brl(tot_falta_receber)}</div>
                <div class="kpi-meta">Parcelas restantes em aberto</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

        if st.button(
            "**Demonstrativo Acumulado por Cliente (Boleto AD, Somente Seguro e Ituran)**\n*Clique para abrir a tabela consolidada completa sobreposta na tela*",
            key="btn_demo_modal",
            use_container_width=True
        ):
            modal_demonstrativo_clientes()

        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown("""
            <div class="sec-header">
                <div>
                    <div class="sec-title">Baixa Mensal de Pagamentos e Repasses (Boletos AD)</div>
                    <div class="sec-sub">Clique no cliente para ver detalhes/corrigir parcelas ou confirme o pagamento em 1 clique</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            fm1, fm2, fm3, fm4 = st.columns([1.1, 0.9, 1.4, 1.6])
            with fm1:
                mes_sel = st.selectbox("Mês de Referência", list(MESES_PT.keys()), format_func=lambda m: MESES_PT[m], index=hoje.month - 1)
            with fm2:
                anos_disp = sorted(list(set(df_parcelas_ad["dt_venc"].dt.year.tolist() + [hoje.year])))
                ano_sel = st.selectbox("Ano", anos_disp, index=anos_disp.index(hoje.year))
            with fm3:
                filtro_st = st.selectbox("Situação", ["Todos", "Em Aberto", "Quitados", "Vencidos / Urgentes (2 dias)"])
            with fm4:
                busca_m = st.text_input("Pesquisar cliente, placa ou seguradora", key="busca_mensal").strip().lower()

            df_m = df_parcelas_ad[
                (df_parcelas_ad["dt_venc"].dt.month == mes_sel) &
                (df_parcelas_ad["dt_venc"].dt.year == ano_sel)
            ].merge(df_apolices, left_on="apolice_id", right_on="id", suffixes=("", "_ap")).sort_values("data_vencimento")

            if busca_m:
                df_m = df_m[
                    df_m["cliente_nome"].str.lower().str.contains(busca_m, na=False) |
                    df_m["veiculo_placa"].str.lower().str.contains(busca_m, na=False) |
                    df_m["seguradora"].str.lower().str.contains(busca_m, na=False)
                ]

            if filtro_st == "Em Aberto":
                df_m = df_m[~df_m["cliente_pagou"]]
            elif filtro_st == "Quitados":
                df_m = df_m[df_m["cliente_pagou"]]
            elif filtro_st == "Vencidos / Urgentes (2 dias)":
                df_m = df_m[(~df_m["cliente_pagou"]) & (df_m["dt_venc"].dt.date <= hoje + timedelta(days=2))]

            st.markdown("<hr style='margin:12px 0; border:none; border-top:1px solid #DCE2EE;'>", unsafe_allow_html=True)

            if df_m.empty:
                st.markdown(f'<div class="empty-state">Nenhum boleto AD encontrado para {MESES_PT[mes_sel]}/{ano_sel} com os filtros aplicados.</div>', unsafe_allow_html=True)
            else:
                for _, r in df_m.iterrows():
                    dt_v = parse_date_safe(r["data_vencimento"])
                    quitado = bool(r["cliente_pagou"] and r["repasse_seguradora_pago"])
                    st_lbl = status_vencimento_texto(dt_v, quitado)
                    urg = eh_parcela_urgente(dt_v, quitado)
                    pref_fin = "fin_card_urg_" if urg else "fin_card_ok_"

                    col_card_m, col_acao_m = st.columns([4.5, 1.5], vertical_alignment="center")
                    with col_card_m:
                        lbl_fin = (
                            f"**{r['cliente_nome']}**   `{r['veiculo_placa']}`   •   {r['seguradora']}\n"
                            f"*Parcela {int(r['numero_parcela']):02d}/{int(r['total_parcelas']):02d}  •  {st_lbl}  •  Total: {brl(r['valor_total_cliente'])}  •  Clique para detalhes*"
                        )
                        if st.button(lbl_fin, key=f"{pref_fin}{r['id']}", use_container_width=True):
                            modal_cliente_completo(r["apolice_id"])
                    with col_acao_m:
                        if quitado:
                            if st.button("Quitado • Desfazer", key=f"fin_unpay_{r['id']}", use_container_width=True):
                                supabase.table("seguros_parcelas").update({
                                    "cliente_pagou": False,
                                    "data_pagamento_cliente": None,
                                    "repasse_seguradora_pago": False,
                                    "data_repasse_seguradora": None
                                }).eq("id", r["id"]).execute()
                                limpar_cache()
                                st.rerun()
                        else:
                            if st.button(f"Confirmar • {brl(r['valor_total_cliente'])}", key=f"fin_pay_{r['id']}", type="primary", use_container_width=True):
                                supabase.table("seguros_parcelas").update({
                                    "cliente_pagou": True,
                                    "data_pagamento_cliente": hoje.isoformat(),
                                    "repasse_seguradora_pago": True,
                                    "data_repasse_seguradora": hoje.isoformat()
                                }).eq("id", r["id"]).execute()
                                limpar_cache()
                                st.rerun()

# ==============================================================================
# ABA 4: RENOVAÇÕES PRÓXIMAS (VENCIDAS & 30 DIAS CLICÁVEIS + CONFIRMAÇÃO SEGURA)
# ==============================================================================
@st.dialog("Renovações — Clientes do Período", width="large")
def modal_renovacoes_grupo(tipo_grupo: str):
    if df_apolices.empty:
        st.info("Nenhuma apólice registrada.")
        return

    df_at = df_apolices[~df_apolices.apply(eh_renovada, axis=1)].copy()
    df_at["dias_para_fim"] = df_at["vigencia_fim"].apply(lambda d: (parse_date_safe(d) - hoje).days)

    if tipo_grupo == "vencidas":
        st.subheader("Vigências Vencidas — Renovação Imediata")
        st.caption("Clique em 'Renovar...' para confirmar se mantém os termos ou substitui por nova apólice")
        df_sub = df_at[df_at["dias_para_fim"] < 0].sort_values("dias_para_fim")
        msg_vazio = "Nenhuma apólice com vigência vencida no momento."
    else:
        st.subheader("Vigências Vencendo em 30 Dias")
        st.caption("Clique em 'Renovar...' para confirmar se mantém os termos ou substitui por nova apólice")
        df_sub = df_at[(df_at["dias_para_fim"] >= 0) & (df_at["dias_para_fim"] <= 30)].sort_values("dias_para_fim")
        msg_vazio = "Nenhuma apólice vencendo nos próximos 30 dias."

    if df_sub.empty:
        st.success(msg_vazio)
        return

    for _, ap in df_sub.iterrows():
        dt_fim = parse_date_safe(ap["vigencia_fim"])
        dias = int(ap["dias_para_fim"])
        if dias < 0:
            pill = f'<span class="pill pill-danger">Vencida há {abs(dias)}d ({dt_fim.strftime("%d/%m/%Y")})</span>'
        elif dias == 0:
            pill = f'<span class="pill pill-danger">VENCE HOJE ({dt_fim.strftime("%d/%m/%Y")})</span>'
        else:
            pill = f'<span class="pill pill-warn">Vence em {dias} dia(s) ({dt_fim.strftime("%d/%m/%Y")})</span>'

        is_it = eh_ituran(ap["seguradora"])
        _, franq_r = parse_cobertura_franquia(ap)
        val_txt = f"Seguro: {brl(ap['premio_total'])} (Comissão {float(to_dec(ap.get('comissao_pct'))):.1f}%)" if is_it else f"Mensalidade: {brl(ap['valor_total_cliente'])}"

        c1, c2, c3 = st.columns([3.2, 2.2, 1.5], vertical_alignment="center")
        with c1:
            st.markdown(
                f"**{ap['cliente_nome']}** &nbsp; `{ap['veiculo_placa']}` • {ap['seguradora']}<br>"
                f"<small>{ap['veiculo_modelo'] or 'Veículo'} • Tel: **{ap['cliente_telefone'] or 'N/I'}** • Franquia: {franq_r}</small>",
                unsafe_allow_html=True
            )
        with c2:
            st.markdown(f"{pill}<br><small>{val_txt}</small>", unsafe_allow_html=True)
        with c3:
            if st.button("Renovar...", key=f"mrg_ren_{tipo_grupo}_{ap['id']}", type="primary", use_container_width=True):
                st.session_state["abrir_modal_renovacao_id"] = ap["id"]
                st.rerun()
        st.markdown("<hr style='margin:6px 0; border:none; border-top:1px solid #DCE2EE;'>", unsafe_allow_html=True)

with tab_renovacoes:
    if df_apolices.empty:
        st.markdown('<div class="empty-state">Nenhuma apólice registrada até o momento.</div>', unsafe_allow_html=True)
    else:
        df_ativas_ren = df_apolices[~df_apolices.apply(eh_renovada, axis=1)].copy()
        df_ativas_ren["dias_para_fim"] = df_ativas_ren["vigencia_fim"].apply(lambda d: (parse_date_safe(d) - hoje).days)

        qtd_vencidas_ren = int((df_ativas_ren["dias_para_fim"] < 0).sum())
        qtd_30d_ren = int(((df_ativas_ren["dias_para_fim"] >= 0) & (df_ativas_ren["dias_para_fim"] <= 30)).sum())

        opcoes_janela_ren = [
            "Vencidas e Próximos 30 dias",
            "Somente Vigências Vencidas",
            "Somente Vencendo em 30 dias",
            "Todas ordenadas por vencimento"
        ]
        if st.session_state.get("sel_janela_ren") not in opcoes_janela_ren:
            st.session_state["sel_janela_ren"] = "Vencidas e Próximos 30 dias"

        rr1, rr2 = st.columns(2)
        with rr1:
            key_v = "ren_kpi_vencidas_urg" if qtd_vencidas_ren > 0 else "ren_kpi_vencidas"
            sub_v = "Clique para ver os clientes vencidos" if qtd_vencidas_ren > 0 else "Nenhuma vigência vencida — clique para conferir"
            if st.button(
                f"VIGÊNCIAS VENCIDAS\n**{qtd_vencidas_ren} cliente(s)**\n*{sub_v}*",
                key=key_v,
                use_container_width=True
            ):
                st.session_state["sel_janela_ren"] = "Somente Vigências Vencidas"
                modal_renovacoes_grupo("vencidas")
        with rr2:
            key_30 = "ren_kpi_30d_urg" if qtd_30d_ren > 0 else "ren_kpi_30d"
            sub_30 = "Clique para ver quem vence nos próximos 30 dias" if qtd_30d_ren > 0 else "Nenhuma vencendo em 30 dias — clique para conferir"
            if st.button(
                f"VENCENDO EM 30 DIAS\n**{qtd_30d_ren} cliente(s)**\n*{sub_30}*",
                key=key_30,
                use_container_width=True
            ):
                st.session_state["sel_janela_ren"] = "Somente Vencendo em 30 dias"
                modal_renovacoes_grupo("30d")

        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            rh_esq, rh_dir = st.columns([2.6, 1.8], vertical_alignment="center")
            with rh_esq:
                st.markdown("""
                <div class="sec-header sec-header-amber">
                    <div>
                        <div class="sec-title">Controle de Renovação de Apólices (12 Meses)</div>
                        <div class="sec-sub">Clique no cliente para abrir a ficha ou em 'Renovar...' para escolher entre manter os termos ou substituir</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with rh_dir:
                janela_ren = st.selectbox(
                    "Filtro de renovações",
                    opcoes_janela_ren,
                    key="sel_janela_ren",
                    label_visibility="collapsed"
                )

            df_ren_show = df_ativas_ren.sort_values("dias_para_fim")
            if janela_ren == "Vencidas e Próximos 30 dias":
                df_ren_show = df_ren_show[df_ren_show["dias_para_fim"] <= 30]
            elif janela_ren == "Somente Vigências Vencidas":
                df_ren_show = df_ren_show[df_ren_show["dias_para_fim"] < 0]
            elif janela_ren == "Somente Vencendo em 30 dias":
                df_ren_show = df_ren_show[(df_ren_show["dias_para_fim"] >= 0) & (df_ren_show["dias_para_fim"] <= 30)]

            if df_ren_show.empty:
                st.markdown('<div class="empty-state">Nenhuma apólice encontrada para este filtro de renovação.</div>', unsafe_allow_html=True)
            else:
                for _, ap in df_ren_show.iterrows():
                    dt_fim = parse_date_safe(ap["vigencia_fim"])
                    dias = int(ap["dias_para_fim"])
                    if dias < 0:
                        txt_prazo = f"VIGÊNCIA VENCIDA HÁ {abs(dias)} DIA(S) ({dt_fim.strftime('%d/%m/%Y')})"
                    elif dias == 0:
                        txt_prazo = f"VIGÊNCIA VENCE HOJE ({dt_fim.strftime('%d/%m/%Y')})"
                    else:
                        txt_prazo = f"Vence em {dias} dia(s) ({dt_fim.strftime('%d/%m/%Y')})"

                    is_it = eh_ituran(ap["seguradora"])
                    val_info = f"Seguro: {brl(ap['premio_total'])} (Comissão {float(to_dec(ap.get('comissao_pct'))):.1f}%)" if is_it else f"Mensalidade: {brl(ap['valor_total_cliente'])}"

                    col_rc, col_rb = st.columns([4.6, 1.4], vertical_alignment="center")
                    with col_rc:
                        lbl_ren = (
                            f"**{ap['cliente_nome']}**   `{ap['veiculo_placa']}`   •   {ap['seguradora']}\n"
                            f"*{ap['veiculo_modelo'] or 'Veículo'}  •  {txt_prazo}  •  {val_info}*"
                        )
                        if st.button(lbl_ren, key=f"ren_card_{ap['id']}", use_container_width=True):
                            modal_cliente_completo(ap["id"])
                    with col_rb:
                        if st.button("Renovar...", key=f"tab_ren_ok_{ap['id']}", type="primary", use_container_width=True):
                            modal_confirmar_renovacao(ap["id"])

# ==============================================================================
# ABA 5: CARTEIRA DE APÓLICES (COM ETIQUETA DE CICLO ATIVO / RENOVADA)
# ==============================================================================
with tab_carteira:
    if df_apolices.empty:
        st.markdown('<div class="empty-state">Carteira sem registros. Cadastre a primeira apólice na aba Nova Apólice.</div>', unsafe_allow_html=True)
    else:
        with st.container(border=True):
            st.markdown("""
            <div class="sec-header">
                <div>
                    <div class="sec-title">Consulta Geral da Carteira</div>
                    <div class="sec-sub">Clique sobre o cliente para abrir todos os veículos e ciclos do CPF (Ativo e Renovada / Concluída)</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            fc1, fc2, fc3, fc4 = st.columns([2.0, 1.2, 1.3, 1.2])
            with fc1:
                busca_c = st.text_input("Buscar por cliente, CPF, placa ou apólice", key="busca_carteira").strip().lower()
            with fc2:
                segs_list = ["Todas"] + sorted(df_apolices["seguradora"].dropna().unique().tolist())
                seg_filt = st.selectbox("Seguradora", segs_list, key="filt_seg_cart")
            with fc3:
                mod_filt = st.selectbox("Modalidade", ["Todas", "Boleto AD + Rastreador", "Somente Seguro", "Ituran (Comissão)"], key="filt_mod_cart")
            with fc4:
                st_vig_filt = st.selectbox(
                    "Vigência / Ciclo",
                    ["Todas", "Ativas", "Vencendo em 30 dias", "Vencidas", "Renovadas / Concluídas"],
                    key="filt_vig_cart"
                )

            df_cart = df_apolices.copy()
            if busca_c:
                df_cart = df_cart[
                    df_cart["cliente_nome"].str.lower().str.contains(busca_c, na=False) |
                    df_cart["cliente_cpf"].fillna("").str.lower().str.contains(busca_c, na=False) |
                    df_cart["veiculo_placa"].str.lower().str.contains(busca_c, na=False) |
                    df_cart["numero_apolice"].fillna("").str.lower().str.contains(busca_c, na=False)
                ]
            if seg_filt != "Todas":
                df_cart = df_cart[df_cart["seguradora"] == seg_filt]
            if mod_filt == "Boleto AD + Rastreador":
                df_cart = df_cart[(~df_cart["seguradora"].apply(eh_ituran)) & (df_cart["inclui_rastreador"] == True)]
            elif mod_filt == "Somente Seguro":
                df_cart = df_cart[(~df_cart["seguradora"].apply(eh_ituran)) & (df_cart["inclui_rastreador"] == False)]
            elif mod_filt == "Ituran (Comissão)":
                df_cart = df_cart[df_cart["seguradora"].apply(eh_ituran)]

            st.markdown("<hr style='margin:10px 0; border:none; border-top:1px solid #DCE2EE;'>", unsafe_allow_html=True)

            exibiu_algo = False
            for _, ap in df_cart.iterrows():
                dt_fim = parse_date_safe(ap["vigencia_fim"])
                dias_fim = (dt_fim - hoje).days
                renovada_flag = eh_renovada(ap)

                if st_vig_filt == "Renovadas / Concluídas" and not renovada_flag:
                    continue
                if st_vig_filt == "Ativas" and (renovada_flag or dias_fim < 0):
                    continue
                if st_vig_filt == "Vencendo em 30 dias" and (renovada_flag or not (0 <= dias_fim <= 30)):
                    continue
                if st_vig_filt == "Vencidas" and (renovada_flag or dias_fim >= 0):
                    continue

                exibiu_algo = True
                if renovada_flag:
                    st_vig_txt = f"Renovada / Concluída (ciclo até {dt_fim.strftime('%d/%m/%Y')})"
                elif dias_fim < 0:
                    st_vig_txt = f"Vigência Vencida ({abs(dias_fim)}d)"
                elif dias_fim <= 30:
                    st_vig_txt = f"Vence em {dias_fim}d"
                else:
                    st_vig_txt = f"Ativa até {dt_fim.strftime('%d/%m/%Y')}"

                _, franq_c = parse_cobertura_franquia(ap)
                ciclo_tag_card = "Renovada / Concluída" if renovada_flag else "Ativo"
                if eh_ituran(ap["seguradora"]):
                    st_com_it = "Recebida" if ap.get("comissao_recebida") else "A Receber"
                    lbl_cart = (
                        f"**{ap['cliente_nome']}**   `{ap['veiculo_placa']}`   •   {ciclo_tag_card}   •   Ituran Brasil   •   Comissão {brl(ap.get('comissao_valor'))} ({st_com_it})\n"
                        f"*{ap['veiculo_modelo'] or 'Veículo'}  •  Seguro: {brl(ap['premio_total'])} ({float(to_dec(ap.get('comissao_pct'))):.1f}%)  •  Franquia: {franq_c}  •  {st_vig_txt}*"
                    )
                else:
                    res_c = calcular_resumo_apolice(ap, df_parcelas)
                    if bool(ap["inclui_rastreador"]):
                        mod_txt = f"Boleto AD + Rastr. ({brl(ap['valor_rastreador_mensal'])})"
                        val_txt = f"{brl(ap['valor_total_cliente'])}/mês"
                    else:
                        mod_txt = "Somente Seguro (Controle)"
                        val_txt = f"{brl(ap['valor_seguro_mensal'])}/mês"
                    lbl_cart = (
                        f"**{ap['cliente_nome']}**   `{ap['veiculo_placa']}`   •   {ciclo_tag_card}   •   {ap['seguradora']}   •   {res_c['qtd_pagas']:02d}/{res_c['tot_parc']:02d} pagas\n"
                        f"*{ap['veiculo_modelo'] or 'Veículo'}  •  {val_txt} ({mod_txt})  •  Franquia: {franq_c}  •  {st_vig_txt}*"
                    )

                if st.button(lbl_cart, key=f"cart_card_{ap['id']}", use_container_width=True):
                    modal_cliente_completo(ap["id"])

            if not exibiu_algo:
                st.markdown('<div class="empty-state">Nenhuma apólice corresponde aos critérios informados.</div>', unsafe_allow_html=True)

# ==============================================================================
# ABA 6: BACKUP & SISTEMA
# ==============================================================================
with tab_backup:
    qtd_ap = len(df_apolices)
    qtd_pa = len(df_parcelas)
    bytes_est = (df_apolices.memory_usage(deep=True).sum() if not df_apolices.empty else 0) + \
                (df_parcelas.memory_usage(deep=True).sum() if not df_parcelas.empty else 0)
    kb_est = bytes_est / 1024.0
    mb_est = kb_est / 1024.0
    pct_plano = min(100.0, (mb_est / 500.0) * 100.0)

    b1, b2, b3 = st.columns(3)
    with b1:
        st.markdown(f"""
        <div class="kpi-card kpi-accent-purple">
            <div class="kpi-label">Apólices Armazenadas</div>
            <div class="kpi-value kpi-value-purple">{qtd_ap}</div>
            <div class="kpi-meta">Suhai, Ituran e Outras Seguradoras</div>
        </div>
        """, unsafe_allow_html=True)
    with b2:
        st.markdown(f"""
        <div class="kpi-card kpi-accent-crimson">
            <div class="kpi-label">Parcelas Registradas</div>
            <div class="kpi-value kpi-value-crimson">{qtd_pa}</div>
            <div class="kpi-meta">Cronogramas vinculados</div>
        </div>
        """, unsafe_allow_html=True)
    with b3:
        uso_fmt = f"{kb_est:.1f} KB" if mb_est < 1 else f"{mb_est:.2f} MB"
        st.markdown(f"""
        <div class="kpi-card kpi-accent-emerald">
            <div class="kpi-label">Consumo do Módulo</div>
            <div class="kpi-value kpi-value-emerald">{uso_fmt}</div>
            <div class="kpi-meta">Ocupação estimada sobre 500 MB</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.progress(max(0.01, pct_plano / 100.0), text=f"Capacidade utilizada no banco Supabase (plano 500 MB): {pct_plano:.3f}% — Operação Normal")

        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
        col_bkp, col_cache = st.columns(2)

        with col_bkp:
            st.markdown("""
            <div class="sec-header">
                <div>
                    <div class="sec-title">Exportação Completa (Excel)</div>
                    <div class="sec-sub">Baixa uma cópia de segurança (.xlsx) no seu computador — não altera nem apaga dados no sistema</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            buf_xlsx = io.BytesIO()
            with pd.ExcelWriter(buf_xlsx, engine="openpyxl") as writer:
                if not df_apolices.empty:
                    df_ap_exp = df_apolices.copy()
                    parsed_cf = df_ap_exp.apply(parse_cobertura_franquia, axis=1)
                    df_ap_exp["cobertura_tipo"] = [x[0] for x in parsed_cf]
                    df_ap_exp["franquia"] = [x[1] for x in parsed_cf]
                else:
                    df_ap_exp = pd.DataFrame()
                df_ap_exp.to_excel(writer, sheet_name="Apolices", index=False)
                df_pa_exp = df_parcelas.drop(columns=["dt_venc"], errors="ignore") if not df_parcelas.empty else pd.DataFrame()
                df_pa_exp.to_excel(writer, sheet_name="Parcelas", index=False)
            st.download_button(
                label="Baixar Backup Completo (.xlsx)",
                data=buf_xlsx.getvalue(),
                file_name=f"AD_Gestao_Seguros_Backup_{hoje.strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                use_container_width=True
            )

        with col_cache:
            st.markdown("""
            <div class="sec-header sec-header-crimson">
                <div>
                    <div class="sec-title">Atualizar Dados da Tela (Cache)</div>
                    <div class="sec-sub">Apenas recarrega os dados mais recentes do Supabase na tela — nunca apaga registros salvos</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Recarregar Dados do Supabase", use_container_width=True):
                limpar_cache()
                st.success("Tela sincronizada com os dados mais recentes do Supabase.")
                st.rerun()

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("""
        <div class="sec-header">
            <div>
                <div class="sec-title">Higienização de Contratos Encerrados</div>
                <div class="sec-sub">Única ação que remove dados: exclui somente apólices vencidas há mais de 12 meses (baixe o Excel antes)</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        antigas = []
        if not df_apolices.empty:
            limite_antigo = hoje - timedelta(days=365)
            antigas = df_apolices[df_apolices["vigencia_fim"].apply(parse_date_safe) < limite_antigo]

        if len(antigas) == 0:
            st.info("Não existem contratos encerrados há mais de 12 meses pendentes de arquivamento.")
        else:
            st.warning(f"Localizadas {len(antigas)} apólice(s) encerradas há mais de 12 meses elegíveis para remoção.")
            chk_bkp = st.checkbox("Confirmo que o backup em Excel foi realizado antes da remoção dos registros antigos.")
            if st.button("Remover Contratos Antigos do Banco", disabled=not chk_bkp):
                ids_old = antigas["id"].tolist()
                for oid in ids_old:
                    supabase.table("seguros_apolices").delete().eq("id", oid).execute()
                limpar_cache()
                st.success(f"{len(ids_old)} contrato(s) antigo(s) removido(s) com segurança.")
                st.rerun()

# ==============================================================================
# RODAPÉ CORPORATIVO
# ==============================================================================
st.markdown("""
<div class="ad-footer">
    <span>O caminho é seu, a responsabilidade é nossa</span>
    <span>AD Rastreamento Veicular LTDA • São Gonçalo do Amarante, RN</span>
</div>
""", unsafe_allow_html=True)
