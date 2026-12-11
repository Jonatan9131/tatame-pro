import streamlit as st
import streamlit.components.v1 as components
import json
import copy
import os
import re
import io
import base64
import hashlib
import secrets
import smtplib
import requests
from urllib.parse import quote
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, date, timedelta

try:
    from PIL import Image
    PIL_DISPONIVEL = True
except ImportError:
    PIL_DISPONIVEL = False

def obter_caminho_logo():
    for nome in ["logo.jpg", "logo.jpeg", "logo.png"]:
        if os.path.exists(nome):
            return nome
    return None

LOGO_PATH = obter_caminho_logo()

st.set_page_config(
    page_title="Tatame Pro",
    page_icon=LOGO_PATH if LOGO_PATH else "🥋",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Trava definitiva contra o Tradutor Automático do Chrome (evita erro NotFoundError: removeChild)
components.html(
    """
    <script>
    try {
        const doc = window.parent.document;
        doc.documentElement.setAttribute('lang', 'pt-BR');
        doc.documentElement.setAttribute('translate', 'no');
        doc.documentElement.classList.add('notranslate');
        if (doc.body) {
            doc.body.setAttribute('translate', 'no');
            doc.body.classList.add('notranslate');
        }
        if (!doc.querySelector('meta[name="google"][content="notranslate"]')) {
            const meta = doc.createElement('meta');
            meta.name = 'google';
            meta.content = 'notranslate';
            doc.head.appendChild(meta);
        }
    } catch (e) {}
    </script>
    """,
    height=0
)

SUPER_ADMIN_LOGIN = os.environ.get("SUPER_ADMIN_CPF", "adminmaster").strip()
SUPER_ADMIN_SENHA = os.environ.get("SUPER_ADMIN_SENHA", "Master@2026").strip()
CODIGO_LIBERACAO_SAAS = os.environ.get("CODIGO_LIBERACAO_SAAS", "").strip().upper()

CARENCIA_ACADEMIA_DIAS = 5
DIAS_LIMPEZA_HISTORICO = 30        # Mantém 30 dias no banco para o Ranking Mensal
DIAS_APROVACAO_RETROATIVA = 14     # Professor pode voltar até 14 dias para aprovar check-ins
DB_FILE = "dados_tatame.json"
LINK_PADRAO_APP = "https://tatameprobjj.com.br"

DIAS_SEMANA = [
    "Segunda-feira", "Terça-feira", "Quarta-feira",
    "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"
]
DIAS_CURTOS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]

TURMAS_OPCOES = [
    "Baby Kids",
    "Infanto/Juvenil",
    "Juvenil",
    "Iniciante / Intermediário",
    "Avançado",
    "Treino Livre",
    "No-Gi (Sem Kimono)"
]

CATEGORIAS_OPCOES = ["Baby Kids", "Infanto/Juvenil", "Juvenil", "Adulto", "Master"]
CATEGORIAS_KIDS = ["Baby Kids", "Infanto/Juvenil"]

FAIXAS_INFANTIS = [
    "Branca",
    "Cinza e Branca", "Cinza", "Cinza e Preta",
    "Amarela e Branca", "Amarela", "Amarela e Preta",
    "Laranja e Branca", "Laranja", "Laranja e Preta",
    "Verde e Branca", "Verde", "Verde e Preta"
]
FAIXAS_ADULTO = ["Branca", "Azul", "Roxa", "Marrom", "Preta"]

PALETA_FAIXA_SVG = {
    "Branca": ("#F8FAFC", "#CBD5E1", "#111827", "#030712"),
    "Azul": ("#2563EB", "#1D4ED8", "#111827", "#030712"),
    "Roxa": ("#7C3AED", "#5B21B6", "#111827", "#030712"),
    "Marrom": ("#78350F", "#451A03", "#111827", "#030712"),
    "Preta": ("#18181B", "#09090B", "#DC2626", "#991B1B"),
    "Cinza": ("#9CA3AF", "#6B7280", "#111827", "#030712"),
    "Amarela": ("#EAB308", "#CA8A04", "#111827", "#030712"),
    "Laranja": ("#EA580C", "#C2410C", "#111827", "#030712"),
    "Verde": ("#16A34A", "#15803D", "#111827", "#030712"),
}

# ==========================================
# CSS GLOBAL — VISUAL NATIVO DE APLICATIVO
# ==========================================
st.markdown(
    "<style>"
    "#MainMenu,footer,header,[data-testid='stToolbar'],[data-testid='stDecoration'],[data-testid='stStatusWidget']{display:none!important;}"
    ".stApp{background:#0B0F17!important;color:#F8FAFC!important;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif!important;}"
    ".block-container{max-width:460px!important;padding:1rem 0.95rem 6.2rem 0.95rem!important;margin:0 auto!important;}"
    "h1,h2,h3,h4{color:#FFFFFF!important;font-weight:800!important;letter-spacing:-0.02em!important;}"
    "p,li,span{line-height:1.4;}"
    "label,.stTextInput label,.stNumberInput label,.stSelectbox label,.stMultiSelect label,.stDateInput label,.stTextArea label,.stRadio label,.stCheckbox label{color:#CBD5E1!important;font-weight:600!important;font-size:13.5px!important;}"
    "input,textarea,select{background-color:#151C28!important;color:#FFFFFF!important;border:1px solid #263247!important;border-radius:12px!important;font-size:15px!important;}"
    "div[data-baseweb='input'],div[data-baseweb='select']>div{background-color:#151C28!important;border-color:#263247!important;border-radius:12px!important;}"
    ".stButton>button,.stFormSubmitButton>button{border-radius:12px!important;font-weight:700!important;min-height:46px!important;font-size:14.5px!important;background:#171F2E!important;color:#F8FAFC!important;border:1px solid #2A364D!important;box-shadow:0 4px 12px rgba(0,0,0,0.28)!important;transition:all 0.15s ease!important;}"
    ".stButton>button:hover,.stFormSubmitButton>button:hover{border-color:#475569!important;background:#1E293B!important;}"
    ".stButton>button[kind='primary'],.stFormSubmitButton>button[kind='primary']{background:linear-gradient(135deg,#DC2626 0%,#B91C1C 100%)!important;border:1px solid #EF4444!important;color:#FFFFFF!important;box-shadow:0 6px 18px rgba(220,38,38,0.35)!important;}"
    ".stButton>button[kind='primary']:hover,.stFormSubmitButton>button[kind='primary']:hover{filter:brightness(1.08)!important;}"
    "div[data-testid='stVerticalBlockBorderWrapper']{background:#141B26!important;border:1px solid #243044!important;border-radius:16px!important;padding:4px!important;margin-bottom:8px!important;}"
    "div[data-testid='stExpander']{background:#141B26!important;border:1px solid #243044!important;border-radius:14px!important;margin-bottom:8px!important;}"
    ".app-header{display:flex;align-items:center;justify-content:space-between;padding:4px 2px 14px 2px;}"
    ".app-title{font-size:22px;font-weight:900;letter-spacing:0.01em;color:#FFFFFF;display:flex;align-items:center;gap:8px;}"
    ".app-title span.red{color:#EF4444;}"
    ".app-avatar{width:58px;height:58px;border-radius:50%;object-fit:cover;border:2.5px solid #EF4444;flex-shrink:0;box-shadow:0 4px 12px rgba(0,0,0,0.45);}"
    ".app-avatar-ph{width:58px;height:58px;border-radius:50%;background:linear-gradient(135deg,#DC2626,#991B1B);color:#FFF;font-weight:800;font-size:19px;display:flex;align-items:center;justify-content:center;border:2.5px solid #F87171;flex-shrink:0;box-shadow:0 4px 12px rgba(0,0,0,0.45);}"
    ".profile-hero{display:flex;flex-direction:column;align-items:center;margin:4px 0 14px 0;}"
    ".profile-avatar-lg{width:92px;height:92px;border-radius:50%;object-fit:cover;border:3px solid #EF4444;box-shadow:0 6px 18px rgba(0,0,0,0.55);margin-bottom:8px;}"
    ".profile-avatar-lg-ph{width:92px;height:92px;border-radius:50%;background:linear-gradient(135deg,#DC2626,#991B1B);color:#FFF;font-weight:900;font-size:30px;display:flex;align-items:center;justify-content:center;border:3px solid #F87171;box-shadow:0 6px 18px rgba(0,0,0,0.55);margin-bottom:8px;}"
    ".profile-name-lg{font-size:18px;font-weight:800;color:#FFFFFF;}"
    ".app-greeting{font-size:21px;font-weight:800;color:#FFFFFF;margin:2px 0 12px 0;}"
    ".section-title{font-size:15px;font-weight:700;color:#E2E8F0;margin:14px 0 8px 0;letter-spacing:0.01em;}"
    ".kpi-grid-3{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:12px;}"
    ".kpi-grid-2{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin-bottom:12px;}"
    ".kpi-card{background:#151C28;border:1px solid #263247;border-radius:14px;padding:12px 10px;text-align:center;}"
    ".kpi-card-red{background:linear-gradient(135deg,#DC2626,#991B1B);border:1px solid #F87171;border-radius:14px;padding:12px 10px;text-align:center;color:#FFF;}"
    ".kpi-label{font-size:11px;font-weight:700;color:#94A3B8;text-transform:uppercase;letter-spacing:0.03em;}"
    ".kpi-val{font-size:24px;font-weight:900;color:#FFFFFF;margin:4px 0 2px 0;}"
    ".kpi-sub{font-size:11.5px;color:#94A3B8;}"
    ".belt-box{background:#151C28;border:1px solid #263247;border-radius:18px;padding:16px 14px;margin-bottom:12px;text-align:center;}"
    ".belt-label{font-size:16px;font-weight:900;color:#FFFFFF;letter-spacing:0.03em;margin-top:10px;}"
    ".belt-sub{font-size:12px;color:#94A3B8;margin-top:2px;}"
    ".gym-card{background:#151C28;border:1px solid #263247;border-radius:14px;padding:12px 14px;margin-bottom:8px;}"
    ".gym-card-pending{background:#191620;border:1px solid #EF4444;border-radius:14px;padding:12px 14px;margin-bottom:8px;}"
    ".gym-name{font-size:15.5px;font-weight:800;color:#FFFFFF;}"
    ".gym-meta{display:flex;justify-content:space-between;font-size:12.5px;color:#94A3B8;margin-top:4px;}"
    ".st-ok{color:#34D399;font-weight:700;}"
    ".st-warn{color:#FBBF24;font-weight:700;}"
    ".st-err{color:#F87171;font-weight:700;}"
    ".class-card{background:#151C28;border:1px solid #2A364D;border-radius:16px;padding:14px;margin-bottom:8px;display:flex;gap:12px;align-items:center;}"
    ".class-card-confirmed{background:#142121;border:1px solid #10B981;border-radius:16px;padding:14px;margin-bottom:8px;display:flex;gap:12px;align-items:center;}"
    ".class-time-col{min-width:64px;text-align:center;border-right:1px solid #263247;padding-right:10px;}"
    ".class-time{font-size:18px;font-weight:900;color:#FFFFFF;line-height:1.1;}"
    ".class-period{font-size:10px;font-weight:700;color:#94A3B8;text-transform:uppercase;margin-bottom:2px;}"
    ".class-info{flex:1;}"
    ".class-title{font-size:15.5px;font-weight:800;color:#FFFFFF;}"
    ".class-sub{font-size:12.5px;color:#94A3B8;margin-top:2px;}"
    ".badge-green{background:#A7F3D0;color:#064E3B;padding:4px 9px;border-radius:999px;font-size:11px;font-weight:800;display:inline-block;}"
    ".badge-amber{background:#FDE68A;color:#78350F;padding:4px 9px;border-radius:999px;font-size:11px;font-weight:800;display:inline-block;}"
    ".badge-red{background:#FECACA;color:#7F1D1D;padding:4px 9px;border-radius:999px;font-size:11px;font-weight:800;display:inline-block;}"
    ".checkin-row{display:flex;align-items:center;gap:10px;padding:5px 0;}"
    ".mini-avatar{width:34px;height:34px;border-radius:50%;object-fit:cover;border:2px solid #EF4444;flex-shrink:0;}"
    ".mini-avatar-ph{width:34px;height:34px;border-radius:50%;background:linear-gradient(135deg,#DC2626,#991B1B);color:#FFF;font-weight:800;font-size:12.5px;display:flex;align-items:center;justify-content:center;border:2px solid #F87171;flex-shrink:0;}"
    ".podium-wrap{display:flex;align-items:flex-end;justify-content:center;gap:8px;margin:14px 0;}"
    ".podium-col{flex:1;display:flex;flex-direction:column;align-items:center;text-align:center;}"
    ".podium-avatar{width:56px;height:56px;border-radius:50%;object-fit:cover;margin-bottom:5px;}"
    ".podium-avatar-ph{width:56px;height:56px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:19px;color:#FFF;margin-bottom:5px;}"
    ".podium-name{font-weight:700;font-size:13px;color:#F8FAFC;margin-bottom:5px;}"
    ".podium-step{width:100%;border-radius:10px 10px 4px 4px;padding:8px 4px;color:#FFF;font-weight:800;display:flex;flex-direction:column;align-items:center;justify-content:center;}"
    ".step-1{height:88px;background:linear-gradient(180deg,#EAB308,#A16207);border:2px solid #FDE047;}"
    ".step-2{height:70px;background:linear-gradient(180deg,#94A3B8,#475569);border:2px solid #CBD5E1;}"
    ".step-3{height:58px;background:linear-gradient(180deg,#D97706,#78350F);border:2px solid #FDBA74;}"
    ".wa-btn{display:block;background:#25D366;color:#FFFFFF!important;padding:11px 16px;border-radius:12px;font-weight:800;font-size:14.5px;text-decoration:none;text-align:center;margin-top:8px;}"
    ".pay-box{background:#151C28;border:1px solid #334155;border-radius:12px;padding:12px;margin:8px 0;}"
    ".bottom-nav{position:fixed;bottom:0;left:50%;transform:translateX(-50%);width:100%;max-width:460px;background:rgba(15,20,30,0.96);backdrop-filter:blur(12px);border-top:1px solid #243044;display:flex;justify-content:space-around;align-items:center;padding:8px 4px 10px 4px;z-index:9999;}"
    ".nav-item{text-decoration:none!important;display:flex;flex-direction:column;align-items:center;gap:3px;color:#94A3B8!important;font-size:11px;font-weight:700;padding:4px 10px;border-radius:10px;transition:color 0.15s;}"
    ".nav-item.active{color:#EF4444!important;}"
    ".nav-icon{font-size:20px;line-height:1;}"
    "</style>",
    unsafe_allow_html=True
)

