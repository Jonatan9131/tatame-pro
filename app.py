import streamlit as st
import json
import os
import re
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, date, timedelta

st.set_page_config(page_title="Tatame Pro", page_icon="🥋", layout="centered")

# Código mestre que você entrega para o Professor que comprar/assinar o aplicativo
CODIGO_LIBERACAO_SAAS = "TATAME2026"

st.markdown("""
<style>
    .stApp { background-color: #0E1117; color: #FFFFFF; }
    .belt-visual {
        display: flex; align-items: center; justify-content: space-between;
        height: 54px; border-radius: 8px; overflow: hidden;
        border: 2px solid #444; margin: 12px 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.6);
    }
    .belt-body {
        flex-grow: 1; height: 100%; display: flex; align-items: center;
        padding-left: 16px; font-weight: bold; font-size: 16px;
    }
    .belt-tip {
        width: 110px; height: 100%; background-color: #111111;
        display: flex; align-items: center; justify-content: center; gap: 5px;
        border-left: 2px solid #333;
    }
    .stripe {
        width: 6px; height: 38px; background-color: #FFFFFF; border-radius: 2px;
    }
    .stat-card {
        background-color: #1A1D24; padding: 16px; border-radius: 12px;
        text-align: center; border: 1px solid #2E333D;
    }
    .stat-card-red {
        background-color: #E53935; color: #FFFFFF; padding: 16px;
        border-radius: 12px; text-align: center;
    }
    .stat-card-gray {
        background-color: #262A34; color: #CCCCCC; padding: 16px;
        border-radius: 12px; text-align: center; border: 1px dashed #555;
    }
    .prof-badge-card {
        background-color: #1A1D24; padding: 12px 16px; border-radius: 10px;
        border-left: 4px solid #D32F2F; margin-bottom: 12px;
    }
    .podium-box {
        background-color: #1A1D24; padding: 14px; border-radius: 12px;
        text-align: center; border: 1px solid #333; margin-bottom: 10px;
    }
    .status-pendente {
        background-color: #FF4B4B; color: white; padding: 4px 12px;
        border-radius: 12px; font-size: 12px; font-weight: bold;
    }
    .status-confirmado {
        background-color: #00CC66; color: black; padding: 4px 12px;
        border-radius: 12px; font-size: 12px; font-weight: bold;
    }
    .badge-negativo {
        background-color: #FF9800; color: #000; padding: 2px 8px;
        border-radius: 6px; font-size: 12px; font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

DB_FILE = "dados_tatame.json"

DIAS_SEMANA = [
    "Segunda-feira",
    "Terça-feira",
    "Quarta-feira",
    "Quinta-feira",
    "Sexta-feira",
    "Sábado",
    "Domingo"
]

DIAS_CURTOS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]

GRADE_PADRAO = [
    {"id": 1, "academia_id": "ESC_1", "dia_semana": 0, "horario": "19:30", "turma": "Iniciante / Intermediário"},
    {"id": 2, "academia_id": "ESC_1", "dia_semana": 2, "horario": "19:30", "turma": "Iniciante / Intermediário"},
    {"id": 3, "academia_id": "ESC_1", "dia_semana": 3, "horario": "19:30", "turma": "Iniciante / Intermediário"},
    {"id": 4, "academia_id": "ESC_1", "dia_semana": 3, "horario": "20:30", "turma": "No-Gi (Sem Kimono)"},
    {"id": 5, "academia_id": "ESC_1", "dia_semana": 4, "horario": "19:30", "turma": "Todos os Níveis"}
]

def limpar_cpf(cpf_str):
    return re.sub(r'\D', '', str(cpf_str))

def enviar_email_convite(destinatario, nome_aluno, cpf_aluno, senha_temp, nome_escola, link_app, remetente, senha_app_gmail):
    if not remetente or not senha_app_gmail or not destinatario:
        return False, "E-mail remetente da academia não configurado."
    try:
        msg = MIMEMultipart()
        msg["From"] = remetente
        msg["To"] = destinatario
        msg["Subject"] = f"🥋 Bem-vindo à {nome_escola} — Seu acesso ao Aplicativo"

        corpo = f"""Olá, {nome_aluno}!

Seu cadastro na {nome_escola} foi realizado com sucesso!
Para instalar e acessar o aplicativo no seu celular:

1. Abra este link no navegador do seu celular (Chrome ou Safari):
{link_app}

2. Para instalar como aplicativo na tela inicial:
- No Android (Chrome): toque nos 3 pontinhos no canto superior e clique em "Adicionar à tela inicial".
- No iPhone (Safari): toque no ícone de Compartilhar e clique em "Adicionar à Tela de Início".

3. Seus dados de primeiro acesso:
- CPF: {cpf_aluno}
- Senha Temporária: {senha_temp}

Por segurança, recomendamos que você altere essa senha temporária assim que entrar no aplicativo.

Oss!
Equipe {nome_escola}
"""
        msg.attach(MIMEText(corpo, "plain", "utf-8"))
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(remetente, senha_app_gmail.replace(" ", ""))
        server.send_message(msg)
        server.quit()
        return True, "E-mail enviado com sucesso!"
    except Exception as e:
        return False, f"Erro ao enviar e-mail: {e}"

def carregar_dados():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            dados = json.load(f)
            if "academias" not in dados:
                nome_antigo = dados.get("config", {}).get("nome_escola", "TREVUS MARTIAL ARTS")
                dados["academias"] = {
                    "ESC_1": {
                        "nome_escola": nome_antigo,
                        "link_app": dados.get("config", {}).get("link_app", "https://tatamepro.streamlit.app"),
                        "email_remetente": dados.get("config", {}).get("email_remetente", ""),
                        "senha_app_gmail": dados.get("config", {}).get("senha_app_gmail", "")
                    }
                }
            for lista_nome in ["usuarios", "grade_semanal", "treinos", "checkins", "historico", "mural", "notificacoes", "alertas_prof"]:
                dados.setdefault(lista_nome, [])
                for item in dados[lista_nome]:
                    item.setdefault("academia_id", "ESC_1")
            for u in dados["usuarios"]:
                u.setdefault("cpf", "00000000000" if u["perfil"] == "Professor" else f"1111111111{u['id']}")
                u.setdefault("senha", "admin" if u["perfil"] == "Professor" else "123456")
                u.setdefault("senha_temporaria", False)
                u.setdefault("aulas_grau", u.get("aulas_faixa", 0))
                u.setdefault("meta_grau", 0)
            return dados
    
    dados_iniciais = {
        "academias": {
            "ESC_1": {
                "nome_escola": "TREVUS MARTIAL ARTS",
                "link_app": "https://tatamepro.streamlit.app",
                "email_remetente": "",
                "senha_app_gmail": ""
            }
        },
        "usuarios": [
            {"id": 1, "academia_id": "ESC_1", "nome": "Mestre Carlos", "cpf": "00000000000", "senha": "admin", "senha_temporaria": False, "email": "professor@tatame.com", "perfil": "Professor", "faixa": "Preta", "graus": 2, "aulas_faixa": 0, "aulas_grau": 0, "meta_grau": 0, "aulas_mes": 0, "idade": 38, "categoria": "Adulto", "mensalidade": "Em dia"},
            {"id": 2, "academia_id": "ESC_1", "nome": "Jonatan Pais", "cpf": "11111111111", "senha": "123456", "senha_temporaria": True, "email": "aluno@tatame.com", "perfil": "Aluno", "faixa": "Branca", "graus": 2, "aulas_faixa": 18, "aulas_grau": 5, "meta_grau": 0, "aulas_mes": 5, "idade": 30, "categoria": "Adulto", "mensalidade": "Em dia"},
            {"id": 3, "academia_id": "ESC_1", "nome": "Diego Moura", "cpf": "22222222222", "senha": "123456", "senha_temporaria": False, "email": "diego@tatame.com", "perfil": "Aluno", "faixa": "Azul", "graus": 3, "aulas_faixa": 45, "aulas_grau": 15, "meta_grau": 40, "aulas_mes": 16, "idade": 27, "categoria": "Adulto", "mensalidade": "Em dia"},
            {"id": 4, "academia_id": "ESC_1", "nome": "Katlin Silva", "cpf": "33333333333", "senha": "123456", "senha_temporaria": False, "email": "katlin@tatame.com", "perfil": "Aluno", "faixa": "Roxa", "graus": 1, "aulas_faixa": 22, "aulas_grau": 22, "meta_grau": 50, "aulas_mes": 13, "idade": 25, "categoria": "Adulto", "mensalidade": "Pendente"}
        ],
        "grade_semanal": GRADE_PADRAO.copy(),
        "treinos": [],
        "checkins": [],
        "historico": [
            {"usuario_id": 2, "academia_id": "ESC_1", "data": "01/06/2026", "conquista": "Faixa Branca - 1º Grau", "obs": "Parabéns você subiu de nível!"},
            {"usuario_id": 2, "academia_id": "ESC_1", "data": "17/09/2026", "conquista": "Faixa Branca - 2º Grau", "obs": "Evolução constante na guarda."},
            {"usuario_id": 3, "academia_id": "ESC_1", "data": "10/08/2026", "conquista": "Faixa Azul - 3º Grau", "obs": "Excelente desempenho."}
        ],
        "mural": [
            {"academia_id": "ESC_1", "data": "26/11/2026", "titulo": "🥋 Seminário de Passagem de Guarda", "texto": "Neste sábado às 10h teremos seminário aberto para todas as faixas. Não falte!"}
        ],
        "notificacoes": [],
        "alertas_prof": []
    }
    salvar_dados(dados_iniciais)
    return dados_iniciais

def salvar_dados(dados):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)

dados = carregar_dados()

CORES_FAIXA = {
    "Branca": ("#F5F5F5", "#111111", "#111111"),
    "Azul": ("#0055FF", "#FFFFFF", "#111111"),
    "Roxa": ("#6A0DAD", "#FFFFFF", "#111111"),
    "Marrom": ("#5C3317", "#FFFFFF", "#111111"),
    "Preta": ("#151515", "#FFFFFF", "#D32F2F")
}

TURMAS_OPCOES = ["Iniciante / Intermediário", "Todos os Níveis", "No-Gi (Sem Kimono)", "Infantil", "Competição", "Treinão Geral"]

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

# --- TELA DE ACESSO: LOGIN OU PRIMEIRO CADASTRO DE NOVA ACADEMIA (PROFESSOR) ---
if "usuario_logado" not in st.session_state:
    st.session_state.usuario_logado = None

if st.session_state.usuario_logado is None:
    st.title("🥋 Tatame Pro")
    st.caption("Sistema de Gestão para Academias de Jiu-Jitsu")
    
    tab_entrar, tab_nova_academia = st.tabs(["🔑 Já tenho conta (Entrar)", "🏛️ Sou Professor (Criar Academia)"])
    
    with tab_entrar:
        with st.form("form_login"):
            cpf_digitado = st.text_input("CPF (somente números ou com pontos)", placeholder="Ex: 000.000.000-00")
            senha_digitada = st.text_input("Senha", type="password", placeholder="Digite sua senha")
            entrar = st.form_submit_button("Acessar Conta", type="primary", use_container_width=True)
            
            if entrar:
                cpf_limpo = limpar_cpf(cpf_digitado)
                user_encontrado = next(
                    (u for u in dados["usuarios"] if limpar_cpf(u.get("cpf", "")) == cpf_limpo and u.get("senha") == senha_digitada),
                    None
                )
                if user_encontrado:
                    st.session_state.usuario_logado = user_encontrado["id"]
                    st.rerun()
                else:
                    st.error("CPF ou senha incorretos. Se você é aluno, peça seu cadastro ao seu Professor.")
                    
        with st.expander("ℹ️ Dados de Teste Inicial (Clique para ver)"):
            st.write("**Professor (Trevus):** CPF `00000000000` | Senha `admin`")
            st.write("**Aluno (Jonatan):** CPF `11111111111` | Senha `123456`")
            st.write("**Código de Ativação p/ Nova Academia:** `TATAME2026`")

    with tab_nova_academia:
        st.subheader("Cadastrar Nova Academia")
        st.info("Crie o espaço exclusivo da sua equipe. Nenhuma outra academia terá acesso aos seus alunos ou dados.")
        with st.form("form_criar_academia"):
            p_escola = st.text_input("Nome da Sua Academia / Equipe *", placeholder="Ex: Gracie Barra Centro")
            p_nome = st.text_input("Seu Nome Completo (Professor Responsável) *", placeholder="Ex: Mestre Rodrigo")
            col_p1, col_p2 = st.columns(2)
            p_cpf = col_p1.text_input("Seu CPF (será seu login) *", placeholder="000.000.000-00")
            p_email = col_p2.text_input("Seu E-mail *", placeholder="professor@email.com")
            
            col_p3, col_p4, col_p5 = st.columns(3)
            p_graus = col_p3.number_input("Seus Graus na Faixa Preta", 0, 6, 0)
            p_senha = col_p4.text_input("Crie sua Senha *", type="password")
            p_codigo = col_p5.text_input("Código de Liberação *", type="password", help="Código fornecido pelo criador do app")
            
            if st.form_submit_button("Criar Minha Academia e Entrar", type="primary", use_container_width=True):
                cpf_p_limpo = limpar_cpf(p_cpf)
                if p_codigo.strip() != CODIGO_LIBERACAO_SAAS:
                    st.error("Código de liberação inválido. Solicite o código de ativação ao administrador.")
                elif not p_escola.strip() or not p_nome.strip() or not cpf_p_limpo or len(p_senha.strip()) < 4:
                    st.error("Preencha todos os campos obrigatórios (senha com mínimo 4 caracteres).")
                elif any(limpar_cpf(u.get("cpf", "")) == cpf_p_limpo for u in dados["usuarios"]):
                    st.error("Este CPF já está cadastrado no sistema.")
                else:
                    novo_acad_id = f"ESC_{len(dados['academias']) + 1}"
                    dados["academias"][novo_acad_id] = {
                        "nome_escola": p_escola.strip().upper(),
                        "link_app": "https://tatamepro.streamlit.app",
                        "email_remetente": "",
                        "senha_app_gmail": ""
                    }
                    novo_prof_id = max([u["id"] for u in dados["usuarios"]], default=0) + 1
                    dados["usuarios"].append({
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
                        "mensalidade": "Em dia"
                    })
                    dados["mural"].append({
                        "academia_id": novo_acad_id,
                        "data": datetime.now().strftime("%d/%m/%Y"),
                        "titulo": f"🥋 Bem-vindos à {p_escola.strip().upper()}!",
                        "texto": "Acompanhe aqui os avisos, horários de treino e sua evolução rumo à próxima graduação. Oss!"
                    })
                    salvar_dados(dados)
                    st.session_state.usuario_logado = novo_prof_id
                    st.rerun()
    st.stop()

# --- USUÁRIO AUTENTICADO E ISOLAMENTO DA ACADEMIA ---
usuario = next((u for u in dados["usuarios"] if u["id"] == st.session_state.usuario_logado), None)
if not usuario:
    st.session_state.usuario_logado = None
    st.rerun()

acad_id = usuario.get("academia_id", "ESC_1")
academia_atual = dados["academias"].get(acad_id, {"nome_escola": "ACADEMIA BJJ", "link_app": "https://tatamepro.streamlit.app"})

is_prof = usuario["perfil"] == "Professor"
professor_principal = next((u for u in dados["usuarios"] if u["perfil"] == "Professor" and u.get("academia_id") == acad_id), None)

# --- CABEÇALHO FIXO ---
col_head1, col_head2 = st.columns([3, 1])
with col_head1:
    badge = "🛡️ PROFESSOR / ADMIN" if is_prof else "🥋 ALUNO"
    st.markdown(f"### {usuario['nome']}")
    st.caption(f"🏛️ **{academia_atual['nome_escola']}** | `{badge}`")
with col_head2:
    if st.button("Sair"):
        st.session_state.usuario_logado = None
        st.rerun()

# --- AVISO DE SEGURANÇA PARA TROCA DE SENHA TEMPORÁRIA ---
if usuario.get("senha_temporaria", False):
    st.warning("🔐 **Aviso de Segurança:** Você está usando uma **senha temporária** criada pelo Professor. Recomendamos alterar sua senha agora na aba **Início > Alterar Minha Senha** para proteger sua conta.")

# --- ALERTAS NO PAINEL DO PROFESSOR (APENAS ALUNOS DA ACADEMIA DELE) ---
if is_prof:
    alertas_da_escola = [a for a in dados["alertas_prof"] if a.get("academia_id") == acad_id]
    for idx_a, alerta in enumerate(alertas_da_escola):
        aluno_meta = next((u for u in dados["usuarios"] if u["id"] == alerta["usuario_id"] and u.get("academia_id") == acad_id), None)
        if aluno_meta:
            with st.container(border=True):
                st.warning(f"🔔 **META DE AULAS CONCLUÍDA!** O aluno **{aluno_meta['nome']}** completou **{aluno_meta['aulas_grau']} de {aluno_meta['meta_grau']} aulas** definidas para graduar. Deseja graduar agora?")
                col_al1, col_al2 = st.columns(2)
                if col_al1.button(f"✅ Sim, Graduar (+1 Grau)", key=f"grad_sim_{alerta['usuario_id']}_{idx_a}", type="primary"):
                    hoje_str = datetime.now().strftime("%d/%m/%Y")
                    if aluno_meta["graus"] < 4:
                        aluno_meta["graus"] += 1
                        conquista = f"Faixa {aluno_meta['faixa']} - {aluno_meta['graus']}º Grau"
                    else:
                        ordem = ["Branca", "Azul", "Roxa", "Marrom", "Preta"]
                        prox_idx = min(len(ordem) - 1, ordem.index(aluno_meta["faixa"]) + 1)
                        aluno_meta["faixa"] = ordem[prox_idx]
                        aluno_meta["graus"] = 0
                        aluno_meta["aulas_faixa"] = 0
                        conquista = f"Nova Faixa: {aluno_meta['faixa']}"
                    
                    aluno_meta["aulas_grau"] = 0
                    aluno_meta["meta_grau"] = 0
                    
                    dados["historico"].append({
                        "usuario_id": aluno_meta["id"],
                        "academia_id": acad_id,
                        "data": hoje_str,
                        "conquista": conquista,
                        "obs": "Graduação aprovada após conclusão da meta de aulas!"
                    })
                    dados["notificacoes"].append({
                        "usuario_id": aluno_meta["id"],
                        "academia_id": acad_id,
                        "data": hoje_str,
                        "mensagem": f"Parabéns! O Professor aprovou sua graduação: {conquista}!",
                        "lida": False
                    })
                    dados["alertas_prof"] = [a for a in dados["alertas_prof"] if not (a["usuario_id"] == aluno_meta["id"] and a.get("academia_id") == acad_id)]
                    salvar_dados(dados)
                    st.rerun()
                if col_al2.button("❌ Não graduar agora", key=f"grad_nao_{alerta['usuario_id']}_{idx_a}"):
                    dados["alertas_prof"] = [a for a in dados["alertas_prof"] if not (a["usuario_id"] == aluno_meta["id"] and a.get("academia_id") == acad_id)]
                    salvar_dados(dados)
                    st.rerun()

# --- NOTIFICAÇÕES DE GRADUAÇÃO PARA O ALUNO ---
if not is_prof:
    minhas_notifs = [n for n in dados["notificacoes"] if n["usuario_id"] == usuario["id"] and not n["lida"]]
    for idx, notif in enumerate(minhas_notifs):
        st.success(f"🎉 **NOVA GRADUAÇÃO!** {notif['mensagem']} ({notif['data']})")
        if st.button("Marcar notificação como vista", key=f"notif_{idx}"):
            notif["lida"] = True
            salvar_dados(dados)
            st.rerun()

st.divider()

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
            <div class="belt-body" style="background-color: #151515; color: #FFFFFF;">
                Faixa Preta — {usuario['graus']}º Grau
            </div>
            <div class="belt-tip" style="background-color: #D32F2F;">
                {graus_html}
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("🥋 Atualizar Meus Graus na Faixa Preta"):
            col_pg1, col_pg2 = st.columns([2, 1])
            meus_graus_prof = col_pg1.number_input("Quantos graus você possui na Faixa Preta?", min_value=0, max_value=6, value=usuario["graus"])
            if col_pg2.button("Salvar Grau", use_container_width=True):
                usuario["graus"] = meus_graus_prof
                salvar_dados(dados)
                st.success("Graus atualizados!")
                st.rerun()

        st.divider()
        st.subheader("⚙️ Painel Administrativo do Professor")
        
        with st.expander("🏛️ Configurar Escola, Link do App e Disparo de E-mail"):
            novo_nome = st.text_input("Nome da Academia:", value=academia_atual["nome_escola"])
            novo_link = st.text_input("Link Público do Aplicativo (para enviar aos alunos):", value=academia_atual.get("link_app", "https://tatamepro.streamlit.app"))
            st.markdown("---")
            st.caption("📧 **Configuração opcional de envio automático por Gmail** (Use uma Senha de App do Google):")
            col_em1, col_em2 = st.columns(2)
            em_rem = col_em1.text_input("E-mail Gmail da Academia", value=academia_atual.get("email_remetente", ""))
            em_pass = col_em2.text_input("Senha de App do Gmail", value=academia_atual.get("senha_app_gmail", ""), type="password")
            
            if st.button("Salvar Configurações da Escola"):
                academia_atual["nome_escola"] = novo_nome
                academia_atual["link_app"] = novo_link.strip()
                academia_atual["email_remetente"] = em_rem.strip()
                academia_atual["senha_app_gmail"] = em_pass.strip()
                salvar_dados(dados)
                st.success("Configurações atualizadas!")
                st.rerun()

        with st.expander("➕ Cadastrar Novo Aluno (Envia Convite e Senha Temporária)", expanded=True):
            with st.form("form_novo_aluno"):
                n_nome = st.text_input("Nome Completo do Aluno *")
                col_doc1, col_doc2 = st.columns(2)
                n_cpf = col_doc1.text_input("CPF do Aluno (será o login dele) *", placeholder="Ex: 123.456.789-00")
                n_email = col_doc2.text_input("E-mail do Aluno (para receber o link) *", placeholder="aluno@email.com")
                
                col_s1, col_s2, col_s3 = st.columns(3)
                n_senha_temp = col_s1.text_input("Senha Temporária *", value="123456")
                n_idade = col_s2.number_input("Idade", min_value=4, max_value=90, value=25)
                n_cat = col_s3.selectbox("Categoria", ["Infantil", "Juvenil", "Adulto", "Master"])
                
                col_n3, col_n4 = st.columns(2)
                n_faixa = col_n3.selectbox("Faixa Inicial", list(CORES_FAIXA.keys()))
                n_grau = col_n4.number_input("Graus", 0, 4, 0)
                
                col_n5, col_n6 = st.columns(2)
                n_aulas_feitas = col_n5.number_input("Aulas já feitas no grau atual", 0, 1000, 0)
                n_meta = col_n6.number_input("Meta de Aulas p/ Próximo Grau (0 = definir depois)", 0, 500, 0)
                
                if st.form_submit_button("Cadastrar Aluno e Enviar Acesso", type="primary"):
                    cpf_limpo = limpar_cpf(n_cpf)
                    if not n_nome.strip() or not cpf_limpo or not n_senha_temp.strip():
                        st.error("Preencha Nome, CPF e Senha Temporária.")
                    elif any(limpar_cpf(u.get("cpf", "")) == cpf_limpo for u in dados["usuarios"]):
                        st.error("Já existe um usuário cadastrado com este CPF!")
                    else:
                        novo_id = max([u["id"] for u in dados["usuarios"]], default=0) + 1
                        dados["usuarios"].append({
                            "id": novo_id,
                            "academia_id": acad_id,
                            "nome": n_nome.strip(),
                            "cpf": cpf_limpo,
                            "senha": n_senha_temp.strip(),
                            "senha_temporaria": True,
                            "email": n_email.strip(),
                            "perfil": "Aluno",
                            "faixa": n_faixa,
                            "graus": n_grau,
                            "aulas_faixa": n_aulas_feitas,
                            "aulas_grau": n_aulas_feitas,
                            "meta_grau": n_meta,
                            "aulas_mes": 0,
                            "idade": n_idade,
                            "categoria": n_cat,
                            "mensalidade": "Em dia"
                        })
                        dados["historico"].append({
                            "usuario_id": novo_id,
                            "academia_id": acad_id,
                            "data": datetime.now().strftime("%d/%m/%Y"),
                            "conquista": f"Cadastro Inicial: Faixa {n_faixa} ({n_grau} graus)",
                            "obs": "Bem-vindo à equipe!"
                        })
                        if n_meta > 0 and n_aulas_feitas >= n_meta:
                            dados["alertas_prof"].append({
                                "usuario_id": novo_id,
                                "academia_id": acad_id,
                                "data": datetime.now().strftime("%d/%m/%Y")
                            })
                        salvar_dados(dados)
                        
                        enviado, msg_email = enviar_email_convite(
                            n_email.strip(),
                            n_nome.strip(),
                            cpf_limpo,
                            n_senha_temp.strip(),
                            academia_atual["nome_escola"],
                            academia_atual.get("link_app", ""),
                            academia_atual.get("email_remetente", ""),
                            academia_atual.get("senha_app_gmail", "")
                        )
                        
                        st.success(f"✅ Aluno **{n_nome}** cadastrado na sua academia!")
                        if enviado:
                            st.info(f"📧 {msg_email} para **{n_email}**")
                        else:
                            st.warning(f"ℹ️ {msg_email} — Copie o convite abaixo para mandar no WhatsApp do aluno:")
                            st.code(f"🥋 Bem-vindo à {academia_atual['nome_escola']}!\nAcesse o app: {academia_atual.get('link_app', '')}\nCPF: {cpf_limpo}\nSenha temporária: {n_senha_temp.strip()}\n(Troque sua senha ao entrar por segurança)")

        with st.expander("👥 Definir Aulas por Aluno, Graduar e Mensalidades"):
            alunos_da_escola = [u for u in dados["usuarios"] if u["perfil"] == "Aluno" and u.get("academia_id") == acad_id]
            if not alunos_da_escola:
                st.info("Nenhum aluno cadastrado na sua academia ainda.")
            for u in alunos_da_escola:
                aulas_feitas_grau = u.get("aulas_grau", 0)
                meta_ind = u.get("meta_grau", 0)
                
                if meta_ind == 0:
                    status_meta_txt = f"<span class='badge-negativo'>⚠️ Meta não definida | Saldo: -{aulas_feitas_grau} aulas</span>"
                else:
                    restantes = max(0, meta_ind - aulas_feitas_grau)
                    status_meta_txt = f"Meta: {meta_ind} aulas | Feitas: {aulas_feitas_grau} | Faltam: **{restantes}**"

                st.markdown(f"**{u['nome']}** (CPF: `{u.get('cpf', '')}`) — Faixa {u['faixa']} ({u['graus']} graus)<br>{status_meta_txt}", unsafe_allow_html=True)
                
                col_a, col_b, col_c = st.columns(3)
                nova_faixa = col_a.selectbox("Faixa", list(CORES_FAIXA.keys()), index=list(CORES_FAIXA.keys()).index(u["faixa"]), key=f"f_{u['id']}")
                novo_grau = col_b.number_input("Graus", 0, 4, u["graus"], key=f"g_{u['id']}")
                nova_mens = col_c.selectbox("Mensalidade", ["Em dia", "Pendente"], index=0 if u["mensalidade"]=="Em dia" else 1, key=f"m_{u['id']}")
                
                col_d, col_e = st.columns(2)
                novas_aulas_feitas = col_d.number_input("Aulas já feitas", 0, 1000, aulas_feitas_grau, key=f"feitas_{u['id']}")
                nova_meta_ind = col_e.number_input("Aulas p/ Grau (0 = definir depois)", 0, 500, meta_ind, key=f"meta_{u['id']}")
                
                if st.button(f"Salvar {u['nome']}", key=f"btn_{u['id']}"):
                    graduou_manual = (nova_faixa != u["faixa"] or novo_grau != u["graus"])
                    if graduou_manual:
                        texto_conquista = f"Faixa {nova_faixa} - {novo_grau}º Grau"
                        hoje_str = datetime.now().strftime("%d/%m/%Y")
                        dados["historico"].append({
                            "usuario_id": u["id"],
                            "academia_id": acad_id,
                            "data": hoje_str,
                            "conquista": texto_conquista,
                            "obs": "Parabéns pela sua evolução no tatame!"
                        })
                        dados["notificacoes"].append({
                            "usuario_id": u["id"],
                            "academia_id": acad_id,
                            "data": hoje_str,
                            "mensagem": f"O Professor graduou você para {texto_conquista}!",
                            "lida": False
                        })
                        u["aulas_grau"] = 0
                        if nova_faixa != u["faixa"]:
                            u["aulas_faixa"] = 0
                    else:
                        diferenca = novas_aulas_feitas - aulas_feitas_grau
                        u["aulas_grau"] = novas_aulas_feitas
                        u["aulas_faixa"] = max(0, u.get("aulas_faixa", 0) + diferenca)

                    u["faixa"] = nova_faixa
                    u["graus"] = novo_grau
                    u["meta_grau"] = nova_meta_ind
                    u["mensalidade"] = nova_mens
                    
                    if nova_meta_ind > 0 and u["aulas_grau"] >= nova_meta_ind:
                        if not any(a["usuario_id"] == u["id"] for a in dados["alertas_prof"]):
                            dados["alertas_prof"].append({
                                "usuario_id": u["id"],
                                "academia_id": acad_id,
                                "data": datetime.now().strftime("%d/%m/%Y")
                            })

                    salvar_dados(dados)
                    st.success(f"Cadastro de {u['nome']} atualizado!")
                    st.rerun()
                st.markdown("---")
    else:
        if professor_principal:
            st.markdown(f"""
            <div class="prof-badge-card">
                <span style="font-size: 12px; color: #AAA;">PROFESSOR RESPONSÁVEL</span><br>
                <b>🥋 {professor_principal['nome']}</b> — Faixa Preta ({professor_principal['graus']}º Grau)
            </div>
            """, unsafe_allow_html=True)

        cor_fundo, cor_texto, cor_ponteira = CORES_FAIXA.get(usuario["faixa"], ("#FFFFFF", "#000000", "#111111"))
        graus_html = "".join(['<div class="stripe"></div>' for _ in range(usuario["graus"])]) if usuario["graus"] > 0 else "<span></span>"
        
        st.markdown(f"""
        <div class="belt-visual">
            <div class="belt-body" style="background-color: {cor_fundo}; color: {cor_texto};">
                Faixa {usuario['faixa']} ({usuario['categoria']}) — Grau {usuario['graus']}
            </div>
            <div class="belt-tip" style="background-color: {cor_ponteira};">
                {graus_html}
            </div>
        </div>
        """, unsafe_allow_html=True)

        feitas_no_grau = usuario.get("aulas_grau", 0)
        meta_aluno = usuario.get("meta_grau", 0)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"""
            <div class="stat-card">
                <div style="font-size: 32px; font-weight: bold;">{feitas_no_grau}</div>
                <div style="font-size: 13px; color: #AAA;">Aulas realizadas no grau atual</div>
            </div>
            """, unsafe_allow_html=True)
        with c2:
            if meta_aluno > 0:
                faltam = max(0, meta_aluno - feitas_no_grau)
                st.markdown(f"""
                <div class="stat-card-red">
                    <div style="font-size: 32px; font-weight: bold;">{faltam}</div>
                    <div style="font-size: 13px;">Aulas para a próxima graduação</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div class="stat-card-gray">
                    <div style="font-size: 18px; font-weight: bold; padding: 10px 0;">A definir</div>
                    <div style="font-size: 12px;">Aguardando meta do Professor</div>
                </div>
                """, unsafe_allow_html=True)

        st.write("")
        st.write(f"**Total na faixa:** {usuario['aulas_faixa']} aulas | **Mensalidade:** {'🟢 Em dia' if usuario['mensalidade'] == 'Em dia' else '🔴 Pendente'} | **Idade:** {usuario['idade']} anos")

    st.divider()
    with st.expander("🔒 Alterar Minha Senha", expanded=usuario.get("senha_temporaria", False)):
        with st.form("form_trocar_senha"):
            senha_atual = st.text_input("Senha Atual", type="password")
            nova_senha = st.text_input("Nova Senha Pessoal", type="password")
            conf_senha = st.text_input("Confirme a Nova Senha", type="password")
            if st.form_submit_button("Salvar Nova Senha", type="primary"):
                if senha_atual != usuario.get("senha"):
                    st.error("A senha atual está incorreta.")
                elif len(nova_senha.strip()) < 4:
                    st.error("A nova senha deve ter pelo menos 4 caracteres.")
                elif nova_senha != conf_senha:
                    st.error("A confirmação da nova senha não confere.")
                else:
                    usuario["senha"] = nova_senha.strip()
                    usuario["senha_temporaria"] = False
                    salvar_dados(dados)
                    st.success("✅ Senha alterada com sucesso! Sua conta agora está protegida.")
                    st.rerun()

# ==========================================
# ABA 2: EVOLUÇÃO (ISOLADA POR ACADEMIA)
# ==========================================
with aba_evolucao:
    alunos_lista = [u for u in dados["usuarios"] if u["perfil"] == "Aluno" and u.get("academia_id") == acad_id]
    
    if is_prof:
        st.subheader("📊 Consultar Evolução por Aluno")
        if not alunos_lista:
            st.info("Nenhum aluno cadastrado na sua academia ainda.")
            aluno_alvo = None
        else:
            opcoes_alunos = {"-- Selecione um aluno para ver o gráfico e aulas --": None}
            for al in alunos_lista:
                opcoes_alunos[f"{al['nome']} (Faixa {al['faixa']} - {al['graus']} graus)"] = al
            escolha_al = st.selectbox("Clique para escolher o aluno:", list(opcoes_alunos.keys()))
            aluno_alvo = opcoes_alunos[escolha_al]
    else:
        aluno_alvo = usuario

    if aluno_alvo:
        feitas_alvo = aluno_alvo.get("aulas_grau", 0)
        meta_alvo = aluno_alvo.get("meta_grau", 0)
        
        st.subheader(f"Evolução de {aluno_alvo['nome']}" if is_prof else "Evolução na Faixa")
        
        if meta_alvo > 0:
            faltam_alvo = max(0, meta_alvo - feitas_alvo)
            progresso = min(100, int((feitas_alvo / meta_alvo) * 100))
            
            col_g1, col_g2 = st.columns([1, 1.3])
            with col_g1:
                st.markdown(f"""
                <div style="display: flex; justify-content: center; align-items: center; padding: 10px;">
                    <div style="
                        width: 140px; height: 140px; border-radius: 50%;
                        background: conic-gradient(#E53935 {progresso * 3.6}deg, #2A2E39 0deg);
                        display: flex; justify-content: center; align-items: center;
                    ">
                        <div style="
                            width: 108px; height: 108px; border-radius: 50%;
                            background-color: #0E1117; display: flex; flex-direction: column;
                            justify-content: center; align-items: center;
                        ">
                            <span style="font-size: 26px; font-weight: bold; color: #FFF;">{progresso}%</span>
                            <span style="font-size: 11px; color: #AAA;">Concluído</span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with col_g2:
                st.markdown(f"""
                <div style="margin-top: 10px;">
                    <div style="font-size: 22px; font-weight: bold;">{feitas_alvo} <span style="font-size: 14px; font-weight: normal; color: #AAA;">de {meta_alvo} aulas definidas (Total na faixa: {aluno_alvo['aulas_faixa']})</span></div>
                    <div style="background-color: #E53935; color: white; padding: 12px; border-radius: 10px; margin-top: 10px; text-align: center;">
                        <b style="font-size: 20px;">{faltam_alvo}</b><br>
                        <span style="font-size: 12px;">Aulas restantes para a próxima graduação</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            if is_prof:
                st.warning(f"⚠️ Você ainda não definiu a quantidade de aulas para **{aluno_alvo['nome']}**. Ele já possui **-{feitas_alvo} aulas** acumuladas aguardando sua definição no Painel Administrativo da aba Início.")
            else:
                st.info(f"Você já realizou **{feitas_alvo} aulas** neste grau. Assim que o Professor definir sua meta de aulas, o gráfico de contagem regressiva aparecerá aqui!")

    st.divider()
    
    if is_prof:
        st.subheader("📜 Última Graduação por Aluno")
        st.caption("Exibindo apenas a graduação mais recente de cada aluno da sua academia.")
        
        ultimas_por_aluno = {}
        for h in dados["historico"]:
            if h.get("academia_id") == acad_id:
                ultimas_por_aluno[h["usuario_id"]] = h
        
        if not ultimas_por_aluno:
            st.write("Nenhuma graduação registrada ainda.")
        else:
            for uid, h in reversed(list(ultimas_por_aluno.items())):
                aluno_info = next((u for u in alunos_lista if u["id"] == uid), None)
                if aluno_info:
                    with st.container(border=True):
                        st.markdown(f"**👤 {aluno_info['nome']}** — 🥋 {h['conquista']}")
                        st.caption(f"📅 Data da graduação: **{h['data']}**")
    else:
        st.subheader("📜 Meu Histórico Completo de Graduação")
        hist_filtrado = [h for h in dados["historico"] if h["usuario_id"] == usuario["id"]]
        if not hist_filtrado:
            st.write("Nenhum registro de graduação encontrado ainda.")
        else:
            for h in reversed(hist_filtrado):
                with st.container(border=True):
                    st.markdown(f"**🥋 {h['conquista']}**")
                    st.caption(f"📅 Data: **{h['data']}**")
                    st.write(h['obs'])

    st.divider()
    st.subheader("🏆 Ranking de Frequência")
    tipo_rank = st.radio("Período:", ["Ranking Geral", "Ranking Mensal"], horizontal=True)
    campo_ordenacao = "aulas_faixa" if tipo_rank == "Ranking Geral" else "aulas_mes"
    alunos_rank = sorted(alunos_lista, key=lambda x: x.get(campo_ordenacao, 0), reverse=True)
    
    if len(alunos_rank) >= 3:
        p1, p2, p3 = st.columns(3)
        with p2:
            st.markdown(f"<div class='podium-box' style='border-color: #FFD700;'>🥇 <b>1º</b><br>{alunos_rank[0]['nome']}<br>🔥 {alunos_rank[0].get(campo_ordenacao, 0)} check-ins</div>", unsafe_allow_html=True)
        with p1:
            st.markdown(f"<div class='podium-box'>🥈 <b>2º</b><br>{alunos_rank[1]['nome']}<br>🔥 {alunos_rank[1].get(campo_ordenacao, 0)} check-ins</div>", unsafe_allow_html=True)
        with p3:
            st.markdown(f"<div class='podium-box'>🥉 <b>3º</b><br>{alunos_rank[2]['nome']}<br>🔥 {alunos_rank[2].get(campo_ordenacao, 0)} check-ins</div>", unsafe_allow_html=True)

    if len(alunos_rank) > 3:
        for pos, al in enumerate(alunos_rank[3:], start=4):
            st.write(f"**{pos}º** — {al['nome']} ({al.get(campo_ordenacao, 0)} check-ins)")
    elif len(alunos_rank) < 3 and len(alunos_rank) > 0:
        for pos, al in enumerate(alunos_rank, start=1):
            st.write(f"**{pos}º** — {al['nome']} ({al.get(campo_ordenacao, 0)} check-ins)")

# ==========================================
# ABA 3: AGENDAR (ISOLADA POR ACADEMIA)
# ==========================================
with aba_agendar:
    st.subheader("📅 Agendar Treinos")
    
    grade_escola = [g for g in dados.get("grade_semanal", []) if g.get("academia_id") == acad_id]
    
    if is_prof:
        with st.expander("🗓️ Configurar / Alterar Grade da Semana (Salva para todas as semanas)", expanded=True):
            st.caption("Adicione horários para um ou vários dias de uma vez. Eles ficam salvos automaticamente para todas as próximas semanas.")
            
            dias_escolhidos_form = st.multiselect(
                "Selecione os dias da semana para este horário:",
                DIAS_SEMANA,
                default=["Segunda-feira", "Quarta-feira", "Sexta-feira"]
            )
            col_gs1, col_gs2 = st.columns(2)
            hora_sem = col_gs1.text_input("Horário (ex: 19:30)", value="19:30")
            turma_sem = col_gs2.selectbox("Turma", TURMAS_OPCOES)
            
            if st.button("💾 Salvar na Grade Semanal", type="primary"):
                if not dias_escolhidos_form:
                    st.warning("Selecione pelo menos um dia da semana.")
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
                                "id": novo_gid,
                                "academia_id": acad_id,
                                "dia_semana": dia_idx,
                                "horario": hora_sem.strip(),
                                "turma": turma_sem
                            })
                            adicionados += 1
                    salvar_dados(dados)
                    if adicionados > 0:
                        st.success(f"{adicionados} horário(s) salvo(s) na grade semanal!")
                        st.rerun()
                    else:
                        st.info("Esses horários já estavam cadastrados.")

            st.markdown("---")
            st.markdown("**📋 Alterar ou Excluir Horários da Semana:**")
            if not grade_escola:
                st.info("Nenhuma aula fixa cadastrada na semana ainda.")
            else:
                for g in sorted(grade_escola, key=lambda x: (x["dia_semana"], x["horario"])):
                    col_ed1, col_ed2, col_ed3, col_ed4 = st.columns([1.4, 1, 1.8, 0.8])
                    col_ed1.markdown(f"**{DIAS_SEMANA[g['dia_semana']]}**")
                    novo_h = col_ed2.text_input("Hora", value=g["horario"], key=f"ed_h_{g['id']}", label_visibility="collapsed")
                    idx_turma = TURMAS_OPCOES.index(g["turma"]) if g["turma"] in TURMAS_OPCOES else 0
                    nova_t = col_ed3.selectbox("Turma", TURMAS_OPCOES, index=idx_turma, key=f"ed_t_{g['id']}", label_visibility="collapsed")
                    
                    with col_ed4:
                        c_b1, c_b2 = st.columns(2)
                        if c_b1.button("💾", key=f"sv_g_{g['id']}", help="Salvar alteração"):
                            g["horario"] = novo_h.strip()
                            g["turma"] = nova_t
                            salvar_dados(dados)
                            st.rerun()
                        if c_b2.button("🗑️", key=f"dl_g_{g['id']}", help="Excluir horário"):
                            dados["grade_semanal"] = [item for item in dados["grade_semanal"] if item["id"] != g["id"]]
                            salvar_dados(dados)
                            st.rerun()

        with st.expander("📌 Cadastrar Aula Extra / Avulsa (Apenas um dia específico)"):
            col_av1, col_av2, col_av3 = st.columns(3)
            data_aula = col_av1.date_input("Data Específica", value=date.today())
            hora_aula = col_av2.text_input("Horário", value="10:00", key="hora_avulsa")
            turma_aula = col_av3.selectbox("Turma", TURMAS_OPCOES, index=5, key="turma_avulsa")
            if st.button("Adicionar Aula Extra"):
                novo_id = max([t["id"] for t in dados["treinos"]], default=100) + 1
                dados["treinos"].append({
                    "id": novo_id,
                    "academia_id": acad_id,
                    "data": str(data_aula),
                    "horario": hora_aula.strip(),
                    "turma": turma_aula
                })
                salvar_dados(dados)
                st.success("Aula extra adicionada!")
                st.rerun()

    if "dia_escolhido_cal" not in st.session_state:
        st.session_state.dia_escolhido_cal = date.today()

    st.caption("🟢 = Dia com aula disponível | ⚪ = Sem aula")
    
    col_nav1, col_nav2, col_nav3 = st.columns([1, 2, 1])
    if col_nav1.button("⬅️ Semana Ant."):
        st.session_state.dia_escolhido_cal -= timedelta(days=7)
        st.rerun()
    nova_data_picker = col_nav2.date_input(
        "Ir para data:",
        value=st.session_state.dia_escolhido_cal,
        label_visibility="collapsed"
    )
    if nova_data_picker != st.session_state.dia_escolhido_cal:
        st.session_state.dia_escolhido_cal = nova_data_picker
        st.rerun()
    if col_nav3.button("Próx. Semana ➡️"):
        st.session_state.dia_escolhido_cal += timedelta(days=7)
        st.rerun()

    inicio_semana = st.session_state.dia_escolhido_cal - timedelta(days=st.session_state.dia_escolhido_cal.weekday())
    cols_dias = st.columns(7)
    for i in range(7):
        dia_atual = inicio_semana + timedelta(days=i)
        aulas_nesse_dia = obter_aulas_da_data(dia_atual, acad_id)
        tem_aula = len(aulas_nesse_dia) > 0
        marcador = "🟢" if tem_aula else "⚪"
        selecionado = (dia_atual == st.session_state.dia_escolhido_cal)
        
        label_btn = f"{DIAS_CURTOS[i]} {dia_atual.day:02d}\n{marcador}"
        if cols_dias[i].button(
            label_btn,
            key=f"cal_btn_{dia_atual}",
            type="primary" if selecionado else "secondary",
            use_container_width=True
        ):
            st.session_state.dia_escolhido_cal = dia_atual
            st.rerun()

    dia_selecionado = st.session_state.dia_escolhido_cal
    nome_dia_sel = DIAS_SEMANA[dia_selecionado.weekday()]
    st.markdown(f"#### Horários para {nome_dia_sel} ({dia_selecionado.strftime('%d/%m/%Y')})")

    treinos_do_dia = obter_aulas_da_data(dia_selecionado, acad_id)

    if not treinos_do_dia:
        st.info("Nenhuma aula cadastrada para este dia.")
    else:
        for t in treinos_do_dia:
            with st.container(border=True):
                c_t1, c_t2 = st.columns([2.2, 1])
                tipo_tag = "🔁 Semanal" if t["origem"] == "semanal" else "📌 Extra"
                c_t1.markdown(f"### ⏰ {t['horario']} — {t['turma']}")
                c_t1.caption(tipo_tag)
                
                if is_prof:
                    if c_t2.button("🗑️ Excluir", key=f"del_view_{t['chave_unica']}"):
                        if t["origem"] == "semanal":
                            dados["grade_semanal"] = [g for g in dados["grade_semanal"] if g["id"] != t["id_ref"]]
                        else:
                            dados["treinos"] = [tr for tr in dados["treinos"] if tr["id"] != t["id_ref"]]
                        salvar_dados(dados)
                        st.rerun()
                else:
                    meu_checkin = next((c for c in dados["checkins"] if c.get("chave_unica") == t["chave_unica"] and c["usuario_id"] == usuario["id"]), None)
                    
                    if meu_checkin:
                        if meu_checkin["status"] == "Pendente":
                            c_t2.markdown("<br><span class='status-pendente'>⏳ Pendente</span>", unsafe_allow_html=True)
                        else:
                            c_t2.markdown("<br><span class='status-confirmado'>✅ Confirmado</span>", unsafe_allow_html=True)
                    else:
                        if c_t2.button("Fazer Check-in", key=f"chk_{t['chave_unica']}", type="primary"):
                            dados["checkins"].append({
                                "id": len(dados["checkins"]) + 1,
                                "academia_id": acad_id,
                                "chave_unica": t["chave_unica"],
                                "usuario_id": usuario["id"],
                                "usuario_nome": usuario["nome"],
                                "data": t["data"],
                                "horario": t["horario"],
                                "turma": t["turma"],
                                "status": "Pendente"
                            })
                            salvar_dados(dados)
                            st.rerun()

    if is_prof:
        st.divider()
        st.subheader("✅ Lista de Presença (Aprovar Pendentes)")
        pendentes = [c for c in dados["checkins"] if c["status"] == "Pendente" and c.get("academia_id") == acad_id]
        if not pendentes:
            st.write("Nenhum check-in pendente no momento.")
        else:
            for p in pendentes:
                col_p1, col_p2 = st.columns([3, 1])
                col_p1.write(f"**{p['usuario_nome']}** — {p['turma']} ({p['data']} às {p['horario']})")
                if col_p2.button("Confirmar", key=f"conf_{p['id']}", type="primary"):
                    p["status"] = "Confirmado"
                    for u in dados["usuarios"]:
                        if u["id"] == p["usuario_id"]:
                            u["aulas_faixa"] += 1
                            u["aulas_grau"] = u.get("aulas_grau", 0) + 1
                            u["aulas_mes"] = u.get("aulas_mes", 0) + 1
                            
                            meta_u = u.get("meta_grau", 0)
                            if meta_u > 0 and u["aulas_grau"] >= meta_u:
                                if not any(a["usuario_id"] == u["id"] for a in dados["alertas_prof"]):
                                    dados["alertas_prof"].append({
                                        "usuario_id": u["id"],
                                        "academia_id": acad_id,
                                        "data": datetime.now().strftime("%d/%m/%Y")
                                    })
                    salvar_dados(dados)
                    st.success(f"Presença de {p['usuario_nome']} confirmada!")
                    st.rerun()

# ==========================================
# ABA 4: MURAL DE AVISOS (ISOLADO POR ACADEMIA)
# ==========================================
with aba_mural:
    st.subheader("📢 Mural da Academia")
    
    if is_prof:
        with st.expander("➕ Publicar Novo Aviso"):
            tit_aviso = st.text_input("Título do Aviso")
            txt_aviso = st.text_area("Mensagem")
            if st.button("Publicar no Mural"):
                if tit_aviso.strip():
                    dados["mural"].append({
                        "academia_id": acad_id,
                        "data": datetime.now().strftime("%d/%m/%Y"),
                        "titulo": tit_aviso,
                        "texto": txt_aviso
                    })
                    salvar_dados(dados)
                    st.success("Aviso publicado!")
                    st.rerun()

    avisos_escola = [(i, av) for i, av in enumerate(dados["mural"]) if av.get("academia_id") == acad_id]
    if not avisos_escola:
        st.info("Nenhum aviso publicado no mural ainda.")
    for idx_real, aviso in reversed(avisos_escola):
        with st.container(border=True):
            col_av1, col_av2 = st.columns([4, 1])
            with col_av1:
                st.markdown(f"**{aviso['titulo']}**")
                st.caption(f"Publicado em {aviso['data']}")
            with col_av2:
                if is_prof:
                    if st.button("🗑️ Excluir", key=f"del_aviso_{idx_real}"):
                        dados["mural"].pop(idx_real)
                        salvar_dados(dados)
                        st.rerun()
            st.write(aviso["texto"])
