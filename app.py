import streamlit as st
import streamlit.components.v1 as components
import json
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
    layout="centered"
)

# Credenciais do Administrador do Programa (Configure SUPER_ADMIN_CPF e SUPER_ADMIN_SENHA no Render > Environment)
SUPER_ADMIN_LOGIN = os.environ.get("SUPER_ADMIN_CPF", "adminmaster").strip()
SUPER_ADMIN_SENHA = os.environ.get("SUPER_ADMIN_SENHA", "Master@2026").strip()

# Código mestre opcional de reserva
CODIGO_LIBERACAO_SAAS = os.environ.get("CODIGO_LIBERACAO_SAAS", "").strip().upper()

CARENCIA_ACADEMIA_DIAS = 5
DIAS_LIMPEZA_HISTORICO = 30

st.markdown("""
<style>
    .block-container {
        padding-top: 4rem !important;
        padding-bottom: 2rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        max-width: 720px;
    }
    .stApp { background-color: #0F131C; color: #F8FAFC; font-size: 16px; }
    h1 { font-size: 1.8rem !important; margin-bottom: 0.2rem !important; }
    h2 { font-size: 1.45rem !important; margin-bottom: 0.3rem !important; }
    h3 { font-size: 1.25rem !important; margin-bottom: 0.2rem !important; }
    h4 { font-size: 1.1rem !important; margin-bottom: 0.3rem !important; }
    p, li { font-size: 15.5px !important; line-height: 1.4; }
    label, .stTextInput label, .stNumberInput label, .stSelectbox label,
    .stMultiSelect label, .stDateInput label, .stTextArea label, .stRadio label, .stCheckbox label {
        color: #F1F5F9 !important;
        font-weight: 600 !important;
        font-size: 15px !important;
    }
    input, textarea, select {
        background-color: #1A2232 !important;
        color: #FFFFFF !important;
        border: 1px solid #334155 !important;
        font-size: 15.5px !important;
    }
    div[data-baseweb="input"], div[data-baseweb="select"] > div {
        background-color: #1A2232 !important;
        border-color: #334155 !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background-color: #161C29;
        padding: 5px;
        border-radius: 12px;
        border: 1px solid #263045;
    }
    .stTabs [data-baseweb="tab"] {
        height: 44px;
        border-radius: 8px;
        font-weight: 700;
        font-size: 15px !important;
        color: #CBD5E1;
        flex: 1;
    }
    .stTabs [aria-selected="true"] {
        background-color: #DC2626 !important;
        color: #FFFFFF !important;
    }
    .profile-header {
        display: flex; align-items: center; gap: 14px;
        background: linear-gradient(135deg, #1A2232 0%, #141A26 100%);
        padding: 12px 16px; border-radius: 14px;
        border: 1px solid #2A354B; margin-bottom: 10px;
    }
    .avatar-img {
        width: 58px; height: 58px; border-radius: 50%;
        object-fit: cover; border: 2px solid #EF4444; flex-shrink: 0;
    }
    .avatar-placeholder {
        width: 58px; height: 58px; border-radius: 50%;
        background: linear-gradient(135deg, #DC2626, #991B1B);
        color: #FFFFFF; font-weight: 800; font-size: 22px;
        display: flex; align-items: center; justify-content: center;
        border: 2px solid #F87171; flex-shrink: 0;
    }
    .checkin-row {
        display: flex; align-items: center; gap: 10px;
        padding: 4px 0;
    }
    .mini-avatar {
        width: 34px; height: 34px; border-radius: 50%;
        object-fit: cover; border: 2px solid #EF4444; flex-shrink: 0;
    }
    .mini-avatar-ph {
        width: 34px; height: 34px; border-radius: 50%;
        background: linear-gradient(135deg, #DC2626, #991B1B);
        color: #FFFFFF; font-weight: 800; font-size: 13px;
        display: flex; align-items: center; justify-content: center;
        border: 2px solid #F87171; flex-shrink: 0;
    }
    .belt-visual {
        display: flex; align-items: center; justify-content: space-between;
        height: 54px; border-radius: 10px; overflow: hidden;
        border: 2px solid #475569; margin: 10px 0;
        box-shadow: 0 4px 14px rgba(0,0,0,0.45);
    }
    .belt-body {
        flex-grow: 1; height: 100%; display: flex; align-items: center;
        padding-left: 16px; font-weight: 800; font-size: 16px;
        text-shadow: 0 1px 3px rgba(0,0,0,0.45);
    }
    .belt-tip {
        min-width: 110px; padding: 0 8px; height: 100%; background-color: #0F172A;
        display: flex; align-items: center; justify-content: center; gap: 4px;
        border-left: 2px solid #334155;
    }
    .stripe { width: 5px; height: 36px; background-color: #FFFFFF; border-radius: 2px; }
    .stat-card {
        background-color: #1A2232; padding: 14px 10px; border-radius: 12px;
        text-align: center; border: 1px solid #2E3A52;
    }
    .stat-card-red {
        background: linear-gradient(135deg, #DC2626, #B91C1C); color: #FFFFFF;
        padding: 14px 10px; border-radius: 12px; text-align: center;
        box-shadow: 0 4px 12px rgba(220,38,38,0.3);
    }
    .stat-card-gray {
        background-color: #1A2232; color: #CBD5E1; padding: 14px 10px;
        border-radius: 12px; text-align: center; border: 1px dashed #64748B;
    }
    .prof-badge-card {
        background-color: #1A2232; padding: 10px 14px; border-radius: 10px;
        border-left: 4px solid #EF4444; margin-bottom: 10px; font-size: 15px;
    }
    .podium-wrap {
        display: flex; align-items: flex-end; justify-content: center;
        gap: 10px; margin: 18px 0 14px 0; padding: 8px 4px;
    }
    .podium-col {
        flex: 1; display: flex; flex-direction: column; align-items: center;
        text-align: center; max-width: 165px;
    }
    .podium-avatar {
        width: 64px; height: 64px; border-radius: 50%; object-fit: cover;
        margin-bottom: 6px; box-shadow: 0 4px 10px rgba(0,0,0,0.5);
    }
    .podium-avatar-ph {
        width: 64px; height: 64px; border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-weight: 800; font-size: 22px; color: #FFF;
        margin-bottom: 6px; box-shadow: 0 4px 10px rgba(0,0,0,0.5);
    }
    .podium-name {
        font-weight: 700; font-size: 14px; color: #F8FAFC;
        margin-bottom: 6px; line-height: 1.2;
    }
    .podium-step {
        width: 100%; border-radius: 10px 10px 4px 4px;
        padding: 10px 6px; color: #FFF; font-weight: 800;
        display: flex; flex-direction: column; align-items: center; justify-content: center;
    }
    .step-1 { height: 96px; background: linear-gradient(180deg, #EAB308, #A16207); border: 2px solid #FDE047; }
    .step-2 { height: 76px; background: linear-gradient(180deg, #94A3B8, #475569); border: 2px solid #CBD5E1; }
    .step-3 { height: 62px; background: linear-gradient(180deg, #D97706, #78350F); border: 2px solid #FDBA74; }
    .status-pendente {
        background-color: #F59E0B; color: #000000; padding: 3px 10px;
        border-radius: 12px; font-size: 13px; font-weight: 700; display: inline-block;
    }
    .status-confirmado {
        background-color: #10B981; color: #052E16; padding: 3px 10px;
        border-radius: 12px; font-size: 13px; font-weight: 700; display: inline-block;
    }
    .status-recusado {
        background-color: #EF4444; color: #FFFFFF; padding: 3px 10px;
        border-radius: 12px; font-size: 13px; font-weight: 700; display: inline-block;
    }
    .badge-negativo {
        background-color: #F59E0B; color: #000000; padding: 2px 8px;
        border-radius: 6px; font-size: 12.5px; font-weight: 700;
    }
    .wa-btn {
        display: inline-block; background-color: #25D366; color: #FFFFFF !important;
        padding: 10px 16px; border-radius: 10px; font-weight: 700; font-size: 15px;
        text-decoration: none; text-align: center; margin-top: 6px;
    }
    .pay-box {
        background-color: #1A2232; border: 1px solid #334155;
        border-radius: 10px; padding: 12px; margin: 8px 0;
    }
</style>
""", unsafe_allow_html=True)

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

# Sequência Oficial CBJJ / IBJJF
FAIXAS_INFANTIS = [
    "Branca",
    "Cinza e Branca", "Cinza", "Cinza e Preta",
    "Amarela e Branca", "Amarela", "Amarela e Preta",
    "Laranja e Branca", "Laranja", "Laranja e Preta",
    "Verde e Branca", "Verde", "Verde e Preta"
]
FAIXAS_ADULTO = ["Branca", "Azul", "Roxa", "Marrom", "Preta"]

CORES_FAIXA = {
    "Branca": ("#F8FAFC", "#0F172A", "#0F172A"),
    "Azul": ("#2563EB", "#FFFFFF", "#0F172A"),
    "Roxa": ("#7C3AED", "#FFFFFF", "#0F172A"),
    "Marrom": ("#78350F", "#FFFFFF", "#0F172A"),
    "Preta": ("#1E293B", "#FFFFFF", "#DC2626"),
    "Cinza e Branca": ("linear-gradient(180deg, #9CA3AF 0%, #9CA3AF 36%, #FFFFFF 36%, #FFFFFF 64%, #9CA3AF 64%, #9CA3AF 100%)", "#0F172A", "#0F172A"),
    "Cinza": ("#9CA3AF", "#0F172A", "#0F172A"),
    "Cinza e Preta": ("linear-gradient(180deg, #9CA3AF 0%, #9CA3AF 36%, #111827 36%, #111827 64%, #9CA3AF 64%, #9CA3AF 100%)", "#FFFFFF", "#0F172A"),
    "Amarela e Branca": ("linear-gradient(180deg, #EAB308 0%, #EAB308 36%, #FFFFFF 36%, #FFFFFF 64%, #EAB308 64%, #EAB308 100%)", "#0F172A", "#0F172A"),
    "Amarela": ("#EAB308", "#0F172A", "#0F172A"),
    "Amarela e Preta": ("linear-gradient(180deg, #EAB308 0%, #EAB308 36%, #111827 36%, #111827 64%, #EAB308 64%, #EAB308 100%)", "#FFFFFF", "#0F172A"),
    "Laranja e Branca": ("linear-gradient(180deg, #EA580C 0%, #EA580C 36%, #FFFFFF 36%, #FFFFFF 64%, #EA580C 64%, #EA580C 100%)", "#0F172A", "#0F172A"),
    "Laranja": ("#EA580C", "#FFFFFF", "#0F172A"),
    "Laranja e Preta": ("linear-gradient(180deg, #EA580C 0%, #EA580C 36%, #111827 36%, #111827 64%, #EA580C 64%, #EA580C 100%)", "#FFFFFF", "#0F172A"),
    "Verde e Branca": ("linear-gradient(180deg, #16A34A 0%, #16A34A 36%, #FFFFFF 36%, #FFFFFF 64%, #16A34A 64%, #16A34A 100%)", "#0F172A", "#0F172A"),
    "Verde": ("#16A34A", "#FFFFFF", "#0F172A"),
    "Verde e Preta": ("linear-gradient(180deg, #16A34A 0%, #16A34A 36%, #111827 36%, #111827 64%, #16A34A 64%, #16A34A 100%)", "#FFFFFF", "#0F172A"),
}

def faixas_por_categoria(categoria):
    if categoria in CATEGORIAS_KIDS:
        return FAIXAS_INFANTIS
    return FAIXAS_ADULTO

def max_graus_por_categoria(categoria, faixa=""):
    if faixa == "Preta":
        return 6
    if categoria in CATEGORIAS_KIDS:
        return 8
    return 4

