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
# CONFIGURAÇÃO DA PÁGINA & IDENTIDADE VISUAL AD RASTREAMENTO (ROXO / VERMELHO)
# ==============================================================================
st.set_page_config(
    page_title="AD Gestão de Seguros • AD Rastreamento",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background-color: #F3F4F8;
        color: #1E1B2E;
    }
    .stApp {
        background: linear-gradient(180deg, #ECEEF4 0%, #F7F8FB 100%);
    }
    .ad-header {
        background: linear-gradient(135deg, #2D114D 0%, #581845 55%, #900C3F 100%);
        padding: 18px 26px;
        border-radius: 14px;
        color: #FFFFFF;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 8px 24px rgba(45, 17, 77, 0.22);
        margin-bottom: 18px;
        border: 1px solid rgba(255,255,255,0.15);
    }
    .ad-logo-box {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .ad-badge-logo {
        background: #FFFFFF;
        padding: 6px 14px;
        border-radius: 10px;
        font-weight: 800;
        font-size: 22px;
        letter-spacing: -1px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    }
    .letter-a { color: #4A148C; }
    .letter-d { color: #B71C1C; }

    .kpi-card {
        background: linear-gradient(145deg, #FFFFFF 0%, #F1F3F9 100%);
        border: 1px solid #D8DCE8;
        border-radius: 14px;
        padding: 16px 20px;
        box-shadow: 0 4px 14px rgba(24, 24, 48, 0.06);
    }
    .kpi-card-alert {
        background: linear-gradient(145deg, #FFFDF9 0%, #FFF3E0 100%);
        border: 1.5px solid #F59E0B;
        border-radius: 14px;
        padding: 16px 20px;
        box-shadow: 0 4px 16px rgba(245, 158, 11, 0.15);
    }
    .kpi-title {
        font-size: 12px;
        font-weight: 700;
        text-transform: uppercase;
        color: #5A5E72;
        letter-spacing: 0.4px;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-size: 24px;
        font-weight: 800;
        color: #1A162B;
        margin-bottom: 4px;
    }
    .kpi-sub {
        font-size: 12px;
        color: #6B7280;
    }
    .resumo-roxo {
        background: linear-gradient(135deg, #3A0CA3 0%, #7209B7 45%, #B51748 100%);
        color: #FFFFFF;
        padding: 20px;
        border-radius: 14px;
        box-shadow: 0 8px 22px rgba(58, 12, 163, 0.25);
        margin-top: 10px;
    }
    .box-repasse {
        background: #FFF5F5;
        border: 1.5px solid #DC2626;
        border-radius: 10px;
        padding: 12px 14px;
    }
    .box-cliente {
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-radius: 10px;
        padding: 12px 14px;
    }
    .badge-vencido {
        background-color: #FEE2E2;
        color: #B91C1C;
        border: 1px solid #F87171;
        padding: 3px 9px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 700;
        display: inline-block;
    }
    .badge-hoje {
        background-color: #FEF3C7;
        color: #B45309;
        border: 1px solid #F59E0B;
        padding: 3px 9px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 700;
        display: inline-block;
    }
    .badge-2dias {
        background-color: #FEF9C3;
        color: #854D0E;
        border: 1px solid #FACC15;
        padding: 3px 9px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 700;
        display: inline-block;
    }
    .badge-ok {
        background-color: #DCFCE7;
        color: #15803D;
        border: 1px solid #86EFAC;
        padding: 3px 9px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 700;
        display: inline-block;
    }
    .badge-parcela {
        background-color: #EDE9FE;
        color: #5B21B6;
        border: 1px solid #C4B5FD;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 700;
        display: inline-block;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background-color: #E5E7F0;
        padding: 6px;
        border-radius: 12px;
        flex-wrap: wrap;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 9px;
        padding: 8px 14px;
        font-weight: 600;
        color: #374151;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #4A148C 0%, #900C3F 100%) !important;
        color: #FFFFFF !important;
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
# FUNÇÕES AUXILIARES: FORMATADORES, FIPE, PARSER DE PDF E CRONOGRAMA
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
    limpo = re.sub(r"[^\d,.-]", "", texto).replace(".", "").replace(",", ".")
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

def icone_cliente(nome: str) -> str:
    primeiro = str(nome or "").strip().split()[0].lower() if nome else ""
    return "👩" if primeiro.endswith("a") or primeiro.endswith("z") else "👨"

@st.cache_data(ttl=86400, show_spinner=False)
def consultar_fipe_por_codigo(codigo_fipe: str, ano_modelo: str = "") -> dict:
    """Consulta modelo e valor FIPE atualizado via API Parallelum usando código FIPE."""
    resultado = {"valor": 0.0, "modelo": ""}
    if not codigo_fipe:
        return resultado
    cod_limpo = codigo_fipe.strip()
    for tipo in ["motos", "carros", "caminhoes"]:
        try:
            r = requests.get(
                f"https://parallelum.com.br/fipe/api/v2/{tipo}/{cod_limpo}/years",
                timeout=6
            )
            if r.status_code == 200:
                anos = r.json()
                if anos:
                    alvo = anos[0]["code"]
                    if ano_modelo:
                        for item in anos:
                            if str(ano_modelo) in item.get("name", ""):
                                alvo = item["code"]
                                break
                    r2 = requests.get(
                        f"https://parallelum.com.br/fipe/api/v2/{tipo}/{cod_limpo}/years/{alvo}",
                        timeout=6
                    )
                    if r2.status_code == 200:
                        info = r2.json()
                        resultado["valor"] = parse_brl_float(info.get("price", ""))
                        marca = info.get("brand", "")
                        mod = info.get("model", "")
                        ano_r = info.get("modelYear", "")
                        resultado["modelo"] = f"{marca} {mod} - {ano_r}".strip()
                        return resultado
        except Exception:
            continue
    return resultado

def extrair_dados_apolice_pdf(arquivo_bytes: bytes) -> dict:
    """Extrai automaticamente dados de apólices em PDF (editáveis no formulário)."""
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
        dados["codigo_fipe"] = m_fipe.group(1).strip()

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
    """Monta todas as parcelas e marca retroativamente as já pagas em contratos em andamento."""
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
# CABEÇALHO PRINCIPAL & ALERTAS AUTOMÁTICOS (2 DIAS / HOJE / VENCIDOS)
# ==============================================================================
st.markdown(f"""
<div class="ad-header">
    <div class="ad-logo-box">
        <div class="ad-badge-logo"><span class="letter-a">A</span><span class="letter-d">D</span></div>
        <div>
            <div style="font-size:19px; font-weight:800; line-height:1.1;">AD Gestão de Seguros</div>
            <div style="font-size:12px; opacity:0.85;">AD Rastreamento Veicular • O caminho é seu, a responsabilidade é nossa</div>
        </div>
    </div>
    <div style="text-align:right; font-size:13px;">
        <div style="font-weight:700;">👤 David Allan • Controle Interno</div>
        <div style="opacity:0.85;">📅 {hoje.strftime('%d/%m/%Y')}</div>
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
    st.error(f"🚨 **ATENÇÃO — {len(alertas_vencidos)} parcela(s) VENCIDA(S) aguardando pagamento do cliente** (Não repassar à seguradora antes do cliente quitar).")
if alertas_hoje:
    st.warning(f"⏰ **VENCE HOJE ({hoje.strftime('%d/%m')}) — {len(alertas_hoje)} seguro(s) com boleto real vencendo hoje!** Confira o recebimento e confirme o repasse.")
if alertas_2dias:
    st.info(f"🔔 **AVISO ANTECIPADO (2 DIAS) — {len(alertas_2dias)} seguro(s) vencem nos próximos 2 dias.**")

# ==============================================================================
# NAVEGAÇÃO PRINCIPAL (6 ABAS)
# ==============================================================================
tab_painel, tab_cadastro, tab_mensal, tab_comissoes, tab_carteira, tab_backup = st.tabs([
    "📊 Painel & Vencimentos",
    "➕ Novo Cadastro",
    "📅 Controle Mensal & Repasse",
    "💰 Comissões da Venda",
    "🗂️ Carteira Geral & Consulta",
    "💾 Backup & Memória Supabase"
])

# ==============================================================================
# ABA 1: PAINEL & VENCIMENTOS
# ==============================================================================
with tab_painel:
    mes_atual = hoje.month
    ano_atual = hoje.year

    total_cobrado_mes = 0.0
    total_repasse_pendente = 0.0
    receita_rastreador_mes = 0.0
    total_comissoes_ganhas = 0.0

    if not df_parcelas.empty:
        parc_mes = df_parcelas[
            (df_parcelas["dt_venc"].dt.month == mes_atual) &
            (df_parcelas["dt_venc"].dt.year == ano_atual)
        ]
        total_cobrado_mes = float(parc_mes["valor_total_cliente"].sum())
        total_repasse_pendente = float(parc_mes[~parc_mes["repasse_seguradora_pago"]]["valor_seguro_real"].sum())
        receita_rastreador_mes = float(parc_mes["valor_rastreador"].sum())

    if not df_apolices.empty:
        total_comissoes_ganhas = float(df_apolices["comissao_valor"].sum())

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Total Cobrado Clientes (Mês)</div>
            <div class="kpi-value">{brl(total_cobrado_mes)}</div>
            <div class="kpi-sub">Seguro + Rastreador AD no mês</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="kpi-card-alert">
            <div class="kpi-title">Repasse Pendente Seguradoras</div>
            <div class="kpi-value" style="color:#B45309;">{brl(total_repasse_pendente)}</div>
            <div class="kpi-sub">Boletos reais a quitar no mês</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Receita Rastreador AD (Mês)</div>
            <div class="kpi-value" style="color:#4A148C;">{brl(receita_rastreador_mes)}</div>
            <div class="kpi-sub">Recorrência mensal líquida AD</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Comissões de Venda Acumuladas</div>
            <div class="kpi-value" style="color:#15803D;">{brl(total_comissoes_ganhas)}</div>
            <div class="kpi-sub">Ganho AD sobre apólices fechadas</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    g1, g2 = st.columns(2)
    with g1:
        st.markdown("#### 📊 Repasse Seguradoras vs. Receita Rastreador (Mensal)")
        if not df_parcelas.empty:
            df_g = df_parcelas.copy()
            df_g["MesRef"] = df_g["dt_venc"].dt.strftime("%Y-%m")
            resumo_m = df_g.groupby("MesRef", as_index=False).agg({
                "valor_seguro_real": "sum",
                "valor_rastreador": "sum"
            }).sort_values("MesRef").tail(6)

            fig1 = go.Figure(data=[
                go.Bar(
                    name="Repasse Seguradoras",
                    x=resumo_m["MesRef"],
                    y=resumo_m["valor_seguro_real"],
                    marker_color="#4A148C",
                    text=[brl(v) for v in resumo_m["valor_seguro_real"]],
                    textposition="outside"
                ),
                go.Bar(
                    name="Rastreador AD",
                    x=resumo_m["MesRef"],
                    y=resumo_m["valor_rastreador"],
                    marker_color="#B71C1C",
                    text=[brl(v) for v in resumo_m["valor_rastreador"]],
                    textposition="outside"
                )
            ])
            fig1.update_layout(
                barmode="group",
                height=310,
                margin=dict(l=10, r=10, t=25, b=10),
                paper_bgcolor="rgba(255,255,255,0.85)",
                plot_bgcolor="rgba(255,255,255,0.0)",
                legend=dict(orientation="h", y=1.12)
            )
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.info("Cadastre a primeira apólice para visualizar o comparativo mensal.")

    with g2:
        st.markdown("#### 🏢 Carteira & Comissões por Seguradora")
        if not df_apolices.empty:
            resumo_seg = df_apolices.groupby("seguradora", as_index=False).agg({
                "premio_total": "sum",
                "comissao_valor": "sum"
            })
            fig2 = go.Figure(data=[
                go.Bar(
                    name="Volume Vendido (Prêmio)",
                    x=resumo_seg["seguradora"],
                    y=resumo_seg["premio_total"],
                    marker_color="#311B92",
                    text=[brl(v) for v in resumo_seg["premio_total"]],
                    textposition="outside"
                ),
                go.Bar(
                    name="Comissão AD",
                    x=resumo_seg["seguradora"],
                    y=resumo_seg["comissao_valor"],
                    marker_color="#C62828",
                    text=[brl(v) for v in resumo_seg["comissao_valor"]],
                    textposition="outside"
                )
            ])
            fig2.update_layout(
                barmode="group",
                height=310,
                margin=dict(l=10, r=10, t=25, b=10),
                paper_bgcolor="rgba(255,255,255,0.85)",
                plot_bgcolor="rgba(255,255,255,0.0)",
                legend=dict(orientation="h", y=1.12)
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("Nenhuma apólice cadastrada ainda.")

    st.markdown("---")
    st.markdown("### 🔔 Próximos Vencimentos de Repasse & Cobrança")

    if not df_parcelas.empty and not df_apolices.empty:
        df_v = df_parcelas[~df_parcelas["repasse_seguradora_pago"]].merge(
            df_apolices, left_on="apolice_id", right_on="id", suffixes=("", "_ap")
        ).sort_values("data_vencimento").head(25)

        if df_v.empty:
            st.success("✅ Todos os repasses pendentes estão quitados!")
        else:
            for _, item in df_v.iterrows():
                dt_v = parse_date_safe(item["data_vencimento"])
                diff = (dt_v - hoje).days

                if diff < 0 and not item["cliente_pagou"]:
                    tag_status = f'<span class="badge-vencido">🚨 VENCIDO ({abs(diff)}d) • AGUARDANDO CLIENTE</span>'
                elif diff == 0:
                    tag_status = '<span class="badge-hoje">⏰ VENCE HOJE</span>'
                elif 1 <= diff <= 2:
                    tag_status = f'<span class="badge-2dias">🔔 VENCE EM {diff} DIA(S)</span>'
                else:
                    tag_status = f'<span class="badge-ok">📅 {dt_v.strftime("%d/%m/%Y")}</span>'

                tag_parc = f'<span class="badge-parcela">Parcela {int(item["numero_parcela"]):02d}/{int(item["total_parcelas"]):02d}</span>'
                icone_cli = icone_cliente(item["cliente_nome"])

                col_info, col_seg, col_val, col_acao = st.columns([3.2, 2.2, 2.6, 2.0])
                with col_info:
                    st.markdown(f"**{icone_cli} {item['cliente_nome']}** {tag_parc}<br><small>{item['veiculo_modelo']} • Placa **{item['veiculo_placa']}**</small>", unsafe_allow_html=True)
                with col_seg:
                    st.markdown(f"**{item['seguradora']}**<br>{tag_status}", unsafe_allow_html=True)
                with col_val:
                    pg_cli = "✅ Cliente Pagou" if item["cliente_pagou"] else "⏳ Aguardando Cliente"
                    st.markdown(
                        f"Seguro Real: **{brl(item['valor_seguro_real'])}** | Rastr.: **{brl(item['valor_rastreador'])}**<br>"
                        f"Total Cliente: **{brl(item['valor_total_cliente'])}** ({pg_cli})",
                        unsafe_allow_html=True
                    )
                with col_acao:
                    b1, b2 = st.columns(2)
                    with b1:
                        if st.button("✅ Repassar", key=f"rep_p1_{item['id']}", use_container_width=True):
                            supabase.table("seguros_parcelas").update({
                                "repasse_seguradora_pago": True,
                                "data_repasse_seguradora": hoje.isoformat(),
                                "cliente_pagou": True,
                                "data_pagamento_cliente": hoje.isoformat()
                            }).eq("id", item["id"]).execute()
                            limpar_cache()
                            st.rerun()
                    with b2:
                        if st.button("👁️ Ver", key=f"ver_p1_{item['id']}", use_container_width=True):
                            st.session_state["ficha_apolice_id"] = item["apolice_id"]
                            st.toast("Ficha carregada! Clique na aba 'Carteira Geral & Consulta' para ver todos os detalhes.")
                st.markdown("<hr style='margin:6px 0; border-color:#E5E7EB;'>", unsafe_allow_html=True)
              # ==============================================================================
# ABA 2: NOVO CADASTRO (IMPORTAR PDF + FIPE + COMISSÃO %/R$ + RASTREADOR LIVRE)
# ==============================================================================
with tab_cadastro:
    st.markdown("### 📄 Importar Apólice (PDF) — Preenchimento Automático")
    col_up, col_reset = st.columns([4, 1])
    with col_up:
        pdf_file = st.file_uploader(
            "Arraste o PDF da apólice aqui para preencher automaticamente (todos os campos continuam editáveis abaixo)",
            type=["pdf"],
            key="pdf_apolice_upload"
        )
    with col_reset:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🧹 Limpar Campos", use_container_width=True):
            for k in list(st.session_state.keys()):
                if k.startswith("cad_") or k in ["ultimo_pdf_nome", "cad_parcelas_pdf"]:
                    del st.session_state[k]
            st.rerun()

    # Inicializa estado padrão do formulário
    defaults_cad = {
        "cad_cliente_nome": "",
        "cad_cliente_cpf": "",
        "cad_cliente_telefone": "",
        "cad_cliente_endereco": "",
        "cad_veiculo_placa": "",
        "cad_veiculo_modelo": "",
        "cad_veiculo_chassi": "",
        "cad_codigo_fipe": "",
        "cad_valor_fipe": 0.0,
        "cad_percentual_fipe": 100.0,
        "cad_seguradora": "Suhai Seguradora",
        "cad_numero_apolice": "",
        "cad_numero_proposta": "",
        "cad_cobertura_tipo": "Exclusiva Roubo/Furto",
        "cad_vigencia_inicio": hoje,
        "cad_vigencia_fim": hoje + timedelta(days=365),
        "cad_premio_liquido": 0.0,
        "cad_premio_total": 0.0,
        "cad_qtd_parcelas": 12,
        "cad_valor_seguro_mensal": 0.0,
        "cad_dia_vencimento": 15,
        "cad_parcelas_pdf": []
    }
    for k, v in defaults_cad.items():
        if k not in st.session_state:
            st.session_state[k] = v

    # Processa PDF quando um novo arquivo é enviado
    if pdf_file is not None and st.session_state.get("ultimo_pdf_nome") != pdf_file.name:
        with st.spinner("Lendo dados da apólice e consultando FIPE..."):
            extraido = extrair_dados_apolice_pdf(pdf_file.read())
            st.session_state["cad_cliente_nome"] = extraido["cliente_nome"]
            st.session_state["cad_cliente_cpf"] = extraido["cliente_cpf"]
            st.session_state["cad_cliente_telefone"] = extraido["cliente_telefone"]
            st.session_state["cad_cliente_endereco"] = extraido["cliente_endereco"]
            st.session_state["cad_veiculo_placa"] = extraido["veiculo_placa"]
            st.session_state["cad_veiculo_modelo"] = extraido["veiculo_modelo"]
            st.session_state["cad_veiculo_chassi"] = extraido["veiculo_chassi"]
            st.session_state["cad_codigo_fipe"] = extraido["codigo_fipe"]
            st.session_state["cad_percentual_fipe"] = extraido["percentual_fipe"]
            st.session_state["cad_seguradora"] = extraido["seguradora"]
            st.session_state["cad_numero_apolice"] = extraido["numero_apolice"]
            st.session_state["cad_numero_proposta"] = extraido["numero_proposta"]
            st.session_state["cad_cobertura_tipo"] = extraido["cobertura_tipo"]
            st.session_state["cad_vigencia_inicio"] = extraido["vigencia_inicio"]
            st.session_state["cad_vigencia_fim"] = extraido["vigencia_fim"]
            st.session_state["cad_premio_liquido"] = extraido["premio_liquido"]
            st.session_state["cad_premio_total"] = extraido["premio_total"]
            st.session_state["cad_qtd_parcelas"] = extraido["qtd_parcelas"]
            st.session_state["cad_valor_seguro_mensal"] = extraido["valor_seguro_mensal"]
            st.session_state["cad_dia_vencimento"] = extraido["dia_vencimento_real"]
            st.session_state["cad_parcelas_pdf"] = extraido["parcelas_extraidas"]

            # Busca automática da FIPE usando o código extraído
            if extraido["codigo_fipe"]:
                ano_match = re.search(r"(19|20)\d{2}", extraido["veiculo_modelo"])
                ano_str = ano_match.group(0) if ano_match else ""
                fipe_res = consultar_fipe_por_codigo(extraido["codigo_fipe"], ano_str)
                if fipe_res["valor"] > 0:
                    st.session_state["cad_valor_fipe"] = fipe_res["valor"]

            st.session_state["ultimo_pdf_nome"] = pdf_file.name
            st.success("✅ Apólice lida com sucesso! Confira ou ajuste qualquer campo abaixo.")
            st.rerun()

    col_esq, col_dir = st.columns([1.25, 1.0])

    with col_esq:
        st.markdown("#### 👤 Dados do Cliente, Veículo e Apólice")
        cliente_nome = st.text_input("Nome do Cliente *", key="cad_cliente_nome")
        c_cpf, c_tel = st.columns(2)
        with c_cpf:
            cliente_cpf = st.text_input("CPF / CNPJ", key="cad_cliente_cpf")
        with c_tel:
            cliente_telefone = st.text_input("Telefone / Celular", key="cad_cliente_telefone")
        cliente_endereco = st.text_input("Endereço", key="cad_cliente_endereco")

        st.markdown("---")
        v1, v2, v3 = st.columns([1.1, 1.1, 1.0])
        with v1:
            veiculo_placa = st.text_input("Placa do Veículo *", key="cad_veiculo_placa").upper()
        with v2:
            codigo_fipe = st.text_input("Código FIPE (ex: 811116-2)", key="cad_codigo_fipe")
        with v3:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🔎 Buscar FIPE", use_container_width=True):
                if codigo_fipe.strip():
                    ano_m = re.search(r"(19|20)\d{2}", st.session_state.get("cad_veiculo_modelo", ""))
                    res_f = consultar_fipe_por_codigo(codigo_fipe, ano_m.group(0) if ano_m else "")
                    if res_f["valor"] > 0:
                        st.session_state["cad_valor_fipe"] = res_f["valor"]
                        if not st.session_state.get("cad_veiculo_modelo") and res_f["modelo"]:
                            st.session_state["cad_veiculo_modelo"] = res_f["modelo"]
                        st.success(f"FIPE encontrada: {brl(res_f['valor'])}")
                        st.rerun()
                    else:
                        st.warning("Código FIPE não encontrado automaticamente. Você pode digitar o valor manualmente.")
                else:
                    st.warning("Informe o Código FIPE para buscar automaticamente.")

        m1, m2 = st.columns([1.6, 1.0])
        with m1:
            veiculo_modelo = st.text_input("Marca / Modelo / Ano", key="cad_veiculo_modelo")
        with m2:
            veiculo_chassi = st.text_input("Chassi", key="cad_veiculo_chassi")

        f1, f2, f3 = st.columns(3)
        with f1:
            valor_fipe = st.number_input("Tabela FIPE (R$)", min_value=0.0, step=500.0, format="%.2f", key="cad_valor_fipe")
        with f2:
            opcoes_pct = ["100%", "90%", "80%", "70%", "60%", "50%", "Outro (Digitar)"]
            pct_atual = float(st.session_state.get("cad_percentual_fipe", 100.0))
            idx_pct = opcoes_pct.index(f"{int(pct_atual)}%") if f"{int(pct_atual)}%" in opcoes_pct else 6
            escolha_pct = st.selectbox("% Cobertura FIPE", opcoes_pct, index=idx_pct)
            if escolha_pct == "Outro (Digitar)":
                percentual_fipe = st.number_input("Digite a % FIPE", min_value=1.0, max_value=150.0, value=pct_atual, step=1.0)
            else:
                percentual_fipe = float(escolha_pct.replace("%", ""))
        with f3:
            valor_coberto = round(valor_fipe * (percentual_fipe / 100.0), 2)
            st.metric("Valor Coberto (FIPE)", brl(valor_coberto))

        st.markdown("---")
        s1, s2 = st.columns(2)
        with s1:
            lista_segs = ["Suhai Seguradora", "Ituran Brasil", "Tokio Marine", "Porto Seguro", "Outra Seguradora"]
            seg_atual = st.session_state.get("cad_seguradora", "Suhai Seguradora")
            idx_seg = lista_segs.index(seg_atual) if seg_atual in lista_segs else 4
            seg_sel = st.selectbox("Seguradora", lista_segs, index=idx_seg)
            if seg_sel == "Outra Seguradora":
                seguradora = st.text_input("Digite o nome da seguradora", value="" if seg_atual in lista_segs else seg_atual)
                if not seguradora:
                    seguradora = "Outra Seguradora"
            else:
                seguradora = seg_sel
        with s2:
            cobertura_tipo = st.text_input("Tipo de Cobertura", key="cad_cobertura_tipo")

        ap1, ap2 = st.columns(2)
        with ap1:
            numero_apolice = st.text_input("Nº da Apólice", key="cad_numero_apolice")
        with ap2:
            numero_proposta = st.text_input("Nº da Proposta", key="cad_numero_proposta")

        vg1, vg2 = st.columns(2)
        with vg1:
            vigencia_inicio = st.date_input("Início da Vigência", key="cad_vigencia_inicio")
        with vg2:
            vigencia_fim = st.date_input("Fim da Vigência", key="cad_vigencia_fim")

    with col_dir:
        st.markdown("#### 💵 Composição Financeira (Seguro + Rastreador + Comissão)")

        p1, p2 = st.columns(2)
        with p1:
            premio_total = st.number_input("Prêmio Total da Apólice (R$)", min_value=0.0, step=10.0, format="%.2f", key="cad_premio_total")
        with p2:
            premio_liquido = st.number_input("Prêmio Líquido (Opcional R$)", min_value=0.0, step=10.0, format="%.2f", key="cad_premio_liquido")

        q1, q2, q3 = st.columns(3)
        with q1:
            qtd_parcelas = st.number_input("Qtd. Parcelas", min_value=1, max_value=36, step=1, key="cad_qtd_parcelas")
        with q2:
            valor_seguro_mensal = st.number_input("Valor Seguro Real/Mês (R$)", min_value=0.0, step=1.0, format="%.2f", key="cad_valor_seguro_mensal")
        with q3:
            dia_vencimento_real = st.number_input("Dia Venc. Real", min_value=1, max_value=31, step=1, key="cad_dia_vencimento")

        # Cálculo automático de parcelas já pagas (contratos em andamento)
        parcelas_pdf = st.session_state.get("cad_parcelas_pdf", [])
        if parcelas_pdf and len(parcelas_pdf) == int(qtd_parcelas):
            sugestao_pagas = sum(1 for p in parcelas_pdf if parse_date_safe(p["vencimento"]) < hoje)
        else:
            sugestao_pagas = sum(
                1 for i in range(int(qtd_parcelas))
                if add_months(vigencia_inicio, i, int(dia_vencimento_real)) < hoje
            )

        parcelas_ja_pagas = st.number_input(
            "Parcelas já pagas anteriormente (contrato em andamento)",
            min_value=0,
            max_value=int(qtd_parcelas),
            value=min(int(sugestao_pagas), int(qtd_parcelas)),
            step=1,
            help="Detectado automaticamente pelas datas de vencimento anteriores a hoje. Você pode ajustar se necessário."
        )

        st.markdown("---")
        st.markdown("**💰 Comissão da Venda (AD Rastreamento)**")
        modo_comissao = st.radio(
            "Como informar sua comissão?",
            ["Por Porcentagem (%)", "Por Valor Fixo em Reais (R$)"],
            horizontal=True,
            key="radio_modo_com"
        )
        if modo_comissao == "Por Porcentagem (%)":
            comissao_pct = st.number_input("% Comissão AD sobre o Prêmio Total", min_value=0.0, max_value=100.0, value=20.0, step=1.0)
            comissao_valor = round(premio_total * (comissao_pct / 100.0), 2)
            st.caption(f"Ganho líquido da venda calculado: **{brl(comissao_valor)}**")
        else:
            comissao_valor = st.number_input("Valor da Comissão AD (R$)", min_value=0.0, value=0.0, step=10.0, format="%.2f")
            comissao_pct = round((comissao_valor / premio_total * 100.0), 2) if premio_total > 0 else 0.0
            st.caption(f"Equivalente a **{comissao_pct:.2f}%** sobre o prêmio total")

        st.markdown("---")
        st.markdown("**🛰️ Rastreador AD (Opcional — Valor Livre)**")
        inclui_rastreador = st.toggle("Incluir Rastreador AD neste contrato?", value=False)
        if inclui_rastreador:
            modo_rastr = st.radio(
                "Como deseja informar o valor do rastreador?",
                ["Digitar Valor do Rastreador", "Digitar Total Cobrado do Cliente"],
                horizontal=True,
                key="radio_modo_rastr"
            )
            if modo_rastr == "Digitar Valor do Rastreador":
                valor_rastreador_mensal = st.number_input(
                    "Valor Mensal do Rastreador (R$)",
                    min_value=0.0,
                    value=50.0,
                    step=1.0,
                    format="%.2f"
                )
                valor_total_cliente = round(valor_seguro_mensal + valor_rastreador_mensal, 2)
            else:
                valor_total_cliente = st.number_input(
                    "Valor Total Cobrado do Cliente por Mês (R$)",
                    min_value=float(valor_seguro_mensal),
                    value=max(float(valor_seguro_mensal), 110.0),
                    step=1.0,
                    format="%.2f"
                )
                valor_rastreador_mensal = round(max(0.0, valor_total_cliente - valor_seguro_mensal), 2)
                st.caption(f"Diferença calculada como Rastreador AD: **{brl(valor_rastreador_mensal)}/mês**")
        else:
            valor_rastreador_mensal = 0.0
            valor_total_cliente = round(valor_seguro_mensal, 2)

        # Resumo Ao Vivo do Contrato em Andamento
        faltam_parc = int(qtd_parcelas) - int(parcelas_ja_pagas)
        ja_recebido_cli = round(parcelas_ja_pagas * valor_total_cliente, 2)
        falta_receber_cli = round(faltam_parc * valor_total_cliente, 2)

        st.markdown(f"""
        <div class="resumo-roxo">
            <div style="font-size:12px; text-transform:uppercase; opacity:0.85; font-weight:700;">Total a Cobrar do Cliente</div>
            <div style="font-size:28px; font-weight:800; margin:4px 0;">{brl(valor_total_cliente)} / mês</div>
            <div style="background:rgba(0,0,0,0.22); padding:8px 12px; border-radius:8px; font-size:13px; margin-top:8px;">
                ⚠️ <b>REPASSE OBRIGATÓRIO:</b> {brl(valor_seguro_mensal)} para <b>{seguradora}</b> (todo dia {int(dia_vencimento_real)})<br>
                🛰️ <b>Rastreador AD:</b> {brl(valor_rastreador_mensal)}/mês &nbsp;|&nbsp; 💰 <b>Comissão Venda:</b> {brl(comissao_valor)} ({comissao_pct:.1f}%)<br>
                📊 <b>Andamento:</b> {int(parcelas_ja_pagas):02d}/{int(qtd_parcelas):02d} pagas ({brl(ja_recebido_cli)}) • Faltam {faltam_parc} ({brl(falta_receber_cli)})
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("💾 Salvar Apólice & Gerar Parcelas", type="primary", use_container_width=True):
            if not cliente_nome.strip() or not veiculo_placa.strip():
                st.error("Preencha pelo menos o **Nome do Cliente** e a **Placa do Veículo**.")
            elif valor_seguro_mensal <= 0:
                st.error("Informe o **Valor Seguro Real/Mês** (maior que R$ 0,00).")
            else:
                payload_ap = {
                    "cliente_nome": cliente_nome.strip(),
                    "cliente_cpf": cliente_cpf.strip(),
                    "cliente_telefone": cliente_telefone.strip(),
                    "cliente_endereco": cliente_endereco.strip(),
                    "veiculo_modelo": veiculo_modelo.strip(),
                    "veiculo_placa": veiculo_placa.strip().upper(),
                    "veiculo_chassi": veiculo_chassi.strip().upper(),
                    "codigo_fipe": codigo_fipe.strip(),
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
                    "comissao_pct": round(comissao_pct, 2),
                    "comissao_valor": round(comissao_valor, 2),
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

                    for k in list(st.session_state.keys()):
                        if k.startswith("cad_") or k in ["ultimo_pdf_nome", "cad_parcelas_pdf"]:
                            del st.session_state[k]
                    limpar_cache()
                    st.success(f"✅ Apólice de **{cliente_nome}** cadastrada com {int(qtd_parcelas)} parcelas ({int(parcelas_ja_pagas):02d}/{int(qtd_parcelas):02d} já marcadas como pagas)!")
                    st.rerun()

# ==============================================================================
# ABA 3: CONTROLE MENSAL DE COBRANÇA E REPASSE
# ==============================================================================
with tab_mensal:
    st.markdown("### 📅 Controle Mensal de Cobrança (Cliente) vs. Repasse Obrigatório (Seguradora)")

    if df_parcelas.empty or df_apolices.empty:
        st.info("Nenhuma parcela cadastrada ainda. Cadastre uma apólice na aba 'Novo Cadastro'.")
    else:
        fm1, fm2, fm3, fm4 = st.columns([1.1, 1.0, 1.4, 1.5])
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
            filtro_st = st.selectbox("Filtrar Status", ["Todos", "Aguardando Cliente", "Cliente Pago • Repasse Pendente", "Repasse Quitado", "Vencidos (Sem Pgto)"])
        with fm4:
            busca_m = st.text_input("Buscar cliente, placa ou seguradora", key="busca_mensal").strip().lower()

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
        elif filtro_st == "Repasse Quitado":
            df_m = df_m[df_m["repasse_seguradora_pago"]]
        elif filtro_st == "Vencidos (Sem Pgto)":
            df_m = df_m[(~df_m["cliente_pagou"]) & (df_m["dt_venc"].dt.date < hoje)]

        # KPIs do Mês Selecionado
        km1, km2, km3, km4 = st.columns(4)
        km1.metric("Total a Receber (Clientes)", brl(df_m["valor_total_cliente"].sum()))
        km2.metric("Já Recebido de Clientes", brl(df_m[df_m["cliente_pagou"]]["valor_total_cliente"].sum()))
        km3.metric("Repasses Pendentes Seguradoras", brl(df_m[~df_m["repasse_seguradora_pago"]]["valor_seguro_real"].sum()))
        km4.metric("Lucro Rastreador AD (Mês)", brl(df_m["valor_rastreador"].sum()))

        st.markdown("---")
        if df_m.empty:
            st.info(f"Nenhum lançamento encontrado para {meses_nomes[mes_sel]}/{ano_sel} com os filtros atuais.")
        else:
            for _, r in df_m.iterrows():
                dt_v = parse_date_safe(r["data_vencimento"])
                diff = (dt_v - hoje).days
                icone = icone_cliente(r["cliente_nome"])
                tag_p = f'<span class="badge-parcela">Parcela {int(r["numero_parcela"]):02d}/{int(r["total_parcelas"]):02d}</span>'

                if r["repasse_seguradora_pago"]:
                    tag_dt = '<span class="badge-ok">✅ REPASSE QUITADO</span>'
                elif diff < 0 and not r["cliente_pagou"]:
                    tag_dt = f'<span class="badge-vencido">🚨 VENCIDO ({dt_v.strftime("%d/%m")}) • NÃO REPASSAR AINDA</span>'
                elif diff == 0:
                    tag_dt = f'<span class="badge-hoje">⏰ VENCE HOJE ({dt_v.strftime("%d/%m")})</span>'
                elif 1 <= diff <= 2:
                    tag_dt = f'<span class="badge-2dias">🔔 VENCE EM {diff}d ({dt_v.strftime("%d/%m")})</span>'
                else:
                    tag_dt = f'<span class="badge-ok">📅 Venc. Real: {dt_v.strftime("%d/%m/%Y")}</span>'

                st.markdown(
                    f"**{icone} {r['cliente_nome']}** &nbsp; {tag_p} &nbsp; • &nbsp; "
                    f"Placa **{r['veiculo_placa']}** ({r['veiculo_modelo']}) • Apólice `{r['numero_apolice'] or '-'}`",
                    unsafe_allow_html=True
                )

                col_cli, col_rep = st.columns(2)
                with col_cli:
                    st.markdown(f"""
                    <div class="box-cliente">
                        <div style="font-size:11px; font-weight:700; color:#475569; text-transform:uppercase;">Cobrança do Cliente</div>
                        <div style="font-size:20px; font-weight:800; color:#1E293B;">{brl(r['valor_total_cliente'])}</div>
                        <div style="font-size:12px; color:#64748B;">Seguro Real: {brl(r['valor_seguro_real'])} + Rastreador AD: {brl(r['valor_rastreador'])}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    if r["cliente_pagou"]:
                        if st.button("✅ Cliente Pago (Clique p/ desfazer)", key=f"cli_unpay_{r['id']}", use_container_width=True):
                            supabase.table("seguros_parcelas").update({
                                "cliente_pagou": False,
                                "data_pagamento_cliente": None
                            }).eq("id", r["id"]).execute()
                            limpar_cache()
                            st.rerun()
                    else:
                        if st.button("💵 Marcar Cliente como PAGO", key=f"cli_pay_{r['id']}", use_container_width=True):
                            supabase.table("seguros_parcelas").update({
                                "cliente_pagou": True,
                                "data_pagamento_cliente": hoje.isoformat()
                            }).eq("id", r["id"]).execute()
                            limpar_cache()
                            st.rerun()

                with col_rep:
                    st.markdown(f"""
                    <div class="box-repasse">
                        <div style="font-size:11px; font-weight:700; color:#991B1B; text-transform:uppercase;">Repasse Obrigatório Seguradora</div>
                        <div style="font-size:18px; font-weight:800; color:#7F1D1D;">{r['seguradora']} • {brl(r['valor_seguro_real'])}</div>
                        <div style="margin-top:4px;">{tag_dt}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    if r["repasse_seguradora_pago"]:
                        if st.button("🏦 Repassado à Seguradora (Desfazer)", key=f"rep_unpay_{r['id']}", use_container_width=True):
                            supabase.table("seguros_parcelas").update({
                                "repasse_seguradora_pago": False,
                                "data_repasse_seguradora": None
                            }).eq("id", r["id"]).execute()
                            limpar_cache()
                            st.rerun()
                    else:
                        label_btn = "✅ Confirmar Repasse à Seguradora" if r["cliente_pagou"] else "⚠️ Confirmar Repasse (Cliente ainda pendente)"
                        if st.button(label_btn, key=f"rep_pay_{r['id']}", use_container_width=True):
                            supabase.table("seguros_parcelas").update({
                                "repasse_seguradora_pago": True,
                                "data_repasse_seguradora": hoje.isoformat()
                            }).eq("id", r["id"]).execute()
                            limpar_cache()
                            st.rerun()

                st.markdown("<hr style='margin:10px 0; border-color:#CBD5E1;'>", unsafe_allow_html=True)

# ==============================================================================
# ABA 4: COMISSÕES DA VENDA (GANHO AD SOBRE APÓLICES)
# ==============================================================================
with tab_comissoes:
    st.markdown("### 💰 Comissões da Venda — Controle Exclusivo AD Rastreamento")
    if df_apolices.empty:
        st.info("Nenhuma venda de seguro registrada ainda.")
    else:
        tot_com = float(df_apolices["comissao_valor"].sum())
        tot_rec = float(df_apolices[df_apolices["comissao_recebida"]]["comissao_valor"].sum())
        tot_pend = float(df_apolices[~df_apolices["comissao_recebida"]]["comissao_valor"].sum())

        cc1, cc2, cc3 = st.columns(3)
        cc1.metric("Total de Comissões Geradas", brl(tot_com))
        cc2.metric("Comissões Já Recebidas", brl(tot_rec))
        cc3.metric("Comissões a Receber", brl(tot_pend))

        st.markdown("---")
        filtro_com = st.radio("Exibir:", ["Todas", "A Receber", "Recebidas"], horizontal=True, key="rad_com")
        df_c = df_apolices.copy()
        if filtro_com == "A Receber":
            df_c = df_c[~df_c["comissao_recebida"]]
        elif filtro_com == "Recebidas":
            df_c = df_c[df_c["comissao_recebida"]]

        for _, row in df_c.iterrows():
            col1, col2, col3, col4 = st.columns([3.0, 2.2, 2.3, 1.8])
            with col1:
                st.markdown(f"**{icone_cliente(row['cliente_nome'])} {row['cliente_nome']}**<br><small>{row['veiculo_modelo']} • Placa **{row['veiculo_placa']}**</small>", unsafe_allow_html=True)
            with col2:
                st.markdown(f"**{row['seguradora']}**<br><small>Prêmio Total: {brl(row['premio_total'])}</small>", unsafe_allow_html=True)
            with col3:
                st.markdown(f"**Comissão AD: {brl(row['comissao_valor'])}**<br><small>Taxa: {float(row['comissao_pct'] or 0):.2f}%</small>", unsafe_allow_html=True)
            with col4:
                if row["comissao_recebida"]:
                    if st.button("✅ Recebida", key=f"com_rec_{row['id']}", use_container_width=True):
                        supabase.table("seguros_apolices").update({"comissao_recebida": False}).eq("id", row["id"]).execute()
                        limpar_cache()
                        st.rerun()
                else:
                    if st.button("💵 Marcar Recebida", key=f"com_pend_{row['id']}", use_container_width=True):
                        supabase.table("seguros_apolices").update({"comissao_recebida": True}).eq("id", row["id"]).execute()
                        limpar_cache()
                        st.rerun()
            st.markdown("<hr style='margin:6px 0; border-color:#E5E7EB;'>", unsafe_allow_html=True)

# ==============================================================================
# ABA 5: CARTEIRA GERAL, FICHA COMPLETA (VISUALIZAR), EDIÇÃO E RENOVAÇÃO
# ==============================================================================
with tab_carteira:
    st.markdown("### 🗂️ Carteira Geral & Consulta de Apólices")

    if df_apolices.empty:
        st.info("Sua carteira está vazia. Cadastre a primeira apólice na aba 'Novo Cadastro'.")
    else:
        # Ficha Completa Detalhada (quando clicado em Visualizar)
        ficha_id = st.session_state.get("ficha_apolice_id")
        if ficha_id and ficha_id in df_apolices["id"].values:
            ap_sel = df_apolices[df_apolices["id"] == ficha_id].iloc[0]
            parc_sel = df_parcelas[df_parcelas["apolice_id"] == ficha_id].sort_values("numero_parcela") if not df_parcelas.empty else pd.DataFrame()

            with st.container(border=True):
                h_esq, h_dir = st.columns([4, 1])
                with h_esq:
                    st.markdown(f"#### 📋 Ficha Completa — {icone_cliente(ap_sel['cliente_nome'])} {ap_sel['cliente_nome']}")
                with h_dir:
                    if st.button("✖️ Fechar Ficha", use_container_width=True):
                        del st.session_state["ficha_apolice_id"]
                        st.rerun()

                d1, d2, d3 = st.columns(3)
                with d1:
                    st.markdown(
                        f"**CPF/CNPJ:** {ap_sel['cliente_cpf'] or '-'}  \n"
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
                        f"**Seguradora:** {ap_sel['seguradora']} (Apólice `{ap_sel['numero_apolice'] or '-'}`)  \n"
                        f"**Vigência:** {parse_date_safe(ap_sel['vigencia_inicio']).strftime('%d/%m/%Y')} até {parse_date_safe(ap_sel['vigencia_fim']).strftime('%d/%m/%Y')}  \n"
                        f"**Mensal:** Seguro {brl(ap_sel['valor_seguro_mensal'])} + Rastr. {brl(ap_sel['valor_rastreador_mensal'])} = **{brl(ap_sel['valor_total_cliente'])}**  \n"
                        f"**Comissão Venda:** {brl(ap_sel['comissao_valor'])} ({float(ap_sel['comissao_pct'] or 0):.1f}%)"
                    )

                if not parc_sel.empty:
                    pagas_cnt = int(parc_sel["repasse_seguradora_pago"].sum())
                    tot_cnt = len(parc_sel)
                    st.markdown(f"**Progresso das Parcelas:** `{pagas_cnt:02d}/{tot_cnt:02d}` repassadas")
                    df_show_p = parc_sel[["numero_parcela", "data_vencimento", "valor_seguro_real", "valor_rastreador", "valor_total_cliente", "cliente_pagou", "repasse_seguradora_pago"]].copy()
                    df_show_p.columns = ["Parcela", "Vencimento", "Seguro Real", "Rastreador AD", "Total Cliente", "Cliente Pagou", "Repasse Seguradora"]
                    st.dataframe(df_show_p, use_container_width=True, hide_index=True)

                # Edição Rápida e Renovação Inline
                exp_ed, exp_ren, exp_del = st.columns(3)
                with exp_ed:
                    with st.expander("✏️ Editar Valores / Telefone"):
                        novo_tel = st.text_input("Telefone", value=ap_sel["cliente_telefone"] or "", key="ed_tel")
                        novo_rastr = st.number_input("Rastreador AD (R$)", min_value=0.0, value=float(ap_sel["valor_rastreador_mensal"] or 0), step=1.0, key="ed_rastr")
                        nova_com_v = st.number_input("Comissão AD (R$)", min_value=0.0, value=float(ap_sel["comissao_valor"] or 0), step=5.0, key="ed_comv")
                        if st.button("Salvar Alterações", key="btn_save_ed", use_container_width=True):
                            novo_tot_c = round(float(ap_sel["valor_seguro_mensal"]) + novo_rastr, 2)
                            supabase.table("seguros_apolices").update({
                                "cliente_telefone": novo_tel,
                                "inclui_rastreador": novo_rastr > 0,
                                "valor_rastreador_mensal": round(novo_rastr, 2),
                                "valor_total_cliente": novo_tot_c,
                                "comissao_valor": round(nova_com_v, 2)
                            }).eq("id", ficha_id).execute()
                            # Atualiza parcelas ainda em aberto
                            supabase.table("seguros_parcelas").update({
                                "valor_rastreador": round(novo_rastr, 2),
                                "valor_total_cliente": novo_tot_c
                            }).eq("apolice_id", ficha_id).eq("repasse_seguradora_pago", False).execute()
                            limpar_cache()
                            st.success("Atualizado!")
                            st.rerun()

                with exp_ren:
                    with st.expander("🔄 Renovar Apólice (+12 meses)"):
                        nova_vig_ini = st.date_input("Novo Início", value=parse_date_safe(ap_sel["vigencia_fim"]), key="ren_ini")
                        nova_vig_fim = st.date_input("Novo Fim", value=parse_date_safe(ap_sel["vigencia_fim"]) + timedelta(days=365), key="ren_fim")
                        novo_seg_m = st.number_input("Novo Valor Seguro/Mês (R$)", min_value=0.0, value=float(ap_sel["valor_seguro_mensal"]), step=1.0, key="ren_seg")
                        if st.button("Confirmar Renovação", key="btn_ren_ok", use_container_width=True):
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
                                "comissao_pct": float(ap_sel["comissao_pct"] or 20),
                                "comissao_valor": round(novo_seg_m * 12 * (float(ap_sel["comissao_pct"] or 20) / 100.0), 2),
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
                                supabase.table("seguros_apolices").update({"status_contrato": "Renovada"}).eq("id", ficha_id).execute()
                                limpar_cache()
                                st.success("✅ Apólice renovada por +12 meses!")
                                st.rerun()

                with exp_del:
                    with st.expander("🗑️ Excluir Apólice"):
                        conf_del = st.checkbox("Confirmo excluir esta apólice e todas as parcelas dela", key="chk_del_ap")
                        if st.button("Confirmar Exclusão Definitiva", disabled=not conf_del, key="btn_del_ap", use_container_width=True):
                            supabase.table("seguros_apolices").delete().eq("id", ficha_id).execute()
                            del st.session_state["ficha_apolice_id"]
                            limpar_cache()
                            st.rerun()

        # Filtros da Carteira
        fc1, fc2, fc3 = st.columns([2.2, 1.4, 1.4])
        with fc1:
            busca_c = st.text_input("Buscar por cliente, placa ou número da apólice...", key="busca_carteira").strip().lower()
        with fc2:
            segs_list = ["Todas"] + sorted(df_apolices["seguradora"].dropna().unique().tolist())
            seg_filt = st.selectbox("Seguradora", segs_list, key="filt_seg_cart")
        with fc3:
            st_vig_filt = st.selectbox("Status da Vigência", ["Todas", "Ativas", "Vencendo em 30 dias", "Vencidas"], key="filt_vig_cart")

        df_cart = df_apolices.copy()
        if busca_c:
            df_cart = df_cart[
                df_cart["cliente_nome"].str.lower().str.contains(busca_c, na=False) |
                df_cart["veiculo_placa"].str.lower().str.contains(busca_c, na=False) |
                df_cart["numero_apolice"].fillna("").str.lower().str.contains(busca_c, na=False)
            ]
        if seg_filt != "Todas":
            df_cart = df_cart[df_cart["seguradora"] == seg_filt]

        for _, ap in df_cart.iterrows():
            dt_fim = parse_date_safe(ap["vigencia_fim"])
            dias_fim = (dt_fim - hoje).days

            if st_vig_filt == "Ativas" and dias_fim < 0:
                continue
            if st_vig_filt == "Vencendo em 30 dias" and not (0 <= dias_fim <= 30):
                continue
            if st_vig_filt == "Vencidas" and dias_fim >= 0:
                continue

            if dias_fim < 0:
                tag_vig = f'<span class="badge-vencido">❌ VENCIDA ({abs(dias_fim)}d)</span>'
            elif dias_fim <= 30:
                tag_vig = f'<span class="badge-hoje">⚠️ VENCE EM {dias_fim} DIA(S)</span>'
            else:
                tag_vig = '<span class="badge-ok">🟢 ATIVA</span>'

            # Progresso 04/12
            if not df_parcelas.empty:
                p_ap = df_parcelas[df_parcelas["apolice_id"] == ap["id"]]
                p_pagas = int(p_ap["repasse_seguradora_pago"].sum())
                p_tot = len(p_ap)
            else:
                p_pagas, p_tot = 0, int(ap["qtd_parcelas"] or 12)

            c_a, c_b, c_c, c_d, c_e = st.columns([2.6, 2.0, 1.8, 2.0, 1.3])
            with c_a:
                st.markdown(f"**{icone_cliente(ap['cliente_nome'])} {ap['cliente_nome']}** <span class='badge-parcela'>{p_pagas:02d}/{p_tot:02d}</span><br><small>{ap['veiculo_modelo']} • Placa **{ap['veiculo_placa']}**</small>", unsafe_allow_html=True)
            with c_b:
                st.markdown(f"**{ap['seguradora']}**<br><small>FIPE: {brl(ap['valor_fipe'])} ({float(ap['percentual_fipe'] or 100):.0f}%)</small>", unsafe_allow_html=True)
            with c_c:
                rastr_txt = f"+ Rastr. {brl(ap['valor_rastreador_mensal'])}" if ap["inclui_rastreador"] else "Só Seguro"
                st.markdown(f"**{brl(ap['valor_total_cliente'])}/mês**<br><small>{rastr_txt}</small>", unsafe_allow_html=True)
            with c_d:
                st.markdown(f"{tag_vig}<br><small>Fim: {dt_fim.strftime('%d/%m/%Y')} • Com: {brl(ap['comissao_valor'])}</small>", unsafe_allow_html=True)
            with c_e:
                if st.button("👁️ Visualizar", key=f"ver_cart_{ap['id']}", use_container_width=True):
                    st.session_state["ficha_apolice_id"] = ap["id"]
                    st.rerun()
            st.markdown("<hr style='margin:6px 0; border-color:#E5E7EB;'>", unsafe_allow_html=True)

# ==============================================================================
# ABA 6: BACKUP & SAÚDE / LIMPEZA DE MEMÓRIA DO SUPABASE
# ==============================================================================
with tab_backup:
    st.markdown("### 💾 Backup Completo & Controle de Memória do Supabase")
    st.caption("Mantenha o banco gratuito do Supabase leve e seguro baixando o backup completo antes de qualquer limpeza.")

    qtd_ap = len(df_apolices)
    qtd_pa = len(df_parcelas)
    bytes_est = (df_apolices.memory_usage(deep=True).sum() if not df_apolices.empty else 0) + \
                (df_parcelas.memory_usage(deep=True).sum() if not df_parcelas.empty else 0)
    kb_est = bytes_est / 1024.0
    mb_est = kb_est / 1024.0
    pct_plano = min(100.0, (mb_est / 500.0) * 100.0)

    b1, b2, b3 = st.columns(3)
    b1.metric("Apólices Armazenadas", f"{qtd_ap}")
    b2.metric("Parcelas Registradas", f"{qtd_pa}")
    b3.metric("Uso Estimado (Módulo Seguros)", f"{kb_est:.1f} KB" if mb_est < 1 else f"{mb_est:.2f} MB")

    st.progress(max(0.01, pct_plano / 100.0), text=f"Ocupação do módulo no plano gratuito (500 MB): {pct_plano:.3f}% — Saúde Excelente")

    st.markdown("---")
    col_bkp, col_cache = st.columns(2)

    with col_bkp:
        st.markdown("#### 📥 1. Baixar Backup Completo (Excel)")
        st.write("Salva todas as apólices, dados de veículos, parcelas, repasses e comissões no seu computador em um arquivo Excel com 2 abas.")
        buf_xlsx = io.BytesIO()
        with pd.ExcelWriter(buf_xlsx, engine="openpyxl") as writer:
            (df_apolices if not df_apolices.empty else pd.DataFrame()).to_excel(writer, sheet_name="Apolices", index=False)
            df_pa_exp = df_parcelas.drop(columns=["dt_venc"], errors="ignore") if not df_parcelas.empty else pd.DataFrame()
            df_pa_exp.to_excel(writer, sheet_name="Parcelas", index=False)
        st.download_button(
            label="📥 Baixar Backup Completo (.xlsx)",
            data=buf_xlsx.getvalue(),
            file_name=f"AD_Gestao_Seguros_Backup_{hoje.strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            use_container_width=True
        )

    with col_cache:
        st.markdown("#### ⚡ 2. Limpar Memória / Cache do Aplicativo")
        st.write("Libera a memória temporária do Streamlit e recarrega os dados limpos direto do Supabase sem apagar nenhum registro.")
        if st.button("🧹 Limpar Memória do App & Sincronizar", use_container_width=True):
            limpar_cache()
            consultar_fipe_por_codigo.clear()
            st.success("✅ Memória temporária limpa e sincronizada com o Supabase!")
            st.rerun()

    st.markdown("---")
    st.markdown("#### 🗑️ 3. Limpeza Segura de Contratos Encerrados no Supabase")
    st.write("Remove do banco apenas apólices cuja vigência terminou há mais de **12 meses** (mantendo 100% dos contratos ativos e recentes intactos).")

    antigas = []
    if not df_apolices.empty:
        limite_antigo = hoje - timedelta(days=365)
        antigas = df_apolices[df_apolices["vigencia_fim"].apply(parse_date_safe) < limite_antigo]

    if len(antigas) == 0:
        st.success("✅ Não há contratos antigos (> 12 meses vencidos) ocupando espaço no Supabase.")
    else:
        st.warning(f"Encontradas **{len(antigas)} apólice(s)** encerradas há mais de 12 meses elegíveis para arquivamento/limpeza.")
        chk_bkp = st.checkbox("Confirmo que já baixei o Backup Completo (.xlsx) acima antes de limpar os registros antigos.")
        if st.button("🗑️ Limpar Apólices Antigas do Supabase", disabled=not chk_bkp):
            ids_old = antigas["id"].tolist()
            for oid in ids_old:
                supabase.table("seguros_apolices").delete().eq("id", oid).execute()
            limpar_cache()
            st.success(f"✅ {len(ids_old)} contrato(s) antigo(s) removido(s) com segurança! Memória liberada.")
            st.rerun()