# ==========================================
# FUNÇÕES AUXILIARES E BANCO DE DADOS (COM CACHE)
# ==========================================
def faixas_por_categoria(categoria):
    return FAIXAS_INFANTIS if categoria in CATEGORIAS_KIDS else FAIXAS_ADULTO

def max_graus_por_categoria(categoria, faixa=""):
    if faixa == "Preta":
        return 6
    if categoria in CATEGORIAS_KIDS:
        return 8
    return 4

def obter_cores_svg_faixa(faixa):
    base_nome = faixa.split(" e ")[0].strip() if " e " in faixa else faixa.strip()
    cor_1, cor_2, pont_1, pont_2 = PALETA_FAIXA_SVG.get(base_nome, ("#F8FAFC", "#CBD5E1", "#111827", "#030712"))
    listra_infantil = ""
    if " e " in faixa:
        segunda = faixa.split(" e ", 1)[1].strip()
        cor_l = "#FFFFFF" if segunda == "Branca" else "#111827"
        listra_infantil = f"<line x1='22' y1='38' x2='298' y2='38' stroke='{cor_l}' stroke-width='7' opacity='0.9'/>"
    return cor_1, cor_2, pont_1, pont_2, listra_infantil

def renderizar_faixa_app(faixa, graus, subtitulo=""):
    qtd_graus = max(0, int(graus or 0))
    cor_1, cor_2, pont_1, pont_2, listra_inf = obter_cores_svg_faixa(faixa)
    uid = secrets.token_hex(3)

    graus_svg = []
    max_g = min(qtd_graus, 8)
    passo = 9.0 if max_g <= 6 else 7.2
    largura_g = 4.5 if max_g <= 6 else 3.8
    inicio_x = 13.0 if max_g <= 6 else 11.0
    for i in range(max_g):
        x = inicio_x + (i * passo)
        graus_svg.append(f"<rect x='{x:.1f}' y='1.5' width='{largura_g}' height='17' rx='1' fill='#FFFFFF'/>")

    svg = (
        f"<svg viewBox='0 0 320 115' width='100%' style='max-width:300px;margin:0 auto;display:block;filter:drop-shadow(0 8px 14px rgba(0,0,0,0.5));'>"
        f"<defs>"
        f"<linearGradient id='b_{uid}' x1='0%' y1='0%' x2='0%' y2='100%'><stop offset='0%' stop-color='{cor_1}'/><stop offset='100%' stop-color='{cor_2}'/></linearGradient>"
        f"<linearGradient id='t_{uid}' x1='0%' y1='0%' x2='0%' y2='100%'><stop offset='0%' stop-color='{pont_1}'/><stop offset='100%' stop-color='{pont_2}'/></linearGradient>"
        f"</defs>"
        f"<rect x='18' y='24' width='284' height='28' rx='5' fill='url(#b_{uid})' stroke='#090D16' stroke-width='2.4'/>"
        f"{listra_inf}"
        f"<g transform='translate(40, 88) rotate(-25)'>"
        f"<rect x='0' y='0' width='115' height='20' rx='2' fill='url(#b_{uid})' stroke='#090D16' stroke-width='2.2'/>"
        f"<rect x='8' y='0' width='66' height='20' fill='url(#t_{uid})' stroke='#090D16' stroke-width='1.8'/>"
        f"{''.join(graus_svg)}"
        f"</g>"
        f"<g transform='translate(176, 39) rotate(25)'>"
        f"<rect x='0' y='0' width='115' height='20' rx='2' fill='url(#b_{uid})' stroke='#090D16' stroke-width='2.2'/>"
        f"</g>"
        f"<path d='M134,20 Q160,11 186,20 L191,54 Q160,65 129,54 Z' fill='url(#b_{uid})' stroke='#090D16' stroke-width='2.6'/>"
        f"<path d='M136,33 Q160,24 184,33' fill='none' stroke='rgba(0,0,0,0.35)' stroke-width='2.4'/>"
        f"<path d='M134,45 Q160,54 186,45' fill='none' stroke='rgba(0,0,0,0.35)' stroke-width='2.4'/>"
        f"</svg>"
    )

    txt_grau = f"{qtd_graus}º GRAU" if qtd_graus > 0 else "SEM GRAU"
    sub_html = f"<div class='belt-sub'>{subtitulo}</div>" if subtitulo else ""
    return f"<div class='belt-box'>{svg}<div class='belt-label'>FAIXA {faixa.upper()} — {txt_grau}</div>{sub_html}</div>"

def obter_credenciais_supabase():
    url = os.environ.get("SUPABASE_URL", "").strip()
    key = os.environ.get("SUPABASE_KEY", "").strip()
    if not url or not key:
        try:
            url = st.secrets.get("SUPABASE_URL", "").strip()
            key = st.secrets.get("SUPABASE_KEY", "").strip()
        except Exception:
            pass
    return url.rstrip("/"), key

def headers_supabase(key, extra=None):
    h = {"apikey": key, "Content-Type": "application/json"}
    if key.startswith("eyJ"):
        h["Authorization"] = f"Bearer {key}"
    if extra:
        h.update(extra)
    return h

def verificar_vencimentos_e_testes(dados):
    alterou = False
    agora = datetime.now()
    hoje = date.today()
    limite_hist = hoje - timedelta(days=DIAS_LIMPEZA_HISTORICO)

    for aid, ac in dados.get("academias", {}).items():
        link_atual = str(ac.get("link_app", "")).strip()
        if not link_atual or "streamlit.app" in link_atual:
            ac["link_app"] = LINK_PADRAO_APP
            alterou = True

        if ac.get("tipo_plano") == "Teste 24h" and ac.get("expira_em") and ac.get("status", "Ativa") == "Ativa":
            try:
                dt_exp = datetime.fromisoformat(ac["expira_em"])
                if agora >= dt_exp:
                    ac["status"] = "Bloqueada"
                    ac["bloqueio_motivo"] = "teste_expirado"
                    ac["mensalidade_saas"] = "Teste Expirado"
                    alterou = True
            except Exception:
                pass
        elif ac.get("tipo_plano", "Definitivo") == "Definitivo" and ac.get("proximo_vencimento"):
            try:
                dt_venc = datetime.strptime(ac["proximo_vencimento"], "%Y-%m-%d").date()
                dt_limite_bloqueio = dt_venc + timedelta(days=CARENCIA_ACADEMIA_DIAS)
                if hoje > dt_venc and ac.get("mensalidade_saas") == "Em dia":
                    ac["mensalidade_saas"] = "Pendente"
                    alterou = True
                if hoje > dt_limite_bloqueio and ac.get("mensalidade_saas") != "Em dia":
                    if ac.get("status", "Ativa") == "Ativa":
                        ac["status"] = "Bloqueada"
                        ac["bloqueio_motivo"] = "vencimento_carencia"
                        alterou = True
                elif ac.get("bloqueio_motivo") == "vencimento_carencia" and hoje <= dt_limite_bloqueio:
                    ac["status"] = "Ativa"
                    ac["bloqueio_motivo"] = ""
                    alterou = True
            except Exception:
                pass

    for chave_lista in ["checkins", "treinos"]:
        lista_orig = dados.get(chave_lista, [])
        lista_nova = []
        for item in lista_orig:
            try:
                dt_item = datetime.strptime(item.get("data", ""), "%Y-%m-%d").date()
                if dt_item >= limite_hist:
                    lista_nova.append(item)
                else:
                    alterou = True
            except Exception:
                lista_nova.append(item)
        dados[chave_lista] = lista_nova

    if alterou:
        salvar_dados(dados)
    return dados

def normalizar_estrutura(dados):
    if "academias" not in dados:
        dados["academias"] = {}
    for aid, ac in dados["academias"].items():
        ac.setdefault("status", "Ativa")
        ac.setdefault("bloqueio_motivo", "")
        ac.setdefault("mensalidade_saas", "Em dia")
        ac.setdefault("tipo_plano", "Definitivo")
        ac.setdefault("expira_em", "")
        ac.setdefault("criada_em", datetime.now().strftime("%d/%m/%Y"))
        ac.setdefault("link_app", LINK_PADRAO_APP)
        ac.setdefault("email_remetente", "")
        ac.setdefault("senha_app_gmail", "")
        ac.setdefault("chave_pix", "")
        ac.setdefault("link_pagamento", "")
        ac.setdefault("plano_nome", "Mensalidade")
        ac.setdefault("ciclo_cobranca", "Mensal")
        ac.setdefault("valor_plano", 0.0)
        ac.setdefault("proximo_vencimento", "")

    dados.setdefault("codigos_liberacao", [])
    for c in dados["codigos_liberacao"]:
        c.setdefault("tipo", "Definitivo")

    dados.setdefault("notificacoes_globais", [])
    for ng in dados["notificacoes_globais"]:
        ng.setdefault("lida_por", [])

    for lista_nome in ["usuarios", "grade_semanal", "treinos", "checkins", "historico", "mural", "notificacoes", "alertas_prof"]:
        dados.setdefault(lista_nome, [])
        for item in dados[lista_nome]:
            item.setdefault("academia_id", "ESC_1")
    for u in dados["usuarios"]:
        u.setdefault("cpf", "00000000000" if u["perfil"] == "Professor" else f"1111111111{u['id']}")
        u.setdefault("senha", "Admin@2026" if u["perfil"] == "Professor" else "Aluno@2026")
        u.setdefault("senha_temporaria", False)
        u.setdefault("aulas_grau", u.get("aulas_faixa", 0))
        u.setdefault("meta_grau", 0)
        u.setdefault("foto_b64", "")
        u.setdefault("pode_aprovar_presenca", False)
        u.setdefault("bloqueado", False)
        u.setdefault("categoria", "Adulto")
        u.setdefault("mensalidade", "Em dia")
        u.setdefault("dia_vencimento", 10)
    return dados

def criar_dados_iniciais():
    return {
        "academias": {}, "codigos_liberacao": [], "notificacoes_globais": [],
        "usuarios": [], "grade_semanal": [], "treinos": [], "checkins": [],
        "historico": [], "mural": [], "notificacoes": [], "alertas_prof": []
    }

@st.cache_data(ttl=15, show_spinner=False)
def _buscar_dados_supabase_cached(url, key):
    resp = requests.get(
        f"{url}/rest/v1/tatame_db?chave=eq.principal&select=dados",
        headers=headers_supabase(key),
        timeout=10
    )
    if resp.status_code == 200:
        linhas = resp.json()
        if linhas and isinstance(linhas, list) and "dados" in linhas[0]:
            return linhas[0]["dados"]
    return None

def salvar_dados(dados):
    url, key = obter_credenciais_supabase()
    if url and key:
        try:
            resp = requests.post(
                f"{url}/rest/v1/tatame_db?on_conflict=chave",
                headers=headers_supabase(key, {"Prefer": "resolution=merge-duplicates,return=minimal"}),
                json={"chave": "principal", "dados": dados},
                timeout=12
            )
            _buscar_dados_supabase_cached.clear()
            if resp.status_code in (200, 201, 204):
                return
            else:
                st.error(f"Erro ao salvar no Supabase ({resp.status_code}): {resp.text}")
        except Exception as e:
            st.error(f"Falha de conexão com Supabase ao salvar: {e}")
    try:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=4)
    except Exception:
        pass

def carregar_dados():
    url, key = obter_credenciais_supabase()
    if url and key:
        try:
            bruto = _buscar_dados_supabase_cached(url, key)
            if bruto is not None:
                d = normalizar_estrutura(copy.deepcopy(bruto))
                return verificar_vencimentos_e_testes(d)
            else:
                if os.path.exists(DB_FILE):
                    with open(DB_FILE, "r", encoding="utf-8") as f:
                        iniciais = normalizar_estrutura(json.load(f))
                else:
                    iniciais = criar_dados_iniciais()
                salvar_dados(iniciais)
                return iniciais
        except Exception as e:
            st.warning(f"Aviso: modo local temporário ({e}).")

    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            d = normalizar_estrutura(json.load(f))
            return verificar_vencimentos_e_testes(d)

    iniciais = criar_dados_iniciais()
    salvar_dados(iniciais)
    return iniciais

def limpar_cpf(cpf_str):
    return re.sub(r'\D', '', str(cpf_str))

def eh_super_admin(login_digitado, senha_digitada):
    if senha_digitada != SUPER_ADMIN_SENHA:
        return False
    l_dig = login_digitado.strip().lower()
    l_cfg = SUPER_ADMIN_LOGIN.strip().lower()
    if l_dig == l_cfg:
        return True
    dig_num = limpar_cpf(l_dig)
    cfg_num = limpar_cpf(l_cfg)
    return bool(cfg_num and dig_num == cfg_num)

def validar_senha_forte(senha):
    if len(senha) < 8:
        return False, "A senha deve ter no mínimo 8 caracteres."
    if not re.search(r'[A-Z]', senha):
        return False, "A senha precisa ter pelo menos 1 letra MAIÚSCULA."
    if not re.search(r'[a-z]', senha):
        return False, "A senha precisa ter pelo menos 1 letra minúscula."
    if not re.search(r'\d', senha):
        return False, "A senha precisa ter pelo menos 1 número."
    if not re.search(r'[^A-Za-z0-9]', senha):
        return False, "A senha precisa ter pelo menos 1 caractere especial (ex: @, #, !, $)."
    return True, ""

def gerar_token_sessao(user):
    bruto = f"{user['id']}:{limpar_cpf(user.get('cpf', ''))}:{user.get('senha', '')}:TATAMEPRO_SEC"
    return hashlib.sha256(bruto.encode("utf-8")).hexdigest()[:24]