# ==========================================
# CONEXÃO COM SUPABASE (NUVEM)
# ==========================================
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
    """Bloqueia testes 24h, aplica carência de 5 dias nas academias e limpa histórico com +30 dias."""
    alterou = False
    agora = datetime.now()
    hoje = date.today()
    limite_30d = hoje - timedelta(days=DIAS_LIMPEZA_HISTORICO)

    for aid, ac in dados.get("academias", {}).items():
        # 1. Corrige automaticamente qualquer link antigo do Streamlit para o domínio oficial
        link_atual = str(ac.get("link_app", "")).strip()
        if not link_atual or "streamlit.app" in link_atual:
            ac["link_app"] = LINK_PADRAO_APP
            alterou = True

        # 2. Verifica testes 24h e vencimentos de mensalidade (com 5 dias de carência antes do bloqueio)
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

    # 3. Limpeza automática de check-ins e aulas extras com mais de 30 dias (mantém graduações e totais dos alunos)
    for chave_lista in ["checkins", "treinos"]:
        lista_orig = dados.get(chave_lista, [])
        lista_nova = []
        for item in lista_orig:
            try:
                dt_item = datetime.strptime(item.get("data", ""), "%Y-%m-%d").date()
                if dt_item >= limite_30d:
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
        # Campos financeiros livres
        ac.setdefault("plano_nome", "Mensalidade")
        ac.setdefault("ciclo_cobranca", "Mensal")
        ac.setdefault("valor_plano", 0.0)
        ac.setdefault("proximo_vencimento", "")

    dados.setdefault("codigos_liberacao", [])
    for c in dados["codigos_liberacao"]:
        c.setdefault("tipo", "Definitivo")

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
        "academias": {},
        "codigos_liberacao": [],
        "usuarios": [],
        "grade_semanal": [],
        "treinos": [],
        "checkins": [],
        "historico": [],
        "mural": [],
        "notificacoes": [],
        "alertas_prof": []
    }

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
            resp = requests.get(
                f"{url}/rest/v1/tatame_db?chave=eq.principal&select=dados",
                headers=headers_supabase(key),
                timeout=12
            )
            if resp.status_code == 200:
                linhas = resp.json()
                if linhas and isinstance(linhas, list) and "dados" in linhas[0]:
                    d = normalizar_estrutura(linhas[0]["dados"])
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
            st.warning(f"Aviso: não foi possível ler do Supabase agora ({e}). Usando modo local temporário.")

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
    if cfg_num and dig_num == cfg_num:
        return True
    return False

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
    parte = secrets.token_hex(3).upper()
    return f"{prefixo}-{parte}"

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
            left = (w - lado) // 2
            top = (h - lado) // 2
            img = img.crop((left, top, left + lado, top + lado))
            img = img.resize((180, 180))
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=82)
            b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
            return f"data:image/jpeg;base64,{b64}"
        except Exception:
            pass
    b64 = base64.b64encode(raw_bytes).decode("utf-8")
    return f"data:image/png;base64,{b64}"

def iniciais_nome(nome):
    partes = [p for p in str(nome).strip().split() if p]
    if not partes:
        return "TP"
    if len(partes) == 1:
        return partes[0][:2].upper()
    return (partes[0][0] + partes[-1][0]).upper()

def html_avatar(user, classe_img="avatar-img", classe_ph="avatar-placeholder", cor_borda="#EF4444", cor_bg="#DC2626"):
    foto = user.get("foto_b64", "")
    if foto:
        return f'<img src="{foto}" class="{classe_img}" style="border: 3px solid {cor_borda};" />'
    return f'<div class="{classe_ph}" style="background:{cor_bg}; border: 3px solid {cor_borda};">{iniciais_nome(user["nome"])}</div>'

def html_mini_avatar_por_id(uid, nome_fallback):
    u_encontrado = next((u for u in dados["usuarios"] if u["id"] == uid), None)
    if u_encontrado and u_encontrado.get("foto_b64"):
        return f'<img src="{u_encontrado["foto_b64"]}" class="mini-avatar" />'
    nome_usar = u_encontrado["nome"] if u_encontrado else nome_fallback
    return f'<div class="mini-avatar-ph">{iniciais_nome(nome_usar)}</div>'

def enviar_emails_cadastro(email_aluno, email_prof, nome_aluno, cpf_aluno, senha_temp, nome_escola, link_app, remetente, senha_app_gmail):
    if not remetente or not senha_app_gmail:
        return False, "E-mail Gmail da academia não configurado (use o botão do WhatsApp abaixo ou configure o Gmail no painel)."
    try:
        server = smtplib.SMTP("smtp.gmail.com", 587, timeout=12)
        server.starttls()
        server.login(remetente, senha_app_gmail.replace(" ", ""))

        enviados = []
        if email_aluno:
            msg = MIMEMultipart()
            msg["From"] = remetente
            msg["To"] = email_aluno
            msg["Subject"] = f"🥋 Bem-vindo à {nome_escola} — Seu acesso ao Tatame Pro"
            corpo_aluno = f"""Olá, {nome_aluno}!

Seu cadastro na {nome_escola} foi realizado com sucesso!

1. Acesse o aplicativo pelo celular:
{link_app}

2. Seus dados de primeiro acesso:
- CPF: {cpf_aluno}
- Senha Temporária: {senha_temp}

Por segurança, altere sua senha assim que entrar (mínimo 8 caracteres com maiúscula, minúscula, número e símbolo).

Oss!
Equipe {nome_escola}
"""
            msg.attach(MIMEText(corpo_aluno, "plain", "utf-8"))
            server.send_message(msg)
            enviados.append(f"Aluno ({email_aluno})")

        if email_prof:
            msg_p = MIMEMultipart()
            msg_p["From"] = remetente
            msg_p["To"] = email_prof
            msg_p["Subject"] = f"✅ Novo Aluno Cadastrado — {nome_aluno} ({nome_escola})"
            corpo_prof = f"""Olá, Professor!

Você acabou de cadastrar um novo aluno na {nome_escola}:

- Nome: {nome_aluno}
- CPF (Login): {cpf_aluno}
- E-mail do Aluno: {email_aluno or 'Não informado'}
- Senha Temporária: {senha_temp}
- Link do App: {link_app}

Este é um registro automático do sistema Tatame Pro.
"""
            msg_p.attach(MIMEText(corpo_prof, "plain", "utf-8"))
            server.send_message(msg_p)
            enviados.append(f"Professor ({email_prof})")

        server.quit()
        return True, "E-mail enviado para: " + " e ".join(enviados)
    except Exception as e:
        return False, f"Não foi possível enviar o e-mail ({e}). Use o botão do WhatsApp abaixo."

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
    """Feriados nacionais fixos e a Sexta-feira Santa."""
    pascoa = _pascoa(ano)
    feriados = {
        date(ano, 1, 1),
        pascoa - timedelta(days=2),
        date(ano, 4, 21),
        date(ano, 5, 1),
        date(ano, 9, 7),
        date(ano, 10, 12),
        date(ano, 11, 2),
        date(ano, 11, 15),
        date(ano, 12, 25),
    }
    if ano >= 2024:
        feriados.add(date(ano, 11, 20))
    return feriados

def _parse_data_marcada(valor):
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    if isinstance(valor, dict):
        if valor.get("feriado") is False and valor.get("bloqueada") is False:
            return None
        valor = valor.get("data") or valor.get("dia") or ""
    if not isinstance(valor, str):
        return None
    texto = valor.strip()[:10]
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(texto, fmt).date()
        except ValueError:
            continue
    return None

def datas_marcadas_como_feriado(acad_id):
    marcadas = set()
    fontes = []
    academias = dados.get("academias") or {}
    if isinstance(academias, dict):
        ac = academias.get(acad_id) or {}
        for chave in ("feriados", "datas_bloqueadas", "datas_feriado"):
            fontes.append(ac.get(chave) or [])
    fontes.append(dados.get("feriados") or [])
    fontes.append(dados.get("datas_bloqueadas") or [])
    for lista in fontes:
        if isinstance(lista, dict):
            lista = list(lista.values())
        if not isinstance(lista, list):
            continue
        for item in lista:
            if isinstance(item, dict) and item.get("academia_id") not in (None, "", acad_id):
                continue
            data_item = _parse_data_marcada(item)
            if data_item:
                marcadas.add(data_item)
    return marcadas

def data_eh_feriado(data_obj, acad_id=None):
    if data_obj in feriados_nacionais_brasil(data_obj.year):
        return True
    return bool(acad_id) and data_obj in datas_marcadas_como_feriado(acad_id)

