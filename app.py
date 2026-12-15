import re
import io
import calendar
from datetime import datetime, date, timedelta
import requests
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from pypdf import PdfReader
from supabase import create_client, Client

# ==============================================================================
# CONFIGURAÇÃO DA PÁGINA & DESIGN EXECUTIVO METÁLICO — AD RASTREAMENTO
# ==============================================================================
st.set_page_config(
    page_title="AD Gestão de Seguros | AD Rastreamento",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    :root {
        --ad-purple-dark: #240B47;
        --ad-purple-mid: #5B21B6;
        --ad-purple-bright: #7C3AED;
        --ad-crimson-dark: #881337;
        --ad-crimson-bright: #E11D48;
        --ad-slate-900: #0F172A;
        --ad-slate-700: #334155;
        --ad-slate-500: #64748B;
        --ad-border: #D5DCE8;
    }

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        color: var(--ad-slate-900);
    }

    .stApp {
        background: linear-gradient(160deg, #E5EAF3 0%, #F4F6FA 48%, #E9EDF5 100%);
    }

    [data-testid="stHeaderActionElements"],
    a.header-anchor {
        display: none !important;
    }

    .block-container {
        padding-top: 1.4rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1420px;
    }

    /* ==========================================================================
       MODAL SOBREPOSTO COM FUNDO FOSCO (ESTILO SITE AD RASTREAMENTO)
    ========================================================================== */
    [data-testid="stDialog"],
    div[data-baseweb="modal"] > div:first-child {
        background-color: rgba(15, 23, 42, 0.58) !important;
        backdrop-filter: blur(9px) !important;
        -webkit-backdrop-filter: blur(9px) !important;
    }
    [data-testid="stDialog"] [role="dialog"],
    div[data-baseweb="modal"] [role="dialog"] {
        background: linear-gradient(180deg, #FFFFFF 0%, #F4F6FA 100%) !important;
        border-radius: 18px !important;
        border: 1px solid #CBD5E1 !important;
        border-top: 5px solid #5B21B6 !important;
        box-shadow: 0 28px 64px rgba(15, 23, 42, 0.40) !important;
        padding: 8px 12px !important;
    }

    /* ==========================================================================
       CABEÇALHO EXECUTIVO METÁLICO
    ========================================================================== */
    .ad-header {
        background: linear-gradient(125deg, #16072B 0%, #3B0F70 38%, #7E1045 75%, #B91C1C 100%);
        padding: 22px 30px;
        border-radius: 16px;
        color: #FFFFFF;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 12px 32px rgba(28, 10, 56, 0.28), inset 0 1px 0 rgba(255,255,255,0.22);
        margin-bottom: 20px;
        border: 1px solid rgba(255, 255, 255, 0.16);
        position: relative;
        overflow: hidden;
    }
    .ad-header::after {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #A78BFA 0%, #F43F5E 50%, #FDE047 100%);
        opacity: 0.85;
    }
    .ad-logo-box {
        display: flex;
        align-items: center;
        gap: 18px;
    }
    .ad-badge-logo {
        background: linear-gradient(145deg, #FFFFFF 0%, #E2E8F0 100%);
        padding: 8px 16px;
        border-radius: 12px;
        font-family: 'Montserrat', sans-serif;
        font-weight: 800;
        font-size: 24px;
        letter-spacing: -1px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.30), inset 0 1px 0 #FFFFFF;
        border: 1px solid rgba(255,255,255,0.8);
    }
    .letter-a { color: #5B21B6; }
    .letter-d { color: #BE123C; }

    .ad-brand-title {
        font-family: 'Montserrat', sans-serif;
        font-size: 21px;
        font-weight: 800;
        letter-spacing: -0.3px;
        line-height: 1.15;
    }
    .ad-brand-sub {
        font-size: 12.5px;
        color: rgba(255, 255, 255, 0.82);
        font-weight: 500;
        margin-top: 2px;
        letter-spacing: 0.2px;
    }
    .ad-header-right {
        text-align: right;
        background: rgba(255, 255, 255, 0.08);
        padding: 10px 16px;
        border-radius: 10px;
        border: 1px solid rgba(255, 255, 255, 0.16);
        backdrop-filter: blur(6px);
    }
    .ad-header-unit {
        font-family: 'Montserrat', sans-serif;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 0.3px;
        color: #FFFFFF;
    }
    .ad-header-date {
        font-size: 11.5px;
        color: rgba(255, 255, 255, 0.78);
        margin-top: 2px;
        font-weight: 600;
    }

    /* ==========================================================================
       ABAS METÁLICAS
    ========================================================================== */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: linear-gradient(180deg, #DDE3EE 0%, #E9EEF6 100%);
        padding: 7px;
        border-radius: 14px;
        border: 1px solid #CBD5E1;
        box-shadow: inset 0 1px 3px rgba(15, 23, 42, 0.07);
        margin-bottom: 18px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 10px 20px;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        font-size: 13.5px;
        color: #334155;
        background: transparent;
        border: 1px solid transparent;
        transition: all 0.2s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(255, 255, 255, 0.75);
        color: #4C1D95;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #4C1D95 0%, #9F1239 100%) !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 14px rgba(91, 33, 182, 0.35), inset 0 1px 0 rgba(255,255,255,0.25) !important;
        border: 1px solid rgba(255,255,255,0.18) !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        display: none !important;
    }

    /* ==========================================================================
       CARTÕES KPI INTERATIVOS (HOVER COM DESTAQUE E ELEVAÇÃO + ABERTURA MODAL)
    ========================================================================== */
    .st-key-kpi_btn_faturamento button,
    .st-key-kpi_btn_repasses button,
    .st-key-kpi_btn_receita button,
    .st-key-kpi_btn_apolices button {
        width: 100% !important;
        min-height: 126px !important;
        padding: 18px 20px !important;
        border-radius: 16px !important;
        background: linear-gradient(145deg, #FFFFFF 0%, #F1F5FA 65%, #E7ECF5 100%) !important;
        border: 1px solid #CFD8E6 !important;
        box-shadow: 0 6px 20px rgba(15, 23, 42, 0.07), inset 0 1px 0 #FFFFFF !important;
        text-align: left !important;
        display: flex !important;
        align-items: flex-start !important;
        justify-content: flex-start !important;
        transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease, background 0.22s ease !important;
        cursor: pointer !important;
    }

    .st-key-kpi_btn_faturamento button { border-top: 4px solid #6D28D9 !important; }
    .st-key-kpi_btn_repasses button    { border-top: 4px solid #D97706 !important; }
    .st-key-kpi_btn_receita button     { border-top: 4px solid #E11D48 !important; }
    .st-key-kpi_btn_apolices button    { border-top: 4px solid #059669 !important; }

    .st-key-kpi_btn_faturamento button:hover {
        transform: translateY(-4px) scale(1.01) !important;
        background: linear-gradient(145deg, #FFFFFF 0%, #F5F3FF 100%) !important;
        border-color: #7C3AED !important;
        box-shadow: 0 14px 30px rgba(109, 40, 217, 0.22), 0 0 0 2px rgba(124, 58, 237, 0.16) !important;
    }
    .st-key-kpi_btn_repasses button:hover {
        transform: translateY(-4px) scale(1.01) !important;
        background: linear-gradient(145deg, #FFFFFF 0%, #FFFBEB 100%) !important;
        border-color: #F59E0B !important;
        box-shadow: 0 14px 30px rgba(217, 119, 6, 0.22), 0 0 0 2px rgba(245, 158, 11, 0.18) !important;
    }
    .st-key-kpi_btn_receita button:hover {
        transform: translateY(-4px) scale(1.01) !important;
        background: linear-gradient(145deg, #FFFFFF 0%, #FFF1F2 100%) !important;
        border-color: #F43F5E !important;
        box-shadow: 0 14px 30px rgba(225, 29, 72, 0.22), 0 0 0 2px rgba(244, 63, 94, 0.16) !important;
    }
    .st-key-kpi_btn_apolices button:hover {
        transform: translateY(-4px) scale(1.01) !important;
        background: linear-gradient(145deg, #FFFFFF 0%, #ECFDF5 100%) !important;
        border-color: #10B981 !important;
        box-shadow: 0 14px 30px rgba(5, 150, 105, 0.22), 0 0 0 2px rgba(16, 185, 129, 0.16) !important;
    }

    .st-key-kpi_btn_faturamento button p,
    .st-key-kpi_btn_repasses button p,
    .st-key-kpi_btn_receita button p,
    .st-key-kpi_btn_apolices button p {
        white-space: pre-line !important;
        text-align: left !important;
        width: 100% !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 11.5px !important;
        font-weight: 800 !important;
        letter-spacing: 0.7px !important;
        color: #475569 !important;
        line-height: 1.4 !important;
        margin: 0 !important;
    }

    .st-key-kpi_btn_faturamento button p strong,
    .st-key-kpi_btn_repasses button p strong,
    .st-key-kpi_btn_receita button p strong,
    .st-key-kpi_btn_apolices button p strong {
        display: block !important;
        font-family: 'Montserrat', sans-serif !important;
        font-size: 26px !important;
        font-weight: 800 !important;
        letter-spacing: -0.6px !important;
        margin: 8px 0 6px 0 !important;
        line-height: 1.1 !important;
    }
    .st-key-kpi_btn_faturamento button p strong { color: #5B21B6 !important; }
    .st-key-kpi_btn_repasses button p strong    { color: #B45309 !important; }
    .st-key-kpi_btn_receita button p strong     { color: #BE123C !important; }
    .st-key-kpi_btn_apolices button p strong    { color: #047857 !important; }

    .st-key-kpi_btn_faturamento button p em,
    .st-key-kpi_btn_repasses button p em,
    .st-key-kpi_btn_receita button p em,
    .st-key-kpi_btn_apolices button p em {
        display: block !important;
        font-style: normal !important;
        font-size: 11.5px !important;
        font-weight: 600 !important;
        color: #64748B !important;
        letter-spacing: 0.1px !important;
    }

    /* Cartões KPI Estáticos (Outras Abas / Modais) */
    .kpi-card {
        background: linear-gradient(145deg, #FFFFFF 0%, #F1F5FA 65%, #E7ECF5 100%);
        border: 1px solid #CFD8E6;
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 6px 20px rgba(15, 23, 42, 0.07), inset 0 1px 0 #FFFFFF;
    }
    .kpi-accent-purple  { border-top: 4px solid #6D28D9; }
    .kpi-accent-amber   { border-top: 4px solid #D97706; }
    .kpi-accent-crimson { border-top: 4px solid #E11D48; }
    .kpi-accent-emerald { border-top: 4px solid #059669; }

    .kpi-label {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 11px;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.7px;
        color: #475569;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-family: 'Montserrat', sans-serif;
        font-size: 24px;
        font-weight: 800;
        letter-spacing: -0.5px;
        color: #0F172A;
        line-height: 1.15;
    }
    .kpi-value-purple  { color: #5B21B6; }
    .kpi-value-amber   { color: #B45309; }
    .kpi-value-crimson { color: #BE123C; }
    .kpi-value-emerald { color: #047857; }

    .kpi-meta {
        font-size: 11.5px;
        font-weight: 500;
        color: #64748B;
        margin-top: 5px;
    }

    /* Cabeçalho de Seção Limpo e Corporativo */
    .sec-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        border-left: 4px solid #6D28D9;
        padding: 4px 0 4px 14px;
        margin: 8px 0 14px 0;
    }
    .sec-header-crimson {
        border-left-color: #E11D48;
    }
    .sec-title {
        font-family: 'Montserrat', sans-serif;
        font-size: 16px;
        font-weight: 800;
        color: #1E1B4B;
        letter-spacing: -0.2px;
        margin: 0;
    }
    .sec-sub {
        font-size: 12px;
        color: #64748B;
        font-weight: 500;
        margin-top: 2px;
    }

    /* Faixas de Alerta Corporativas */
    .alert-strip {
        padding: 12px 18px;
        border-radius: 12px;
        margin-bottom: 10px;
        font-size: 13px;
        font-weight: 600;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.05);
    }
    .alert-danger {
        background: linear-gradient(90deg, #FFF1F2 0%, #FFE4E6 100%);
        border: 1px solid #FDA4AF;
        border-left: 5px solid #E11D48;
        color: #9F1239;
    }
    .alert-warn {
        background: linear-gradient(90deg, #FFFBEB 0%, #FEF3C7 100%);
        border: 1px solid #FCD34D;
        border-left: 5px solid #D97706;
        color: #92400E;
    }
    .alert-info {
        background: linear-gradient(90deg, #F5F3FF 0%, #EDE9FE 100%);
        border: 1px solid #C4B5FD;
        border-left: 5px solid #6D28D9;
        color: #4C1D95;
    }

    /* Avatar com Iniciais */
    .client-row-head {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .avatar-initials {
        width: 38px;
        height: 38px;
        min-width: 38px;
        border-radius: 10px;
        background: linear-gradient(135deg, #4C1D95 0%, #BE123C 100%);
        color: #FFFFFF;
        font-family: 'Montserrat', sans-serif;
        font-weight: 800;
        font-size: 13px;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 3px 8px rgba(91, 33, 182, 0.25);
        letter-spacing: 0.5px;
    }
    .client-name {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 14.5px;
        font-weight: 700;
        color: #0F172A;
    }
    .client-meta {
        font-size: 12px;
        color: #475569;
        font-weight: 500;
    }

    /* Badges Corporativos Metálicos */
    .pill {
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.3px;
        text-transform: uppercase;
        display: inline-block;
        vertical-align: middle;
    }
    .pill-parcela {
        background: linear-gradient(135deg, #EDE9FE 0%, #DDD6FE 100%);
        color: #4C1D95;
        border: 1px solid #C4B5FD;
    }
    .pill-neutral {
        background: linear-gradient(135deg, #F1F5F9 0%, #E2E8F0 100%);
        color: #334155;
        border: 1px solid #CBD5E1;
    }
    .pill-danger {
        background: linear-gradient(135deg, #FFE4E6 0%, #FECDD3 100%);
        color: #9F1239;
        border: 1px solid #FDA4AF;
    }
    .pill-warn {
        background: linear-gradient(135deg, #FEF3C7 0%, #FDE68A 100%);
        color: #92400E;
        border: 1px solid #F59E0B;
    }
    .pill-info {
        background: linear-gradient(135deg, #E0E7FF 0%, #C7D2FE 100%);
        color: #3730A3;
        border: 1px solid #818CF8;
    }
    .pill-success {
        background: linear-gradient(135deg, #DCFCE7 0%, #BBF7D0 100%);
        color: #065F46;
        border: 1px solid #34D399;
    }

    /* Cartão Resumo Financeiro Vibrante (Tela de Cadastro) */
    .resumo-executivo {
        background: linear-gradient(135deg, #1E0B3B 0%, #5B21B6 52%, #BE123C 100%);
        color: #FFFFFF;
        padding: 22px 24px;
        border-radius: 16px;
        box-shadow: 0 12px 28px rgba(76, 29, 149, 0.30), inset 0 1px 0 rgba(255,255,255,0.22);
        border: 1px solid rgba(255,255,255,0.18);
        margin-top: 12px;
    }
    .resumo-kicker {
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 0.9px;
        font-weight: 700;
        color: rgba(255,255,255,0.78);
    }
    .resumo-total {
        font-family: 'Montserrat', sans-serif;
        font-size: 30px;
        font-weight: 800;
        margin: 6px 0 12px 0;
        letter-spacing: -0.5px;
    }
    .resumo-grid {
        background: rgba(15, 23, 42, 0.28);
        padding: 12px 14px;
        border-radius: 10px;
        border: 1px solid rgba(255,255,255,0.14);
        font-size: 12.5px;
        line-height: 1.75;
    }

    /* Blocos de Cobrança x Repasse x Acumulado */
    .box-cobranca {
        background: linear-gradient(145deg, #FFFFFF 0%, #F1F5F9 100%);
        border: 1px solid #CBD5E1;
        border-left: 4px solid #5B21B6;
        border-radius: 12px;
        padding: 14px 16px;
        margin-bottom: 8px;
    }
    .box-repasse {
        background: linear-gradient(145deg, #FFFBFB 0%, #FFF1F2 100%);
        border: 1px solid #FECDD3;
        border-left: 4px solid #E11D48;
        border-radius: 12px;
        padding: 14px 16px;
        margin-bottom: 8px;
    }
    .strip-acumulado {
        background: linear-gradient(90deg, #F8FAFC 0%, #F1F5F9 100%);
        border: 1px solid #CBD5E1;
        border-radius: 10px;
        padding: 10px 14px;
        margin-top: 10px;
        display: flex;
        flex-wrap: wrap;
        gap: 14px;
        justify-content: space-between;
        font-size: 12px;
        color: #334155;
    }
    .strip-item-label {
        font-size: 10.5px;
        text-transform: uppercase;
        font-weight: 700;
        color: #64748B;
        letter-spacing: 0.4px;
    }
    .strip-item-val {
        font-family: 'Montserrat', sans-serif;
        font-size: 13.5px;
        font-weight: 800;
        color: #0F172A;
    }

    /* Containers e Botões Profissionais */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%);
        border: 1px solid #D5DCE8 !important;
        border-radius: 16px !important;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
        padding: 6px 8px;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #5B21B6 0%, #BE123C 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(255,255,255,0.20) !important;
        border-radius: 10px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 700 !important;
        letter-spacing: 0.2px !important;
        box-shadow: 0 4px 14px rgba(159, 18, 57, 0.28) !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button[kind="primary"]:hover {
        filter: brightness(1.08);
        transform: translateY(-1px);
    }
    .stButton > button[kind="secondary"] {
        background: linear-gradient(180deg, #FFFFFF 0%, #F1F5F9 100%) !important;
        color: #1E293B !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button[kind="secondary"]:hover {
        border-color: #7C3AED !important;
        color: #5B21B6 !important;
    }

    .stTextInput input, .stNumberInput input, .stDateInput input, [data-baseweb="select"] > div {
        border-radius: 9px !important;
        border-color: #CBD5E1 !important;
        background-color: #FFFFFF !important;
        font-weight: 500 !important;
    }

    .empty-state {
        background: linear-gradient(145deg, #F8FAFC 0%, #EEF2F7 100%);
        border: 1px dashed #CBD5E1;
        border-radius: 12px;
        padding: 28px 20px;
        text-align: center;
        color: #64748B;
        font-size: 13.5px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# CONEXÃO SUPABASE
# ==============================================================================
@st.cache_resource
def init_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

supabase = init_supabase()

# ==============================================================================
# FUNÇÕES AUXILIARES: FORMATADORES, FIPE (DUPLA API), PDF E CÁLCULOS
# ==============================================================================
def brl(valor) -> str:
    try:
        v = float(valor or 0)
    except Exception:
        v = 0.0
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def parse_brl_float(texto: str) -> float:
    if not texto:
        return 0.0
    limpo = re.sub(r"[^\d,.-]", "", str(texto)).replace(".", "").replace(",", ".")
    try:
        return float(limpo)
    except ValueError:
        return 0.0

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

def iniciais_cliente(nome: str) -> str:
    partes = [p for p in str(nome or "").strip().split() if p]
    if not partes:
        return "AD"
    if len(partes) == 1:
        return partes[0][:2].upper()
    return (partes[0][0] + partes[-1][0]).upper()

def normalizar_codigo_fipe(codigo: str) -> str:
    digitos = re.sub(r"\D", "", str(codigo or ""))
    if len(digitos) == 7:
        return f"{digitos[:6]}-{digitos[6]}"
    return str(codigo or "").strip()

def extrair_ano_modelo_texto(modelo_texto: str) -> str:
    anos = re.findall(r"(?:19|20)\d{2}", str(modelo_texto or ""))
    return anos[-1] if anos else ""

def consultar_fipe_por_codigo(codigo_fipe: str, ano_modelo: str = "") -> dict:
    """Consulta FIPE via Parallelum v2 com fallback BrasilAPI."""
    resultado = {"valor": 0.0, "modelo": "", "ano": "", "fonte": ""}
    cod_fmt = normalizar_codigo_fipe(codigo_fipe)
    if not cod_fmt:
        return resultado

    headers = {"User-Agent": "AD-Gestao-Seguros/3.0"}
    if cod_fmt.startswith("8"):
        tipos = ["motorcycles", "cars", "trucks"]
    elif cod_fmt.startswith("5"):
        tipos = ["trucks", "cars", "motorcycles"]
    else:
        tipos = ["cars", "motorcycles", "trucks"]

    for tipo in tipos:
        try:
            r = requests.get(
                f"https://fipe.parallelum.com.br/api/v2/{tipo}/{cod_fmt}/years",
                headers=headers,
                timeout=8
            )
            if r.status_code == 200:
                anos = r.json()
                if isinstance(anos, list) and len(anos) > 0:
                    alvo = None
                    if ano_modelo:
                        for item in anos:
                            if str(ano_modelo) in str(item.get("name", "")) or str(ano_modelo) in str(item.get("code", "")):
                                alvo = item["code"]
                                break
                    if not alvo:
                        nao_zero = [a for a in anos if not str(a.get("code", "")).startswith("32000")]
                        alvo = (nao_zero[0] if nao_zero else anos[0])["code"]

                    r2 = requests.get(
                        f"https://fipe.parallelum.com.br/api/v2/{tipo}/{cod_fmt}/years/{alvo}",
                        headers=headers,
                        timeout=8
                    )
                    if r2.status_code == 200:
                        info = r2.json()
                        val = parse_brl_float(info.get("price", ""))
                        if val > 0:
                            marca = info.get("brand", "")
                            mod = info.get("model", "")
                            ano_r = info.get("modelYear", "")
                            resultado["valor"] = val
                            resultado["modelo"] = f"{marca} {mod} - {ano_r}".strip()
                            resultado["ano"] = str(ano_r)
                            resultado["fonte"] = "Parallelum FIPE"
                            return resultado
        except Exception:
            continue

    try:
        rb = requests.get(
            f"https://brasilapi.com.br/api/fipe/preco/v1/{cod_fmt}",
            headers=headers,
            timeout=8
        )
        if rb.status_code == 200:
            itens = rb.json()
            if isinstance(itens, list) and len(itens) > 0:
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
                    marca = escolhido.get("marca", "")
                    mod = escolhido.get("modelo", "")
                    ano_r = escolhido.get("anoModelo", "")
                    resultado["valor"] = val
                    resultado["modelo"] = f"{marca} {mod} - {ano_r}".strip()
                    resultado["ano"] = str(ano_r)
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
        "numero_apolice": "",
        "numero_proposta": "",
        "cliente_nome": "",
        "cliente_cpf": "",
        "cliente_telefone": "",
        "cliente_endereco": "",
        "veiculo_modelo": "",
        "veiculo_placa": "",
        "veiculo_chassi": "",
        "codigo_fipe": "",
        "percentual_fipe": 100.0,
        "cobertura_tipo": "Roubo/Furto Total",
        "vigencia_inicio": date.today(),
        "vigencia_fim": date.today() + timedelta(days=365),
        "premio_liquido": 0.0,
        "premio_total": 0.0,
        "qtd_parcelas": 12,
        "valor_seguro_mensal": 0.0,
        "dia_vencimento_real": 15,
        "parcelas_extraidas": []
    }

    m_apol = re.search(r"AP[ÓO]LICE\s*N[°º]?:\s*([0-9.-]+)", texto, re.I)
    if m_apol:
        dados["numero_apolice"] = m_apol.group(1).strip()

    m_prop = re.search(r"Proposta:\s*([0-9.-]+)", texto, re.I)
    if m_prop:
        dados["numero_proposta"] = m_prop.group(1).strip()

    m_vig = re.search(
        r"Data de Vig[êe]ncia:.*?(\d{2}/\d{2}/\d{4})\s*at[ée].*?(\d{2}/\d{2}/\d{4})",
        texto, re.I | re.S
    )
    if m_vig:
        dados["vigencia_inicio"] = datetime.strptime(m_vig.group(1), "%d/%m/%Y").date()
        dados["vigencia_fim"] = datetime.strptime(m_vig.group(2), "%d/%m/%Y").date()

    m_nome = re.search(r"PROPONENTE.*?Nome:\s*([A-ZÀ-Ú\s]+?)\n", texto, re.S)
    if not m_nome:
        m_nome = re.search(r"ESTIPULANTE.*?Nome:\s*([A-ZÀ-Ú\s]+?)\n", texto, re.S)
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

    m_pliq = re.search(r"Pr[êe]mio L[íi]quido Total\s*R\$\s*([\d.,]+)", texto, re.I)
    if m_pliq:
        dados["premio_liquido"] = parse_brl_float(m_pliq.group(1))

    m_ptot = re.search(r"Pr[êe]mio Total:\s*R\$\s*([\d.,]+)", texto, re.I)
    if m_ptot:
        dados["premio_total"] = parse_brl_float(m_ptot.group(1))

    parcelas_found = re.findall(
        r"(\d{1,2})[aª]\s*parcela:\s*R\$\s*([\d.,]+)\s*\|?\s*(\d{2}/\d{2}/\d{4})",
        texto, re.I
    )
    if parcelas_found:
        lista_p = []
        for num_s, val_s, dt_s in parcelas_found:
            lista_p.append({
                "numero": int(num_s),
                "valor": parse_brl_float(val_s),
                "vencimento": datetime.strptime(dt_s, "%d/%m/%Y").date().isoformat()
            })
        lista_p.sort(key=lambda x: x["numero"])
        dados["parcelas_extraidas"] = lista_p
        dados["qtd_parcelas"] = len(lista_p)
        dados["valor_seguro_mensal"] = lista_p[1]["valor"] if len(lista_p) > 1 else lista_p[0]["valor"]
        dados["dia_vencimento_real"] = parse_date_safe(lista_p[0]["vencimento"]).day
    else:
        m_qtd = re.search(r"N[°º]\s*de parcelas:\s*(\d+)", texto, re.I)
        if m_qtd:
            dados["qtd_parcelas"] = int(m_qtd.group(1))
        if dados["premio_total"] > 0 and dados["qtd_parcelas"] > 0:
            dados["valor_seguro_mensal"] = round(dados["premio_total"] / dados["qtd_parcelas"], 2)

    return dados

def gerar_cronograma_parcelas(
    vigencia_inicio: date,
    qtd_parcelas: int,
    dia_vencimento: int,
    valor_seguro: float,
    valor_rastreador: float,
    parcelas_extraidas: list = None,
    parcelas_pagas_manual: int = 0
) -> list:
    cronograma = []
    if parcelas_extraidas and len(parcelas_extraidas) == qtd_parcelas:
        for idx, p in enumerate(parcelas_extraidas):
            v_seg = float(p["valor"])
            v_tot = round(v_seg + valor_rastreador, 2)
            venc_str = str(p["vencimento"])[:10]
            ja_paga = idx < parcelas_pagas_manual
            cronograma.append({
                "numero_parcela": int(p["numero"]),
                "total_parcelas": int(qtd_parcelas),
                "data_vencimento": venc_str,
                "valor_seguro_real": v_seg,
                "valor_rastreador": round(valor_rastreador, 2),
                "valor_total_cliente": v_tot,
                "cliente_pagou": ja_paga,
                "data_pagamento_cliente": venc_str if ja_paga else None,
                "repasse_seguradora_pago": ja_paga,
                "data_repasse_seguradora": venc_str if ja_paga else None,
            })
    else:
        for i in range(int(qtd_parcelas)):
            venc = add_months(vigencia_inicio, i, int(dia_vencimento))
            venc_str = venc.isoformat()
            v_tot = round(valor_seguro + valor_rastreador, 2)
            ja_paga = i < parcelas_pagas_manual
            cronograma.append({
                "numero_parcela": i + 1,
                "total_parcelas": int(qtd_parcelas),
                "data_vencimento": venc_str,
                "valor_seguro_real": round(valor_seguro, 2),
                "valor_rastreador": round(valor_rastreador, 2),
                "valor_total_cliente": v_tot,
                "cliente_pagou": ja_paga,
                "data_pagamento_cliente": venc_str if ja_paga else None,
                "repasse_seguradora_pago": ja_paga,
                "data_repasse_seguradora": venc_str if ja_paga else None,
            })
    return cronograma

def calcular_resumo_apolice(ap_row, df_pa: pd.DataFrame) -> dict:
    """Calcula acumulados já pagos, repassados e receita recorrente AD de uma apólice."""
    p_ap = df_pa[df_pa["apolice_id"] == ap_row["id"]] if not df_pa.empty else pd.DataFrame()

    tot_parc = len(p_ap) if not p_ap.empty else int(ap_row.get("qtd_parcelas") or 12)
    pagas_cli = p_ap[p_ap["cliente_pagou"]] if not p_ap.empty else pd.DataFrame()
    pendentes_cli = p_ap[~p_ap["cliente_pagou"]] if not p_ap.empty else pd.DataFrame()
    repassadas = p_ap[p_ap["repasse_seguradora_pago"]] if not p_ap.empty else pd.DataFrame()

    qtd_pagas = len(pagas_cli)
    recebido_cliente = float(pagas_cli["valor_total_cliente"].sum()) if not pagas_cli.empty else 0.0
    repassado_seg = float(repassadas["valor_seguro_real"].sum()) if not repassadas.empty else 0.0
    rastreador_recebido = float(pagas_cli["valor_rastreador"].sum()) if not pagas_cli.empty else 0.0
    rastreador_previsto = float(p_ap["valor_rastreador"].sum()) if not p_ap.empty else 0.0
    falta_receber = float(pendentes_cli["valor_total_cliente"].sum()) if not pendentes_cli.empty else 0.0

    return {
        "qtd_pagas": qtd_pagas,
        "tot_parc": tot_parc,
        "recebido_cliente": round(recebido_cliente, 2),
        "repassado_seg": round(repassado_seg, 2),
        "rastreador_recebido": round(rastreador_recebido, 2),
        "rastreador_previsto": round(rastreador_previsto, 2),
        "falta_receber": round(falta_receber, 2),
    }

def resetar_formulario_cadastro(mensagem_sucesso: str = ""):
    """Força a recriação limpa de todos os campos e do anexador de PDF."""
    ver_atual = int(st.session_state.get("cad_form_ver", 0))
    for k in list(st.session_state.keys()):
        if k.startswith("cad_") or k.startswith("pdf_apolice_upload_") or k in ["ultimo_pdf_nome", "parcelas_pdf_atual"]:
            del st.session_state[k]
    st.session_state["cad_form_ver"] = ver_atual + 1
    if mensagem_sucesso:
        st.session_state["cad_flash_ok"] = mensagem_sucesso

# ==============================================================================
# CARREGAMENTO DE DADOS DO SUPABASE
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

df_apolices, df_parcelas = carregar_dados()
hoje = date.today()

# ==============================================================================
# JANELAS SOBREPOSTAS COM FUNDO FOSCO (@st.dialog)
# ==============================================================================
@st.dialog("Detalhamento — Faturamento Mensal", width="large")
def modal_faturamento_mensal():
    st.caption(f"Visão consolidada de todas as cobranças previstas para {hoje.strftime('%m/%Y')}")
    if df_parcelas.empty or df_apolices.empty:
        st.info("Nenhum lançamento registrado para o mês atual.")
        return

    df_m = df_parcelas[
        (df_parcelas["dt_venc"].dt.month == hoje.month) &
        (df_parcelas["dt_venc"].dt.year == hoje.year)
    ].merge(df_apolices, left_on="apolice_id", right_on="id", suffixes=("", "_ap")).sort_values("data_vencimento")

    tot_prev = float(df_m["valor_total_cliente"].sum())
    tot_rec = float(df_m[df_m["cliente_pagou"]]["valor_total_cliente"].sum())
    tot_ab = float(df_m[~df_m["cliente_pagou"]]["valor_total_cliente"].sum())

    m1, m2, m3 = st.columns(3)
    m1.metric("Previsto no Mês", brl(tot_prev))
    m2.metric("Já Recebido", brl(tot_rec))
    m3.metric("Em Aberto", brl(tot_ab))

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    if df_m.empty:
        st.info("Nenhuma parcela com vencimento neste mês.")
    else:
        tab = pd.DataFrame({
            "Cliente": df_m["cliente_nome"],
            "Placa": df_m["veiculo_placa"],
            "Seguradora": df_m["seguradora"],
            "Parcela": df_m.apply(lambda r: f"{int(r['numero_parcela']):02d}/{int(r['total_parcelas']):02d}", axis=1),
            "Vencimento": df_m["data_vencimento"].apply(lambda d: parse_date_safe(d).strftime("%d/%m/%Y")),
            "Seguro Real": df_m["valor_seguro_real"].apply(brl),
            "Rastreador AD": df_m["valor_rastreador"].apply(brl),
            "Total Cliente": df_m["valor_total_cliente"].apply(brl),
            "Situação": df_m["cliente_pagou"].apply(lambda p: "Pago" if p else "Pendente")
        })
        st.dataframe(tab, use_container_width=True, hide_index=True)

@st.dialog("Detalhamento — Repasses em Aberto (Seguradoras)", width="large")
def modal_repasses_abertos():
    st.caption("Boletos de seguro pendentes de pagamento às seguradoras")
    if df_parcelas.empty or df_apolices.empty:
        st.info("Nenhum repasse pendente no momento.")
        return

    escopo = st.radio(
        "Escopo de visualização",
        ["Apenas Mês Atual + Vencidos", "Todos os Repasses em Aberto"],
        horizontal=True,
        key="rad_modal_rep"
    )
    df_r = df_parcelas[~df_parcelas["repasse_seguradora_pago"]].merge(
        df_apolices, left_on="apolice_id", right_on="id", suffixes=("", "_ap")
    ).sort_values("data_vencimento")

    if escopo == "Apenas Mês Atual + Vencidos":
        ultimo_dia_mes = date(hoje.year, hoje.month, calendar.monthrange(hoje.year, hoje.month)[1])
        df_r = df_r[df_r["dt_venc"].dt.date <= ultimo_dia_mes]

    tot_rep = float(df_r["valor_seguro_real"].sum())
    qtd_venc = int((df_r["dt_venc"].dt.date < hoje).sum()) if not df_r.empty else 0
    qtd_hoje = int((df_r["dt_venc"].dt.date == hoje).sum()) if not df_r.empty else 0

    r1, r2, r3 = st.columns(3)
    r1.metric("Total a Repassar", brl(tot_rep))
    r2.metric("Parcelas Vencidas", f"{qtd_venc}")
    r3.metric("Vencendo Hoje", f"{qtd_hoje}")

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    if df_r.empty:
        st.success("Todos os repasses deste período estão liquidados.")
    else:
        for _, item in df_r.iterrows():
            dt_v = parse_date_safe(item["data_vencimento"])
            diff = (dt_v - hoje).days
            if diff < 0:
                st_txt = f'<span class="pill pill-danger">Vencido ({abs(diff)}d)</span>'
            elif diff == 0:
                st_txt = '<span class="pill pill-warn">Vence Hoje</span>'
            elif diff <= 2:
                st_txt = f'<span class="pill pill-info">Em {diff} dia(s)</span>'
            else:
                st_txt = f'<span class="pill pill-success">{dt_v.strftime("%d/%m/%Y")}</span>'

            c_i, c_v, c_b = st.columns([3.2, 2.3, 1.5])
            with c_i:
                st.markdown(
                    f"**{item['cliente_nome']}** (`{item['veiculo_placa']}`) • {item['seguradora']}<br>"
                    f"<small>Parcela {int(item['numero_parcela']):02d}/{int(item['total_parcelas']):02d} • {'Cliente Pago' if item['cliente_pagou'] else 'Aguardando Cliente'}</small>",
                    unsafe_allow_html=True
                )
            with c_v:
                st.markdown(f"**{brl(item['valor_seguro_real'])}**<br>{st_txt}", unsafe_allow_html=True)
            with c_b:
                if st.button("Confirmar Repasse", key=f"mod_rep_btn_{item['id']}", type="primary", use_container_width=True):
                    supabase.table("seguros_parcelas").update({
                        "repasse_seguradora_pago": True,
                        "data_repasse_seguradora": hoje.isoformat(),
                        "cliente_pagou": True,
                        "data_pagamento_cliente": hoje.isoformat()
                    }).eq("id", item["id"]).execute()
                    limpar_cache()
                    st.rerun()
            st.markdown("<hr style='margin:6px 0; border:none; border-top:1px solid #E2E8F0;'>", unsafe_allow_html=True)

@st.dialog("Detalhamento — Receita Recorrente AD (Rastreador)", width="large")
def modal_receita_ad():
    st.caption("Consolidado de contratos com mensalidade de rastreamento agregada ao seguro")
    if df_apolices.empty:
        st.info("Nenhuma apólice cadastrada.")
        return

    df_com_rastr = df_apolices[df_apolices["inclui_rastreador"] == True]
    if df_com_rastr.empty:
        st.info("Nenhum contrato ativo com rastreador agregado no momento.")
        return

    mensal_rec = float(df_com_rastr["valor_rastreador_mensal"].sum())
    tot_ja_rec = float(df_parcelas[df_parcelas["cliente_pagou"]]["valor_rastreador"].sum()) if not df_parcelas.empty else 0.0
    tot_contrato = float(df_parcelas["valor_rastreador"].sum()) if not df_parcelas.empty else 0.0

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
            "Mensal Rastreador": brl(ap["valor_rastreador_mensal"]),
            "Parcelas Pagas": f"{rs['qtd_pagas']:02d}/{rs['tot_parc']:02d}",
            "Já Recebido AD": brl(rs["rastreador_recebido"]),
            "Previsto Total AD": brl(rs["rastreador_previsto"])
        })
    st.dataframe(pd.DataFrame(linhas), use_container_width=True, hide_index=True)

@st.dialog("Detalhamento — Carteira Ativa e Vigências", width="large")
def modal_carteira_ativa():
    st.caption("Resumo geral de apólices ativas e vencimentos de vigência próximos")
    if df_apolices.empty:
        st.info("Nenhuma apólice cadastrada.")
        return

    linhas = []
    ativas_cnt, venc30_cnt, vencidas_cnt = 0, 0, 0
    for _, ap in df_apolices.iterrows():
        dt_fim = parse_date_safe(ap["vigencia_fim"])
        dias = (dt_fim - hoje).days
        if dias < 0:
            st_vig = f"Vencida ({abs(dias)}d)"
            vencidas_cnt += 1
        elif dias <= 30:
            st_vig = f"Vence em {dias}d"
            ativas_cnt += 1
            venc30_cnt += 1
        else:
            st_vig = "Ativa"
            ativas_cnt += 1

        rs = calcular_resumo_apolice(ap, df_parcelas)
        linhas.append({
            "Cliente": ap["cliente_nome"],
            "Placa": ap["veiculo_placa"],
            "Seguradora": ap["seguradora"],
            "Mensalidade": brl(ap["valor_total_cliente"]),
            "Andamento": f"{rs['qtd_pagas']:02d}/{rs['tot_parc']:02d}",
            "Término Vigência": dt_fim.strftime("%d/%m/%Y"),
            "Status": st_vig
        })

    c1, c2, c3 = st.columns(3)
    c1.metric("Apólices Ativas", f"{ativas_cnt}")
    c2.metric("Vencendo em 30 dias", f"{venc30_cnt}")
    c3.metric("Vigências Encerradas", f"{vencidas_cnt}")

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    st.dataframe(pd.DataFrame(linhas), use_container_width=True, hide_index=True)

@st.dialog("Prontuário Completo da Apólice", width="large")
def modal_prontuario_apolice(ap_id):
    if df_apolices.empty or ap_id not in df_apolices["id"].values:
        st.warning("Apólice não localizada.")
        return

    ap_sel = df_apolices[df_apolices["id"] == ap_id].iloc[0]
    parc_sel = df_parcelas[df_parcelas["apolice_id"] == ap_id].sort_values("numero_parcela") if not df_parcelas.empty else pd.DataFrame()
    res_ficha = calcular_resumo_apolice(ap_sel, df_parcelas)

    st.markdown(f"""
    <div class="sec-header sec-header-crimson" style="margin-top:0;">
        <div>
            <div class="sec-title">{ap_sel['cliente_nome']}</div>
            <div class="sec-sub">Placa {ap_sel['veiculo_placa']} • {ap_sel['seguradora']} • Apólice {ap_sel['numero_apolice'] or 'N/I'}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    d1, d2, d3 = st.columns(3)
    with d1:
        st.markdown(
            f"**CPF / CNPJ:** {ap_sel['cliente_cpf'] or '-'}  \n"
            f"**Telefone:** {ap_sel['cliente_telefone'] or '-'}  \n"
            f"**Endereço:** {ap_sel['cliente_endereco'] or '-'}"
        )
    with d2:
        val_cob_f = float(ap_sel["valor_fipe"] or 0) * (float(ap_sel["percentual_fipe"] or 100) / 100.0)
        st.markdown(
            f"**Veículo:** {ap_sel['veiculo_modelo']}  \n"
            f"**Placa:** `{ap_sel['veiculo_placa']}` | **Chassi:** `{ap_sel['veiculo_chassi'] or '-'}`  \n"
            f"**FIPE:** {brl(ap_sel['valor_fipe'])} ({float(ap_sel['percentual_fipe'] or 100):.0f}% = **{brl(val_cob_f)}**)"
        )
    with d3:
        st.markdown(
            f"**Vigência:** {parse_date_safe(ap_sel['vigencia_inicio']).strftime('%d/%m/%Y')} a {parse_date_safe(ap_sel['vigencia_fim']).strftime('%d/%m/%Y')}  \n"
            f"**Seguro/Mês:** {brl(ap_sel['valor_seguro_mensal'])}  \n"
            f"**Rastreador AD:** {brl(ap_sel['valor_rastreador_mensal'])} • **Total:** **{brl(ap_sel['valor_total_cliente'])}**"
        )

    st.markdown(f"""
    <div class="strip-acumulado" style="margin-bottom:12px;">
        <div><div class="strip-item-label">Parcelas Pagas</div><div class="strip-item-val">{res_ficha['qtd_pagas']:02d}/{res_ficha['tot_parc']:02d}</div></div>
        <div><div class="strip-item-label">Já Recebido Cliente</div><div class="strip-item-val" style="color:#4C1D95;">{brl(res_ficha['recebido_cliente'])}</div></div>
        <div><div class="strip-item-label">Já Repassado Seguradora</div><div class="strip-item-val">{brl(res_ficha['repassado_seg'])}</div></div>
        <div><div class="strip-item-label">Receita Rastreador AD</div><div class="strip-item-val" style="color:#047857;">{brl(res_ficha['rastreador_recebido'])}</div></div>
        <div><div class="strip-item-label">Saldo Restante</div><div class="strip-item-val" style="color:#B45309;">{brl(res_ficha['falta_receber'])}</div></div>
    </div>
    """, unsafe_allow_html=True)

    if not parc_sel.empty:
        pagas_cnt = int(parc_sel["repasse_seguradora_pago"].sum())
        tot_cnt = len(parc_sel)
        st.markdown(f"<div style='margin:6px 0; font-weight:700; color:#4C1D95;'>Cronograma de Parcelas ({pagas_cnt:02d}/{tot_cnt:02d} repassadas)</div>", unsafe_allow_html=True)
        df_show_p = parc_sel[["numero_parcela", "data_vencimento", "valor_seguro_real", "valor_rastreador", "valor_total_cliente", "cliente_pagou", "repasse_seguradora_pago"]].copy()
        df_show_p["data_vencimento"] = df_show_p["data_vencimento"].apply(lambda d: parse_date_safe(d).strftime("%d/%m/%Y"))
        df_show_p["valor_seguro_real"] = df_show_p["valor_seguro_real"].apply(brl)
        df_show_p["valor_rastreador"] = df_show_p["valor_rastreador"].apply(brl)
        df_show_p["valor_total_cliente"] = df_show_p["valor_total_cliente"].apply(brl)
        df_show_p.columns = ["Parcela", "Vencimento", "Seguro Real", "Rastreador AD", "Total Cliente", "Cliente Pagou", "Repasse Seguradora"]
        st.dataframe(df_show_p, use_container_width=True, hide_index=True)

    exp_ed, exp_ren, exp_del = st.columns(3)
    with exp_ed:
        with st.expander("Editar Contato e Rastreador"):
            novo_tel = st.text_input("Telefone", value=ap_sel["cliente_telefone"] or "", key=f"ed_tel_{ap_id}")
            novo_rastr = st.number_input("Rastreador AD (R$)", min_value=0.0, value=float(ap_sel["valor_rastreador_mensal"] or 0), step=1.0, key=f"ed_rastr_{ap_id}")
            if st.button("Salvar Alterações", key=f"btn_save_ed_{ap_id}", type="primary", use_container_width=True):
                novo_tot_c = round(float(ap_sel["valor_seguro_mensal"]) + novo_rastr, 2)
                supabase.table("seguros_apolices").update({
                    "cliente_telefone": novo_tel,
                    "inclui_rastreador": novo_rastr > 0,
                    "valor_rastreador_mensal": round(novo_rastr, 2),
                    "valor_total_cliente": novo_tot_c
                }).eq("id", ap_id).execute()
                supabase.table("seguros_parcelas").update({
                    "valor_rastreador": round(novo_rastr, 2),
                    "valor_total_cliente": novo_tot_c
                }).eq("apolice_id", ap_id).eq("repasse_seguradora_pago", False).execute()
                limpar_cache()
                st.rerun()

    with exp_ren:
        with st.expander("Renovar Apólice (+12 meses)"):
            nova_vig_ini = st.date_input("Novo Início", value=parse_date_safe(ap_sel["vigencia_fim"]), key=f"ren_ini_{ap_id}")
            nova_vig_fim = st.date_input("Novo Término", value=parse_date_safe(ap_sel["vigencia_fim"]) + timedelta(days=365), key=f"ren_fim_{ap_id}")
            novo_seg_m = st.number_input("Nova Parcela Seguro (R$)", min_value=0.0, value=float(ap_sel["valor_seguro_mensal"]), step=1.0, key=f"ren_seg_{ap_id}")
            if st.button("Efetivar Renovação", key=f"btn_ren_ok_{ap_id}", type="primary", use_container_width=True):
                novo_tot_ren = round(novo_seg_m + float(ap_sel["valor_rastreador_mensal"] or 0), 2)
                nova_ap = {
                    "cliente_nome": ap_sel["cliente_nome"],
                    "cliente_cpf": ap_sel["cliente_cpf"],
                    "cliente_telefone": ap_sel["cliente_telefone"],
                    "cliente_endereco": ap_sel["cliente_endereco"],
                    "veiculo_modelo": ap_sel["veiculo_modelo"],
                    "veiculo_placa": ap_sel["veiculo_placa"],
                    "veiculo_chassi": ap_sel["veiculo_chassi"],
                    "codigo_fipe": ap_sel["codigo_fipe"],
                    "valor_fipe": float(ap_sel["valor_fipe"] or 0),
                    "percentual_fipe": float(ap_sel["percentual_fipe"] or 100),
                    "seguradora": ap_sel["seguradora"],
                    "numero_apolice": f"REN-{ap_sel['numero_apolice'] or ''}",
                    "numero_proposta": "",
                    "cobertura_tipo": ap_sel["cobertura_tipo"],
                    "vigencia_inicio": nova_vig_ini.isoformat(),
                    "vigencia_fim": nova_vig_fim.isoformat(),
                    "premio_liquido": 0.0,
                    "premio_total": round(novo_seg_m * 12, 2),
                    "qtd_parcelas": 12,
                    "valor_seguro_mensal": round(novo_seg_m, 2),
                    "inclui_rastreador": bool(ap_sel["inclui_rastreador"]),
                    "valor_rastreador_mensal": float(ap_sel["valor_rastreador_mensal"] or 0),
                    "valor_total_cliente": novo_tot_ren,
                    "dia_vencimento_real": int(ap_sel["dia_vencimento_real"]),
                    "comissao_pct": 0.0,
                    "comissao_valor": 0.0,
                    "comissao_recebida": False,
                    "status_contrato": "Ativo"
                }
                r_new = supabase.table("seguros_apolices").insert(nova_ap).execute()
                if r_new.data:
                    cid = r_new.data[0]["id"]
                    cron = gerar_cronograma_parcelas(nova_vig_ini, 12, int(ap_sel["dia_vencimento_real"]), novo_seg_m, float(ap_sel["valor_rastreador_mensal"] or 0), None, 0)
                    for cp in cron:
                        cp["apolice_id"] = cid
                    supabase.table("seguros_parcelas").insert(cron).execute()
                    supabase.table("seguros_apolices").update({"status_contrato": "Renovada"}).eq("id", ap_id).execute()
                    limpar_cache()
                    st.rerun()

    with exp_del:
        with st.expander("Excluir Registro"):
            conf_del = st.checkbox("Confirmo a exclusão permanente desta apólice", key=f"chk_del_ap_{ap_id}")
            if st.button("Excluir Definitivamente", disabled=not conf_del, key=f"btn_del_ap_{ap_id}", use_container_width=True):
                supabase.table("seguros_apolices").delete().eq("id", ap_id).execute()
                limpar_cache()
                st.rerun()

# ==============================================================================
# CABEÇALHO CORPORATIVO & NOTIFICAÇÕES DE VENCIMENTO
# ==============================================================================
st.markdown(f"""
<div class="ad-header">
    <div class="ad-logo-box">
        <div class="ad-badge-logo"><span class="letter-a">A</span><span class="letter-d">D</span></div>
        <div>
            <div class="ad-brand-title">AD Gestão de Seguros</div>
            <div class="ad-brand-sub">AD Rastreamento Veicular • O caminho é seu, a responsabilidade é nossa</div>
        </div>
    </div>
    <div class="ad-header-right">
        <div class="ad-header-unit">AD Rastreamento • Controle Interno</div>
        <div class="ad-header-date">Referência: {hoje.strftime('%d/%m/%Y')}</div>
    </div>
</div>
""", unsafe_allow_html=True)

alertas_2dias, alertas_hoje, alertas_vencidos = [], [], []
if not df_parcelas.empty and not df_apolices.empty:
    df_merge_alertas = df_parcelas.merge(df_apolices, left_on="apolice_id", right_on="id", suffixes=("", "_ap"))
    for _, row in df_merge_alertas.iterrows():
        if row["repasse_seguradora_pago"]:
            continue
        dt_v = parse_date_safe(row["data_vencimento"])
        diff = (dt_v - hoje).days
        if diff < 0 and not row["cliente_pagou"]:
            alertas_vencidos.append(row)
        elif diff == 0:
            alertas_hoje.append(row)
        elif 1 <= diff <= 2:
            alertas_2dias.append(row)

if alertas_vencidos:
    st.markdown(
        f'<div class="alert-strip alert-danger">'
        f'<span>PENDÊNCIA CRÍTICA: {len(alertas_vencidos)} parcela(s) vencida(s) aguardando pagamento do cliente.</span>'
        f'<span>Aguardar quitação antes do repasse</span></div>',
        unsafe_allow_html=True
    )
if alertas_hoje:
    st.markdown(
        f'<div class="alert-strip alert-warn">'
        f'<span>VENCIMENTO HOJE ({hoje.strftime("%d/%m")}): {len(alertas_hoje)} seguro(s) com repasse previsto para esta data.</span>'
        f'<span>Conferir recebimento e pagar seguradora</span></div>',
        unsafe_allow_html=True
    )
if alertas_2dias:
    st.markdown(
        f'<div class="alert-strip alert-info">'
        f'<span>AVISO PROGRAMADO: {len(alertas_2dias)} parcela(s) com vencimento nos próximos 2 dias.</span>'
        f'<span>Monitoramento preventivo</span></div>',
        unsafe_allow_html=True
    )

# ==============================================================================
# NAVEGAÇÃO PRINCIPAL (5 ABAS EXECUTIVAS — SEM COMISSÕES)
# ==============================================================================
tab_painel, tab_cadastro, tab_mensal, tab_carteira, tab_backup = st.tabs([
    "Painel Executivo",
    "Nova Apólice",
    "Financeiro & Repasses",
    "Carteira de Apólices",
    "Backup & Sistema"
])

# ==============================================================================
# ABA 1: PAINEL EXECUTIVO (CARTÕES INTERATIVOS + MODAIS COM FUNDO FOSCO)
# ==============================================================================
with tab_painel:
    mes_atual = hoje.month
    ano_atual = hoje.year

    total_cobrado_mes = 0.0
    total_repasse_pendente = 0.0
    receita_rastreador_mes = 0.0
    qtd_apolices_ativas = 0

    if not df_parcelas.empty:
        parc_mes = df_parcelas[
            (df_parcelas["dt_venc"].dt.month == mes_atual) &
            (df_parcelas["dt_venc"].dt.year == ano_atual)
        ]
        total_cobrado_mes = float(parc_mes["valor_total_cliente"].sum())
        total_repasse_pendente = float(parc_mes[~parc_mes["repasse_seguradora_pago"]]["valor_seguro_real"].sum())
        receita_rastreador_mes = float(parc_mes["valor_rastreador"].sum())

    if not df_apolices.empty:
        qtd_apolices_ativas = int(df_apolices["vigencia_fim"].apply(lambda d: parse_date_safe(d) >= hoje).sum())

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if st.button(
            f"FATURAMENTO MENSAL\n**{brl(total_cobrado_mes)}**\n*Clique para abrir o detalhamento*",
            key="kpi_btn_faturamento",
            use_container_width=True
        ):
            modal_faturamento_mensal()
    with c2:
        if st.button(
            f"REPASSES EM ABERTO\n**{brl(total_repasse_pendente)}**\n*Clique para ver e quitar repasses*",
            key="kpi_btn_repasses",
            use_container_width=True
        ):
            modal_repasses_abertos()
    with c3:
        if st.button(
            f"RECEITA RECORRENTE AD\n**{brl(receita_rastreador_mes)}**\n*Clique para detalhar rastreamento*",
            key="kpi_btn_receita",
            use_container_width=True
        ):
            modal_receita_ad()
    with c4:
        if st.button(
            f"APÓLICES ATIVAS\n**{qtd_apolices_ativas} contrato(s)**\n*Clique para ver vigências e status*",
            key="kpi_btn_apolices",
            use_container_width=True
        ):
            modal_carteira_ativa()

    st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)

    g1, g2 = st.columns(2)
    with g1:
        with st.container(border=True):
            st.markdown("""
            <div class="sec-header">
                <div>
                    <div class="sec-title">Demonstrativo Financeiro Mensal</div>
                    <div class="sec-sub">Evolução de repasses às seguradoras e receita própria AD nos últimos 6 meses</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            if not df_parcelas.empty:
                df_g = df_parcelas.copy()
                df_g["MesRef"] = df_g["dt_venc"].dt.strftime("%m/%Y")
                df_g["MesOrd"] = df_g["dt_venc"].dt.strftime("%Y-%m")
                resumo_m = df_g.groupby(["MesOrd", "MesRef"], as_index=False).agg({
                    "valor_seguro_real": "sum",
                    "valor_rastreador": "sum"
                }).sort_values("MesOrd").tail(6)

                fig1 = go.Figure(data=[
                    go.Bar(
                        name="Repasse Seguradoras",
                        x=resumo_m["MesRef"],
                        y=resumo_m["valor_seguro_real"],
                        marker=dict(color="#5B21B6", line=dict(color="#3B0F70", width=1)),
                        text=[brl(v) for v in resumo_m["valor_seguro_real"]],
                        textposition="outside"
                    ),
                    go.Bar(
                        name="Receita Própria AD",
                        x=resumo_m["MesRef"],
                        y=resumo_m["valor_rastreador"],
                        marker=dict(color="#E11D48", line=dict(color="#9F1239", width=1)),
                        text=[brl(v) for v in resumo_m["valor_rastreador"]],
                        textposition="outside"
                    )
                ])
                fig1.update_layout(
                    barmode="group",
                    height=310,
                    margin=dict(l=12, r=12, t=30, b=16),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Plus Jakarta Sans", size=12, color="#334155"),
                    yaxis=dict(gridcolor="#E2E8F0", zeroline=False),
                    xaxis=dict(showgrid=False),
                    legend=dict(orientation="h", y=1.14, x=0)
                )
                st.plotly_chart(fig1, use_container_width=True)
            else:
                st.markdown('<div class="empty-state">Cadastre a primeira apólice na aba Nova Apólice para gerar o demonstrativo financeiro.</div>', unsafe_allow_html=True)

    with g2:
        with st.container(border=True):
            st.markdown("""
            <div class="sec-header sec-header-crimson">
                <div>
                    <div class="sec-title">Distribuição da Carteira por Seguradora</div>
                    <div class="sec-sub">Volume mensal de repasses e receita agregada por parceira</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            if not df_apolices.empty:
                resumo_seg = df_apolices.groupby("seguradora", as_index=False).agg({
                    "valor_seguro_mensal": "sum",
                    "valor_rastreador_mensal": "sum"
                })
                fig2 = go.Figure(data=[
                    go.Bar(
                        name="Repasse Mensal Seguro",
                        x=resumo_seg["seguradora"],
                        y=resumo_seg["valor_seguro_mensal"],
                        marker=dict(color="#312E81", line=dict(color="#1E1B4B", width=1)),
                        text=[brl(v) for v in resumo_seg["valor_seguro_mensal"]],
                        textposition="outside"
                    ),
                    go.Bar(
                        name="Rastreador AD Mensal",
                        x=resumo_seg["seguradora"],
                        y=resumo_seg["valor_rastreador_mensal"],
                        marker=dict(color="#059669", line=dict(color="#047857", width=1)),
                        text=[brl(v) for v in resumo_seg["valor_rastreador_mensal"]],
                        textposition="outside"
                    )
                ])
                fig2.update_layout(
                    barmode="group",
                    height=310,
                    margin=dict(l=12, r=12, t=30, b=16),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Plus Jakarta Sans", size=12, color="#334155"),
                    yaxis=dict(gridcolor="#E2E8F0", zeroline=False),
                    xaxis=dict(showgrid=False),
                    legend=dict(orientation="h", y=1.14, x=0)
                )
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.markdown('<div class="empty-state">Nenhuma apólice registrada até o momento.</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        hd_esq, hd_dir = st.columns([3.0, 1.5])
        with hd_esq:
            st.markdown("""
            <div class="sec-header">
                <div>
                    <div class="sec-title">Agenda de Vencimentos por Cliente</div>
                    <div class="sec-sub">Exibe o próximo vencimento de cada segurado — clique em Detalhes para abrir a ficha completa sobreposta</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        with hd_dir:
            busca_ag = st.text_input("Filtrar cliente ou placa", key="busca_agenda_painel", label_visibility="collapsed", placeholder="Pesquisar cliente ou placa...").strip().lower()

        if not df_parcelas.empty and not df_apolices.empty:
            df_pend = df_parcelas[~df_parcelas["repasse_seguradora_pago"]].merge(
                df_apolices, left_on="apolice_id", right_on="id", suffixes=("", "_ap")
            ).sort_values("data_vencimento")

            if busca_ag:
                df_pend = df_pend[
                    df_pend["cliente_nome"].str.lower().str.contains(busca_ag, na=False) |
                    df_pend["veiculo_placa"].str.lower().str.contains(busca_ag, na=False) |
                    df_pend["seguradora"].str.lower().str.contains(busca_ag, na=False)
                ]

            if df_pend.empty:
                st.markdown('<div class="empty-state">Nenhum vencimento pendente encontrado.</div>', unsafe_allow_html=True)
            else:
                ordem_apolices = df_pend.groupby("apolice_id", sort=False)["data_vencimento"].min().sort_values().index.tolist()

                for ap_id in ordem_apolices:
                    grupo = df_pend[df_pend["apolice_id"] == ap_id].sort_values("data_vencimento")
                    prox = grupo.iloc[0]
                    demais = grupo.iloc[1:]

                    ap_row = df_apolices[df_apolices["id"] == ap_id].iloc[0]
                    res_ap = calcular_resumo_apolice(ap_row, df_parcelas)

                    dt_v = parse_date_safe(prox["data_vencimento"])
                    diff = (dt_v - hoje).days

                    if diff < 0 and not prox["cliente_pagou"]:
                        tag_status = f'<span class="pill pill-danger">Vencido ({abs(diff)}d) • Aguardando Cliente</span>'
                    elif diff == 0:
                        tag_status = '<span class="pill pill-warn">Vence Hoje</span>'
                    elif 1 <= diff <= 2:
                        tag_status = f'<span class="pill pill-info">Vence em {diff} dia(s)</span>'
                    else:
                        tag_status = f'<span class="pill pill-success">Vencimento {dt_v.strftime("%d/%m/%Y")}</span>'

                    tag_parc = f'<span class="pill pill-parcela">Parcela {int(prox["numero_parcela"]):02d}/{int(prox["total_parcelas"]):02d}</span>'
                    tag_rest = f'<span class="pill pill-neutral">{len(grupo)} em aberto</span>'
                    iniciais = iniciais_cliente(prox["cliente_nome"])

                    col_info, col_seg, col_val, col_acao = st.columns([3.3, 2.2, 2.5, 2.0])
                    with col_info:
                        st.markdown(f"""
                        <div class="client-row-head">
                            <div class="avatar-initials">{iniciais}</div>
                            <div>
                                <div class="client-name">{prox['cliente_nome']} &nbsp;{tag_parc} &nbsp;{tag_rest}</div>
                                <div class="client-meta">{prox['veiculo_modelo'] or 'Veículo'} • Placa <b>{prox['veiculo_placa']}</b></div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    with col_seg:
                        st.markdown(
                            f"<div style='font-weight:700; color:#1E293B; margin-bottom:4px;'>{prox['seguradora']}</div>{tag_status}",
                            unsafe_allow_html=True
                        )
                    with col_val:
                        pg_cli = "Cliente Quitado" if prox["cliente_pagou"] else "Aguardando Cliente"
                        cor_pg = "#047857" if prox["cliente_pagou"] else "#B45309"
                        st.markdown(
                            f"<div style='font-size:13px;'>Repasse: <b>{brl(prox['valor_seguro_real'])}</b> &nbsp;|&nbsp; Rastreador: <b>{brl(prox['valor_rastreador'])}</b></div>"
                            f"<div style='font-size:12.5px; margin-top:2px;'>Total: <b>{brl(prox['valor_total_cliente'])}</b> • <span style='color:{cor_pg}; font-weight:700;'>{pg_cli}</span></div>",
                            unsafe_allow_html=True
                        )
                    with col_acao:
                        b1, b2 = st.columns(2)
                        with b1:
                            if st.button("Quitar", key=f"rep_p1_{prox['id']}", type="primary", use_container_width=True):
                                supabase.table("seguros_parcelas").update({
                                    "repasse_seguradora_pago": True,
                                    "data_repasse_seguradora": hoje.isoformat(),
                                    "cliente_pagou": True,
                                    "data_pagamento_cliente": hoje.isoformat()
                                }).eq("id", prox["id"]).execute()
                                limpar_cache()
                                st.rerun()
                        with b2:
                            if st.button("Detalhes", key=f"ver_p1_{prox['id']}", use_container_width=True):
                                modal_prontuario_apolice(ap_id)

                    if len(demais) > 0:
                        rotulo_exp = f"Ver demais vencimentos de {prox['cliente_nome']} ({len(demais)} parcela(s) futura(s) • {res_ap['qtd_pagas']:02d}/{res_ap['tot_parc']:02d} já pagas)"
                    else:
                        rotulo_exp = f"Ver posição financeira acumulada de {prox['cliente_nome']} ({res_ap['qtd_pagas']:02d}/{res_ap['tot_parc']:02d} já pagas)"

                    with st.expander(rotulo_exp):
                        st.markdown(f"""
                        <div class="strip-acumulado" style="margin-top:0; margin-bottom:10px;">
                            <div><div class="strip-item-label">Já Recebido do Cliente</div><div class="strip-item-val" style="color:#4C1D95;">{brl(res_ap['recebido_cliente'])}</div></div>
                            <div><div class="strip-item-label">Já Repassado Seguradora</div><div class="strip-item-val">{brl(res_ap['repassado_seg'])}</div></div>
                            <div><div class="strip-item-label">Receita Rastreador AD</div><div class="strip-item-val" style="color:#047857;">{brl(res_ap['rastreador_recebido'])}</div></div>
                            <div><div class="strip-item-label">Saldo Restante a Receber</div><div class="strip-item-val" style="color:#B45309;">{brl(res_ap['falta_receber'])}</div></div>
                        </div>
                        """, unsafe_allow_html=True)

                        if not demais.empty:
                            for _, sub_p in demais.iterrows():
                                dt_sub = parse_date_safe(sub_p["data_vencimento"])
                                s_c1, s_c2, s_c3, s_c4 = st.columns([1.6, 2.0, 3.2, 1.4])
                                with s_c1:
                                    st.markdown(f"<span class='pill pill-parcela'>Parcela {int(sub_p['numero_parcela']):02d}/{int(sub_p['total_parcelas']):02d}</span>", unsafe_allow_html=True)
                                with s_c2:
                                    st.markdown(f"**Vencimento:** {dt_sub.strftime('%d/%m/%Y')}")
                                with s_c3:
                                    st.markdown(f"Seguro: **{brl(sub_p['valor_seguro_real'])}** | Rastr.: **{brl(sub_p['valor_rastreador'])}** | Total: **{brl(sub_p['valor_total_cliente'])}**")
                                with s_c4:
                                    if st.button("Quitar", key=f"sub_rep_{sub_p['id']}", use_container_width=True):
                                        supabase.table("seguros_parcelas").update({
                                            "repasse_seguradora_pago": True,
                                            "data_repasse_seguradora": hoje.isoformat(),
                                            "cliente_pagou": True,
                                            "data_pagamento_cliente": hoje.isoformat()
                                        }).eq("id", sub_p["id"]).execute()
                                        limpar_cache()
                                        st.rerun()

                    st.markdown("<hr style='margin:10px 0; border:none; border-top:1px solid #E2E8F0;'>", unsafe_allow_html=True)
        else:
            st.markdown('<div class="empty-state">Nenhum vencimento pendente registrado.</div>', unsafe_allow_html=True)
            # ==============================================================================
# ABA 2: NOVA APÓLICE (IMPORTAÇÃO PDF + FIPE AUTOMÁTICA + LIMPEZA TOTAL)
# ==============================================================================
with tab_cadastro:
    ver = int(st.session_state.get("cad_form_ver", 0))

    if "cad_flash_ok" in st.session_state:
        msg_ok = st.session_state.pop("cad_flash_ok")
        st.success(msg_ok)

    # Chaves versionadas: garantem limpeza instantânea 100% real ao resetar ou salvar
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
        f"cad_vigencia_inicio_{ver}": hoje,
        f"cad_vigencia_fim_{ver}": hoje + timedelta(days=365),
        f"cad_premio_liquido_{ver}": 0.0,
        f"cad_premio_total_{ver}": 0.0,
        f"cad_qtd_parcelas_{ver}": 12,
        f"cad_valor_seguro_mensal_{ver}": 0.0,
        f"cad_dia_vencimento_{ver}": 15,
    }
    for k, v in defaults_cad.items():
        if k not in st.session_state:
            st.session_state[k] = v
    if "parcelas_pdf_atual" not in st.session_state:
        st.session_state["parcelas_pdf_atual"] = []

    with st.container(border=True):
        st.markdown("""
        <div class="sec-header">
            <div>
                <div class="sec-title">Importação Inteligente de Apólice (PDF)</div>
                <div class="sec-sub">Envie o arquivo da apólice para preenchimento automático com conferência editável</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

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
        with st.spinner("Processando documento e consultando referência FIPE..."):
            extraido = extrair_dados_apolice_pdf(pdf_file.read())
            st.session_state[f"cad_cliente_nome_{ver}"] = extraido["cliente_nome"]
            st.session_state[f"cad_cliente_cpf_{ver}"] = extraido["cliente_cpf"]
            st.session_state[f"cad_cliente_telefone_{ver}"] = extraido["cliente_telefone"]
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

            lista_segs_init = ["Suhai Seguradora", "Ituran Brasil", "Tokio Marine", "Porto Seguro", "Outra Seguradora"]
            st.session_state[f"cad_sel_seg_{ver}"] = extraido["seguradora"] if extraido["seguradora"] in lista_segs_init else "Outra Seguradora"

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

            if extraido["codigo_fipe"]:
                ano_str = extrair_ano_modelo_texto(extraido["veiculo_modelo"])
                fipe_res = consultar_fipe_por_codigo(extraido["codigo_fipe"], ano_str)
                if fipe_res["valor"] > 0:
                    st.session_state[f"cad_valor_fipe_{ver}"] = fipe_res["valor"]

            st.session_state["ultimo_pdf_nome"] = f"{ver}_{pdf_file.name}"
            st.toast("Dados extraídos com sucesso. Revise os campos abaixo.")
            st.rerun()

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    col_esq, col_dir = st.columns([1.22, 1.0])

    with col_esq:
        with st.container(border=True):
            st.markdown("""
            <div class="sec-header">
                <div>
                    <div class="sec-title">Identificação do Segurado e Veículo</div>
                    <div class="sec-sub">Dados cadastrais, referência FIPE e informações da seguradora</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            cliente_nome = st.text_input("Nome Completo do Segurado *", key=f"cad_cliente_nome_{ver}")
            c_cpf, c_tel = st.columns(2)
            with c_cpf:
                cliente_cpf = st.text_input("CPF / CNPJ", key=f"cad_cliente_cpf_{ver}")
            with c_tel:
                cliente_telefone = st.text_input("Telefone / WhatsApp", key=f"cad_cliente_telefone_{ver}")
            cliente_endereco = st.text_input("Endereço Residencial / Comercial", key=f"cad_cliente_endereco_{ver}")

            st.markdown("<hr style='margin:14px 0; border:none; border-top:1px solid #E2E8F0;'>", unsafe_allow_html=True)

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
                valor_coberto = round(valor_fipe * (percentual_fipe / 100.0), 2)
                st.markdown(f"""
                <div style="background:#F1F5F9; border:1px solid #CBD5E1; border-radius:10px; padding:10px 14px; margin-top:4px;">
                    <div style="font-size:11px; font-weight:700; text-transform:uppercase; color:#475569;">Valor Indenizado</div>
                    <div style="font-family:'Montserrat',sans-serif; font-size:18px; font-weight:800; color:#4C1D95; margin-top:2px;">{brl(valor_coberto)}</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<hr style='margin:14px 0; border:none; border-top:1px solid #E2E8F0;'>", unsafe_allow_html=True)

            s1, s2 = st.columns(2)
            with s1:
                lista_segs = ["Suhai Seguradora", "Ituran Brasil", "Tokio Marine", "Porto Seguro", "Outra Seguradora"]
                seg_atual = st.session_state.get(f"cad_seguradora_{ver}", "Suhai Seguradora")
                if f"cad_sel_seg_{ver}" not in st.session_state:
                    st.session_state[f"cad_sel_seg_{ver}"] = seg_atual if seg_atual in lista_segs else "Outra Seguradora"
                seg_sel = st.selectbox("Seguradora", lista_segs, key=f"cad_sel_seg_{ver}")
                if seg_sel == "Outra Seguradora":
                    seguradora = st.text_input("Nome da Seguradora", value="" if seg_atual in lista_segs else seg_atual, key=f"cad_seg_custom_{ver}")
                    if not seguradora:
                        seguradora = "Outra Seguradora"
                else:
                    seguradora = seg_sel
            with s2:
                cobertura_tipo = st.text_input("Modalidade de Cobertura", key=f"cad_cobertura_tipo_{ver}")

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
        with st.container(border=True):
            st.markdown("""
            <div class="sec-header sec-header-crimson">
                <div>
                    <div class="sec-title">Estrutura Financeira do Contrato</div>
                    <div class="sec-sub">Parcelamento do seguro, vencimento real e rastreamento agregado</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            p1, p2 = st.columns(2)
            with p1:
                premio_total = st.number_input("Prêmio Total (R$)", min_value=0.0, step=10.0, format="%.2f", key=f"cad_premio_total_{ver}")
            with p2:
                premio_liquido = st.number_input("Prêmio Líquido (R$)", min_value=0.0, step=10.0, format="%.2f", key=f"cad_premio_liquido_{ver}")

            q1, q2, q3 = st.columns(3)
            with q1:
                qtd_parcelas = st.number_input("Parcelas", min_value=1, max_value=36, step=1, key=f"cad_qtd_parcelas_{ver}")
            with q2:
                valor_seguro_mensal = st.number_input("Parcela Seguro (R$)", min_value=0.0, step=1.0, format="%.2f", key=f"cad_valor_seguro_mensal_{ver}")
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

            st.markdown("<hr style='margin:14px 0; border:none; border-top:1px solid #E2E8F0;'>", unsafe_allow_html=True)
            st.markdown("<div style='font-weight:700; font-size:13px; color:#1E293B; margin-bottom:4px;'>Serviço de Rastreamento Agregado</div>", unsafe_allow_html=True)
            inclui_rastreador = st.toggle("Incluir mensalidade de rastreamento neste contrato", value=False, key=f"cad_toggle_rastr_{ver}")
            if inclui_rastreador:
                modo_rastr = st.radio(
                    "Definição do valor mensal",
                    ["Informar Valor do Rastreador", "Informar Total Cobrado do Cliente"],
                    horizontal=True,
                    key=f"cad_radio_rastr_{ver}",
                    label_visibility="collapsed"
                )
                if modo_rastr == "Informar Valor do Rastreador":
                    valor_rastreador_mensal = st.number_input(
                        "Mensalidade do Rastreador (R$)",
                        min_value=0.0,
                        value=50.0,
                        step=1.0,
                        format="%.2f",
                        key=f"cad_val_rastr_{ver}"
                    )
                    valor_total_cliente = round(valor_seguro_mensal + valor_rastreador_mensal, 2)
                else:
                    valor_total_cliente = st.number_input(
                        "Total Mensal Cobrado do Cliente (R$)",
                        min_value=float(valor_seguro_mensal),
                        value=max(float(valor_seguro_mensal), 110.0),
                        step=1.0,
                        format="%.2f",
                        key=f"cad_tot_cli_{ver}"
                    )
                    valor_rastreador_mensal = round(max(0.0, valor_total_cliente - valor_seguro_mensal), 2)
                    st.caption(f"Parcela referente ao rastreamento: {brl(valor_rastreador_mensal)}/mês")
            else:
                valor_rastreador_mensal = 0.0
                valor_total_cliente = round(valor_seguro_mensal, 2)

            faltam_parc = int(qtd_parcelas) - int(parcelas_ja_pagas)
            ja_recebido_cli = round(parcelas_ja_pagas * valor_total_cliente, 2)
            ja_repassado_seg = round(parcelas_ja_pagas * valor_seguro_mensal, 2)
            ganho_rastr_ate_hoje = round(parcelas_ja_pagas * valor_rastreador_mensal, 2)
            falta_receber_cli = round(faltam_parc * valor_total_cliente, 2)

            st.markdown(f"""
            <div class="resumo-executivo">
                <div class="resumo-kicker">Resumo Consolidado da Mensalidade</div>
                <div class="resumo-total">{brl(valor_total_cliente)} <span style="font-size:14px; font-weight:600; opacity:0.8;">/ mês</span></div>
                <div class="resumo-grid">
                    <b>Repasse Seguradora:</b> {brl(valor_seguro_mensal)} para {seguradora} (Dia {int(dia_vencimento_real)})<br>
                    <b>Rastreador AD:</b> {brl(valor_rastreador_mensal)}/mês<br>
                    <b>Já Pago ({int(parcelas_ja_pagas):02d}/{int(qtd_parcelas):02d}):</b> Cliente {brl(ja_recebido_cli)} • Repassado {brl(ja_repassado_seg)}<br>
                    <b>Receita AD Recebida:</b> {brl(ganho_rastr_ate_hoje)} &nbsp;|&nbsp; <b>Restante ({faltam_parc}x):</b> {brl(falta_receber_cli)}
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
            if st.button("Registrar Apólice e Gerar Cronograma", key=f"btn_salvar_ap_{ver}", type="primary", use_container_width=True):
                if not cliente_nome.strip() or not veiculo_placa.strip():
                    st.error("Informe obrigatoriamente o Nome do Segurado e a Placa do Veículo.")
                elif valor_seguro_mensal <= 0:
                    st.error("Informe o valor da Parcela do Seguro maior que R$ 0,00.")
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
                        "valor_fipe": round(valor_fipe, 2),
                        "percentual_fipe": round(percentual_fipe, 2),
                        "seguradora": seguradora.strip(),
                        "numero_apolice": numero_apolice.strip(),
                        "numero_proposta": numero_proposta.strip(),
                        "cobertura_tipo": cobertura_tipo.strip(),
                        "vigencia_inicio": vigencia_inicio.isoformat(),
                        "vigencia_fim": vigencia_fim.isoformat(),
                        "premio_liquido": round(premio_liquido, 2),
                        "premio_total": round(premio_total, 2),
                        "qtd_parcelas": int(qtd_parcelas),
                        "valor_seguro_mensal": round(valor_seguro_mensal, 2),
                        "inclui_rastreador": bool(inclui_rastreador),
                        "valor_rastreador_mensal": round(valor_rastreador_mensal, 2),
                        "valor_total_cliente": round(valor_total_cliente, 2),
                        "dia_vencimento_real": int(dia_vencimento_real),
                        "comissao_pct": 0.0,
                        "comissao_valor": 0.0,
                        "comissao_recebida": False,
                        "status_contrato": "Ativo"
                    }
                    res_ins = supabase.table("seguros_apolices").insert(payload_ap).execute()
                    if res_ins.data:
                        novo_id = res_ins.data[0]["id"]
                        cronograma = gerar_cronograma_parcelas(
                            vigencia_inicio=vigencia_inicio,
                            qtd_parcelas=int(qtd_parcelas),
                            dia_vencimento=int(dia_vencimento_real),
                            valor_seguro=valor_seguro_mensal,
                            valor_rastreador=valor_rastreador_mensal,
                            parcelas_extraidas=parcelas_pdf,
                            parcelas_pagas_manual=int(parcelas_ja_pagas)
                        )
                        for item_p in cronograma:
                            item_p["apolice_id"] = novo_id
                        supabase.table("seguros_parcelas").insert(cronograma).execute()

                        limpar_cache()
                        resetar_formulario_cadastro(
                            f"Apólice de {cliente_nome.strip()} registrada com {int(qtd_parcelas)} parcelas ({int(parcelas_ja_pagas):02d}/{int(qtd_parcelas):02d} liquidadas). Formulário limpo para o próximo cadastro."
                        )
                        st.rerun()

# ==============================================================================
# ABA 3: FINANCEIRO & REPASSES (ACUMULADO GERAL + CONCILIAÇÃO MENSAL)
# ==============================================================================
with tab_mensal:
    if df_parcelas.empty or df_apolices.empty:
        st.markdown('<div class="empty-state">Nenhuma parcela disponível. Registre uma apólice na aba Nova Apólice.</div>', unsafe_allow_html=True)
    else:
        tot_recebido_geral = float(df_parcelas[df_parcelas["cliente_pagou"]]["valor_total_cliente"].sum())
        tot_repassado_geral = float(df_parcelas[df_parcelas["repasse_seguradora_pago"]]["valor_seguro_real"].sum())
        tot_rastr_recebido = float(df_parcelas[df_parcelas["cliente_pagou"]]["valor_rastreador"].sum())
        tot_falta_receber = float(df_parcelas[~df_parcelas["cliente_pagou"]]["valor_total_cliente"].sum())

        st.markdown("""
        <div class="sec-header sec-header-crimson" style="margin-top:0;">
            <div>
                <div class="sec-title">Posição Financeira Acumulada (Todos os Contratos)</div>
                <div class="sec-sub">Consolidado de parcelas já pagas, repasses liquidados e receita recorrente de rastreamento AD</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        ga1, ga2, ga3, ga4 = st.columns(4)
        with ga1:
            st.markdown(f"""
            <div class="kpi-card kpi-accent-purple">
                <div class="kpi-label">Já Recebido de Clientes</div>
                <div class="kpi-value kpi-value-purple">{brl(tot_recebido_geral)}</div>
                <div class="kpi-meta">Soma de todas as parcelas pagas</div>
            </div>
            """, unsafe_allow_html=True)
        with ga2:
            st.markdown(f"""
            <div class="kpi-card kpi-accent-amber">
                <div class="kpi-label">Já Repassado Seguradoras</div>
                <div class="kpi-value kpi-value-amber">{brl(tot_repassado_geral)}</div>
                <div class="kpi-meta">Boletos de seguro liquidados</div>
            </div>
            """, unsafe_allow_html=True)
        with ga3:
            st.markdown(f"""
            <div class="kpi-card kpi-accent-emerald">
                <div class="kpi-label">Receita Rastreador AD</div>
                <div class="kpi-value kpi-value-emerald">{brl(tot_rastr_recebido)}</div>
                <div class="kpi-meta">Receita própria já recebida</div>
            </div>
            """, unsafe_allow_html=True)
        with ga4:
            st.markdown(f"""
            <div class="kpi-card kpi-accent-crimson">
                <div class="kpi-label">Saldo Futuro a Receber</div>
                <div class="kpi-value kpi-value-crimson">{brl(tot_falta_receber)}</div>
                <div class="kpi-meta">Parcelas vincendas na carteira</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

        with st.expander("Abrir Demonstrativo Acumulado por Cliente (Com e Sem Rastreador)"):
            linhas_rent = []
            for _, ap_r in df_apolices.iterrows():
                rs = calcular_resumo_apolice(ap_r, df_parcelas)
                linhas_rent.append({
                    "Cliente": ap_r["cliente_nome"],
                    "Placa": ap_r["veiculo_placa"],
                    "Seguradora": ap_r["seguradora"],
                    "Modalidade": "Com Rastreador" if ap_r["inclui_rastreador"] else "Somente Seguro",
                    "Pagas": f"{rs['qtd_pagas']:02d}/{rs['tot_parc']:02d}",
                    "Recebido Cliente": brl(rs["recebido_cliente"]),
                    "Repassado Seguradora": brl(rs["repassado_seg"]),
                    "Rastreador AD Recebido": brl(rs["rastreador_recebido"]),
                    "Saldo a Receber": brl(rs["falta_receber"])
                })
            st.dataframe(pd.DataFrame(linhas_rent), use_container_width=True, hide_index=True)

        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown("""
            <div class="sec-header">
                <div>
                    <div class="sec-title">Conciliação Mensal de Recebimentos e Repasses</div>
                    <div class="sec-sub">Baixa mensal de parcelas com visualização do saldo acumulado de cada segurado</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            fm1, fm2, fm3, fm4 = st.columns([1.1, 0.9, 1.5, 1.5])
            meses_nomes = {
                1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
                5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
                9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"
            }
            with fm1:
                mes_sel = st.selectbox("Mês de Referência", list(meses_nomes.keys()), format_func=lambda m: meses_nomes[m], index=hoje.month - 1)
            with fm2:
                anos_disp = sorted(list(set(df_parcelas["dt_venc"].dt.year.tolist() + [hoje.year])))
                ano_sel = st.selectbox("Ano", anos_disp, index=anos_disp.index(hoje.year))
            with fm3:
                filtro_st = st.selectbox("Situação Financeira", ["Todos", "Aguardando Cliente", "Cliente Pago • Repasse Pendente", "Repasse Liquidado", "Vencidos (Em Aberto)"])
            with fm4:
                busca_m = st.text_input("Pesquisar cliente, placa ou seguradora", key="busca_mensal").strip().lower()

        df_m = df_parcelas[
            (df_parcelas["dt_venc"].dt.month == mes_sel) &
            (df_parcelas["dt_venc"].dt.year == ano_sel)
        ].merge(df_apolices, left_on="apolice_id", right_on="id", suffixes=("", "_ap")).sort_values("data_vencimento")

        if busca_m:
            df_m = df_m[
                df_m["cliente_nome"].str.lower().str.contains(busca_m, na=False) |
                df_m["veiculo_placa"].str.lower().str.contains(busca_m, na=False) |
                df_m["seguradora"].str.lower().str.contains(busca_m, na=False)
            ]

        if filtro_st == "Aguardando Cliente":
            df_m = df_m[~df_m["cliente_pagou"]]
        elif filtro_st == "Cliente Pago • Repasse Pendente":
            df_m = df_m[(df_m["cliente_pagou"]) & (~df_m["repasse_seguradora_pago"])]
        elif filtro_st == "Repasse Liquidado":
            df_m = df_m[df_m["repasse_seguradora_pago"]]
        elif filtro_st == "Vencidos (Em Aberto)":
            df_m = df_m[(~df_m["cliente_pagou"]) & (df_m["dt_venc"].dt.date < hoje)]

        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
        km1, km2, km3, km4 = st.columns(4)
        with km1:
            st.markdown(f"""
            <div class="kpi-card kpi-accent-purple">
                <div class="kpi-label">Previsto ({meses_nomes[mes_sel]})</div>
                <div class="kpi-value kpi-value-purple">{brl(df_m["valor_total_cliente"].sum())}</div>
                <div class="kpi-meta">{meses_nomes[mes_sel]} / {ano_sel}</div>
            </div>
            """, unsafe_allow_html=True)
        with km2:
            st.markdown(f"""
            <div class="kpi-card kpi-accent-emerald">
                <div class="kpi-label">Recebido no Mês</div>
                <div class="kpi-value kpi-value-emerald">{brl(df_m[df_m["cliente_pagou"]]["valor_total_cliente"].sum())}</div>
                <div class="kpi-meta">Entradas confirmadas no mês</div>
            </div>
            """, unsafe_allow_html=True)
        with km3:
            st.markdown(f"""
            <div class="kpi-card kpi-accent-amber">
                <div class="kpi-label">Repasses Pendentes</div>
                <div class="kpi-value kpi-value-amber">{brl(df_m[~df_m["repasse_seguradora_pago"]]["valor_seguro_real"].sum())}</div>
                <div class="kpi-meta">A transferir no mês</div>
            </div>
            """, unsafe_allow_html=True)
        with km4:
            st.markdown(f"""
            <div class="kpi-card kpi-accent-crimson">
                <div class="kpi-label">Rastreador no Mês</div>
                <div class="kpi-value kpi-value-crimson">{brl(df_m["valor_rastreador"].sum())}</div>
                <div class="kpi-meta">Receita própria no mês</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

        if df_m.empty:
            st.markdown(f'<div class="empty-state">Nenhum lançamento encontrado para {meses_nomes[mes_sel]}/{ano_sel} com os filtros aplicados.</div>', unsafe_allow_html=True)
        else:
            for _, r in df_m.iterrows():
                dt_v = parse_date_safe(r["data_vencimento"])
                diff = (dt_v - hoje).days
                iniciais = iniciais_cliente(r["cliente_nome"])
                tag_p = f'<span class="pill pill-parcela">Parcela {int(r["numero_parcela"]):02d}/{int(r["total_parcelas"]):02d}</span>'

                ap_ref = df_apolices[df_apolices["id"] == r["apolice_id"]].iloc[0]
                res_cli = calcular_resumo_apolice(ap_ref, df_parcelas)

                if r["repasse_seguradora_pago"]:
                    tag_dt = '<span class="pill pill-success">Repasse Liquidado</span>'
                elif diff < 0 and not r["cliente_pagou"]:
                    tag_dt = f'<span class="pill pill-danger">Vencido ({dt_v.strftime("%d/%m")}) • Aguardar Cliente</span>'
                elif diff == 0:
                    tag_dt = f'<span class="pill pill-warn">Vence Hoje ({dt_v.strftime("%d/%m")})</span>'
                elif 1 <= diff <= 2:
                    tag_dt = f'<span class="pill pill-info">Vence em {diff}d ({dt_v.strftime("%d/%m")})</span>'
                else:
                    tag_dt = f'<span class="pill pill-success">Vencimento {dt_v.strftime("%d/%m/%Y")}</span>'

                with st.container(border=True):
                    st.markdown(f"""
                    <div class="client-row-head" style="margin-bottom:12px;">
                        <div class="avatar-initials">{iniciais}</div>
                        <div>
                            <div class="client-name">{r['cliente_nome']} &nbsp;{tag_p}</div>
                            <div class="client-meta">Placa <b>{r['veiculo_placa']}</b> ({r['veiculo_modelo'] or 'Veículo'}) • Apólice <b>{r['numero_apolice'] or 'N/I'}</b></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    col_cli, col_rep = st.columns(2)
                    with col_cli:
                        det_cob = f"Seguro: {brl(r['valor_seguro_real'])} + Rastreador AD: {brl(r['valor_rastreador'])}" if ap_ref["inclui_rastreador"] else f"Seguro: {brl(r['valor_seguro_real'])} (Sem Rastreador)"
                        st.markdown(f"""
                        <div class="box-cobranca">
                            <div style="font-size:11px; font-weight:800; color:#4C1D95; text-transform:uppercase; letter-spacing:0.5px;">Recebimento do Segurado</div>
                            <div style="font-family:'Montserrat',sans-serif; font-size:21px; font-weight:800; color:#0F172A; margin:3px 0;">{brl(r['valor_total_cliente'])}</div>
                            <div style="font-size:12px; color:#64748B;">{det_cob}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        if r["cliente_pagou"]:
                            if st.button("Recebimento Confirmado (Desfazer)", key=f"cli_unpay_{r['id']}", use_container_width=True):
                                supabase.table("seguros_parcelas").update({
                                    "cliente_pagou": False,
                                    "data_pagamento_cliente": None
                                }).eq("id", r["id"]).execute()
                                limpar_cache()
                                st.rerun()
                        else:
                            if st.button("Confirmar Pagamento do Cliente", key=f"cli_pay_{r['id']}", type="primary", use_container_width=True):
                                supabase.table("seguros_parcelas").update({
                                    "cliente_pagou": True,
                                    "data_pagamento_cliente": hoje.isoformat()
                                }).eq("id", r["id"]).execute()
                                limpar_cache()
                                st.rerun()

                    with col_rep:
                        st.markdown(f"""
                        <div class="box-repasse">
                            <div style="font-size:11px; font-weight:800; color:#9F1239; text-transform:uppercase; letter-spacing:0.5px;">Repasse à Seguradora</div>
                            <div style="font-family:'Montserrat',sans-serif; font-size:20px; font-weight:800; color:#881337; margin:3px 0;">{r['seguradora']} • {brl(r['valor_seguro_real'])}</div>
                            <div style="margin-top:4px;">{tag_dt}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        if r["repasse_seguradora_pago"]:
                            if st.button("Repasse Liquidado (Desfazer)", key=f"rep_unpay_{r['id']}", use_container_width=True):
                                supabase.table("seguros_parcelas").update({
                                    "repasse_seguradora_pago": False,
                                    "data_repasse_seguradora": None
                                }).eq("id", r["id"]).execute()
                                limpar_cache()
                                st.rerun()
                        else:
                            label_btn = "Confirmar Repasse à Seguradora" if r["cliente_pagou"] else "Confirmar Repasse (Cliente Pendente)"
                            if st.button(label_btn, key=f"rep_pay_{r['id']}", use_container_width=True):
                                supabase.table("seguros_parcelas").update({
                                    "repasse_seguradora_pago": True,
                                    "data_repasse_seguradora": hoje.isoformat()
                                }).eq("id", r["id"]).execute()
                                limpar_cache()
                                st.rerun()

                    st.markdown(f"""
                    <div class="strip-acumulado">
                        <div><div class="strip-item-label">Andamento</div><div class="strip-item-val">{res_cli['qtd_pagas']:02d}/{res_cli['tot_parc']:02d} pagas</div></div>
                        <div><div class="strip-item-label">Já Recebido do Cliente</div><div class="strip-item-val" style="color:#4C1D95;">{brl(res_cli['recebido_cliente'])}</div></div>
                        <div><div class="strip-item-label">Já Repassado Seguradora</div><div class="strip-item-val">{brl(res_cli['repassado_seg'])}</div></div>
                        <div><div class="strip-item-label">Receita Rastreador AD</div><div class="strip-item-val" style="color:#047857;">{brl(res_cli['rastreador_recebido'])}</div></div>
                        <div><div class="strip-item-label">Saldo Restante</div><div class="strip-item-val" style="color:#B45309;">{brl(res_cli['falta_receber'])}</div></div>
                    </div>
                    """, unsafe_allow_html=True)

# ==============================================================================
# ABA 4: CARTEIRA DE APÓLICES (ABERTURA DE PRONTUÁRIO EM MODAL SOBREPOSTO)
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
                    <div class="sec-sub">Pesquisa por segurado, placa, apólice, seguradora ou prazo de vigência</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            fc1, fc2, fc3 = st.columns([2.2, 1.4, 1.4])
            with fc1:
                busca_c = st.text_input("Buscar por cliente, placa ou apólice", key="busca_carteira").strip().lower()
            with fc2:
                segs_list = ["Todas"] + sorted(df_apolices["seguradora"].dropna().unique().tolist())
                seg_filt = st.selectbox("Seguradora", segs_list, key="filt_seg_cart")
            with fc3:
                st_vig_filt = st.selectbox("Vigência", ["Todas", "Ativas", "Vencendo em 30 dias", "Vencidas"], key="filt_vig_cart")

            df_cart = df_apolices.copy()
            if busca_c:
                df_cart = df_cart[
                    df_cart["cliente_nome"].str.lower().str.contains(busca_c, na=False) |
                    df_cart["veiculo_placa"].str.lower().str.contains(busca_c, na=False) |
                    df_cart["numero_apolice"].fillna("").str.lower().str.contains(busca_c, na=False)
                ]
            if seg_filt != "Todas":
                df_cart = df_cart[df_cart["seguradora"] == seg_filt]

            st.markdown("<hr style='margin:10px 0; border:none; border-top:1px solid #E2E8F0;'>", unsafe_allow_html=True)

            exibiu_algo = False
            for _, ap in df_cart.iterrows():
                dt_fim = parse_date_safe(ap["vigencia_fim"])
                dias_fim = (dt_fim - hoje).days

                if st_vig_filt == "Ativas" and dias_fim < 0:
                    continue
                if st_vig_filt == "Vencendo em 30 dias" and not (0 <= dias_fim <= 30):
                    continue
                if st_vig_filt == "Vencidas" and dias_fim >= 0:
                    continue

                exibiu_algo = True
                if dias_fim < 0:
                    tag_vig = f'<span class="pill pill-danger">Vencida ({abs(dias_fim)}d)</span>'
                elif dias_fim <= 30:
                    tag_vig = f'<span class="pill pill-warn">Vence em {dias_fim}d</span>'
                else:
                    tag_vig = '<span class="pill pill-success">Ativa</span>'

                res_c = calcular_resumo_apolice(ap, df_parcelas)
                iniciais = iniciais_cliente(ap["cliente_nome"])
                c_a, c_b, c_c, c_d, c_e = st.columns([2.8, 2.0, 1.8, 2.0, 1.3])
                with c_a:
                    st.markdown(f"""
                    <div class="client-row-head">
                        <div class="avatar-initials">{iniciais}</div>
                        <div>
                            <div class="client-name">{ap['cliente_nome']} &nbsp;<span class="pill pill-parcela">{res_c['qtd_pagas']:02d}/{res_c['tot_parc']:02d}</span></div>
                            <div class="client-meta">{ap['veiculo_modelo'] or 'Veículo'} • Placa <b>{ap['veiculo_placa']}</b></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                with c_b:
                    st.markdown(
                        f"<div style='font-weight:700; color:#1E293B;'>{ap['seguradora']}</div>"
                        f"<div class='client-meta'>FIPE: {brl(ap['valor_fipe'])} ({float(ap['percentual_fipe'] or 100):.0f}%)</div>",
                        unsafe_allow_html=True
                    )
                with c_c:
                    rastr_txt = f"+ Rastreador {brl(ap['valor_rastreador_mensal'])}" if ap["inclui_rastreador"] else "Somente Seguro"
                    st.markdown(
                        f"<div style='font-weight:800; color:#4C1D95;'>{brl(ap['valor_total_cliente'])}/mês</div>"
                        f"<div class='client-meta'>{rastr_txt}</div>",
                        unsafe_allow_html=True
                    )
                with c_d:
                    st.markdown(
                        f"{tag_vig}<div class='client-meta' style='margin-top:4px;'>Fim: {dt_fim.strftime('%d/%m/%Y')} • Pago: <b>{brl(res_c['recebido_cliente'])}</b></div>",
                        unsafe_allow_html=True
                    )
                with c_e:
                    if st.button("Visualizar", key=f"ver_cart_{ap['id']}", use_container_width=True):
                        modal_prontuario_apolice(ap["id"])
                st.markdown("<hr style='margin:10px 0; border:none; border-top:1px solid #E2E8F0;'>", unsafe_allow_html=True)

            if not exibiu_algo:
                st.markdown('<div class="empty-state">Nenhuma apólice corresponde aos critérios informados.</div>', unsafe_allow_html=True)

# ==============================================================================
# ABA 5: BACKUP & SISTEMA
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
            <div class="kpi-meta">Registros ativos e históricos</div>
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
                    <div class="sec-sub">Gera cópia integral de apólices, parcelas e repasses em planilha</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            buf_xlsx = io.BytesIO()
            with pd.ExcelWriter(buf_xlsx, engine="openpyxl") as writer:
                df_ap_exp = df_apolices.drop(columns=["comissao_pct", "comissao_valor", "comissao_recebida"], errors="ignore") if not df_apolices.empty else pd.DataFrame()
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
                    <div class="sec-title">Sincronização e Cache</div>
                    <div class="sec-sub">Atualiza memória da sessão e recarrega dados diretamente do banco</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Sincronizar Memória com Supabase", use_container_width=True):
                limpar_cache()
                st.success("Memória temporária atualizada com sucesso.")
                st.rerun()

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("""
        <div class="sec-header">
            <div>
                <div class="sec-title">Higienização de Contratos Encerrados</div>
                <div class="sec-sub">Remove somente apólices encerradas há mais de 12 meses preservando a carteira ativa</div>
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