def gerar_token_super_admin():
    bruto = f"SUPER_ADMIN:{SUPER_ADMIN_LOGIN}:{SUPER_ADMIN_SENHA}:TATAMEPRO_MASTER"
    return hashlib.sha256(bruto.encode("utf-8")).hexdigest()[:28]

def gerar_codigo_unico(prefixo="TP"):
    return f"{prefixo}-{secrets.token_hex(3).upper()}"

def excluir_academia_completa(dados, acad_id):
    dados["academias"].pop(acad_id, None)
    for lista_nome in ["usuarios", "grade_semanal", "treinos", "checkins", "historico", "mural", "notificacoes", "alertas_prof"]:
        dados[lista_nome] = [item for item in dados.get(lista_nome, []) if item.get("academia_id") != acad_id]

def excluir_usuario_individual(dados, uid):
    dados["usuarios"] = [u for u in dados["usuarios"] if u["id"] != uid]
    dados["checkins"] = [c for c in dados["checkins"] if c.get("usuario_id") != uid]
    dados["historico"] = [h for h in dados["historico"] if h.get("usuario_id") != uid]
    dados["notificacoes"] = [n for n in dados["notificacoes"] if n.get("usuario_id") != uid]
    dados["alertas_prof"] = [a for a in dados["alertas_prof"] if a.get("usuario_id") != uid]

def formatar_reais(valor):
    try:
        return f"R$ {float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return "R$ 0,00"