def obter_aulas_da_data(data_obj, acad_id):
    dia_sem = data_obj.weekday()
    data_str = str(data_obj)
    lista = []
    for g in dados.get("grade_semanal", []):
        if g.get("academia_id") == acad_id and g["dia_semana"] == dia_sem:
            lista.append({
                "chave_unica": f"sem_{g['id']}_{data_str}",
                "origem": "semanal",
                "id_ref": g["id"],
                "horario": g["horario"],
                "turma": g["turma"],
                "data": data_str
            })
    for t in dados.get("treinos", []):
        if t.get("academia_id") == acad_id and t["data"] == data_str:
            lista.append({
                "chave_unica": f"avulso_{t['id']}",
                "origem": "avulso",
                "id_ref": t["id"],
                "horario": t["horario"],
                "turma": t["turma"],
                "data": data_str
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
    """Retorna (pode_fazer_checkin: bool, motivo_bloqueio: str, tipo_bloqueio: str)."""
    if acad_dict.get("status", "Ativa") == "Bloqueada":
        return (
            False,
            "O check-in desta academia está temporariamente suspenso. Procure o professor ou responsável da unidade.",
            "academia"
        )
    if aluno_user.get("bloqueado", False):
        return (
            False,
            "Seu check-in está bloqueado. Fale com o seu professor para verificar sua situação.",
            "aluno"
        )
    hoje = date.today()
    dia_venc = int(aluno_user.get("dia_vencimento", 10) or 10)
    dia_venc = max(1, min(31, dia_venc))
    mens_status = aluno_user.get("mensalidade", "Em dia")
    if mens_status != "Em dia" and hoje.day > dia_venc:
        return (
            False,
            f"Seu vencimento mensal é todo dia {dia_venc:02d} e consta pendência. Realize o pagamento para liberar o check-in automaticamente.",
            "aluno_pagamento"
        )
    return True, "", ""

def exibir_dados_pagamento_academia(acad_dict):
    chave_pix = str(acad_dict.get("chave_pix", "")).strip()
    link_pag = str(acad_dict.get("link_pagamento", "")).strip()
    if not chave_pix and not link_pag:
        return
    st.markdown("<div class='pay-box'>", unsafe_allow_html=True)
    st.markdown("**💳 Dados para Pagamento da Academia:**")
    if chave_pix:
        st.text_input("Chave PIX (copie aqui)", value=chave_pix, disabled=True, key=f"pix_copy_{acad_dict.get('nome_escola', 'ac')}_{hash(chave_pix)}")
    if link_pag:
        st.markdown(f"🔗 [Abrir Link de Pagamento]({link_pag})")
    st.markdown("</div>", unsafe_allow_html=True)

# --- RECUPERAÇÃO AUTOMÁTICA DE LOGIN SALVO (CELULAR + NAVEGADOR) ---
if "usuario_logado" not in st.session_state:
    st.session_state.usuario_logado = None

token_url = st.query_params.get("s", "")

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
        components.html(
            "<script>try{localStorage.removeItem('tatame_pro_token');}catch(e){}</script>",
            height=0
        )
    else:
        components.html("""
        <script>
        try {
            const tk = localStorage.getItem('tatame_pro_token');
            if (tk && !window.top.location.search.includes('s=')) {
                const base = window.top.location.href.split('?')[0];
                window.top.location.replace(base + '?s=' + encodeURIComponent(tk));
            }
        } catch(e) {}
        </script>
        """, height=0)
elif token_url:
    components.html(
        f"<script>try{{localStorage.setItem('tatame_pro_token', '{token_url}');}}catch(e){{}}</script>",
        height=0
    )

# ==========================================
# PAINEL DO ADMINISTRADOR DO PROGRAMA
# ==========================================
if st.session_state.usuario_logado == "SUPER_ADMIN":
    col_sa1, col_sa2 = st.columns([4, 1])
    with col_sa1:
        st.markdown("""
        <div class="profile-header">
            <div class="avatar-placeholder" style="background: linear-gradient(135deg, #EAB308, #A16207); border-color: #FDE047;">👑</div>
            <div>
                <div style="font-size: 19px; font-weight: 800; color: #FFFFFF;">Tatame Pro — Painel Master</div>
                <div style="font-size: 13.5px; color: #FDE047; font-weight: 700;">🛡️ ADMINISTRADOR DO PROGRAMA</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with col_sa2:
        st.write("")
        if st.button("🚪 Sair", use_container_width=True):
            st.session_state.usuario_logado = None
            try:
                st.session_state["limpar_token_local"] = True
                st.query_params.clear()
            except Exception:
                pass
            st.rerun()

    # --- ALERTAS AUTOMÁTICOS DE VENCIMENTO E PENDÊNCIAS ---
    hoje_dt = date.today()
    vencidas_lista = []
    vencendo_lista = []
    for aid, ac in dados["academias"].items():
        if ac.get("tipo_plano", "Definitivo") == "Definitivo" and ac.get("proximo_vencimento"):
            try:
                dt_v = datetime.strptime(ac["proximo_vencimento"], "%Y-%m-%d").date()
                diff_dias = (dt_v - hoje_dt).days
                val_fmt = formatar_reais(ac.get("valor_plano", 0))
                plano_txt = ac.get("plano_nome") or ac.get("ciclo_cobranca", "Cobrança")
                if diff_dias < 0:
                    vencidas_lista.append(f"• **{ac['nome_escola']}** ({plano_txt} — {val_fmt}): venceu em **{dt_v.strftime('%d/%m/%Y')}** (há {abs(diff_dias)} dia(s))")
                elif diff_dias <= 5:
                    quando = "HOJE" if diff_dias == 0 else f"em {diff_dias} dia(s) ({dt_v.strftime('%d/%m/%Y')})"
                    vencendo_lista.append(f"• **{ac['nome_escola']}** ({plano_txt} — {val_fmt}): vence **{quando}**")
            except Exception:
                pass

    if vencidas_lista:
        st.error("🚨 **ACADEMIAS COM PAGAMENTO VENCIDO (PENDENTES):**\n\n" + "\n".join(vencidas_lista))
    if vencendo_lista:
        st.warning("⏰ **VENCIMENTOS PRÓXIMOS:**\n\n" + "\n".join(vencendo_lista))

    total_academias = len(dados["academias"])
    total_professores = len([u for u in dados["usuarios"] if u["perfil"] == "Professor"])
    total_alunos = len([u for u in dados["usuarios"] if u["perfil"] == "Aluno"])
    codigos_disp = len([c for c in dados.get("codigos_liberacao", []) if c["status"] == "Disponível"])

    m1, m2, m3, m4 = st.columns(4)
    m1.markdown(f"<div class='stat-card'><div style='font-size:26px;font-weight:800;'>{total_academias}</div><div style='font-size:12px;color:#CBD5E1;'>Academias</div></div>", unsafe_allow_html=True)
    m2.markdown(f"<div class='stat-card'><div style='font-size:26px;font-weight:800;'>{total_professores}</div><div style='font-size:12px;color:#CBD5E1;'>Professores</div></div>", unsafe_allow_html=True)
    m3.markdown(f"<div class='stat-card'><div style='font-size:26px;font-weight:800;'>{total_alunos}</div><div style='font-size:12px;color:#CBD5E1;'>Alunos</div></div>", unsafe_allow_html=True)
    m4.markdown(f"<div class='stat-card-red'><div style='font-size:26px;font-weight:800;'>{codigos_disp}</div><div style='font-size:12px;'>Códigos Livres</div></div>", unsafe_allow_html=True)

    st.write("")
    aba_codigos, aba_academias, aba_geral = st.tabs(["🔑 Códigos de Liberação", "🏛️ Academias e Financeiro", "📊 Acompanhamento"])

    # --- ABA MASTER 1: GERAR CÓDIGOS DE LIBERAÇÃO (DEFINITIVO OU TESTE 24H) ---
    with aba_codigos:
        st.subheader("🔑 Gerar Código para Novo Professor")
        st.caption("Escolha entre **Definitivo** (para quem já comprou) ou **Teste 24 Horas** (a academia bloqueia sozinha após 24h).")

        tipo_cod_gerar = st.radio("Tipo de Código:", ["💎 Definitivo", "🧪 Teste 24 Horas"], horizontal=True)
        col_gc1, col_gc2 = st.columns([2, 1])
        obs_codigo = col_gc1.text_input("Identificação (opcional)", placeholder="Ex: Prof. Marcos - SP")
        if col_gc2.button("✨ Gerar Código", type="primary", use_container_width=True):
            eh_teste = "Teste" in tipo_cod_gerar
            novo_cod = gerar_codigo_unico("TESTE" if eh_teste else "TP")
            dados["codigos_liberacao"].append({
                "codigo": novo_cod,
                "tipo": "Teste 24h" if eh_teste else "Definitivo",
                "status": "Disponível",
                "criado_em": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "obs": obs_codigo.strip(),
                "usado_por": ""
            })
            salvar_dados(dados)
            st.success(f"Código gerado: **{novo_cod}**")
            st.rerun()

        st.divider()
        st.markdown("**🟢 Códigos Disponíveis (Prontos para enviar):**")
        disponiveis = [(i, c) for i, c in enumerate(dados["codigos_liberacao"]) if c["status"] == "Disponível"]
        if not disponiveis:
            st.info("Nenhum código disponível. Clique em 'Gerar Código' acima.")
        else:
            for idx_c, cod in reversed(disponiveis):
                tipo_c = cod.get("tipo", "Definitivo")
                badge_tipo = "<span class='status-pendente'>🧪 Teste 24h</span>" if tipo_c == "Teste 24h" else "<span class='status-confirmado'>💎 Definitivo</span>"
                with st.container(border=True):
                    cc1, cc2 = st.columns([4, 1])
                    obs_txt = f" — _{cod['obs']}_" if cod.get("obs") else ""
                    cc1.markdown(f"**`{cod['codigo']}`** &nbsp; {badge_tipo}{obs_txt}<br><span style='font-size:12.5px;color:#94A3B8;'>Criado em {cod['criado_em']}</span>", unsafe_allow_html=True)
                    aviso_prazo = "\n⏳ *Este é um acesso de demonstração válido por 24 horas.*" if tipo_c == "Teste 24h" else ""
                    texto_wa_cod = (
                        f"🥋 Bem-vindo ao Tatame Pro!\n\n"
                        f"Acesse: {LINK_PADRAO_APP}\n"
                        f"Clique na aba 'Criar Academia (Professor)' e use seu Código de Liberação exclusivo:\n"
                        f"🔑 {cod['codigo']}{aviso_prazo}\n\nOss!"
                    )
                    cc1.markdown(f'<a href="https://wa.me/?text={quote(texto_wa_cod)}" target="_blank" style="color:#25D366;font-size:13px;font-weight:700;text-decoration:none;">📲 Enviar código no WhatsApp</a>', unsafe_allow_html=True)
                    if cc2.button("🗑️", key=f"del_cod_{idx_c}", help="Excluir código"):
                        dados["codigos_liberacao"].pop(idx_c)
                        salvar_dados(dados)
                        st.rerun()

        usados = [c for c in dados["codigos_liberacao"] if c["status"] == "Usado"]
        if usados:
            st.divider()
            with st.expander(f"📜 Histórico de Códigos Já Utilizados ({len(usados)})"):
                for cod in reversed(usados):
                    st.write(f"• **`{cod['codigo']}`** ({cod.get('tipo', 'Definitivo')}) — Usado por: **{cod.get('usado_por', 'N/A')}** *(Criado em {cod['criado_em']})*")

    # --- ABA MASTER 2: GERENCIAR ACADEMIAS, FINANCEIRO E USUÁRIOS ---
    with aba_academias:
        st.subheader("🏛️ Controle de Academias e Mensalidades")
        st.caption(f"Bloqueio automático após **{CARENCIA_ACADEMIA_DIAS} dias** de carência após o vencimento (bloqueando a academia e o check-in dos alunos), além de bloqueio manual.")
        if not dados["academias"]:
            st.info("Nenhuma academia cadastrada no momento.")
        else:
            for aid, ac in list(dados["academias"].items()):
                profs_ac = [u for u in dados["usuarios"] if u.get("academia_id") == aid and u["perfil"] == "Professor"]
                alunos_ac = [u for u in dados["usuarios"] if u.get("academia_id") == aid and u["perfil"] == "Aluno"]
                checkins_ac = [c for c in dados["checkins"] if c.get("academia_id") == aid and c.get("status") == "Confirmado"]
                prof_nome = profs_ac[0]["nome"] if profs_ac else "Sem professor"
                prof_cpf = profs_ac[0].get("cpf", "") if profs_ac else ""

                status_ac = ac.get("status", "Ativa")
                mens_ac = ac.get("mensalidade_saas", "Em dia")
                tipo_pl = ac.get("tipo_plano", "Definitivo")
                plano_nome_atual = ac.get("plano_nome", "Mensalidade")
                ciclo_atual = ac.get("ciclo_cobranca", "Mensal")
                valor_atual = float(ac.get("valor_plano", 0.0))
                venc_str = ac.get("proximo_vencimento", "")

                venc_fmt = "Não definido"
                if venc_str:
                    try:
                        venc_fmt = datetime.strptime(venc_str, "%Y-%m-%d").strftime("%d/%m/%Y")
                    except Exception:
                        venc_fmt = venc_str

                expira_txt = ""
                if tipo_pl == "Teste 24h" and ac.get("expira_em"):
                    try:
                        dt_e = datetime.fromisoformat(ac["expira_em"])
                        expira_txt = f" • Expira em: {dt_e.strftime('%d/%m %H:%M')}"
                    except Exception:
                        pass

                tag_status = "<span class='status-confirmado'>🟢 Ativa</span>" if status_ac == "Ativa" else "<span class='status-recusado'>🔒 Bloqueada</span>"
                if mens_ac == "Teste Expirado":
                    tag_mens = "<span class='status-recusado'>⏰ Teste Expirado</span>"
                elif tipo_pl == "Teste 24h":
                    tag_mens = "<span class='status-pendente'>🧪 Teste 24h</span>"
                elif mens_ac == "Em dia":
                    tag_mens = "<span class='status-confirmado'>💰 Em dia</span>"
                else:
                    tag_mens = "<span class='status-recusado'>⚠️ Pendente</span>"

                with st.container(border=True):
                    ch_ac1, ch_ac2 = st.columns([5, 0.8])
                    ch_ac1.markdown(f"**🏛️ {ac['nome_escola']}** (`{aid}`) &nbsp; {tag_status} &nbsp; {tag_mens}", unsafe_allow_html=True)
                    if ch_ac2.button("🗑️", key=f"del_acad_{aid}", help="Excluir academia e todos os dados dela"):
                        excluir_academia_completa(dados, aid)
                        salvar_dados(dados)
                        st.rerun()

                    st.caption(f"Professor: **{prof_nome}** (CPF: `{prof_cpf}`) • Alunos: **{len(alunos_ac)}** • Check-ins: **{len(checkins_ac)}**{expira_txt}")
                    if tipo_pl != "Teste 24h":
                        st.markdown(
                            f"<div style='font-size:13.5px; color:#E2E8F0; margin-bottom:8px;'>💳 <b>{plano_nome_atual}</b> ({ciclo_atual}) &nbsp;|&nbsp; Valor: <b>{formatar_reais(valor_atual)}</b> &nbsp;|&nbsp; 📅 Próximo Vencimento: <b>{venc_fmt}</b></div>",
                            unsafe_allow_html=True
                        )

                    b1, b2 = st.columns(2)
                    if status_ac == "Ativa":
                        if b1.button("🔒 Bloquear Academia", key=f"bloq_{aid}", use_container_width=True):
                            ac["status"] = "Bloqueada"
                            ac["bloqueio_motivo"] = "manual"
                            salvar_dados(dados)
                            st.rerun()
                    else:
                        if b1.button("🔓 Liberar Academia", key=f"lib_{aid}", type="primary", use_container_width=True):
                            ac["status"] = "Ativa"
                            ac["bloqueio_motivo"] = ""
                            if tipo_pl == "Teste 24h":
                                ac["tipo_plano"] = "Definitivo"
                                ac["expira_em"] = ""
                                ac["mensalidade_saas"] = "Em dia"
                            salvar_dados(dados)
                            st.rerun()

                    if tipo_pl == "Teste 24h":
                        if b2.button("💎 Converter p/ Definitivo", key=f"conv_{aid}", type="primary", use_container_width=True):
                            ac["tipo_plano"] = "Definitivo"
                            ac["expira_em"] = ""
                            ac["bloqueio_motivo"] = ""
                            ac["status"] = "Ativa"
                            ac["mensalidade_saas"] = "Em dia"
                            ac["proximo_vencimento"] = str(date.today() + timedelta(days=30))
                            salvar_dados(dados)
                            st.rerun()
                    else:
                        dias_renov = 365 if "anu" in str(ciclo_atual).lower() else 30
                        txt_renov = "💰 Pagar (+12 Meses)" if "anu" in str(ciclo_atual).lower() else "💰 Pagar (+30 Dias)"
                        if b2.button(txt_renov, key=f"pagar_{aid}", type="primary", use_container_width=True):
                            base_dt = date.today()
                            if venc_str:
                                try:
                                    dt_atual_v = datetime.strptime(venc_str, "%Y-%m-%d").date()
                                    if dt_atual_v > base_dt:
                                        base_dt = dt_atual_v
                                except Exception:
                                    pass
                            ac["proximo_vencimento"] = str(base_dt + timedelta(days=dias_renov))
                            ac["mensalidade_saas"] = "Em dia"
                            ac["bloqueio_motivo"] = ""
                            ac["status"] = "Ativa"
                            salvar_dados(dados)
                            st.success(f"Pagamento registrado! Novo vencimento: {(base_dt + timedelta(days=dias_renov)).strftime('%d/%m/%Y')}")
                            st.rerun()

                    # --- CONFIGURAÇÃO LIVRE DE COBRANÇA, VALOR E VENCIMENTO ---
                    with st.expander("💳 Configurar Cobrança, Valor e Próximo Vencimento"):
                        novo_plano_desc = st.text_input(
                            "Plano / Descrição do Acordo",
                            value=plano_nome_atual,
                            placeholder="Ex: Plano Mensal, Anual Promocional, Turma Kids...",
                            key=f"desc_pl_{aid}"
                        )
                        cp1, cp2, cp3 = st.columns(3)
                        novo_ciclo = cp1.text_input(
                            "Cobrança",
                            value=ciclo_atual,
                            placeholder="Ex: Mensal, Anual",
                            key=f"ciclo_{aid}"
                        )
                        novo_valor = cp2.number_input(
                            "Valor (R$)",
                            min_value=0.0,
                            max_value=100000.0,
                            value=float(valor_atual),
                            step=10.0,
                            format="%.2f",
                            key=f"val_{aid}"
                        )

                        dt_padrao_venc = date.today() + timedelta(days=30)
                        if venc_str:
                            try:
                                dt_padrao_venc = datetime.strptime(venc_str, "%Y-%m-%d").date()
                            except Exception:
                                pass
                        nova_dt_venc = cp3.date_input("Próximo Vencimento", value=dt_padrao_venc, key=f"venc_{aid}")

                        if st.button("💾 Salvar Cobrança e Vencimento", key=f"save_pl_{aid}", type="primary", use_container_width=True):
                            ac["tipo_plano"] = "Definitivo"
                            ac["plano_nome"] = novo_plano_desc.strip() or "Acordo Combinado"
                            ac["ciclo_cobranca"] = novo_ciclo.strip() or "Mensal"
                            ac["valor_plano"] = float(novo_valor)
                            ac["proximo_vencimento"] = str(nova_dt_venc)
                            limite_bloq = nova_dt_venc + timedelta(days=CARENCIA_ACADEMIA_DIAS)
                            ac["mensalidade_saas"] = "Em dia" if nova_dt_venc >= date.today() else "Pendente"
                            if date.today() <= limite_bloq and ac.get("bloqueio_motivo") == "vencimento_carencia":
                                ac["status"] = "Ativa"
                                ac["bloqueio_motivo"] = ""
                            salvar_dados(dados)
                            st.success("Cobrança e vencimento salvos!")
                            st.rerun()

                    with st.expander(f"👥 Professores e Alunos ({len(profs_ac) + len(alunos_ac)}) — Graus, Bloqueio e Exclusão"):
                        usuarios_ac = profs_ac + alunos_ac
                        if not usuarios_ac:
                            st.write("Nenhum usuário nesta academia.")
                        else:
                            for usr in usuarios_ac:
                                bloq_u = usr.get("bloqueado", False)
                                icone_p = "🛡️ Prof." if usr["perfil"] == "Professor" else f"🥋 {usr.get('categoria', 'Aluno')}"
                                st_u = "<span class='status-recusado'>🔒 Bloqueado</span>" if bloq_u else "<span class='status-confirmado'>🟢 Ativo</span>"
                                cu1, cu2, cu3 = st.columns([3.2, 1.3, 0.7])
                                cu1.markdown(
                                    f"**{usr['nome']}** ({icone_p}) &nbsp; {st_u}<br>"
                                    f"<span style='font-size:12.5px;color:#CBD5E1;'>🥋 Faixa **{usr['faixa']} — {usr.get('graus', 0)}º grau** &nbsp;|&nbsp; CPF: `{usr.get('cpf', '')}`</span>",
                                    unsafe_allow_html=True
                                )
                                if bloq_u:
                                    if cu2.button("🔓 Liberar", key=f"unbloq_u_{usr['id']}", type="primary", use_container_width=True):
                                        usr["bloqueado"] = False
                                        salvar_dados(dados)
                                        st.rerun()
                                else:
                                    if cu2.button("🔒 Bloquear", key=f"bloq_u_{usr['id']}", use_container_width=True):
                                        usr["bloqueado"] = True
                                        salvar_dados(dados)
                                        st.rerun()
                                if cu3.button("🗑️", key=f"del_u_{usr['id']}", help="Excluir usuário"):
                                    excluir_usuario_individual(dados, usr["id"])
                                    salvar_dados(dados)
                                    st.rerun()

    # --- ABA MASTER 3: ACOMPANHAMENTO GERAL E SUPORTE ---
    with aba_geral:
        st.subheader("📊 Andamento Geral e Financeiro")
        total_checkins = len([c for c in dados["checkins"] if c.get("status") == "Confirmado"])
        total_mural = len(dados.get("mural", []))

        receita_mensal_est = 0.0
        for aid, ac in dados["academias"].items():
            if ac.get("status", "Ativa") == "Ativa" and ac.get("tipo_plano", "Definitivo") == "Definitivo":
                v = float(ac.get("valor_plano", 0))
                receita_mensal_est += (v / 12.0) if "anu" in str(ac.get("ciclo_cobranca", "")).lower() else v

        st.success(f"💰 **Receita Mensal Estimada (academias ativas):** {formatar_reais(receita_mensal_est)}/mês")
        st.info(f"**Resumo da Plataforma:** {total_academias} academia(s) • {total_professores} professor(es) • {total_alunos} aluno(s) • {total_checkins} presença(s) confirmada(s) • {total_mural} aviso(s) no mural.")

        st.markdown("**🔐 Redefinir Senha de Professor (Suporte Rápido)**")
        profs_todos = [u for u in dados["usuarios"] if u["perfil"] == "Professor"]
        if profs_todos:
            opcoes_profs = {f"{p['nome']} ({dados['academias'].get(p.get('academia_id',''), {}).get('nome_escola', '')}) - CPF: {p.get('cpf','')}": p for p in profs_todos}
            prof_sel_lbl = st.selectbox("Selecione o Professor:", list(opcoes_profs.keys()))
            nova_s_prof = st.text_input("Nova senha temporária para o professor", value="Tatame@2026")
            if st.button("Salvar Nova Senha do Professor", type="primary"):
                ok_s, msg_s = validar_senha_forte(nova_s_prof.strip())
                if not ok_s:
                    st.error(msg_s)
                else:
                    prof_alvo = opcoes_profs[prof_sel_lbl]
                    prof_alvo["senha"] = nova_s_prof.strip()
                    prof_alvo["senha_temporaria"] = True
                    salvar_dados(dados)
                    st.success(f"Senha de **{prof_alvo['nome']}** redefinida para `{nova_s_prof.strip()}`!")

    st.stop()

# --- TELA DE ACESSO (LOGIN OU NOVA ACADEMIA) ---
if st.session_state.usuario_logado is None:
    if LOGO_PATH:
        _, col_logo, _ = st.columns([1.2, 2, 1.2])
        with col_logo:
            st.image(LOGO_PATH, use_container_width=True)
    else:
        st.title("Tatame Pro")
        st.caption("Sistema de Gestão para Academias de Jiu-Jitsu")
    
    tab_entrar, tab_nova_academia = st.tabs(["🔑 Entrar na Conta", "🏛️ Criar Academia (Professor)"])
    
    with tab_entrar:
        with st.form("form_login"):
            cpf_digitado = st.text_input("CPF (somente números ou com pontos)", placeholder="000.000.000-00")
            senha_digitada = st.text_input("Senha", type="password", placeholder="Digite sua senha")
            manter_conectado = st.checkbox("Salvar meu acesso neste dispositivo (não pedir senha novamente)", value=True)
            entrar = st.form_submit_button("Acessar Conta", type="primary", use_container_width=True)
            
            if entrar:
                if eh_super_admin(cpf_digitado, senha_digitada):
                    st.session_state.usuario_logado = "SUPER_ADMIN"
                    if manter_conectado:
                        try:
                            st.query_params["s"] = gerar_token_super_admin()
                        except Exception:
                            pass
                    st.rerun()
                else:
                    cpf_limpo = limpar_cpf(cpf_digitado)
                    user_encontrado = next(
                        (u for u in dados["usuarios"] if limpar_cpf(u.get("cpf", "")) == cpf_limpo and u.get("senha") == senha_digitada),
                        None
                    )
                    if user_encontrado:
                        acad_u = dados["academias"].get(user_encontrado.get("academia_id", "ESC_1"), {})
                        if acad_u.get("status", "Ativa") == "Bloqueada" and user_encontrado.get("perfil") == "Professor":
                            if acad_u.get("mensalidade_saas") == "Teste Expirado":
                                st.error("⏰ Seu período de teste de 24 horas encerrou! Entre em contato com o suporte do Tatame Pro para liberar sua conta definitiva.")
                            else:
                                st.error("🔒 O acesso desta academia está temporariamente suspenso. Entre em contato com o suporte do Tatame Pro.")
                        elif user_encontrado.get("bloqueado", False):
                            st.error("🔒 Seu acesso está temporariamente bloqueado. Entre em contato com o seu professor/responsável.")
                        else:
                            st.session_state.usuario_logado = user_encontrado["id"]
                            if manter_conectado:
                                try:
                                    st.query_params["s"] = gerar_token_sessao(user_encontrado)
                                except Exception:
                                    pass
                            st.rerun()
                    else:
                        st.error("CPF ou senha incorretos. Se você é aluno, peça seu cadastro ao seu Professor.")

    with tab_nova_academia:
        st.subheader("Cadastrar Nova Academia")
        st.caption("A senha deve conter no mínimo 8 caracteres: 1 maiúscula, 1 minúscula, 1 número e 1 símbolo.")
        with st.form("form_criar_academia"):
            p_escola = st.text_input("Nome da Sua Academia / Equipe *", placeholder="")
            p_nome = st.text_input("Seu Nome Completo (Professor Responsável) *", placeholder="")
            col_p1, col_p2 = st.columns(2)
            p_cpf = col_p1.text_input("Seu CPF (será seu login) *", placeholder="000.000.000-00")
            p_email = col_p2.text_input("Seu E-mail *", placeholder="")
            
            col_p3, col_p4, col_p5 = st.columns(3)
            p_graus = col_p3.number_input("Graus na Preta", 0, 6, 0)
            p_senha = col_p4.text_input("Crie sua Senha *", type="password", placeholder="")
            p_codigo = col_p5.text_input("Código de Liberação *", type="password", placeholder="Digite o código")
            
            if st.form_submit_button("Criar Minha Academia e Entrar", type="primary", use_container_width=True):
                cpf_p_limpo = limpar_cpf(p_cpf)
                cod_digitado = p_codigo.strip().upper()
                ok_senha, msg_senha = validar_senha_forte(p_senha.strip())

                cod_encontrado = next(
                    (c for c in dados.get("codigos_liberacao", []) if c["codigo"].upper() == cod_digitado and c["status"] == "Disponível"),
                    None
                )
                cod_valido = (cod_encontrado is not None) or (CODIGO_LIBERACAO_SAAS != "" and cod_digitado == CODIGO_LIBERACAO_SAAS)

                if not cod_valido:
                    st.error("Código de liberação inválido ou já utilizado. Solicite um código ao suporte do Tatame Pro.")
                elif not p_escola.strip() or not p_nome.strip() or not cpf_p_limpo:
                    st.error("Preencha Nome da Academia, Seu Nome e CPF.")
                elif not ok_senha:
                    st.error(msg_senha)
                elif any(limpar_cpf(u.get("cpf", "")) == cpf_p_limpo for u in dados["usuarios"]):
                    st.error("Este CPF já está cadastrado no sistema.")
                else:
                    eh_teste_24h = False
                    if cod_encontrado is not None:
                        cod_encontrado["status"] = "Usado"
                        cod_encontrado["usado_por"] = f"{p_escola.strip().upper()} ({p_nome.strip()})"
                        eh_teste_24h = (cod_encontrado.get("tipo") == "Teste 24h")

                    ids_num = [int(k.split("_")[1]) for k in dados["academias"].keys() if "_" in k and k.split("_")[1].isdigit()]
                    novo_acad_id = f"ESC_{max(ids_num, default=0) + 1}"
                    expira_iso = (datetime.now() + timedelta(hours=24)).isoformat() if eh_teste_24h else ""

                    dados["academias"][novo_acad_id] = {
                        "nome_escola": p_escola.strip().upper(),
                        "link_app": LINK_PADRAO_APP,
                        "email_remetente": "",
                        "senha_app_gmail": "",
                        "chave_pix": "",
                        "link_pagamento": "",
                        "status": "Ativa",
                        "bloqueio_motivo": "",
                        "tipo_plano": "Teste 24h" if eh_teste_24h else "Definitivo",
                        "expira_em": expira_iso,
                        "mensalidade_saas": "Teste 24h" if eh_teste_24h else "Em dia",
                        "plano_nome": "Mensalidade",
                        "ciclo_cobranca": "Mensal",
                        "valor_plano": 0.0,
                        "proximo_vencimento": "" if eh_teste_24h else str(date.today() + timedelta(days=30)),
                        "criada_em": datetime.now().strftime("%d/%m/%Y")
                    }
                    novo_prof_id = max([u["id"] for u in dados["usuarios"]], default=0) + 1
                    novo_user = {
                        "id": novo_prof_id,
                        "academia_id": novo_acad_id,
                        "nome": p_nome.strip(),
                        "cpf": cpf_p_limpo,
                        "senha": p_senha.strip(),
                        "senha_temporaria": False,
                        "email": p_email.strip(),
                        "perfil": "Professor",
                        "faixa": "Preta",
                        "graus": p_graus,
                        "aulas_faixa": 0,
                        "aulas_grau": 0,
                        "meta_grau": 0,
                        "aulas_mes": 0,
                        "idade": 35,
                        "categoria": "Adulto",
                        "mensalidade": "Em dia",
                        "dia_vencimento": 10,
                        "foto_b64": "",
                        "pode_aprovar_presenca": True,
                        "bloqueado": False
                    }
                    dados["usuarios"].append(novo_user)
                    dados["mural"].append({
                        "academia_id": novo_acad_id,
                        "data": datetime.now().strftime("%d/%m/%Y"),
                        "titulo": f"🥋 Bem-vindos à {p_escola.strip().upper()}!",
                        "texto": "Acompanhe aqui os avisos, horários de treino e sua evolução rumo à próxima graduação. Oss!"
                    })
                    salvar_dados(dados)
                    st.session_state.usuario_logado = novo_prof_id
                    try:
                        st.query_params["s"] = gerar_token_sessao(novo_user)
                    except Exception:
                        pass
                    st.rerun()
    st.stop()

# --- USUÁRIO AUTENTICADO ---
usuario = next((u for u in dados["usuarios"] if u["id"] == st.session_state.usuario_logado), None)
if not usuario:
    st.session_state.usuario_logado = None
    st.rerun()

acad_id = usuario.get("academia_id", "ESC_1")
academia_atual = dados["academias"].get(acad_id, {"nome_escola": "ACADEMIA BJJ", "link_app": LINK_PADRAO_APP, "status": "Ativa"})

if academia_atual.get("status", "Ativa") == "Bloqueada" and usuario.get("perfil") == "Professor":
    if academia_atual.get("mensalidade_saas") == "Teste Expirado":
        st.error("⏰ Seu período de teste de 24 horas encerrou! Entre em contato com o suporte do Tatame Pro para ativar sua conta definitiva.")
    else:
        st.error("🔒 Seu acesso está temporariamente suspenso. Entre em contato com o suporte do Tatame Pro.")
    if st.button("Sair"):
        st.session_state.usuario_logado = None
        try:
            st.session_state["limpar_token_local"] = True
            st.query_params.clear()
        except Exception:
            pass
        st.rerun()
    st.stop()

is_prof = usuario["perfil"] == "Professor"
is_auxiliar = (not is_prof) and usuario.get("pode_aprovar_presenca", False)
pode_aprovar = is_prof or is_auxiliar
professor_principal = next((u for u in dados["usuarios"] if u["perfil"] == "Professor" and u.get("academia_id") == acad_id), None)

if is_prof and academia_atual.get("tipo_plano") == "Teste 24h" and academia_atual.get("expira_em"):
    try:
        dt_e = datetime.fromisoformat(academia_atual["expira_em"])
        st.info(f"🧪 **Modo Demonstração (24h):** Seu acesso de teste fica ativo até **{dt_e.strftime('%d/%m/%Y às %H:%M')}**.")
    except Exception:
        pass

# --- CABEÇALHO COMPACTO COM FOTO ---
col_h1, col_h2 = st.columns([4, 1])
with col_h1:
    if is_prof:
        badge = "🛡️ PROFESSOR"
    elif is_auxiliar:
        badge = "🤝 ALUNO AUXILIAR (PRESENÇA)"
    else:
        badge = "🥋 ALUNO"
    av_html = html_avatar(usuario)
    st.markdown(f"""
    <div class="profile-header">
        {av_html}
        <div>
            <div style="font-size: 19px; font-weight: 800; color: #FFFFFF; line-height: 1.2;">{usuario['nome']}</div>
            <div style="font-size: 13.5px; color: #CBD5E1; margin-top: 3px;">🏛️ <b>{academia_atual['nome_escola']}</b> &nbsp;|&nbsp; <span style="color:#F87171; font-weight:700;">{badge}</span></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
with col_h2:
    st.write("")
    if st.button("🚪 Sair", use_container_width=True):
        st.session_state.usuario_logado = None
        try:
            st.session_state["limpar_token_local"] = True
            st.query_params.clear()
        except Exception:
            pass
        st.rerun()

if usuario.get("senha_temporaria", False):
    st.warning("🔐 Você está usando uma **senha temporária**. Altere sua senha abaixo em **Foto e Segurança** para proteger sua conta.")

# --- ALERTAS DE META CONCLUÍDA (APENAS PROFESSOR) ---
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
        if st.button("OK, entendi", key=f"notif_{idx}"):
            notif["lida"] = True
            salvar_dados(dados)
            st.rerun()

# --- MENU DE NAVEGAÇÃO (4 ABAS) ---
aba_inicio, aba_evolucao, aba_agendar, aba_mural = st.tabs(["🏠 Início", "📈 Evolução", "📅 Agendar", "📢 Mural"])

# ==========================================
# ABA 1: INÍCIO
# ==========================================
with aba_inicio:
    if is_prof:
        graus_html = "".join(['<div class="stripe"></div>' for _ in range(usuario["graus"])]) if usuario["graus"] > 0 else "<span></span>"
        st.markdown(f"""
        <div class="belt-visual">
            <div class="belt-body" style="background: #1E293B; color: #FFFFFF;">
                Faixa Preta — {usuario['graus']}º Grau
            </div>
            <div class="belt-tip" style="background-color: #DC2626;">{graus_html}</div>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("⚙️ Configurações da Escola, Pagamento (PIX/Link), Graus e Gmail"):
            col_pg1, col_pg2 = st.columns([2, 1])
            meus_graus_prof = col_pg1.number_input("Seus Graus na Faixa Preta", 0, 6, usuario["graus"])
            if col_pg2.button("Salvar Grau", use_container_width=True):
                usuario["graus"] = meus_graus_prof
                salvar_dados(dados)
                st.rerun()
            st.markdown("---")
            novo_nome = st.text_input("Nome da Academia:", value=academia_atual["nome_escola"])
            novo_link = st.text_input("Link do Aplicativo:", value=academia_atual.get("link_app", LINK_PADRAO_APP))
            st.caption("💳 **Recebimento dos Alunos (leve e direto):** Configure Chave PIX e/ou Link de Pagamento para exibir ao aluno quando houver mensalidade pendente.")
            col_pay1, col_pay2 = st.columns(2)
            nova_chave_pix = col_pay1.text_input("Chave PIX da Academia", value=academia_atual.get("chave_pix", ""), placeholder="CPF, e-mail, telefone ou chave aleatória")
            novo_link_pag = col_pay2.text_input("Link de Pagamento (opcional)", value=academia_atual.get("link_pagamento", ""), placeholder="https://...")
            st.caption("📧 **Disparo automático por Gmail** (envia o acesso para o aluno e uma cópia para você ao cadastrar — use *Senha de App* de 16 letras do Google):")
            col_em1, col_em2 = st.columns(2)
            em_rem = col_em1.text_input("Gmail Remetente", value=academia_atual.get("email_remetente", ""))
            em_pass = col_em2.text_input("Senha de App do Gmail", value=academia_atual.get("senha_app_gmail", ""), type="password")
            if st.button("Salvar Configurações da Escola", type="primary"):
                academia_atual["nome_escola"] = novo_nome
                academia_atual["link_app"] = novo_link.strip()
                academia_atual["chave_pix"] = nova_chave_pix.strip()
                academia_atual["link_pagamento"] = novo_link_pag.strip()
                academia_atual["email_remetente"] = em_rem.strip()
                academia_atual["senha_app_gmail"] = em_pass.strip()
                salvar_dados(dados)
                st.success("Configurações salvas!")
                st.rerun()

        with st.expander("➕ Cadastrar Novo Aluno (E-mail + WhatsApp)"):
            n_cat = st.selectbox("Categoria do Aluno *", CATEGORIAS_OPCOES, index=3, key="cad_cat_aluno")
            opcoes_faixas_cad = faixas_por_categoria(n_cat)
            max_g_cad = max_graus_por_categoria(n_cat)

            with st.form("form_novo_aluno"):
                n_nome = st.text_input("Nome Completo do Aluno *")
                col_doc1, col_doc2 = st.columns(2)
                n_cpf = col_doc1.text_input("CPF do Aluno (login) *", placeholder="000.000.000-00")
                n_email = col_doc2.text_input("E-mail do Aluno *", placeholder="")
                
                col_s1, col_s2, col_s3 = st.columns(3)
                n_senha_temp = col_s1.text_input("Senha Temporária *", value="Tatame@2026", help="Mín. 8 caracteres: maiúscula, minúscula, número e símbolo")
                n_idade = col_s2.number_input("Idade", min_value=4, max_value=90, value=10 if n_cat in CATEGORIAS_KIDS else 25)
                n_dia_venc = col_s3.number_input("Dia Vencimento", min_value=1, max_value=31, value=10)
                
                col_n3, col_n4 = st.columns(2)
                n_faixa = col_n3.selectbox("Faixa Inicial", opcoes_faixas_cad)
                n_grau = col_n4.number_input("Graus", 0, max_g_cad, 0)
                
                col_n5, col_n6 = st.columns(2)
                n_aulas_feitas = col_n5.number_input("Aulas feitas no grau", 0, 1000, 0)
                n_meta = col_n6.number_input("Meta p/ Próximo Grau (0 = depois)", 0, 500, 30)
                
                if st.form_submit_button("Cadastrar Aluno e Gerar Acesso", type="primary", use_container_width=True):
                    cpf_limpo = limpar_cpf(n_cpf)
                    ok_s, msg_s = validar_senha_forte(n_senha_temp.strip())
                    if not n_nome.strip() or not cpf_limpo:
                        st.error("Preencha Nome e CPF do aluno.")
                    elif not ok_s:
                        st.error(f"Senha temporária inválida: {msg_s}")
                    elif any(limpar_cpf(u.get("cpf", "")) == cpf_limpo for u in dados["usuarios"]):
                        st.error("Já existe um usuário cadastrado com este CPF!")
                    else:
                        novo_id = max([u["id"] for u in dados["usuarios"]], default=0) + 1
                        dados["usuarios"].append({
                            "id": novo_id, "academia_id": acad_id, "nome": n_nome.strip(),
                            "cpf": cpf_limpo, "senha": n_senha_temp.strip(), "senha_temporaria": True,
                            "email": n_email.strip(), "perfil": "Aluno", "faixa": n_faixa, "graus": n_grau,
                            "aulas_faixa": n_aulas_feitas, "aulas_grau": n_aulas_feitas, "meta_grau": n_meta,
                            "aulas_mes": 0, "idade": n_idade, "categoria": n_cat, "mensalidade": "Em dia",
                            "dia_vencimento": int(n_dia_venc),
                            "foto_b64": "", "pode_aprovar_presenca": False, "bloqueado": False
                        })
                        dados["historico"].append({
                            "usuario_id": novo_id, "academia_id": acad_id,
                            "data": datetime.now().strftime("%d/%m/%Y"),
                            "conquista": f"Cadastro Inicial: Faixa {n_faixa} ({n_grau} graus)",
                            "obs": "Bem-vindo à equipe!"
                        })
                        if n_meta > 0 and n_aulas_feitas >= n_meta:
                            dados["alertas_prof"].append({"usuario_id": novo_id, "academia_id": acad_id, "data": datetime.now().strftime("%d/%m/%Y")})
                        salvar_dados(dados)
                        
                        enviado, msg_email = enviar_emails_cadastro(
                            n_email.strip(), usuario.get("email", ""), n_nome.strip(), cpf_limpo,
                            n_senha_temp.strip(), academia_atual["nome_escola"],
                            academia_atual.get("link_app", LINK_PADRAO_APP),
                            academia_atual.get("email_remetente", ""), academia_atual.get("senha_app_gmail", "")
                        )
                        
                        st.success(f"✅ Aluno **{n_nome}** cadastrado com sucesso!")
                        if enviado:
                            st.info(f"📧 {msg_email}")
                        else:
                            st.warning(f"ℹ️ {msg_email}")
                        
                        texto_wa = (
                            f"🥋 Bem-vindo à {academia_atual['nome_escola']}!\n\n"
                            f"Acesse o aplicativo Tatame Pro:\n{academia_atual.get('link_app', LINK_PADRAO_APP)}\n\n"
                            f"CPF: {cpf_limpo}\nSenha temporária: {n_senha_temp.strip()}\n"
                            f"(Ao entrar, troque sua senha por segurança). Oss!"
                        )
                        link_wa = f"https://wa.me/?text={quote(texto_wa)}"
                        st.markdown(f'<a href="{link_wa}" target="_blank" class="wa-btn">📲 Enviar Acesso pelo WhatsApp</a>', unsafe_allow_html=True)

        with st.expander("🤝 Alunos Auxiliares (Apenas Aceitar/Recusar Presença)"):
            st.caption("Escolha até **2 alunos** de confiança para ajudar a aprovar ou recusar check-ins nas aulas. Eles **não** poderão alterar nenhuma outra informação do sistema.")
            alunos_da_escola_aux = [u for u in dados["usuarios"] if u["perfil"] == "Aluno" and u.get("academia_id") == acad_id]
            if not alunos_da_escola_aux:
                st.info("Cadastre alunos primeiro para definir auxiliares.")
            else:
                mapa_nomes_aux = {f"{u['nome']} (Faixa {u['faixa']})": u["id"] for u in alunos_da_escola_aux}
                atuais_aux = [label for label, uid in mapa_nomes_aux.items() if any(u["id"] == uid and u.get("pode_aprovar_presenca", False) for u in alunos_da_escola_aux)]
                selecionados_aux = st.multiselect(
                    "Selecione até 2 alunos auxiliares:",
                    options=list(mapa_nomes_aux.keys()),
                    default=atuais_aux[:2],
                    max_selections=2
                )
                if st.button("💾 Salvar Permissões de Auxiliar", type="primary", use_container_width=True):
                    ids_permitidos = {mapa_nomes_aux[lbl] for lbl in selecionados_aux}
                    for u in alunos_da_escola_aux:
                        u["pode_aprovar_presenca"] = (u["id"] in ids_permitidos)
                    salvar_dados(dados)
                    st.success("Permissões de Alunos Auxiliares atualizadas!")
                    st.rerun()

        with st.expander("👥 Gerenciar Alunos, Vencimento, Bloqueio e Graduações"):
            alunos_da_escola = sorted(
                [u for u in dados["usuarios"] if u["perfil"] == "Aluno" and u.get("academia_id") == acad_id],
                key=lambda x: x["nome"].lower()
            )
            if not alunos_da_escola:
                st.info("Nenhum aluno cadastrado ainda.")
            else:
                opcoes_ger = {"-- Selecione um aluno para editar --": None}
                for al in alunos_da_escola:
                    opcoes_ger[f"{al['nome']} ({al.get('categoria', 'Adulto')}) — Faixa {al['faixa']} ({al['graus']}º grau)"] = al
                escolha_ger = st.selectbox(
                    "Selecione o aluno:",
                    options=list(opcoes_ger.keys()),
                    key="sel_gerenciar_aluno"
                )
                u = opcoes_ger[escolha_ger]
                if u is not None:
                    aulas_feitas_grau = u.get("aulas_grau", 0)
                    meta_ind = u.get("meta_grau", 0)
                    cat_atual = u.get("categoria", "Adulto")
                    dia_venc_u = int(u.get("dia_vencimento", 10) or 10)
                    bloq_u = bool(u.get("bloqueado", False))
                    tag_aux = " &nbsp; `🤝 AUXILIAR`" if u.get("pode_aprovar_presenca", False) else ""
                    tag_bloq_u = " &nbsp; `🔒 BLOQUEADO`" if bloq_u else ""
                    status_meta_txt = (
                        f"<span class='badge-negativo'>⚠️ Meta não definida | {aulas_feitas_grau} aulas</span>"
                        if meta_ind == 0 else
                        f"Meta: {meta_ind} | Feitas: {aulas_feitas_grau} | Faltam: **{max(0, meta_ind - aulas_feitas_grau)}**"
                    )
                    st.markdown(f"**{u['nome']}** (`{u.get('cpf', '')}`){tag_aux}{tag_bloq_u} — Faixa {u['faixa']} ({u['graus']} graus) • Venc. dia **{dia_venc_u:02d}**<br>{status_meta_txt}", unsafe_allow_html=True)

                    nova_cat = st.selectbox(
                        "Categoria", CATEGORIAS_OPCOES,
                        index=CATEGORIAS_OPCOES.index(cat_atual) if cat_atual in CATEGORIAS_OPCOES else 3,
                        key=f"cat_{u['id']}"
                    )
                    opcoes_faixas_u = faixas_por_categoria(nova_cat)
                    idx_f_u = opcoes_faixas_u.index(u["faixa"]) if u["faixa"] in opcoes_faixas_u else 0
                    max_g_u = max_graus_por_categoria(nova_cat, u["faixa"])

                    col_a, col_b, col_c, col_dv = st.columns([1.4, 0.9, 1.3, 1.0])
                    nova_faixa = col_a.selectbox("Faixa", opcoes_faixas_u, index=idx_f_u, key=f"f_{u['id']}")
                    novo_grau = col_b.number_input("Graus", 0, max_g_u, min(u["graus"], max_g_u), key=f"g_{u['id']}")
                    nova_mens = col_c.selectbox("Mensalidade", ["Em dia", "Pendente"], index=0 if u["mensalidade"]=="Em dia" else 1, key=f"m_{u['id']}")
                    novo_dia_venc = col_dv.number_input("Dia Venc.", 1, 31, dia_venc_u, key=f"dv_{u['id']}")

                    col_d, col_e, col_bl = st.columns([1.2, 1.2, 1.2])
                    novas_aulas_feitas = col_d.number_input("Aulas feitas", 0, 1000, aulas_feitas_grau, key=f"feitas_{u['id']}")
                    nova_meta_ind = col_e.number_input("Meta p/ Grau", 0, 500, meta_ind, key=f"meta_{u['id']}")
                    novo_bloq_u = col_bl.checkbox("Bloquear aluno", value=bloq_u, key=f"blq_chk_{u['id']}")

                    if st.button(f"💾 Salvar {u['nome']}", key=f"btn_{u['id']}", type="primary", use_container_width=True):
                        graduou_manual = (nova_faixa != u["faixa"] or novo_grau != u["graus"])
                        if graduou_manual:
                            texto_conquista = f"Faixa {nova_faixa} - {novo_grau}º Grau"
                            hoje_str = datetime.now().strftime("%d/%m/%Y")
                            dados["historico"].append({"usuario_id": u["id"], "academia_id": acad_id, "data": hoje_str, "conquista": texto_conquista, "obs": "Parabéns pela sua evolução no tatame!"})
                            dados["notificacoes"].append({"usuario_id": u["id"], "academia_id": acad_id, "data": hoje_str, "mensagem": f"O Professor graduou você para {texto_conquista}!", "lida": False})
                            u["aulas_grau"] = 0
                            if nova_faixa != u["faixa"]:
                                u["aulas_faixa"] = 0
                        else:
                            diferenca = novas_aulas_feitas - aulas_feitas_grau
                            u["aulas_grau"] = novas_aulas_feitas
                            u["aulas_faixa"] = max(0, u.get("aulas_faixa", 0) + diferenca)
                        u["categoria"] = nova_cat
                        u["faixa"] = nova_faixa
                        u["graus"] = novo_grau
                        u["meta_grau"] = nova_meta_ind
                        u["mensalidade"] = nova_mens
                        u["dia_vencimento"] = int(novo_dia_venc)
                        u["bloqueado"] = bool(novo_bloq_u)
                        if nova_meta_ind > 0 and u["aulas_grau"] >= nova_meta_ind:
                            if not any(a["usuario_id"] == u["id"] for a in dados["alertas_prof"]):
                                dados["alertas_prof"].append({"usuario_id": u["id"], "academia_id": acad_id, "data": datetime.now().strftime("%d/%m/%Y")})
                        salvar_dados(dados)
                        st.success(f"Cadastro de {u['nome']} atualizado!")
                        st.rerun()

                    st.markdown("---")
                    st.markdown("**🔑 Esqueceu a senha? Gerar nova senha para o aluno**")
                    if st.button("🔄 Gerar Nova Senha Temporária", key=f"btn_reset_senha_{u['id']}", use_container_width=True):
                        digitos = "".join(secrets.choice("0123456789") for _ in range(6))
                        nova_senha_aluno = f"Bjj@{digitos}"
                        u["senha"] = nova_senha_aluno
                        u["senha_temporaria"] = True
                        salvar_dados(dados)
                        st.session_state[f"nova_senha_gerada_{u['id']}"] = nova_senha_aluno
                        st.rerun()

                    senha_exibir = st.session_state.get(f"nova_senha_gerada_{u['id']}", "")
                    if senha_exibir:
                        st.success(f"Nova senha gerada para **{u['nome']}**: **`{senha_exibir}`**")
                        texto_wa_senha = (
                            f"🥋 Olá, {u['nome']}! Sua senha do aplicativo Tatame Pro foi redefinida.\n\n"
                            f"Acesse: {academia_atual.get('link_app', LINK_PADRAO_APP)}\n"
                            f"CPF: {u.get('cpf', '')}\n"
                            f"Nova senha temporária: {senha_exibir}\n"
                            f"(Ao entrar, altere sua senha por segurança). Oss!"
                        )
                        link_wa_senha = f"https://wa.me/?text={quote(texto_wa_senha)}"
                        st.markdown(
                            f'<a href="{link_wa_senha}" target="_blank" class="wa-btn">📲 Enviar Nova Senha no WhatsApp</a>',
                            unsafe_allow_html=True
                        )
    else:
        if professor_principal:
            st.markdown(f"""
            <div class="prof-badge-card">
                <span style="font-size: 12px; color: #94A3B8;">PROFESSOR RESPONSÁVEL</span><br>
                <b>🥋 {professor_principal['nome']}</b> — Faixa Preta ({professor_principal['graus']}º Grau)
            </div>
            """, unsafe_allow_html=True)

        cor_fundo, cor_texto, cor_ponteira = CORES_FAIXA.get(usuario["faixa"], ("#FFFFFF", "#000000", "#111111"))
        graus_html = "".join(['<div class="stripe"></div>' for _ in range(usuario["graus"])]) if usuario["graus"] > 0 else "<span></span>"
        st.markdown(f"""
        <div class="belt-visual">
            <div class="belt-body" style="background: {cor_fundo}; color: {cor_texto};">
                Faixa {usuario['faixa']} ({usuario['categoria']}) — Grau {usuario['graus']}
            </div>
            <div class="belt-tip" style="background-color: {cor_ponteira};">{graus_html}</div>
        </div>
        """, unsafe_allow_html=True)

        feitas_no_grau = usuario.get("aulas_grau", 0)
        meta_aluno = usuario.get("meta_grau", 0)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"""
            <div class="stat-card">
                <div style="font-size: 32px; font-weight: 800;">{feitas_no_grau}</div>
                <div style="font-size: 14px; color: #CBD5E1;">Aulas no grau atual</div>
            </div>
            """, unsafe_allow_html=True)
        with c2:
            if meta_aluno > 0:
                faltam = max(0, meta_aluno - feitas_no_grau)
                st.markdown(f"""
                <div class="stat-card-red">
                    <div style="font-size: 32px; font-weight: 800;">{faltam}</div>
                    <div style="font-size: 14px;">Faltam p/ graduação</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div class="stat-card-gray">
                    <div style="font-size: 20px; font-weight: 800; padding: 8px 0;">A definir</div>
                    <div style="font-size: 13px;">Aguardando meta</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown(f"<div style='text-align:center; margin-top:10px; font-size:15px;'>Total na faixa: <b>{usuario['aulas_faixa']}</b> &nbsp;|&nbsp; Mensalidade: <b>{'🟢 Em dia' if usuario['mensalidade'] == 'Em dia' else '🔴 Pendente'}</b> (Venc. dia {int(usuario.get('dia_vencimento', 10)):02d})</div>", unsafe_allow_html=True)
        if usuario.get("mensalidade") != "Em dia":
            exibir_dados_pagamento_academia(academia_atual)
        if is_auxiliar:
            st.info("🤝 Você tem permissão de **Aluno Auxiliar**: pode aceitar ou recusar presenças dos alunos na aba **📅 Agendar**.")

    with st.expander("📸 Foto de Perfil e 🔒 Alterar Senha", expanded=usuario.get("senha_temporaria", False)):
        st.markdown("**📷 Foto de Perfil (aparece no topo, nas presenças e no pódio do ranking)**")
        foto_up = st.file_uploader("Escolha uma foto (JPG ou PNG)", type=["jpg", "jpeg", "png", "webp"], key="up_foto_perfil")
        col_f1, col_f2 = st.columns(2)
        if col_f1.button("💾 Salvar Foto", type="primary", use_container_width=True):
            if foto_up is not None:
                usuario["foto_b64"] = processar_foto_upload(foto_up)
                salvar_dados(dados)
                st.success("Foto atualizada!")
                st.rerun()
            else:
                st.warning("Selecione uma imagem primeiro.")
        if usuario.get("foto_b64") and col_f2.button("🗑️ Remover Foto", use_container_width=True):
            usuario["foto_b64"] = ""
            salvar_dados(dados)
            st.rerun()

        st.markdown("---")
        st.markdown("**🔒 Alterar Minha Senha** *(mín. 8 caracteres: maiúscula, minúscula, número e símbolo)*")
        with st.form("form_trocar_senha"):
            senha_atual = st.text_input("Senha Atual", type="password")
            nova_senha = st.text_input("Nova Senha Pessoal", type="password", placeholder="")
            conf_senha = st.text_input("Confirme a Nova Senha", type="password")
            if st.form_submit_button("Salvar Nova Senha", type="primary", use_container_width=True):
                ok_s, msg_s = validar_senha_forte(nova_senha.strip())
                if senha_atual != usuario.get("senha"):
                    st.error("A senha atual está incorreta.")
                elif not ok_s:
                    st.error(msg_s)
                elif nova_senha != conf_senha:
                    st.error("A confirmação da nova senha não confere.")
                else:
                    usuario["senha"] = nova_senha.strip()
                    usuario["senha_temporaria"] = False
                    salvar_dados(dados)
                    try:
                        st.query_params["s"] = gerar_token_sessao(usuario)
                    except Exception:
                        pass
                    st.success("✅ Senha alterada com sucesso!")
                    st.rerun()

# ==========================================
# ABA 2: EVOLUÇÃO
# ==========================================
with aba_evolucao:
    alunos_lista = [u for u in dados["usuarios"] if u["perfil"] == "Aluno" and u.get("academia_id") == acad_id]
    
    if is_prof:
        st.subheader("📊 Evolução por Aluno")
        if not alunos_lista:
            st.info("Nenhum aluno cadastrado ainda.")
            aluno_alvo = None
        else:
            busca_nome_evol = st.text_input(
                "🔍 Buscar aluno pelo nome",
                placeholder="Digite parte do nome para filtrar...",
                key="busca_evolucao_aluno"
            ).strip().lower()

            alunos_ordenados = sorted(alunos_lista, key=lambda x: x["nome"].lower())
            if busca_nome_evol:
                alunos_filtrados = [al for al in alunos_ordenados if busca_nome_evol in al["nome"].lower()]
            else:
                alunos_filtrados = alunos_ordenados

            if not alunos_filtrados:
                st.warning("Nenhum aluno encontrado com esse nome.")
                aluno_alvo = None
            else:
                opcoes_alunos = {"-- Selecione um aluno --": None}
                for al in alunos_filtrados:
                    opcoes_alunos[f"{al['nome']} (Faixa {al['faixa']} - {al['graus']} graus)"] = al
                escolha_al = st.selectbox("Escolher aluno:", list(opcoes_alunos.keys()), label_visibility="collapsed")
                aluno_alvo = opcoes_alunos[escolha_al]
    else:
        aluno_alvo = usuario

    if aluno_alvo:
        feitas_alvo = aluno_alvo.get("aulas_grau", 0)
        meta_alvo = aluno_alvo.get("meta_grau", 0)
        if meta_alvo > 0:
            faltam_alvo = max(0, meta_alvo - feitas_alvo)
            progresso = min(100, int((feitas_alvo / meta_alvo) * 100))
            col_g1, col_g2 = st.columns([1, 1.4])
            with col_g1:
                st.markdown(f"""
                <div style="display: flex; justify-content: center; padding: 6px;">
                    <div style="width: 126px; height: 126px; border-radius: 50%; background: conic-gradient(#DC2626 {progresso * 3.6}deg, #2A354B 0deg); display: flex; justify-content: center; align-items: center;">
                        <div style="width: 96px; height: 96px; border-radius: 50%; background-color: #0F131C; display: flex; flex-direction: column; justify-content: center; align-items: center;">
                            <span style="font-size: 24px; font-weight: 800; color: #FFF;">{progresso}%</span>
                            <span style="font-size: 11px; color: #CBD5E1;">Concluído</span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with col_g2:
                st.markdown(f"""
                <div style="margin-top: 6px;">
                    <div style="font-size: 20px; font-weight: 800;">{feitas_alvo} <span style="font-size: 14px; font-weight: normal; color: #CBD5E1;">de {meta_alvo} aulas</span></div>
                    <div style="background-color: #DC2626; color: white; padding: 10px; border-radius: 10px; margin-top: 8px; text-align: center;">
                        <b style="font-size: 20px;">{faltam_alvo}</b><br>
                        <span style="font-size: 13px;">Aulas restantes p/ graduar</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info(f"**{aluno_alvo['nome']}** tem **{feitas_alvo} aulas** neste grau (meta ainda não definida).")

    st.divider()
    st.subheader("🏆 Ranking de Frequência")
    tipo_rank = st.radio("Período:", ["Ranking Semanal", "Ranking Mensal"], horizontal=True, label_visibility="collapsed")
    modo_rank = "semanal" if tipo_rank == "Ranking Semanal" else "mensal"

    lista_rank = []
    for al in alunos_lista:
        qtd = contar_presencas_periodo(al["id"], acad_id, modo=modo_rank)
        lista_rank.append((al, qtd))
    lista_rank.sort(key=lambda x: (-x[1], x[0]["nome"]))

    if not lista_rank:
        st.info("Nenhum aluno no ranking ainda.")
    else:
        top3 = lista_rank[:3]
        p1_html = ""
        p2_html = ""
        p3_html = ""

        if len(top3) >= 1:
            al1, q1 = top3[0]
            av1 = html_avatar(al1, "podium-avatar", "podium-avatar-ph", "#FDE047", "#CA8A04")
            p1_html = f"""
            <div class="podium-col">
                <div style="font-size: 20px; margin-bottom: 2px;">👑</div>
                {av1}
                <div class="podium-name">{al1['nome'].split()[0]}</div>
                <div class="podium-step step-1">
                    <span style="font-size: 20px;">1º</span>
                    <span style="font-size: 13px;">🔥 {q1} aula(s)</span>
                </div>
            </div>"""
        if len(top3) >= 2:
            al2, q2 = top3[1]
            av2 = html_avatar(al2, "podium-avatar", "podium-avatar-ph", "#CBD5E1", "#64748B")
            p2_html = f"""
            <div class="podium-col">
                {av2}
                <div class="podium-name">{al2['nome'].split()[0]}</div>
                <div class="podium-step step-2">
                    <span style="font-size: 18px;">2º</span>
                    <span style="font-size: 13px;">🔥 {q2} aula(s)</span>
                </div>
            </div>"""
        if len(top3) >= 3:
            al3, q3 = top3[2]
            av3 = html_avatar(al3, "podium-avatar", "podium-avatar-ph", "#FDBA74", "#B45309")
            p3_html = f"""
            <div class="podium-col">
                {av3}
                <div class="podium-name">{al3['nome'].split()[0]}</div>
                <div class="podium-step step-3">
                    <span style="font-size: 17px;">3º</span>
                    <span style="font-size: 13px;">🔥 {q3} aula(s)</span>
                </div>
            </div>"""

        st.markdown(f'<div class="podium-wrap">{p2_html}{p1_html}{p3_html}</div>', unsafe_allow_html=True)

        if len(lista_rank) > 3:
            for pos, (al, qtd) in enumerate(lista_rank[3:], start=4):
                st.write(f"**{pos}º** — {al['nome']} (🔥 {qtd} aula(s) confirmada(s))")

    st.divider()
    if is_prof:
        ultimas_por_aluno = {}
        for idx_h, h in enumerate(dados["historico"]):
            if h.get("academia_id") == acad_id:
                ultimas_por_aluno[h["usuario_id"]] = (idx_h, h)

        with st.expander(f"📜 Última Graduação por Aluno ({len(ultimas_por_aluno)} — ver lista)"):
            if not ultimas_por_aluno:
                st.write("Nenhuma graduação registrada ainda.")
            else:
                for uid, (idx_real_h, h) in reversed(list(ultimas_por_aluno.items())):
                    aluno_info = next((u for u in alunos_lista if u["id"] == uid), None)
                    if aluno_info:
                        with st.container(border=True):
                            ch1, ch2 = st.columns([5, 1])
                            ch1.markdown(f"**👤 {aluno_info['nome']}** — 🥋 {h['conquista']}<br><span style='font-size:13px; color:#94A3B8;'>📅 {h['data']}</span>", unsafe_allow_html=True)
                            if ch2.button("🗑️", key=f"del_grad_{idx_real_h}", help="Excluir este registro de graduação"):
                                dados["historico"].pop(idx_real_h)
                                salvar_dados(dados)
                                st.rerun()
    else:
        st.subheader("📜 Meu Histórico de Graduação")
        hist_filtrado = [h for h in dados["historico"] if h["usuario_id"] == usuario["id"]]
        if not hist_filtrado:
            st.write("Nenhum registro de graduação encontrado ainda.")
        else:
            for h in reversed(hist_filtrado):
                with st.container(border=True):
                    st.markdown(f"**🥋 {h['conquista']}** — 📅 {h['data']}")
                    st.caption(h['obs'])

# ==========================================
# ABA 3: AGENDAR
# ==========================================
with aba_agendar:
    grade_escola = [g for g in dados.get("grade_semanal", []) if g.get("academia_id") == acad_id]
    
    if is_prof:
        with st.expander("🗓️ Configurar Grade Fixa da Semana (Salva p/ todas as semanas e anos)"):
            dias_escolhidos_form = st.multiselect(
                "Dias da semana:", DIAS_SEMANA, default=["Segunda-feira", "Quarta-feira", "Sexta-feira"]
            )
            col_gs1, col_gs2 = st.columns(2)
            hora_sem = col_gs1.text_input("Horário (ex: 19:30)", value="19:30")
            turma_sem = col_gs2.selectbox("Turma", TURMAS_OPCOES)
            
            if st.button("💾 Salvar na Grade Permanente", type="primary", use_container_width=True):
                if not dias_escolhidos_form:
                    st.warning("Selecione pelo menos um dia.")
                else:
                    adicionados = 0
                    for d_nome in dias_escolhidos_form:
                        dia_idx = DIAS_SEMANA.index(d_nome)
                        ja_existe = any(
                            g["dia_semana"] == dia_idx and g["horario"].strip() == hora_sem.strip() and g["turma"] == turma_sem
                            for g in grade_escola
                        )
                        if not ja_existe:
                            novo_gid = max([g["id"] for g in dados["grade_semanal"]], default=0) + 1
                            dados["grade_semanal"].append({
                                "id": novo_gid, "academia_id": acad_id,
                                "dia_semana": dia_idx, "horario": hora_sem.strip(), "turma": turma_sem
                            })
                            adicionados += 1
                    salvar_dados(dados)
                    if adicionados > 0:
                        st.success(f"{adicionados} horário(s) salvo(s) permanentemente!")
                        st.rerun()
                    else:
                        st.info("Esses horários já existem na grade.")

            st.markdown("---")
            st.markdown("**📋 Horários Ativos na Grade:**")
            if not grade_escola:
                st.info("Nenhuma aula fixa cadastrada.")
            else:
                grupos_grade = {i: [] for i in range(7)}
                for g in sorted(grade_escola, key=lambda x: (x["dia_semana"], x["horario"])):
                    grupos_grade.setdefault(g["dia_semana"], []).append(g)
                dias_com_aula = [i for i in range(7) if grupos_grade.get(i)]
                abas_grade = st.tabs([DIAS_CURTOS[i] for i in dias_com_aula])
                for aba, dia_idx in zip(abas_grade, dias_com_aula):
                    with aba:
                        for g in grupos_grade[dia_idx]:
                            col_ed1, col_ed2, col_ed3, col_ed4 = st.columns([1.4, 0.9, 1.8, 0.9])
                            col_ed1.markdown(f"**{DIAS_CURTOS[g['dia_semana']]}**")
                            novo_h = col_ed2.text_input("Hora", value=g["horario"], key=f"ed_h_{g['id']}", label_visibility="collapsed")
                            idx_turma = TURMAS_OPCOES.index(g["turma"]) if g["turma"] in TURMAS_OPCOES else 0
                            nova_t = col_ed3.selectbox("Turma", TURMAS_OPCOES, index=idx_turma, key=f"ed_t_{g['id']}", label_visibility="collapsed")
                            with col_ed4:
                                cb1, cb2 = st.columns(2)
                                if cb1.button("💾", key=f"sv_g_{g['id']}"):
                                    g["horario"] = novo_h.strip()
                                    g["turma"] = nova_t
                                    salvar_dados(dados)
                                    st.rerun()
                                if cb2.button("🗑️", key=f"dl_g_{g['id']}"):
                                    dados["grade_semanal"] = [item for item in dados["grade_semanal"] if item["id"] != g["id"]]
                                    salvar_dados(dados)
                                    st.rerun()

        with st.expander("📌 Adicionar Aula Extra (Dia específico)"):
            col_av1, col_av2, col_av3 = st.columns(3)
            data_aula = col_av1.date_input("Data", value=date.today(), key="data_aula_extra")
            hora_aula = col_av2.text_input("Horário", value="10:00", key="hora_avulsa")
            turma_aula = col_av3.selectbox("Turma", TURMAS_OPCOES, index=5, key="turma_avulsa")
            if st.button("Adicionar Aula Extra"):
                novo_id = max([t["id"] for t in dados["treinos"]], default=100) + 1
                dados["treinos"].append({"id": novo_id, "academia_id": acad_id, "data": str(data_aula), "horario": hora_aula.strip(), "turma": turma_aula})
                salvar_dados(dados)
                st.rerun()

        extras_prof = sorted(
            [t for t in dados.get("treinos", []) if t.get("academia_id") == acad_id],
            key=lambda x: (x["data"], x["horario"])
        )
        for t in extras_prof:
            try:
                data_fmt = datetime.strptime(t["data"], "%Y-%m-%d").strftime("%d/%m/%Y")
            except Exception:
                data_fmt = t["data"]
            with st.container(border=True):
                c_t1, c_t2 = st.columns([2.2, 1])
                c_t1.markdown(f"**{data_fmt} — ⏰ {t['horario']} — {t['turma']}**")
                if c_t2.button("🗑️ Apagar", key=f"del_extra_{t['id']}", use_container_width=True):
                    dados["treinos"] = [tr for tr in dados["treinos"] if tr["id"] != t["id"]]
                    salvar_dados(dados)
                    st.rerun()
    else:
        if "dia_escolhido_cal" not in st.session_state or not isinstance(st.session_state.dia_escolhido_cal, date):
            st.session_state.dia_escolhido_cal = date.today()

        pode_checkin, motivo_bloq, tipo_bloq = avaliar_situacao_checkin(usuario, academia_atual)
        if not pode_checkin:
            st.error(f"🔒 {motivo_bloq}")
            if tipo_bloq == "aluno_pagamento":
                exibir_dados_pagamento_academia(academia_atual)

        def _mover_semana(delta_dias):
            st.session_state.dia_escolhido_cal = st.session_state.dia_escolhido_cal + timedelta(days=delta_dias)
            st.session_state["data_picker_cal"] = st.session_state.dia_escolhido_cal

        def _definir_dia(nova_dt):
            st.session_state.dia_escolhido_cal = nova_dt
            st.session_state["data_picker_cal"] = nova_dt

        def _ao_mudar_picker():
            val_p = st.session_state.get("data_picker_cal")
            if isinstance(val_p, date):
                st.session_state.dia_escolhido_cal = val_p

        if "data_picker_cal" not in st.session_state:
            st.session_state["data_picker_cal"] = st.session_state.dia_escolhido_cal

        col_nav1, col_nav2, col_nav3 = st.columns([1, 2, 1])
        col_nav1.button(
            "⬅️ Ant.",
            key="btn_semana_ant",
            on_click=_mover_semana,
            args=(-7,),
            use_container_width=True
        )
        col_nav2.date_input(
            "Data",
            key="data_picker_cal",
            on_change=_ao_mudar_picker,
            label_visibility="collapsed"
        )
        col_nav3.button(
            "Próx. ➡️",
            key="btn_semana_prox",
            on_click=_mover_semana,
            args=(7,),
            use_container_width=True
        )

        dia_selecionado = st.session_state.dia_escolhido_cal
        inicio_semana = dia_selecionado - timedelta(days=dia_selecionado.weekday())
        cols_dias = st.columns(7)
        for i in range(7):
            dia_atual = inicio_semana + timedelta(days=i)
            tem_aula = len(obter_aulas_da_data(dia_atual, acad_id)) > 0
            marcador = "🟢" if tem_aula else "⚪"
            selecionado = (dia_atual == dia_selecionado)
            cols_dias[i].button(
                f"{DIAS_CURTOS[i]} {dia_atual.day:02d}\n{marcador}",
                key=f"cal_btn_{dia_atual}",
                on_click=_definir_dia,
                args=(dia_atual,),
                type="primary" if selecionado else "secondary",
                use_container_width=True
            )

        st.markdown(f"#### 📅 {DIAS_SEMANA[dia_selecionado.weekday()]} ({dia_selecionado.strftime('%d/%m/%Y')})")
        treinos_do_dia = obter_aulas_da_data(dia_selecionado, acad_id)

        if not treinos_do_dia:
            st.info("Nenhuma aula cadastrada para este dia.")
        else:
            for t in treinos_do_dia:
                with st.container(border=True):
                    c_t1, c_t2 = st.columns([2.2, 1])
                    c_t1.markdown(f"**⏰ {t['horario']} — {t['turma']}**")

                    try:
                        data_aula_obj = datetime.strptime(t["data"], "%Y-%m-%d").date()
                    except Exception:
                        data_aula_obj = None
                    grade_em_feriado = (
                        t.get("origem") == "semanal"
                        and data_aula_obj is not None
                        and data_eh_feriado(data_aula_obj, acad_id)
                    )

                    meu_checkin = next((c for c in dados["checkins"] if c.get("chave_unica") == t["chave_unica"] and c["usuario_id"] == usuario["id"]), None)
                    if grade_em_feriado and not meu_checkin:
                        c_t2.markdown("**Feriado**")
                    elif meu_checkin:
                        if meu_checkin["status"] == "Pendente":
                            c_t2.markdown("<span class='status-pendente'>⏳ Pendente</span>", unsafe_allow_html=True)
                        elif meu_checkin["status"] == "Confirmado":
                            c_t2.markdown("<span class='status-confirmado'>✅ Aceito</span>", unsafe_allow_html=True)
                        else:
                            c_t2.markdown("<span class='status-recusado'>❌ Recusado</span>", unsafe_allow_html=True)
                    elif not pode_checkin:
                        c_t2.markdown("<span class='status-recusado'>🔒 Bloqueado</span>", unsafe_allow_html=True)
                    else:
                        if c_t2.button("Fazer Check-in", key=f"chk_{t['chave_unica']}", type="primary", use_container_width=True):
                            novo_cid = max([c["id"] for c in dados["checkins"]], default=0) + 1
                            dados["checkins"].append({
                                "id": novo_cid, "academia_id": acad_id, "chave_unica": t["chave_unica"],
                                "usuario_id": usuario["id"], "usuario_nome": usuario["nome"],
                                "data": t["data"], "horario": t["horario"], "turma": t["turma"], "status": "Pendente"
                            })
                            salvar_dados(dados)
                            st.rerun()

                    lista_aula = [c for c in dados["checkins"] if c.get("chave_unica") == t["chave_unica"] and c.get("academia_id") == acad_id]
                    if lista_aula:
                        st.markdown("<div style='font-size:13.5px; color:#94A3B8; margin-top:6px; font-weight:700;'>📋 Lista de Presença desta aula:</div>", unsafe_allow_html=True)
                        for p in lista_aula:
                            mini_av = html_mini_avatar_por_id(p["usuario_id"], p["usuario_nome"])
                            if p["status"] == "Confirmado":
                                tag_st = "<span class='status-confirmado'>✅ Aceito</span>"
                            elif p["status"] == "Recusado":
                                tag_st = "<span class='status-recusado'>❌ Recusado</span>"
                            else:
                                tag_st = "<span class='status-pendente'>⏳ Pendente</span>"

                            if pode_aprovar and t["data"] == str(date.today()):
                                cp1, cp2, cp3 = st.columns([2.8, 0.8, 0.8])
                                cp1.markdown(f"<div class='checkin-row'>{mini_av}<div><b>{p['usuario_nome']}</b> &nbsp; {tag_st}</div></div>", unsafe_allow_html=True)
                                if p["status"] != "Confirmado":
                                    if cp2.button("✅", key=f"aceitar_{p['id']}", help="Aceitar presença", use_container_width=True):
                                        p["status"] = "Confirmado"
                                        for u in dados["usuarios"]:
                                            if u["id"] == p["usuario_id"]:
                                                u["aulas_faixa"] += 1
                                                u["aulas_grau"] = u.get("aulas_grau", 0) + 1
                                                meta_u = u.get("meta_grau", 0)
                                                if meta_u > 0 and u["aulas_grau"] >= meta_u:
                                                    if not any(a["usuario_id"] == u["id"] for a in dados["alertas_prof"]):
                                                        dados["alertas_prof"].append({"usuario_id": u["id"], "academia_id": acad_id, "data": datetime.now().strftime("%d/%m/%Y")})
                                        salvar_dados(dados)
                                        st.rerun()
                                if p["status"] != "Recusado":
                                    if cp3.button("❌", key=f"recusar_{p['id']}", help="Recusar presença (faltou)", use_container_width=True):
                                        estava_confirmado = (p["status"] == "Confirmado")
                                        p["status"] = "Recusado"
                                        if estava_confirmado:
                                            for u in dados["usuarios"]:
                                                if u["id"] == p["usuario_id"]:
                                                    u["aulas_faixa"] = max(0, u["aulas_faixa"] - 1)
                                                    u["aulas_grau"] = max(0, u.get("aulas_grau", 0) - 1)
                                        salvar_dados(dados)
                                        st.rerun()
                            else:
                                st.markdown(f"<div class='checkin-row'>{mini_av}<div><b>{p['usuario_nome']}</b> — {tag_st}</div></div>", unsafe_allow_html=True)

    if pode_aprovar:
        hoje_aprovacao = str(date.today())
        pendentes_gerais = [c for c in dados["checkins"] if c["status"] == "Pendente" and c.get("academia_id") == acad_id and c.get("data") == hoje_aprovacao]
        if pendentes_gerais:
            st.divider()
            st.subheader("⏳ Check-ins Aguardando Aprovação")
            for p in pendentes_gerais:
                mini_av = html_mini_avatar_por_id(p["usuario_id"], p["usuario_nome"])
                col_p1, col_p2, col_p3 = st.columns([2.8, 0.9, 0.9])
                col_p1.markdown(
                    f"<div class='checkin-row'>{mini_av}<div><b>{p['usuario_nome']}</b><br><span style='font-size:13px; color:#94A3B8;'>{p['turma']} • {p['data']} às {p['horario']}</span></div></div>",
                    unsafe_allow_html=True
                )
                if col_p2.button("✅ Aceitar", key=f"conf_all_{p['id']}", type="primary", use_container_width=True):
                    p["status"] = "Confirmado"
                    for u in dados["usuarios"]:
                        if u["id"] == p["usuario_id"]:
                            u["aulas_faixa"] += 1
                            u["aulas_grau"] = u.get("aulas_grau", 0) + 1
                            meta_u = u.get("meta_grau", 0)
                            if meta_u > 0 and u["aulas_grau"] >= meta_u:
                                if not any(a["usuario_id"] == u["id"] for a in dados["alertas_prof"]):
                                    dados["alertas_prof"].append({"usuario_id": u["id"], "academia_id": acad_id, "data": datetime.now().strftime("%d/%m/%Y")})
                    salvar_dados(dados)
                    st.rerun()
                if col_p3.button("❌ Recusar", key=f"rec_all_{p['id']}", use_container_width=True):
                    p["status"] = "Recusado"
                    salvar_dados(dados)
                    st.rerun()

# ==========================================
# ABA 4: MURAL DE AVISOS
# ==========================================
with aba_mural:
    st.subheader("📢 Mural da Academia")
    if is_prof:
        with st.expander("➕ Publicar Novo Aviso"):
            tit_aviso = st.text_input("Título do Aviso")
            txt_aviso = st.text_area("Mensagem")
            if st.button("Publicar no Mural", type="primary"):
                if tit_aviso.strip():
                    dados["mural"].append({"academia_id": acad_id, "data": datetime.now().strftime("%d/%m/%Y"), "titulo": tit_aviso, "texto": txt_aviso})
                    salvar_dados(dados)
                    st.rerun()

    avisos_escola = [(i, av) for i, av in enumerate(dados["mural"]) if av.get("academia_id") == acad_id]
    if not avisos_escola:
        st.info("Nenhum aviso publicado ainda.")
    for idx_real, aviso in reversed(avisos_escola):
        with st.container(border=True):
            col_av1, col_av2 = st.columns([4.5, 1])
            with col_av1:
                st.markdown(f"**{aviso['titulo']}**")
                st.caption(f"📅 {aviso['data']}")
            with col_av2:
                if is_prof and st.button("🗑️", key=f"del_aviso_{idx_real}"):
                    dados["mural"].pop(idx_real)
                    salvar_dados(dados)
                    st.rerun()
            st.write(aviso["texto"])