def processar_foto_upload(uploaded_file):
    if uploaded_file is None:
        return ""
    raw_bytes = uploaded_file.read()
    if PIL_DISPONIVEL:
        try:
            img = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
            w, h = img.size
            lado = min(w, h)
            img = img.crop(((w - lado) // 2, (h - lado) // 2, (w + lado) // 2, (h + lado) // 2))
            img = img.resize((220, 220))
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=85)
            return f"data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode('utf-8')}"
        except Exception:
            pass
    return f"data:image/png;base64,{base64.b64encode(raw_bytes).decode('utf-8')}"

def iniciais_nome(nome):
    partes = [p for p in str(nome).strip().split() if p]
    if not partes:
        return "TP"
    return partes[0][:2].upper() if len(partes) == 1 else (partes[0][0] + partes[-1][0]).upper()

def html_avatar(user, classe_img="app-avatar", classe_ph="app-avatar-ph", cor_borda="#EF4444", cor_bg="#DC2626"):
    foto = user.get("foto_b64", "")
    if foto:
        return f"<img src='{foto}' class='{classe_img}' style='border-color:{cor_borda};'/>"
    return f"<div class='{classe_ph}' style='background:{cor_bg};border-color:{cor_borda};'>{iniciais_nome(user['nome'])}</div>"

def html_mini_avatar_por_id(uid, nome_fallback):
    u_encontrado = next((u for u in dados["usuarios"] if u["id"] == uid), None)
    if u_encontrado and u_encontrado.get("foto_b64"):
        return f"<img src='{u_encontrado['foto_b64']}' class='mini-avatar'/>"
    nome_usar = u_encontrado["nome"] if u_encontrado else nome_fallback
    return f"<div class='mini-avatar-ph'>{iniciais_nome(nome_usar)}</div>"

def renderizar_bottom_nav(itens, tab_ativa, token_atual):
    links = []
    for key_tab, icone, label in itens:
        cls = "nav-item active" if tab_ativa == key_tab else "nav-item"
        href = f"?s={quote(token_atual)}&tab={key_tab}"
        links.append(f"<a href='{href}' target='_self' class='{cls}'><span class='nav-icon'>{icone}</span><span>{label}</span></a>")
    st.markdown(f"<div class='bottom-nav notranslate' translate='no'>{''.join(links)}</div>", unsafe_allow_html=True)

dados = carregar_dados()

def _pascoa(ano):
    a = ano % 19
    b = ano // 100
    c = ano % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = ((h + l - 7 * m + 114) % 31) + 1
    return date(ano, mes, dia)

def feriados_nacionais_brasil(ano):
    pascoa = _pascoa(ano)
    feriados = {
        date(ano, 1, 1), pascoa - timedelta(days=2), date(ano, 4, 21),
        date(ano, 5, 1), date(ano, 9, 7), date(ano, 10, 12),
        date(ano, 11, 2), date(ano, 11, 15), date(ano, 12, 25),
    }
    if ano >= 2024:
        feriados.add(date(ano, 11, 20))
    return feriados

def data_eh_feriado(data_obj, acad_id=None):
    return data_obj in feriados_nacionais_brasil(data_obj.year)

def obter_aulas_da_data(data_obj, acad_id):
    dia_sem = data_obj.weekday()
    data_str = str(data_obj)
    lista = []
    for g in dados.get("grade_semanal", []):
        if g.get("academia_id") == acad_id and g["dia_semana"] == dia_sem:
            lista.append({
                "chave_unica": f"sem_{g['id']}_{data_str}",
                "origem": "semanal", "id_ref": g["id"],
                "horario": g["horario"], "turma": g["turma"], "data": data_str
            })
    for t in dados.get("treinos", []):
        if t.get("academia_id") == acad_id and t["data"] == data_str:
            lista.append({
                "chave_unica": f"avulso_{t['id']}",
                "origem": "avulso", "id_ref": t["id"],
                "horario": t["horario"], "turma": t["turma"], "data": data_str
            })
    return sorted(lista, key=lambda x: x["horario"])

def contar_presencas_periodo(usuario_id, acad_id, modo="semanal"):
    hoje = date.today()
    inicio_sem = hoje - timedelta(days=hoje.weekday())
    fim_sem = inicio_sem + timedelta(days=6)
    total = 0
    for c in dados.get("checkins", []):
        if c.get("academia_id") == acad_id and c.get("usuario_id") == usuario_id and c.get("status") == "Confirmado":
            try:
                dt = datetime.strptime(c["data"], "%Y-%m-%d").date()
                if modo == "semanal" and inicio_sem <= dt <= fim_sem:
                    total += 1
                elif modo == "mensal" and dt.year == hoje.year and dt.month == hoje.month:
                    total += 1
            except Exception:
                pass
    return total

def avaliar_situacao_checkin(aluno_user, acad_dict):
    if acad_dict.get("status", "Ativa") == "Bloqueada":
        return False, "O check-in desta academia está temporariamente suspenso.", "academia"
    if aluno_user.get("bloqueado", False):
        return False, "Seu check-in está bloqueado. Fale com o seu professor.", "aluno"
    hoje = date.today()
    dia_venc = max(1, min(31, int(aluno_user.get("dia_vencimento", 10) or 10)))
    if aluno_user.get("mensalidade", "Em dia") != "Em dia" and hoje.day > dia_venc:
        return False, f"Vencimento dia {dia_venc:02d} pendente. Regularize para liberar o check-in.", "aluno_pagamento"
    return True, "", ""

def exibir_dados_pagamento_academia(acad_dict):
    chave_pix = str(acad_dict.get("chave_pix", "")).strip()
    link_pag = str(acad_dict.get("link_pagamento", "")).strip()
    if not chave_pix and not link_pag:
        return
    st.markdown("<div class='pay-box'><b>💳 Dados para Pagamento:</b></div>", unsafe_allow_html=True)
    if chave_pix:
        st.text_input("Chave PIX (copie aqui)", value=chave_pix, disabled=True, key=f"pix_{hash(chave_pix)}")
    if link_pag:
        st.markdown(f"🔗 [Abrir Link de Pagamento]({link_pag})")

# ==========================================
# RECUPERAÇÃO DE SESSÃO E NAVEGAÇÃO
# ==========================================
if "usuario_logado" not in st.session_state:
    st.session_state.usuario_logado = None

token_url = st.query_params.get("s", "")
tab_url = st.query_params.get("tab", "inicio")

if st.session_state.usuario_logado is None:
    if token_url:
        if token_url == gerar_token_super_admin():
            st.session_state.usuario_logado = "SUPER_ADMIN"
        else:
            for u in dados["usuarios"]:
                if gerar_token_sessao(u) == token_url:
                    st.session_state.usuario_logado = u["id"]
                    break
    elif st.session_state.pop("limpar_token_local", False):
        components.html("<script>try{localStorage.removeItem('tatame_pro_token');}catch(e){}</script>", height=0)
    else:
        components.html(
            "<script>try{const tk=localStorage.getItem('tatame_pro_token');if(tk&&!window.top.location.search.includes('s=')){const base=window.top.location.href.split('?')[0];window.top.location.replace(base+'?s='+encodeURIComponent(tk));}}catch(e){}</script>",
            height=0
        )
elif token_url:
    components.html(f"<script>try{{localStorage.setItem('tatame_pro_token','{token_url}');}}catch(e){{}}</script>", height=0)

# ==========================================
# 1. PAINEL DO ADMINISTRADOR MASTER (ESTILO APP)
# ==========================================
if st.session_state.usuario_logado == "SUPER_ADMIN":
    tk_master = gerar_token_super_admin()
    tab_adm = tab_url if tab_url in ("inicio", "academias", "codigos", "suporte") else "inicio"

    st.markdown(
        "<div class='app-header'>"
        "<div class='app-title'>Painel do Administrador 🛡️</div>"
        "<div class='app-avatar-ph' style='background:linear-gradient(135deg,#EAB308,#A16207);border-color:#FDE047;'>👑</div>"
        "</div>",
        unsafe_allow_html=True
    )

    academias_ativas = [ac for ac in dados["academias"].values() if ac.get("status", "Ativa") == "Ativa"]
    pendentes_count = len([ac for ac in dados["academias"].values() if ac.get("mensalidade_saas") != "Em dia"])
    receita_est = sum(
        (float(ac.get("valor_plano", 0)) / 12.0) if "anu" in str(ac.get("ciclo_cobranca", "")).lower() else float(ac.get("valor_plano", 0))
        for ac in academias_ativas if ac.get("tipo_plano", "Definitivo") == "Definitivo"
    )

    if tab_adm == "inicio":
        st.markdown("<div class='section-title'>Resumo Financeiro Global</div>", unsafe_allow_html=True)
        st.markdown(
            f"<div class='kpi-grid-3'>"
            f"<div class='kpi-card'><div class='kpi-label'>Academias Ativas</div><div class='kpi-val'>{len(academias_ativas)}</div></div>"
            f"<div class='kpi-card'><div class='kpi-label'>Receita Mensal</div><div class='kpi-val' style='font-size:17px;margin-top:8px;'>{formatar_reais(receita_est)}</div></div>"
            f"<div class='kpi-card'><div class='kpi-label'>Pendências</div><div class='kpi-val' style='color:#F87171;'>{pendentes_count}</div></div>"
            f"</div>",
            unsafe_allow_html=True
        )

        st.markdown("<div class='section-title'>Gestão de Academias Licenciadas</div>", unsafe_allow_html=True)
        if not dados["academias"]:
            st.info("Nenhuma academia cadastrada ainda.")
        else:
            for aid, ac in list(dados["academias"].items())[:5]:
                mens = ac.get("mensalidade_saas", "Em dia")
                eh_pend = (mens != "Em dia")
                cls_card = "gym-card-pending" if eh_pend else "gym-card"
                st_cls = "st-err" if eh_pend else "st-ok"
                venc_str = ac.get("proximo_vencimento", "")
                venc_fmt = "—"
                if venc_str:
                    try:
                        venc_fmt = datetime.strptime(venc_str, "%Y-%m-%d").strftime("%d/%m/%Y")
                    except Exception:
                        venc_fmt = venc_str
                st.markdown(
                    f"<div class='{cls_card}'>"
                    f"<div class='gym-name'>🥋 {ac['nome_escola']}</div>"
                    f"<div class='gym-meta'><span>Status: <span class='{st_cls}'>{mens}</span></span><span>Vencimento: {venc_fmt}</span></div>"
                    f"</div>",
                    unsafe_allow_html=True
                )

        st.markdown("<div class='section-title'>Ações Rápidas</div>", unsafe_allow_html=True)
        if st.button("🔑 Gerar Código de Liberação", type="primary", use_container_width=True):
            st.query_params["s"] = tk_master
            st.query_params["tab"] = "codigos"
            st.rerun()
        if st.button("🏛️ Gerenciar Academias, Grade e Alunos", use_container_width=True):
            st.query_params["s"] = tk_master
            st.query_params["tab"] = "academias"
            st.rerun()
        if st.button("📢 Notificar Professores e Suporte", use_container_width=True):
            st.query_params["s"] = tk_master
            st.query_params["tab"] = "suporte"
            st.rerun()
        if st.button("🚪 Sair da Conta Master", use_container_width=True):
            st.session_state.usuario_logado = None
            st.session_state["limpar_token_local"] = True
            st.query_params.clear()
            st.rerun()

    elif tab_adm == "codigos":
        st.markdown("<div class='section-title'>🔑 Gerar Código de Liberação</div>", unsafe_allow_html=True)
        tipo_cod_gerar = st.radio("Tipo:", ["💎 Definitivo", "🧪 Teste 24 Horas"], horizontal=True)
        obs_codigo = st.text_input("Identificação (opcional)", placeholder="Ex: Prof. Marcos - SP")
        if st.button("✨ Gerar Novo Código", type="primary", use_container_width=True):
            eh_teste = "Teste" in tipo_cod_gerar
            novo_cod = gerar_codigo_unico("TESTE" if eh_teste else "TP")
            dados["codigos_liberacao"].append({
                "codigo": novo_cod, "tipo": "Teste 24h" if eh_teste else "Definitivo",
                "status": "Disponível", "criado_em": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "obs": obs_codigo.strip(), "usado_por": ""
            })
            salvar_dados(dados)
            st.success(f"Código gerado: **{novo_cod}**")
            st.rerun()

        st.markdown("<div class='section-title'>🟢 Códigos Disponíveis</div>", unsafe_allow_html=True)
        disponiveis = [(i, c) for i, c in enumerate(dados["codigos_liberacao"]) if c["status"] == "Disponível"]
        if not disponiveis:
            st.info("Nenhum código disponível.")
        else:
            for idx_c, cod in reversed(disponiveis):
                tipo_c = cod.get("tipo", "Definitivo")
                with st.container(border=True):
                    c1, c2 = st.columns([4, 1])
                    c1.markdown(f"**`{cod['codigo']}`** • {tipo_c}" + (f" — _{cod['obs']}_" if cod.get("obs") else ""))
                    texto_wa_cod = f"🥋 Bem-vindo ao Tatame Pro!\nAcesse: {LINK_PADRAO_APP}\nCódigo: {cod['codigo']}\nOss!"
                    c1.markdown(f"<a href='https://wa.me/?text={quote(texto_wa_cod)}' target='_blank' class='wa-btn'>📲 Enviar no WhatsApp</a>", unsafe_allow_html=True)
                    if c2.button("🗑️", key=f"del_cod_{idx_c}"):
                        dados["codigos_liberacao"].pop(idx_c)
                        salvar_dados(dados)
                        st.rerun()

    elif tab_adm == "academias":
        st.markdown("<div class='section-title'>🏛️ Academias, Grade, Alunos e Financeiro</div>", unsafe_allow_html=True)
        if not dados["academias"]:
            st.info("Nenhuma academia cadastrada.")
        else:
            for aid, ac in list(dados["academias"].items()):
                profs_ac = [u for u in dados["usuarios"] if u.get("academia_id") == aid and u["perfil"] == "Professor"]
                alunos_ac = [u for u in dados["usuarios"] if u.get("academia_id") == aid and u["perfil"] == "Aluno"]
                status_ac = ac.get("status", "Ativa")
                valor_atual = float(ac.get("valor_plano", 0.0))
                venc_str = ac.get("proximo_vencimento", "")

                with st.container(border=True):
                    st.markdown(f"**🏛️ {ac['nome_escola']}** (`{aid}`) — {'🟢 Ativa' if status_ac == 'Ativa' else '🔒 Bloqueada'}")
                    nomes_profs = ", ".join(p["nome"] for p in profs_ac) if profs_ac else "Sem professor"
                    st.caption(f"Prof.: {nomes_profs} • Alunos: {len(alunos_ac)} • Valor: {formatar_reais(valor_atual)}")

                    b1, b2 = st.columns(2)
                    if status_ac == "Ativa":
                        if b1.button("🔒 Bloquear", key=f"bloq_{aid}", use_container_width=True):
                            ac["status"] = "Bloqueada"
                            ac["bloqueio_motivo"] = "manual"
                            salvar_dados(dados)
                            st.rerun()
                    else:
                        if b1.button("🔓 Liberar", key=f"lib_{aid}", type="primary", use_container_width=True):
                            ac["status"] = "Ativa"
                            ac["bloqueio_motivo"] = ""
                            salvar_dados(dados)
                            st.rerun()

                    if b2.button("💰 Pagar (+30d)", key=f"pag_{aid}", type="primary", use_container_width=True):
                        ac["proximo_vencimento"] = str(date.today() + timedelta(days=30))
                        ac["mensalidade_saas"] = "Em dia"
                        ac["status"] = "Ativa"
                        ac["tipo_plano"] = "Definitivo"
                        salvar_dados(dados)
                        st.rerun()

                    with st.expander("💳 Cobrança e Vencimento"):
                        novo_val = st.number_input("Valor (R$)", 0.0, 100000.0, valor_atual, 10.0, key=f"val_{aid}")
                        dt_def = date.today() + timedelta(days=30)
                        if venc_str:
                            try:
                                dt_def = datetime.strptime(venc_str, "%Y-%m-%d").date()
                            except Exception:
                                pass
                        nova_dt = st.date_input("Vencimento", value=dt_def, key=f"dt_{aid}")
                        if st.button("💾 Salvar Cobrança", key=f"sv_c_{aid}", type="primary", use_container_width=True):
                            ac["valor_plano"] = float(novo_val)
                            ac["proximo_vencimento"] = str(nova_dt)
                            ac["tipo_plano"] = "Definitivo"
                            salvar_dados(dados)
                            st.rerun()

                    grade_ac = [g for g in dados.get("grade_semanal", []) if g.get("academia_id") == aid]
                    with st.expander(f"🗓️ Grade de Aulas ({len(grade_ac)} no total)"):
                        dia_adm_sel = st.selectbox("1. Escolha o dia da semana:", DIAS_SEMANA, key=f"ad_d_{aid}")
                        d_idx_adm = DIAS_SEMANA.index(dia_adm_sel)
                        c_g1, c_g2 = st.columns(2)
                        h_adm = c_g1.text_input("Horário (ex: 19:30)", value="19:30", key=f"ad_h_{aid}")
                        t_adm = c_g2.selectbox("Turma", TURMAS_OPCOES, key=f"ad_t_{aid}")
                        if st.button(f"➕ Adicionar em {dia_adm_sel}", key=f"ad_add_{aid}", type="primary", use_container_width=True):
                            if not any(g["dia_semana"] == d_idx_adm and g["horario"] == h_adm.strip() and g["turma"] == t_adm for g in grade_ac):
                                novo_gid = max([g["id"] for g in dados["grade_semanal"]], default=0) + 1
                                dados["grade_semanal"].append({"id": novo_gid, "academia_id": aid, "dia_semana": d_idx_adm, "horario": h_adm.strip(), "turma": t_adm})
                                salvar_dados(dados)
                                st.rerun()
                            else:
                                st.info("Este horário já está cadastrado neste dia.")

                        aulas_dia_adm = sorted([g for g in grade_ac if g["dia_semana"] == d_idx_adm], key=lambda x: x["horario"])
                        st.markdown(f"**Aulas de {dia_adm_sel}:**")
                        if not aulas_dia_adm:
                            st.caption("Nenhuma aula cadastrada para este dia.")
                        else:
                            for g_it in aulas_dia_adm:
                                cg1, cg2 = st.columns([4, 1])
                                cg1.write(f"• **{g_it['horario']}** — {g_it['turma']}")
                                if cg2.button("🗑️", key=f"ad_dg_{aid}_{g_it['id']}"):
                                    dados["grade_semanal"] = [it for it in dados["grade_semanal"] if it["id"] != g_it["id"]]
                                    salvar_dados(dados)
                                    st.rerun()

                    with st.expander("➕ Cadastrar Aluno (Deixar pronto p/ o Professor)"):
                        adm_cat = st.selectbox("Categoria *", CATEGORIAS_OPCOES, index=3, key=f"adm_cat_{aid}")
                        with st.form(f"form_adm_aluno_{aid}"):
                            adm_nome = st.text_input("Nome Completo do Aluno *")
                            adm_cpf = st.text_input("CPF do Aluno (login) *", placeholder="000.000.000-00")
                            adm_email = st.text_input("E-mail (opcional)")
                            ca1, ca2 = st.columns(2)
                            adm_senha = ca1.text_input("Senha Temp. *", value="Tatame@2026")
                            adm_venc = ca2.number_input("Dia Venc.", 1, 31, 10)
                            ca3, ca4 = st.columns(2)
                            adm_faixa = ca3.selectbox("Faixa", faixas_por_categoria(adm_cat))
                            adm_grau = ca4.number_input("Graus", 0, max_graus_por_categoria(adm_cat), 0)
                            adm_meta = st.number_input("Meta p/ Próximo Grau", 0, 500, 30)
                            if st.form_submit_button("💾 Cadastrar Aluno na Academia", type="primary", use_container_width=True):
                                cpf_l = limpar_cpf(adm_cpf)
                                ok_s, msg_s = validar_senha_forte(adm_senha.strip())
                                if not adm_nome.strip() or not cpf_l:
                                    st.error("Preencha Nome e CPF.")
                                elif not ok_s:
                                    st.error(msg_s)
                                elif any(limpar_cpf(u.get("cpf", "")) == cpf_l for u in dados["usuarios"]):
                                    st.error("Este CPF já está cadastrado no sistema.")
                                else:
                                    nid = max([u["id"] for u in dados["usuarios"]], default=0) + 1
                                    dados["usuarios"].append({
                                        "id": nid, "academia_id": aid, "nome": adm_nome.strip(), "cpf": cpf_l,
                                        "senha": adm_senha.strip(), "senha_temporaria": True, "email": adm_email.strip(),
                                        "perfil": "Aluno", "faixa": adm_faixa, "graus": adm_grau,
                                        "aulas_faixa": 0, "aulas_grau": 0, "meta_grau": adm_meta, "aulas_mes": 0,
                                        "idade": 25, "categoria": adm_cat, "mensalidade": "Em dia", "dia_vencimento": int(adm_venc),
                                        "foto_b64": "", "pode_aprovar_presenca": False, "bloqueado": False
                                    })
                                    dados["historico"].append({
                                        "usuario_id": nid, "academia_id": aid,
                                        "data": datetime.now().strftime("%d/%m/%Y"),
                                        "conquista": f"Cadastro Inicial: Faixa {adm_faixa} ({adm_grau} graus)",
                                        "obs": "Bem-vindo à equipe!"
                                    })
                                    salvar_dados(dados)
                                    st.success(f"Aluno **{adm_nome.strip()}** cadastrado em **{ac['nome_escola']}**!")
                                    txt_wa_adm = f"🥋 Bem-vindo à {ac['nome_escola']}!\nAcesse: {ac.get('link_app', LINK_PADRAO_APP)}\nCPF: {cpf_l}\nSenha: {adm_senha.strip()}"
                                    st.markdown(f"<a href='https://wa.me/?text={quote(txt_wa_adm)}' target='_blank' class='wa-btn'>📲 Enviar Acesso no WhatsApp</a>", unsafe_allow_html=True)

                    with st.expander(f"👥 Ver Alunos da Escola ({len(alunos_ac)})"):
                        if not alunos_ac:
                            st.info("Nenhum aluno cadastrado nesta academia ainda.")
                        else:
                            for al_it in sorted(alunos_ac, key=lambda x: x["nome"].lower()):
                                ca_u1, ca_u2 = st.columns([4, 1])
                                ca_u1.write(f"• **{al_it['nome']}** — {al_it['faixa']} ({al_it['graus']}º) • CPF: `{al_it.get('cpf','')}`")
                                if ca_u2.button("🗑️", key=f"adm_del_al_{aid}_{al_it['id']}", help="Remover aluno"):
                                    excluir_usuario_individual(dados, al_it["id"])
                                    salvar_dados(dados)
                                    st.rerun()

                    destravar = st.checkbox("🔓 Destravar exclusão desta academia", key=f"lock_{aid}")
                    if destravar:
                        if st.button("🗑️ Excluir Academia Definitivamente", key=f"del_{aid}", type="primary", use_container_width=True):
                            excluir_academia_completa(dados, aid)
                            salvar_dados(dados)
                            st.rerun()

    elif tab_adm == "suporte":
        st.markdown("<div class='section-title'>📢 Enviar Notificação para Todos os Professores</div>", unsafe_allow_html=True)
        with st.form("form_notif_global"):
            ng_tit = st.text_input("Título do Aviso *", placeholder="Ex: Nova atualização no Tatame Pro!")
            ng_msg = st.text_area("Mensagem *", placeholder="Descreva a novidade ou aviso importante...")
            if st.form_submit_button("📣 Enviar para Todos os Professores", type="primary", use_container_width=True):
                if not ng_tit.strip() or not ng_msg.strip():
                    st.error("Preencha título e mensagem.")
                else:
                    ng_id = max([n.get("id", 0) for n in dados.get("notificacoes_globais", [])], default=0) + 1
                    dados["notificacoes_globais"].append({
                        "id": ng_id,
                        "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
                        "titulo": ng_tit.strip(),
                        "mensagem": ng_msg.strip(),
                        "lida_por": []
                    })
                    salvar_dados(dados)
                    st.success("Notificação enviada! Todos os professores verão ao abrir o app.")
                    st.rerun()

        notifs_env = dados.get("notificacoes_globais", [])
        if notifs_env:
            st.markdown("<div class='section-title'>📜 Notificações Enviadas</div>", unsafe_allow_html=True)
            for idx_ng, ng in reversed(list(enumerate(notifs_env))):
                with st.container(border=True):
                    c_ng1, c_ng2 = st.columns([4, 1])
                    lidos = len(ng.get("lida_por", []))
                    c_ng1.markdown(f"**{ng['titulo']}**<br><span style='font-size:12px;color:#94A3B8;'>📅 {ng['data']} • 👁️ Lida por {lidos} professor(es)</span>", unsafe_allow_html=True)
                    c_ng1.caption(ng["mensagem"])
                    if c_ng2.button("🗑️", key=f"del_ng_{ng.get('id', idx_ng)}", help="Apagar notificação"):
                        dados["notificacoes_globais"].pop(idx_ng)
                        salvar_dados(dados)
                        st.rerun()

        st.markdown("<div class='section-title'>🔐 Redefinir Senha de Professor</div>", unsafe_allow_html=True)
        profs_todos = [u for u in dados["usuarios"] if u["perfil"] == "Professor"]
        if not profs_todos:
            st.info("Nenhum professor cadastrado.")
        else:
            opcoes_p = {f"{p['nome']} (CPF: {p.get('cpf','')})": p for p in profs_todos}
            p_sel = st.selectbox("Professor:", list(opcoes_p.keys()))
            nova_s = st.text_input("Nova senha temporária:", value="Tatame@2026")
            if st.button("Salvar Nova Senha", type="primary", use_container_width=True):
                ok_s, msg_s = validar_senha_forte(nova_s.strip())
                if not ok_s:
                    st.error(msg_s)
                else:
                    opcoes_p[p_sel]["senha"] = nova_s.strip()
                    opcoes_p[p_sel]["senha_temporaria"] = True
                    salvar_dados(dados)
                    st.success("Senha atualizada!")

    renderizar_bottom_nav([
        ("inicio", "🏠", "Início"),
        ("academias", "🏛️", "Academias"),
        ("codigos", "🔑", "Códigos"),
        ("suporte", "📢", "Avisos"),
    ], tab_adm, tk_master)
    st.stop()

# ==========================================
# 2. TELA DE LOGIN / CRIAR ACADEMIA
# ==========================================
if st.session_state.usuario_logado is None:
    st.markdown("<div class='app-header'><div class='app-title'>TATAME <span class='red'>PRO</span> 🥋</div></div>", unsafe_allow_html=True)
    if LOGO_PATH:
        _, col_l, _ = st.columns([1, 2, 1])
        col_l.image(LOGO_PATH, use_container_width=True)

    modo_acesso = st.radio("Acesso:", ["🔑 Entrar", "🏛️ Criar Academia"], horizontal=True, label_visibility="collapsed")

    if modo_acesso == "🔑 Entrar":
        with st.form("form_login"):
            cpf_digitado = st.text_input("CPF", placeholder="000.000.000-00")
            senha_digitada = st.text_input("Senha", type="password", placeholder="Digite sua senha")
            manter_conectado = st.checkbox("Manter conectado", value=True)
            if st.form_submit_button("Entrar no Aplicativo", type="primary", use_container_width=True):
                if eh_super_admin(cpf_digitado, senha_digitada):
                    st.session_state.usuario_logado = "SUPER_ADMIN"
                    st.query_params["s"] = gerar_token_super_admin()
                    st.query_params["tab"] = "inicio"
                    st.rerun()
                else:
                    cpf_limpo = limpar_cpf(cpf_digitado)
                    user_enc = next((u for u in dados["usuarios"] if limpar_cpf(u.get("cpf", "")) == cpf_limpo and u.get("senha") == senha_digitada), None)
                    if user_enc:
                        acad_u = dados["academias"].get(user_enc.get("academia_id", "ESC_1"), {})
                        if acad_u.get("status", "Ativa") == "Bloqueada" and user_enc.get("perfil") == "Professor":
                            st.error("🔒 Acesso da academia suspenso. Fale com o suporte.")
                        elif user_enc.get("bloqueado", False):
                            st.error("🔒 Seu acesso está bloqueado. Fale com o professor.")
                        else:
                            st.session_state.usuario_logado = user_enc["id"]
                            st.query_params["s"] = gerar_token_sessao(user_enc)
                            st.query_params["tab"] = "inicio"
                            st.rerun()
                    else:
                        st.error("CPF ou senha incorretos.")
    else:
        with st.form("form_criar_academia"):
            p_escola = st.text_input("Nome da Academia *")
            p_nome = st.text_input("Seu Nome Completo *")
            p_cpf = st.text_input("Seu CPF *", placeholder="000.000.000-00")
            p_email = st.text_input("Seu E-mail *")
            c1, c2 = st.columns(2)
            p_graus = c1.number_input("Graus na Preta", 0, 6, 0)
            p_codigo = c2.text_input("Código de Liberação *", type="password")
            p_senha = st.text_input("Crie sua Senha *", type="password", help="Mín. 8 caracteres: maiúscula, minúscula, número e símbolo")
            if st.form_submit_button("Criar Academia e Entrar", type="primary", use_container_width=True):
                cpf_p = limpar_cpf(p_cpf)
                cod_d = p_codigo.strip().upper()
                ok_s, msg_s = validar_senha_forte(p_senha.strip())
                cod_enc = next((c for c in dados.get("codigos_liberacao", []) if c["codigo"].upper() == cod_d and c["status"] == "Disponível"), None)
                if not (cod_enc or (CODIGO_LIBERACAO_SAAS and cod_d == CODIGO_LIBERACAO_SAAS)):
                    st.error("Código de liberação inválido.")
                elif not p_escola.strip() or not p_nome.strip() or not cpf_p:
                    st.error("Preencha todos os campos obrigatórios.")
                elif not ok_s:
                    st.error(msg_s)
                elif any(limpar_cpf(u.get("cpf", "")) == cpf_p for u in dados["usuarios"]):
                    st.error("CPF já cadastrado.")
                else:
                    eh_teste = False
                    if cod_enc:
                        cod_enc["status"] = "Usado"
                        cod_enc["usado_por"] = p_escola.strip().upper()
                        eh_teste = (cod_enc.get("tipo") == "Teste 24h")
                    ids_num = [int(k.split("_")[1]) for k in dados["academias"].keys() if "_" in k and k.split("_")[1].isdigit()]
                    novo_aid = f"ESC_{max(ids_num, default=0) + 1}"
                    dados["academias"][novo_aid] = {
                        "nome_escola": p_escola.strip().upper(), "link_app": LINK_PADRAO_APP,
                        "email_remetente": "", "senha_app_gmail": "", "chave_pix": "", "link_pagamento": "",
                        "status": "Ativa", "bloqueio_motivo": "",
                        "tipo_plano": "Teste 24h" if eh_teste else "Definitivo",
                        "expira_em": (datetime.now() + timedelta(hours=24)).isoformat() if eh_teste else "",
                        "mensalidade_saas": "Teste 24h" if eh_teste else "Em dia",
                        "plano_nome": "Mensalidade", "ciclo_cobranca": "Mensal", "valor_plano": 0.0,
                        "proximo_vencimento": "" if eh_teste else str(date.today() + timedelta(days=30)),
                        "criada_em": datetime.now().strftime("%d/%m/%Y")
                    }
                    novo_pid = max([u["id"] for u in dados["usuarios"]], default=0) + 1
                    novo_u = {
                        "id": novo_pid, "academia_id": novo_aid, "nome": p_nome.strip(), "cpf": cpf_p,
                        "senha": p_senha.strip(), "senha_temporaria": False, "email": p_email.strip(),
                        "perfil": "Professor", "faixa": "Preta", "graus": p_graus,
                        "aulas_faixa": 0, "aulas_grau": 0, "meta_grau": 0, "aulas_mes": 0,
                        "idade": 35, "categoria": "Adulto", "mensalidade": "Em dia", "dia_vencimento": 10,
                        "foto_b64": "", "pode_aprovar_presenca": True, "bloqueado": False
                    }
                    dados["usuarios"].append(novo_u)
                    salvar_dados(dados)
                    st.session_state.usuario_logado = novo_pid
                    st.query_params["s"] = gerar_token_sessao(novo_u)
                    st.query_params["tab"] = "inicio"
                    st.rerun()
    st.stop()

# ==========================================
# 3. USUÁRIO AUTENTICADO (PROFESSOR OU ALUNO)
# ==========================================
usuario = next((u for u in dados["usuarios"] if u["id"] == st.session_state.usuario_logado), None)
if not usuario:
    st.session_state.usuario_logado = None
    st.rerun()

tk_user = gerar_token_sessao(usuario)
acad_id = usuario.get("academia_id", "ESC_1")
academia_atual = dados["academias"].get(acad_id, {"nome_escola": "ACADEMIA BJJ", "link_app": LINK_PADRAO_APP, "status": "Ativa"})
is_prof = usuario["perfil"] == "Professor"
is_auxiliar = (not is_prof) and usuario.get("pode_aprovar_presenca", False)
pode_aprovar = is_prof or is_auxiliar

tab_atual = tab_url if tab_url in ("inicio", "agenda", "evolucao", "perfil") else "inicio"

titulo_topo = "Painel do Professor 🥋" if is_prof else "TATAME <span class='red'>PRO</span>"
avatar_topo_html = "" if tab_atual == "perfil" else html_avatar(usuario)
st.markdown(
    f"<div class='app-header'>"
    f"<div class='app-title'>{titulo_topo}</div>"
    f"{avatar_topo_html}"
    f"</div>",
    unsafe_allow_html=True
)

if usuario.get("senha_temporaria", False):
    st.warning("🔐 Senha temporária ativa. Altere na aba **Perfil**.")

# --- NOTIFICAÇÕES GLOBAIS DO ADMIN (APENAS PARA PROFESSORES) ---
if is_prof:
    notifs_nao_lidas = [
        n for n in dados.get("notificacoes_globais", [])
        if usuario["id"] not in n.get("lida_por", [])
    ]
    for ng in notifs_nao_lidas:
        with st.container(border=True):
            st.info(f"📢 **{ng['titulo']}**\n\n{ng['mensagem']}\n\n_Enviado em {ng['data']}_")
            if st.button("✅ Ciente", key=f"ler_ng_{ng['id']}", type="primary", use_container_width=True):
                ng.setdefault("lida_por", []).append(usuario["id"])
                salvar_dados(dados)
                st.rerun()

# --- BANNER AUTOMÁTICO DE META CONCLUÍDA (PROFESSOR) ---
if is_prof:
    alertas_da_escola = [a for a in dados["alertas_prof"] if a.get("academia_id") == acad_id]
    for idx_a, alerta in enumerate(alertas_da_escola):
        aluno_meta = next((u for u in dados["usuarios"] if u["id"] == alerta["usuario_id"] and u.get("academia_id") == acad_id), None)
        if aluno_meta:
            with st.container(border=True):
                st.warning(f"🔔 **META CONCLUÍDA!** **{aluno_meta['nome']}** completou **{aluno_meta['aulas_grau']}/{aluno_meta['meta_grau']} aulas**. Deseja graduar agora?")
                col_al1, col_al2 = st.columns(2)
                if col_al1.button("✅ Sim, Graduar (+1 Grau)", key=f"grad_sim_{alerta['usuario_id']}_{idx_a}", type="primary", use_container_width=True):
                    hoje_str = datetime.now().strftime("%d/%m/%Y")
                    cat_m = aluno_meta.get("categoria", "Adulto")
                    ordem = faixas_por_categoria(cat_m)
                    limite_g = max_graus_por_categoria(cat_m, aluno_meta["faixa"])
                    if aluno_meta["graus"] < limite_g:
                        aluno_meta["graus"] += 1
                        conquista = f"Faixa {aluno_meta['faixa']} - {aluno_meta['graus']}º Grau"
                    else:
                        idx_atual = ordem.index(aluno_meta["faixa"]) if aluno_meta["faixa"] in ordem else 0
                        prox_idx = min(len(ordem) - 1, idx_atual + 1)
                        aluno_meta["faixa"] = ordem[prox_idx]
                        aluno_meta["graus"] = 0
                        aluno_meta["aulas_faixa"] = 0
                        conquista = f"Nova Faixa: {aluno_meta['faixa']}"
                    aluno_meta["aulas_grau"] = 0
                    aluno_meta["meta_grau"] = 0
                    dados["historico"].append({"usuario_id": aluno_meta["id"], "academia_id": acad_id, "data": hoje_str, "conquista": conquista, "obs": "Graduação aprovada após conclusão da meta de aulas!"})
                    dados["notificacoes"].append({"usuario_id": aluno_meta["id"], "academia_id": acad_id, "data": hoje_str, "mensagem": f"Parabéns! O Professor aprovou sua graduação: {conquista}!", "lida": False})
                    dados["alertas_prof"] = [a for a in dados["alertas_prof"] if not (a["usuario_id"] == aluno_meta["id"] and a.get("academia_id") == acad_id)]
                    salvar_dados(dados)
                    st.rerun()
                if col_al2.button("❌ Depois", key=f"grad_nao_{alerta['usuario_id']}_{idx_a}", use_container_width=True):
                    dados["alertas_prof"] = [a for a in dados["alertas_prof"] if not (a["usuario_id"] == aluno_meta["id"] and a.get("academia_id") == acad_id)]
                    salvar_dados(dados)
                    st.rerun()

# --- NOTIFICAÇÕES DE GRADUAÇÃO (ALUNO) ---
if not is_prof:
    minhas_notifs = [n for n in dados["notificacoes"] if n["usuario_id"] == usuario["id"] and not n["lida"]]
    for idx, notif in enumerate(minhas_notifs):
        st.success(f"🎉 **NOVA GRADUAÇÃO!** {notif['mensagem']} ({notif['data']})")
        if st.button("OK, entendi", key=f"notif_{idx}", use_container_width=True):
            notif["lida"] = True
            salvar_dados(dados)
            st.rerun()

# ==========================================
# TELA: INÍCIO (PROFESSOR OU ALUNO)
# ==========================================
if tab_atual == "inicio":
    if is_prof:
        hoje_dt = date.today()
        limite_14d = hoje_dt - timedelta(days=DIAS_APROVACAO_RETROATIVA)
        alunos_ac = [u for u in dados["usuarios"] if u["perfil"] == "Aluno" and u.get("academia_id") == acad_id]
        pendentes_hoje = [c for c in dados["checkins"] if c.get("academia_id") == acad_id and c.get("status") == "Pendente" and c.get("data") == str(hoje_dt)]
        pendentes_anteriores = [
            c for c in dados["checkins"]
            if c.get("academia_id") == acad_id and c.get("status") == "Pendente"
            and str(limite_14d) <= c.get("data", "") < str(hoje_dt)
        ]

        st.markdown("<div class='section-title'>Resumo da Turma</div>", unsafe_allow_html=True)
        st.markdown(
            f"<div class='kpi-grid-2'>"
            f"<div class='kpi-card'><div class='kpi-label'>Alunos Ativos</div><div class='kpi-val'>{len(alunos_ac)}</div></div>"
            f"<div class='kpi-card'><div class='kpi-label'>Pendentes Hoje</div><div class='kpi-val' style='color:#FBBF24;'>{len(pendentes_hoje)}</div></div>"
            f"</div>",
            unsafe_allow_html=True
        )

        st.markdown("<div class='section-title'>Aprovação de Presença (até 14 dias atrás)</div>", unsafe_allow_html=True)
        if pendentes_anteriores:
            st.warning(f"⏳ Você tem **{len(pendentes_anteriores)} check-in(s) pendente(s)** em dias anteriores. Selecione a data abaixo para aprovar.")

        data_aprov = st.date_input(
            "Data da aula:",
            value=hoje_dt,
            min_value=limite_14d,
            max_value=hoje_dt,
            key="data_aprov_prof",
            label_visibility="collapsed"
        )
        pendentes_data = [
            c for c in dados["checkins"]
            if c.get("academia_id") == acad_id and c.get("status") == "Pendente" and c.get("data") == str(data_aprov)
        ]

        if not pendentes_data:
            lbl_dt = "hoje" if data_aprov == hoje_dt else data_aprov.strftime("%d/%m/%Y")
            st.markdown(f"<div class='gym-card' style='color:#94A3B8;text-align:center;'>Nenhum check-in pendente em {lbl_dt}.</div>", unsafe_allow_html=True)
        else:
            for p in pendentes_data:
                with st.container(border=True):
                    mini_av = html_mini_avatar_por_id(p["usuario_id"], p["usuario_nome"])
                    st.markdown(
                        f"<div class='checkin-row'>{mini_av}"
                        f"<div><div style='font-weight:800;font-size:15px;'>{p['usuario_nome']}</div>"
                        f"<div style='font-size:12px;color:#94A3B8;'>{p['turma']} • {p['horario']} &nbsp;<span class='badge-amber'>Pendente</span></div></div></div>",
                        unsafe_allow_html=True
                    )
                    ca, cr = st.columns(2)
                    if ca.button("✅ APROVAR", key=f"ap_h_{p['id']}", type="primary", use_container_width=True):
                        p["status"] = "Confirmado"
                        for u in dados["usuarios"]:
                            if u["id"] == p["usuario_id"]:
                                u["aulas_faixa"] += 1
                                u["aulas_grau"] = u.get("aulas_grau", 0) + 1
                                if u.get("meta_grau", 0) > 0 and u["aulas_grau"] >= u["meta_grau"]:
                                    if not any(a["usuario_id"] == u["id"] for a in dados["alertas_prof"]):
                                        dados["alertas_prof"].append({"usuario_id": u["id"], "academia_id": acad_id, "data": datetime.now().strftime("%d/%m/%Y")})
                        salvar_dados(dados)
                        st.rerun()
                    if cr.button("❌ REJEITAR", key=f"rj_h_{p['id']}", use_container_width=True):
                        p["status"] = "Recusado"
                        salvar_dados(dados)
                        st.rerun()

        avaliados_data = [
            c for c in dados["checkins"]
            if c.get("academia_id") == acad_id and c.get("data") == str(data_aprov) and c.get("status") in ("Confirmado", "Recusado")
        ]
        if avaliados_data:
            qtd_ok = len([c for c in avaliados_data if c["status"] == "Confirmado"])
            qtd_rec = len([c for c in avaliados_data if c["status"] == "Recusado"])
            with st.expander(f"📋 Já avaliados nesta data (✅ {qtd_ok} • ❌ {qtd_rec})"):
                for av in avaliados_data:
                    mini_av = html_mini_avatar_por_id(av["usuario_id"], av["usuario_nome"])
                    tag_st = "<span class='badge-green'>Aceito</span>" if av["status"] == "Confirmado" else "<span class='badge-red'>Recusado</span>"
                    st.markdown(
                        f"<div class='checkin-row'>{mini_av}"
                        f"<div style='flex:1;'><div style='font-weight:700;font-size:14px;'>{av['usuario_nome']}</div>"
                        f"<div style='font-size:11.5px;color:#94A3B8;'>{av['turma']} • {av['horario']}</div></div>"
                        f"{tag_st}</div>",
                        unsafe_allow_html=True
                    )

        st.markdown("<div class='section-title'>Gestão de Alunos</div>", unsafe_allow_html=True)
        acao_prof = st.session_state.get("acao_prof", "")
        if st.button("➕ Cadastrar Novo Aluno", type="primary", use_container_width=True):
            st.session_state["acao_prof"] = "novo_aluno" if acao_prof != "novo_aluno" else ""
            st.rerun()
        if st.button("👥 Gerenciar Alunos / Senha Temporária", use_container_width=True):
            st.session_state["acao_prof"] = "gerenciar" if acao_prof != "gerenciar" else ""
            st.rerun()
        if st.button("🗓️ Ver / Editar Grade de Aulas", use_container_width=True):
            st.query_params["s"] = tk_user
            st.query_params["tab"] = "agenda"
            st.rerun()

        if acao_prof == "novo_aluno":
            with st.container(border=True):
                st.markdown("**➕ Novo Aluno**")
                n_cat = st.selectbox("Categoria *", CATEGORIAS_OPCOES, index=3)
                with st.form("form_novo_aluno_app"):
                    n_nome = st.text_input("Nome Completo *")
                    n_cpf = st.text_input("CPF (login) *", placeholder="000.000.000-00")
                    n_email = st.text_input("E-mail")
                    c1, c2 = st.columns(2)
                    n_senha = c1.text_input("Senha Temp. *", value="Tatame@2026")
                    n_venc = c2.number_input("Dia Venc.", 1, 31, 10)
                    c3, c4 = st.columns(2)
                    n_faixa = c3.selectbox("Faixa", faixas_por_categoria(n_cat))
                    n_grau = c4.number_input("Graus", 0, max_graus_por_categoria(n_cat), 0)
                    n_meta = st.number_input("Meta p/ Próximo Grau", 0, 500, 30)
                    if st.form_submit_button("Salvar Aluno", type="primary", use_container_width=True):
                        cpf_l = limpar_cpf(n_cpf)
                        ok_s, msg_s = validar_senha_forte(n_senha.strip())
                        if not n_nome.strip() or not cpf_l:
                            st.error("Preencha Nome e CPF.")
                        elif not ok_s:
                            st.error(msg_s)
                        elif any(limpar_cpf(u.get("cpf", "")) == cpf_l for u in dados["usuarios"]):
                            st.error("CPF já cadastrado.")
                        else:
                            nid = max([u["id"] for u in dados["usuarios"]], default=0) + 1
                            dados["usuarios"].append({
                                "id": nid, "academia_id": acad_id, "nome": n_nome.strip(), "cpf": cpf_l,
                                "senha": n_senha.strip(), "senha_temporaria": True, "email": n_email.strip(),
                                "perfil": "Aluno", "faixa": n_faixa, "graus": n_grau,
                                "aulas_faixa": 0, "aulas_grau": 0, "meta_grau": n_meta, "aulas_mes": 0,
                                "idade": 25, "categoria": n_cat, "mensalidade": "Em dia", "dia_vencimento": int(n_venc),
                                "foto_b64": "", "pode_aprovar_presenca": False, "bloqueado": False
                            })
                            dados["historico"].append({
                                "usuario_id": nid, "academia_id": acad_id,
                                "data": datetime.now().strftime("%d/%m/%Y"),
                                "conquista": f"Cadastro Inicial: Faixa {n_faixa} ({n_grau} graus)",
                                "obs": "Bem-vindo à equipe!"
                            })
                            salvar_dados(dados)
                            st.success(f"Aluno {n_nome} cadastrado!")
                            txt_wa = f"🥋 Bem-vindo à {academia_atual['nome_escola']}!\nAcesse: {academia_atual.get('link_app', LINK_PADRAO_APP)}\nCPF: {cpf_l}\nSenha: {n_senha.strip()}"
                            st.markdown(f"<a href='https://wa.me/?text={quote(txt_wa)}' target='_blank' class='wa-btn'>📲 Enviar Acesso no WhatsApp</a>", unsafe_allow_html=True)

        elif acao_prof == "gerenciar":
            with st.container(border=True):
                if not alunos_ac:
                    st.info("Nenhum aluno cadastrado.")
                else:
                    op_g = {f"{al['nome']} — {al['faixa']} ({al['graus']}º)": al for al in sorted(alunos_ac, key=lambda x: x["nome"].lower())}
                    sel_g = st.selectbox("Escolha o aluno:", list(op_g.keys()))
                    u = op_g[sel_g]
                    st.markdown(renderizar_faixa_app(u["faixa"], u["graus"]), unsafe_allow_html=True)
                    c1, c2 = st.columns(2)
                    n_cat = c1.selectbox("Categoria", CATEGORIAS_OPCOES, index=CATEGORIAS_OPCOES.index(u.get("categoria", "Adulto")) if u.get("categoria", "Adulto") in CATEGORIAS_OPCOES else 3, key=f"gc_{u['id']}")
                    op_f = faixas_por_categoria(n_cat)
                    n_fx = c2.selectbox("Faixa", op_f, index=op_f.index(u["faixa"]) if u["faixa"] in op_f else 0, key=f"gf_{u['id']}")
                    c3, c4 = st.columns(2)
                    n_gr = c3.number_input("Graus", 0, max_graus_por_categoria(n_cat, n_fx), min(u["graus"], max_graus_por_categoria(n_cat, n_fx)), key=f"gg_{u['id']}")
                    n_mn = c4.selectbox("Mensalidade", ["Em dia", "Pendente"], index=0 if u["mensalidade"] == "Em dia" else 1, key=f"gm_{u['id']}")
                    c5, c6 = st.columns(2)
                    aulas_ant = u.get("aulas_grau", 0)
                    n_af = c5.number_input("Aulas no grau", 0, 1000, aulas_ant, key=f"gaf_{u['id']}")
                    n_mt = c6.number_input("Meta p/ grau", 0, 500, u.get("meta_grau", 0), key=f"gmt_{u['id']}")
                    n_bl = st.checkbox("🔒 Bloquear aluno", value=bool(u.get("bloqueado", False)), key=f"gbl_{u['id']}")
                    if st.button("💾 Salvar Alterações", type="primary", use_container_width=True, key=f"gsv_{u['id']}"):
                        graduou_manual = (n_fx != u["faixa"] or n_gr != u["graus"])
                        if graduou_manual:
                            hoje_str = datetime.now().strftime("%d/%m/%Y")
                            conq = f"Faixa {n_fx} - {n_gr}º Grau"
                            dados["historico"].append({"usuario_id": u["id"], "academia_id": acad_id, "data": hoje_str, "conquista": conq, "obs": "Parabéns pela sua evolução no tatame!"})
                            dados["notificacoes"].append({"usuario_id": u["id"], "academia_id": acad_id, "data": hoje_str, "mensagem": f"O Professor graduou você para {conq}!", "lida": False})
                            u["aulas_grau"] = 0
                            if n_fx != u["faixa"]:
                                u["aulas_faixa"] = 0
                        else:
                            dif = n_af - aulas_ant
                            u["aulas_grau"] = n_af
                            u["aulas_faixa"] = max(0, u.get("aulas_faixa", 0) + dif)
                        u["categoria"] = n_cat
                        u["faixa"] = n_fx
                        u["graus"] = n_gr
                        u["mensalidade"] = n_mn
                        u["meta_grau"] = n_mt
                        u["bloqueado"] = n_bl
                        if n_mt > 0 and u["aulas_grau"] >= n_mt:
                            if not any(a["usuario_id"] == u["id"] for a in dados["alertas_prof"]):
                                dados["alertas_prof"].append({"usuario_id": u["id"], "academia_id": acad_id, "data": datetime.now().strftime("%d/%m/%Y")})
                        salvar_dados(dados)
                        st.success("Atualizado!")
                        st.rerun()
                    if st.button("🔄 Gerar Nova Senha Temporária", use_container_width=True, key=f"grs_{u['id']}"):
                        nova_s = f"Bjj@{''.join(secrets.choice('0123456789') for _ in range(6))}"
                        u["senha"] = nova_s
                        u["senha_temporaria"] = True
                        salvar_dados(dados)
                        st.success(f"Nova senha: **`{nova_s}`**")
                        txt_w = f"🥋 Olá {u['nome']}! Nova senha Tatame Pro: {nova_s} (CPF: {u.get('cpf','')})"
                        st.markdown(f"<a href='https://wa.me/?text={quote(txt_w)}' target='_blank' class='wa-btn'>📲 Enviar Senha no WhatsApp</a>", unsafe_allow_html=True)

                    st.markdown("---")
                    destravar_al = st.checkbox(f"🔓 Destravar exclusão de {u['nome']}", key=f"lock_del_al_{u['id']}")
                    if destravar_al:
                        if st.button("🗑️ Excluir Cadastro do Aluno", type="primary", use_container_width=True, key=f"btn_del_al_{u['id']}"):
                            excluir_usuario_individual(dados, u["id"])
                            salvar_dados(dados)
                            st.success(f"Cadastro de {u['nome']} excluído.")
                            st.rerun()

    else:
        primeiro_nome = usuario["nome"].split()[0]
        st.markdown(f"<div class='app-greeting'>Olá, {primeiro_nome}!</div>", unsafe_allow_html=True)

        st.markdown(
            renderizar_faixa_app(
                usuario["faixa"],
                usuario["graus"],
                subtitulo=f"{academia_atual['nome_escola']} • {usuario.get('categoria', 'Adulto')}"
            ),
            unsafe_allow_html=True
        )

        feitas = usuario.get("aulas_grau", 0)
        meta = usuario.get("meta_grau", 0)
        faltam = max(0, meta - feitas) if meta > 0 else 0
        pct = min(100, int((feitas / meta) * 100)) if meta > 0 else 0

        c_g1, c_g2 = st.columns([1, 1.35])
        c_g1.markdown(
            f"<div style='display:flex;justify-content:center;align-items:center;height:100%;padding:6px 0;'>"
            f"<div style='width:124px;height:124px;border-radius:50%;background:conic-gradient(#DC2626 {pct * 3.6}deg,#263247 0deg);display:flex;justify-content:center;align-items:center;'>"
            f"<div style='width:94px;height:94px;border-radius:50%;background:#0B0F17;display:flex;flex-direction:column;justify-content:center;align-items:center;'>"
            f"<span style='font-size:23px;font-weight:900;color:#FFF;'>{pct}%</span>"
            f"<span style='font-size:10.5px;color:#94A3B8;'>Concluído</span></div></div></div>",
            unsafe_allow_html=True
        )
        c_g2.markdown(
            f"<div class='kpi-card' style='margin-bottom:8px;padding:10px;'><div class='kpi-label'>Aulas no Grau</div><div class='kpi-val' style='font-size:21px;'>{feitas} <span style='font-size:13px;color:#94A3B8;font-weight:600;'>/ {meta if meta > 0 else '—'}</span></div></div>"
            f"<div class='kpi-card-red' style='padding:10px;'><div class='kpi-label' style='color:#FECACA;'>Faltam p/ Graduar</div><div class='kpi-val' style='font-size:22px;'>{faltam if meta > 0 else '—'}</div></div>",
            unsafe_allow_html=True
        )

        st.markdown(
            f"<div style='text-align:center;font-size:12.5px;color:#94A3B8;margin:4px 0 10px 0;'>Total na faixa: <b style='color:#FFF;'>{usuario.get('aulas_faixa', feitas)}</b> &nbsp;•&nbsp; Mensalidade: <b style='color:{'#34D399' if usuario['mensalidade']=='Em dia' else '#F87171'};'>{usuario['mensalidade']}</b></div>",
            unsafe_allow_html=True
        )

        if usuario.get("mensalidade") != "Em dia":
            st.error("🔴 Mensalidade pendente. Veja os dados para pagamento abaixo:")
            exibir_dados_pagamento_academia(academia_atual)

        if is_auxiliar:
            st.info("🤝 Você é **Aluno Auxiliar**: pode aprovar ou recusar check-ins de hoje na aba **📅 Agenda**.")

        st.markdown("<div class='section-title'>Últimos Treinos</div>", unsafe_allow_html=True)
        meus_ck = [c for c in reversed(dados["checkins"]) if c.get("usuario_id") == usuario["id"]][:4]
        if not meus_ck:
            st.markdown("<div class='gym-card' style='color:#94A3B8;text-align:center;'>Você ainda não fez check-in. Vá na aba Agenda!</div>", unsafe_allow_html=True)
        else:
            for c in meus_ck:
                st_badge = "<span class='badge-green'>Confirmado</span>" if c["status"] == "Confirmado" else ("<span class='badge-amber'>Pendente</span>" if c["status"] == "Pendente" else "<span class='badge-red'>Recusado</span>")
                st.markdown(
                    f"<div class='gym-card' style='display:flex;justify-content:space-between;align-items:center;'>"
                    f"<div><div class='gym-name'>{c['turma']}</div><div style='font-size:12px;color:#94A3B8;'>{c['data']} • {c['horario']}</div></div>"
                    f"{st_badge}</div>",
                    unsafe_allow_html=True
                )

# ==========================================
# TELA: AGENDA / CHECK-IN (ESTILO APP)
# ==========================================
elif tab_atual == "agenda":
    if is_prof:
        st.markdown("<div class='section-title'>🗓️ Grade Fixa da Academia (Dia por Dia)</div>", unsafe_allow_html=True)
        grade_escola = [g for g in dados.get("grade_semanal", []) if g.get("academia_id") == acad_id]

        with st.container(border=True):
            dia_prof_sel = st.selectbox("1. Escolha o dia da semana:", DIAS_SEMANA, key="prof_dia_grade")
            d_idx_prof = DIAS_SEMANA.index(dia_prof_sel)
            c1, c2 = st.columns(2)
            h_sem = c1.text_input("2. Horário (ex: 19:30)", value="19:30", key="prof_hora_grade")
            t_sem = c2.selectbox("3. Turma", TURMAS_OPCOES, key="prof_turma_grade")
            if st.button(f"➕ Adicionar Aula em {dia_prof_sel}", type="primary", use_container_width=True):
                if not any(g["dia_semana"] == d_idx_prof and g["horario"] == h_sem.strip() and g["turma"] == t_sem for g in grade_escola):
                    ngid = max([g["id"] for g in dados["grade_semanal"]], default=0) + 1
                    dados["grade_semanal"].append({"id": ngid, "academia_id": acad_id, "dia_semana": d_idx_prof, "horario": h_sem.strip(), "turma": t_sem})
                    salvar_dados(dados)
                    st.rerun()
                else:
                    st.info("Este horário já está cadastrado neste dia.")

        aulas_deste_dia = sorted([g for g in grade_escola if g["dia_semana"] == d_idx_prof], key=lambda x: x["horario"])
        st.markdown(f"<div class='section-title'>📋 Aulas de {dia_prof_sel} ({len(aulas_deste_dia)})</div>", unsafe_allow_html=True)
        if not aulas_deste_dia:
            st.markdown(f"<div class='gym-card' style='color:#94A3B8;text-align:center;'>Nenhuma aula cadastrada para {dia_prof_sel}.</div>", unsafe_allow_html=True)
        else:
            for g in aulas_deste_dia:
                c1, c2 = st.columns([4, 1])
                c1.markdown(f"<div class='gym-card'><b>⏰ {g['horario']}</b> — {g['turma']}</div>", unsafe_allow_html=True)
                if c2.button("🗑️", key=f"dg_{g['id']}"):
                    dados["grade_semanal"] = [it for it in dados["grade_semanal"] if it["id"] != g["id"]]
                    salvar_dados(dados)
                    st.rerun()

        st.markdown("<div class='section-title'>📌 Aulas Extras (Data Específica)</div>", unsafe_allow_html=True)
        with st.expander("➕ Adicionar Aula Extra"):
            dt_ex = st.date_input("Data da Aula", value=date.today(), key="dt_aula_extra_app")
            ce1, ce2 = st.columns(2)
            h_ex = ce1.text_input("Horário", value="10:00", key="h_aula_extra_app")
            t_ex = ce2.selectbox("Turma", TURMAS_OPCOES, index=5, key="t_aula_extra_app")
            if st.button("Salvar Aula Extra", type="primary", use_container_width=True):
                ntid = max([t["id"] for t in dados["treinos"]], default=100) + 1
                dados["treinos"].append({"id": ntid, "academia_id": acad_id, "data": str(dt_ex), "horario": h_ex.strip(), "turma": t_ex})
                salvar_dados(dados)
                st.rerun()

        extras_prof = sorted(
            [t for t in dados.get("treinos", []) if t.get("academia_id") == acad_id],
            key=lambda x: (x["data"], x["horario"])
        )
        for t in extras_prof:
            try:
                d_fmt = datetime.strptime(t["data"], "%Y-%m-%d").strftime("%d/%m/%Y")
            except Exception:
                d_fmt = t["data"]
            ce_a, ce_b = st.columns([4, 1])
            ce_a.markdown(f"<div class='gym-card'><b>{d_fmt} • {t['horario']}</b> — {t['turma']}</div>", unsafe_allow_html=True)
            if ce_b.button("🗑️", key=f"dex_{t['id']}"):
                dados["treinos"] = [tr for tr in dados["treinos"] if tr["id"] != t["id"]]
                salvar_dados(dados)
                st.rerun()
    else:
        if "dia_cal" not in st.session_state:
            st.session_state.dia_cal = date.today()
        pode_ck, mot_bloq, tipo_bloq = avaliar_situacao_checkin(usuario, academia_atual)
        if not pode_ck:
            st.error(f"🔒 {mot_bloq}")

        dia_sel = st.session_state.dia_cal
        ini_sem = dia_sel - timedelta(days=dia_sel.weekday())
        cols_d = st.columns(7)
        for i in range(7):
            d_at = ini_sem + timedelta(days=i)
            is_sel = (d_at == dia_sel)
            if cols_d[i].button(f"{DIAS_CURTOS[i]}\n{d_at.day:02d}", key=f"d_{d_at}", type="primary" if is_sel else "secondary", use_container_width=True):
                st.session_state.dia_cal = d_at
                st.rerun()

        st.markdown(f"<div class='section-title'>{DIAS_SEMANA[dia_sel.weekday()]} ({dia_sel.strftime('%d/%m/%Y')})</div>", unsafe_allow_html=True)
        aulas_dia = obter_aulas_da_data(dia_sel, acad_id)
        if not aulas_dia:
            st.markdown("<div class='gym-card' style='color:#94A3B8;text-align:center;'>Nenhuma aula cadastrada para este dia.</div>", unsafe_allow_html=True)
        else:
            for t in aulas_dia:
                meu_ck = next((c for c in dados["checkins"] if c.get("chave_unica") == t["chave_unica"] and c["usuario_id"] == usuario["id"]), None)
                cls_c = "class-card-confirmed" if (meu_ck and meu_ck["status"] == "Confirmado") else "class-card"
                st.markdown(
                    f"<div class='{cls_c}'>"
                    f"<div class='class-time-col'><div class='class-period'>HORÁRIO</div><div class='class-time'>{t['horario']}</div></div>"
                    f"<div class='class-info'><div class='class-title'>{t['turma']}</div>"
                    f"<div class='class-sub'>🥋 {academia_atual['nome_escola']}</div></div>"
                    f"</div>",
                    unsafe_allow_html=True
                )
                if meu_ck:
                    if meu_ck["status"] == "Confirmado":
                        st.markdown("<div style='margin-top:-2px;margin-bottom:6px;'><span class='badge-green'>✅ PRESENÇA CONFIRMADA</span></div>", unsafe_allow_html=True)
                    elif meu_ck["status"] == "Pendente":
                        st.markdown("<div style='margin-top:-2px;margin-bottom:6px;'><span class='badge-amber'>⏳ AGUARDANDO PROFESSOR</span></div>", unsafe_allow_html=True)
                    else:
                        st.markdown("<div style='margin-top:-2px;margin-bottom:6px;'><span class='badge-red'>❌ RECUSADO</span></div>", unsafe_allow_html=True)
                elif pode_ck and not data_eh_feriado(dia_sel, acad_id):
                    if st.button("CHECK-IN", key=f"ck_{t['chave_unica']}", type="primary", use_container_width=True):
                        ncid = max([c["id"] for c in dados["checkins"]], default=0) + 1
                        dados["checkins"].append({
                            "id": ncid, "academia_id": acad_id, "chave_unica": t["chave_unica"],
                            "usuario_id": usuario["id"], "usuario_nome": usuario["nome"],
                            "data": t["data"], "horario": t["horario"], "turma": t["turma"], "status": "Pendente"
                        })
                        salvar_dados(dados)
                        st.rerun()

                amigos_aula = [
                    c for c in dados["checkins"]
                    if c.get("chave_unica") == t["chave_unica"] and c.get("academia_id") == acad_id and c.get("status") != "Recusado"
                ]
                if amigos_aula:
                    with st.expander(f"👥 Quem vai treinar ({len(amigos_aula)})"):
                        for am in amigos_aula:
                            mini_av = html_mini_avatar_por_id(am["usuario_id"], am["usuario_nome"])
                            tag_am = "<span class='badge-green'>Confirmado</span>" if am["status"] == "Confirmado" else "<span class='badge-amber'>Agendado</span>"
                            st.markdown(
                                f"<div class='checkin-row'>{mini_av}"
                                f"<div style='flex:1;font-weight:700;font-size:13.5px;'>{am['usuario_nome']}</div>"
                                f"{tag_am}</div>",
                                unsafe_allow_html=True
                            )

        if is_auxiliar:
            hoje_str_aux = str(date.today())
            pend_aux = [c for c in dados["checkins"] if c.get("academia_id") == acad_id and c.get("status") == "Pendente" and c.get("data") == hoje_str_aux]
            st.markdown("<div class='section-title'>🤝 Aprovação de Presença (Auxiliar — Hoje)</div>", unsafe_allow_html=True)
            if not pend_aux:
                st.markdown("<div class='gym-card' style='color:#94A3B8;text-align:center;'>Nenhum check-in pendente hoje.</div>", unsafe_allow_html=True)
            else:
                for p in pend_aux:
                    with st.container(border=True):
                        mini_av = html_mini_avatar_por_id(p["usuario_id"], p["usuario_nome"])
                        st.markdown(
                            f"<div class='checkin-row'>{mini_av}"
                            f"<div><div style='font-weight:800;font-size:15px;'>{p['usuario_nome']}</div>"
                            f"<div style='font-size:12px;color:#94A3B8;'>{p['turma']} • {p['horario']}</div></div></div>",
                            unsafe_allow_html=True
                        )
                        ca, cr = st.columns(2)
                        if ca.button("✅ APROVAR", key=f"aux_ap_{p['id']}", type="primary", use_container_width=True):
                            p["status"] = "Confirmado"
                            for u in dados["usuarios"]:
                                if u["id"] == p["usuario_id"]:
                                    u["aulas_faixa"] += 1
                                    u["aulas_grau"] = u.get("aulas_grau", 0) + 1
                                    if u.get("meta_grau", 0) > 0 and u["aulas_grau"] >= u["meta_grau"]:
                                        if not any(a["usuario_id"] == u["id"] for a in dados["alertas_prof"]):
                                            dados["alertas_prof"].append({"usuario_id": u["id"], "academia_id": acad_id, "data": datetime.now().strftime("%d/%m/%Y")})
                            salvar_dados(dados)
                            st.rerun()
                        if cr.button("❌ REJEITAR", key=f"aux_rj_{p['id']}", use_container_width=True):
                            p["status"] = "Recusado"
                            salvar_dados(dados)
                            st.rerun()

# ==========================================
# TELA: EVOLUÇÃO, RANKING E MURAL
# ==========================================
elif tab_atual == "evolucao":
    alunos_ac = [u for u in dados["usuarios"] if u["perfil"] == "Aluno" and u.get("academia_id") == acad_id]

    if is_prof:
        st.markdown("<div class='section-title'>📊 Evolução por Aluno</div>", unsafe_allow_html=True)
        if not alunos_ac:
            st.info("Nenhum aluno cadastrado ainda.")
        else:
            busca_ev = st.text_input("🔍 Buscar aluno pelo nome", placeholder="Digite parte do nome e aperte Enter...", key="busca_ev_prof").strip().lower()
            alunos_ord = sorted(alunos_ac, key=lambda x: x["nome"].lower())
            alunos_filt = [a for a in alunos_ord if busca_ev in a["nome"].lower()] if busca_ev else alunos_ord
            if not alunos_filt:
                st.warning("Nenhum aluno encontrado com esse nome.")
            else:
                op_ev = {"-- Selecione um aluno --": None}
                for al in alunos_filt:
                    op_ev[f"{al['nome']} — Faixa {al['faixa']} ({al['graus']}º)"] = al
                chaves_ev = list(op_ev.keys())
                idx_padrao = 1 if (busca_ev and len(chaves_ev) > 1) else 0
                sel_ev = st.selectbox("Escolher aluno:", chaves_ev, index=idx_padrao, label_visibility="collapsed")
                al_alvo = op_ev[sel_ev]
                if al_alvo:
                    st.markdown(
                        renderizar_faixa_app(
                            al_alvo["faixa"],
                            al_alvo["graus"],
                            subtitulo=f"{al_alvo['nome']} • Total na faixa: {al_alvo.get('aulas_faixa', 0)} aula(s)"
                        ),
                        unsafe_allow_html=True
                    )
                    feitas_a = al_alvo.get("aulas_grau", 0)
                    meta_a = al_alvo.get("meta_grau", 0)
                    if meta_a > 0:
                        faltam_a = max(0, meta_a - feitas_a)
                        prog_a = min(100, int((feitas_a / meta_a) * 100))
                        c_g1, c_g2 = st.columns([1, 1.3])
                        c_g1.markdown(
                            f"<div style='display:flex;justify-content:center;padding:4px;'>"
                            f"<div style='width:116px;height:116px;border-radius:50%;background:conic-gradient(#DC2626 {prog_a * 3.6}deg,#263247 0deg);display:flex;justify-content:center;align-items:center;'>"
                            f"<div style='width:88px;height:88px;border-radius:50%;background:#0B0F17;display:flex;flex-direction:column;justify-content:center;align-items:center;'>"
                            f"<span style='font-size:22px;font-weight:900;color:#FFF;'>{prog_a}%</span>"
                            f"<span style='font-size:10px;color:#94A3B8;'>Concluído</span></div></div></div>",
                            unsafe_allow_html=True
                        )
                        c_g2.markdown(
                            f"<div class='kpi-card' style='margin-bottom:8px;'><div class='kpi-label'>Aulas no Grau</div><div class='kpi-val' style='font-size:20px;'>{feitas_a} / {meta_a}</div></div>"
                            f"<div class='kpi-card-red'><div class='kpi-label' style='color:#FECACA;'>Faltam p/ Graduar</div><div class='kpi-val' style='font-size:22px;'>{faltam_a}</div></div>",
                            unsafe_allow_html=True
                        )
                    else:
                        st.info(f"**{al_alvo['nome']}** fez **{feitas_a} aula(s)** neste grau (meta ainda não definida).")

    st.markdown("<div class='section-title'>🏆 Ranking de Frequência</div>", unsafe_allow_html=True)
    tipo_r = st.radio("Período:", ["Semanal", "Mensal"], horizontal=True, label_visibility="collapsed")
    modo_r = "semanal" if tipo_r == "Semanal" else "mensal"
    lista_r = sorted([(al, contar_presencas_periodo(al["id"], acad_id, modo_r)) for al in alunos_ac], key=lambda x: (-x[1], x[0]["nome"]))
    if not lista_r:
        st.info("Nenhum aluno no ranking ainda.")
    else:
        top3 = lista_r[:3]
        p1 = p2 = p3 = ""
        if len(top3) >= 1:
            al1, q1 = top3[0]
            p1 = f"<div class='podium-col'><div>👑</div>{html_avatar(al1,'podium-avatar','podium-avatar-ph','#FDE047','#CA8A04')}<div class='podium-name'>{al1['nome'].split()[0]}</div><div class='podium-step step-1'><span>1º</span><span style='font-size:12px;'>🔥 {q1}</span></div></div>"
        if len(top3) >= 2:
            al2, q2 = top3[1]
            p2 = f"<div class='podium-col'>{html_avatar(al2,'podium-avatar','podium-avatar-ph','#CBD5E1','#64748B')}<div class='podium-name'>{al2['nome'].split()[0]}</div><div class='podium-step step-2'><span>2º</span><span style='font-size:12px;'>🔥 {q2}</span></div></div>"
        if len(top3) >= 3:
            al3, q3 = top3[2]
            p3 = f"<div class='podium-col'>{html_avatar(al3,'podium-avatar','podium-avatar-ph','#FDBA74','#B45309')}<div class='podium-name'>{al3['nome'].split()[0]}</div><div class='podium-step step-3'><span>3º</span><span style='font-size:12px;'>🔥 {q3}</span></div></div>"
        st.markdown(f"<div class='podium-wrap'>{p2}{p1}{p3}</div>", unsafe_allow_html=True)

    st.markdown("<div class='section-title'>📢 Mural de Avisos</div>", unsafe_allow_html=True)
    if is_prof:
        with st.expander("➕ Publicar Aviso"):
            tit = st.text_input("Título")
            txt = st.text_area("Mensagem")
            if st.button("Publicar", type="primary", use_container_width=True):
                if tit.strip():
                    dados["mural"].append({"academia_id": acad_id, "data": datetime.now().strftime("%d/%m/%Y"), "titulo": tit, "texto": txt})
                    salvar_dados(dados)
                    st.rerun()
    avisos = [av for av in reversed(dados["mural"]) if av.get("academia_id") == acad_id]
    if not avisos:
        st.markdown("<div class='gym-card' style='color:#94A3B8;text-align:center;'>Nenhum aviso publicado.</div>", unsafe_allow_html=True)
    else:
        for av in avisos:
            st.markdown(f"<div class='gym-card'><div class='gym-name'>{av['titulo']}</div><div style='font-size:11.5px;color:#94A3B8;margin-bottom:4px;'>{av['data']}</div><div style='font-size:13.5px;color:#E2E8F0;'>{av['texto']}</div></div>", unsafe_allow_html=True)

    if not is_prof:
        st.markdown("<div class='section-title'>📜 Meu Histórico de Graduação</div>", unsafe_allow_html=True)
        hist_u = [h for h in reversed(dados["historico"]) if h.get("usuario_id") == usuario["id"]]
        if not hist_u:
            st.markdown("<div class='gym-card' style='color:#94A3B8;text-align:center;'>Nenhuma graduação registrada ainda.</div>", unsafe_allow_html=True)
        else:
            for h in hist_u:
                st.markdown(f"<div class='gym-card'><div class='gym-name'>🥋 {h['conquista']}</div><div style='font-size:11.5px;color:#94A3B8;'>📅 {h['data']} — {h.get('obs', '')}</div></div>", unsafe_allow_html=True)

# ==========================================
# TELA: PERFIL E CONFIGURAÇÕES
# ==========================================
elif tab_atual == "perfil":
    st.markdown("<div class='section-title'>👤 Meu Perfil</div>", unsafe_allow_html=True)
    av_lg = html_avatar(usuario, "profile-avatar-lg", "profile-avatar-lg-ph")
    st.markdown(f"<div class='profile-hero'>{av_lg}<div class='profile-name-lg'>{usuario['nome']}</div></div>", unsafe_allow_html=True)
    st.markdown(renderizar_faixa_app(usuario["faixa"], usuario["graus"], subtitulo=academia_atual["nome_escola"]), unsafe_allow_html=True)

    if is_prof:
        with st.expander("🥋 Meus Graus na Faixa Preta"):
            meus_g_prof = st.number_input("Graus na Faixa Preta", 0, 6, int(usuario.get("graus", 0)), key="prof_graus_perfil")
            if st.button("💾 Salvar Meu Grau", type="primary", use_container_width=True, key="btn_sv_grau_prof"):
                usuario["graus"] = int(meus_g_prof)
                salvar_dados(dados)
                st.success("Grau atualizado!")
                st.rerun()

    with st.expander("📸 Alterar Foto de Perfil"):
        foto_up = st.file_uploader("Foto (JPG/PNG)", type=["jpg", "jpeg", "png", "webp"])
        if st.button("💾 Salvar Foto", type="primary", use_container_width=True):
            if foto_up:
                usuario["foto_b64"] = processar_foto_upload(foto_up)
                salvar_dados(dados)
                st.rerun()

    with st.expander("🔒 Alterar Minha Senha"):
        with st.form("form_senha_app"):
            s_at = st.text_input("Senha Atual", type="password")
            s_nv = st.text_input("Nova Senha", type="password")
            s_cf = st.text_input("Confirmar Nova Senha", type="password")
            if st.form_submit_button("Salvar Nova Senha", type="primary", use_container_width=True):
                ok_s, msg_s = validar_senha_forte(s_nv.strip())
                if s_at != usuario.get("senha"):
                    st.error("Senha atual incorreta.")
                elif not ok_s:
                    st.error(msg_s)
                elif s_nv != s_cf:
                    st.error("Confirmação não confere.")
                else:
                    usuario["senha"] = s_nv.strip()
                    usuario["senha_temporaria"] = False
                    salvar_dados(dados)
                    st.query_params["s"] = gerar_token_sessao(usuario)
                    st.success("Senha alterada!")
                    st.rerun()

    if is_prof:
        profs_escola = [u for u in dados["usuarios"] if u["perfil"] == "Professor" and u.get("academia_id") == acad_id]
        with st.expander(f"🥋 Professores Faixa Preta ({len(profs_escola)})"):
            st.caption("Libere acesso de Professor para outros faixas pretas da sua academia ajudarem na gestão, evolução e graduações.")
            with st.form("form_novo_prof_equipe"):
                np_nome = st.text_input("Nome Completo do Professor *")
                np_cpf = st.text_input("CPF (login) *", placeholder="000.000.000-00")
                np_email = st.text_input("E-mail (opcional)")
                cp1, cp2 = st.columns(2)
                np_graus = cp1.number_input("Graus na Preta", 0, 6, 0)
                np_senha = cp2.text_input("Senha Temp. *", value="Tatame@2026")
                if st.form_submit_button("➕ Liberar Acesso de Professor", type="primary", use_container_width=True):
                    cpf_np = limpar_cpf(np_cpf)
                    ok_s, msg_s = validar_senha_forte(np_senha.strip())
                    if not np_nome.strip() or not cpf_np:
                        st.error("Preencha Nome e CPF.")
                    elif not ok_s:
                        st.error(msg_s)
                    elif any(limpar_cpf(u.get("cpf", "")) == cpf_np for u in dados["usuarios"]):
                        st.error("Este CPF já está cadastrado no sistema.")
                    else:
                        np_id = max([u["id"] for u in dados["usuarios"]], default=0) + 1
                        dados["usuarios"].append({
                            "id": np_id, "academia_id": acad_id, "nome": np_nome.strip(), "cpf": cpf_np,
                            "senha": np_senha.strip(), "senha_temporaria": True, "email": np_email.strip(),
                            "perfil": "Professor", "faixa": "Preta", "graus": int(np_graus),
                            "aulas_faixa": 0, "aulas_grau": 0, "meta_grau": 0, "aulas_mes": 0,
                            "idade": 35, "categoria": "Adulto", "mensalidade": "Em dia", "dia_vencimento": 10,
                            "foto_b64": "", "pode_aprovar_presenca": True, "bloqueado": False
                        })
                        salvar_dados(dados)
                        st.success(f"Professor **{np_nome.strip()}** adicionado à equipe!")
                        txt_wa_p = f"🥋 Oss, Prof. {np_nome.strip()}! Seu acesso de Professor na {academia_atual['nome_escola']} está liberado.\nAcesse: {academia_atual.get('link_app', LINK_PADRAO_APP)}\nCPF: {cpf_np}\nSenha temporária: {np_senha.strip()}"
                        st.markdown(f"<a href='https://wa.me/?text={quote(txt_wa_p)}' target='_blank' class='wa-btn'>📲 Enviar Acesso no WhatsApp</a>", unsafe_allow_html=True)

            st.markdown("**Professores ativos na academia:**")
            for pr in profs_escola:
                c_pr1, c_pr2 = st.columns([4, 1])
                eu_tag = " *(Você)*" if pr["id"] == usuario["id"] else ""
                c_pr1.write(f"• **{pr['nome']}**{eu_tag} — Preta ({pr.get('graus', 0)}º)")
                if pr["id"] != usuario["id"]:
                    if c_pr2.button("🗑️", key=f"del_prof_eq_{pr['id']}", help="Remover acesso deste professor"):
                        excluir_usuario_individual(dados, pr["id"])
                        salvar_dados(dados)
                        st.rerun()

        with st.expander("🤝 Alunos Auxiliares (Outras Faixas — Até 2 alunos)"):
            st.caption("Alunos escolhidos aqui podem apenas aprovar ou recusar presenças de hoje na aba Agenda.")
            alunos_aux_list = [u for u in dados["usuarios"] if u["perfil"] == "Aluno" and u.get("academia_id") == acad_id]
            if not alunos_aux_list:
                st.info("Cadastre alunos primeiro.")
            else:
                mapa_aux = {f"{u['nome']} ({u['faixa']})": u["id"] for u in alunos_aux_list}
                atuais_aux = [lbl for lbl, uid in mapa_aux.items() if any(u["id"] == uid and u.get("pode_aprovar_presenca", False) for u in alunos_aux_list)]
                sel_aux = st.multiselect("Selecione até 2 auxiliares:", list(mapa_aux.keys()), default=atuais_aux[:2], max_selections=2)
                if st.button("💾 Salvar Auxiliares", type="primary", use_container_width=True):
                    ids_ok = {mapa_aux[l] for l in sel_aux}
                    for u in alunos_aux_list:
                        u["pode_aprovar_presenca"] = (u["id"] in ids_ok)
                    salvar_dados(dados)
                    st.success("Auxiliares atualizados!")
                    st.rerun()

        with st.expander("⚙️ Configurações da Academia (PIX / Link)"):
            n_esc = st.text_input("Nome da Academia", value=academia_atual["nome_escola"])
            n_pix = st.text_input("Chave PIX", value=academia_atual.get("chave_pix", ""))
            n_lnk = st.text_input("Link Pagamento", value=academia_atual.get("link_pagamento", ""))
            if st.button("Salvar Configurações", type="primary", use_container_width=True):
                academia_atual["nome_escola"] = n_esc.strip()
                academia_atual["chave_pix"] = n_pix.strip()
                academia_atual["link_pagamento"] = n_lnk.strip()
                salvar_dados(dados)
                st.success("Salvo!")
                st.rerun()

    if st.button("🚪 Sair do Aplicativo", use_container_width=True):
        st.session_state.usuario_logado = None
        st.session_state["limpar_token_local"] = True
        st.query_params.clear()
        st.rerun()

renderizar_bottom_nav([
    ("inicio", "🏠", "Início"),
    ("agenda", "📅", "Agenda"),
    ("evolucao", "🏆", "Ranking"),
    ("perfil", "👤", "Perfil"),
], tab_atual, tk_user)
