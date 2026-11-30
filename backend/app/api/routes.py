import os
import uuid
from datetime import datetime, timezone
from typing import Optional
import httpx
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    criar_token,
    exigir_perfil,
    get_usuario_atual,
    hash_senha,
    verificar_senha,
)
from app.core.timezone import esta_no_horario_efetivo
from app.db.session import get_db
from app.models.entities import (
    ConsentimentoProntuario,
    Consulta,
    Documento,
    Medico,
    ModalidadeEnum,
    Notificacao,
    Paciente,
    RoleEnum,
    StatusConsultaEnum,
    TipoDocumentoEnum,
)
from app.schemas.schemas import (
    CadastroMedicoEtapa1In,
    CadastroPacienteIn,
    CompletarPerfilMedicoIn,
    ConcluirConsultaIn,
    ConsentimentoIn,
    LoginIn,
    ReagendarConsultaIn,
    ResponderConsultaIn,
    ResponderReagendamentoIn,
    SolicitarConsultaIn,
    TokenOut,
)
from app.services.regras import (
    limpar_digitos,
    normalizar_dt,
    validar_antecedencia_24h,
)

router = APIRouter(prefix="/v1")


# ==========================================
# Funções Auxiliares (URLs e Push Notification)
# ==========================================

def montar_url_arquivo(request: Request, caminho_ou_nome: Optional[str]) -> Optional[str]:
    """Monta a URL pública dinâmica para arquivos em /uploads usando o host da requisição."""
    if not caminho_ou_nome:
        return None
    if caminho_ou_nome.startswith("http"):
        return caminho_ou_nome
    base_url = str(request.base_url).rstrip("/")
    nome = os.path.basename(caminho_ou_nome)
    return f"{base_url}/uploads/{nome}"


def enviar_push_nativo_expo(push_token: str, titulo: str, mensagem: str):
    """Dispara a notificação push nativa diretamente para os servidores da Expo."""
    if not push_token or not push_token.startswith("ExponentPushToken"):
        return

    payload = {
        "to": push_token,
        "sound": "default",
        "title": titulo,
        "body": mensagem,
        "badge": 1,
        "priority": "high",
        "channelId": "default",
    }

    try:
        with httpx.Client() as client:
            client.post("https://exp.host/--/api/v2/push/send", json=payload, timeout=5.0)
    except Exception as e:
        print(f"Erro ao enviar Push Nativo Expo: {e}")


def notificar_usuario(db: Session, role: RoleEnum, user_id: str, titulo: str, mensagem: str):
    """Grava a notificação no banco de dados e envia o push nativo para o dispositivo Android."""
    notif = Notificacao(role=role, user_id=user_id, titulo=titulo, mensagem=mensagem)
    db.add(notif)
    db.flush()

    push_token = None
    if role == RoleEnum.PACIENTE:
        paciente = db.query(Paciente).filter(Paciente.id_p == user_id).first()
        if paciente:
            push_token = getattr(paciente, "push_token", None)
    else:
        medico = db.query(Medico).filter(Medico.id_m == user_id).first()
        if medico:
            push_token = getattr(medico, "push_token", None)

    if push_token:
        enviar_push_nativo_expo(push_token, titulo, mensagem)


# ==========================================
# Autenticação, Cadastro e Push Token
# ==========================================

@router.post("/auth/cadastro/paciente", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def cadastrar_paciente(payload: CadastroPacienteIn, db: Session = Depends(get_db)):
    cpf_limpo = limpar_digitos(payload.cpf)
    if db.query(Paciente).filter(Paciente.id_p == cpf_limpo).first():
        raise HTTPException(status_code=400, detail="CPF já cadastrado no perfil de paciente.")

    paciente = Paciente(
        id_p=cpf_limpo,
        cpf=cpf_limpo,
        nome_completo=payload.nome_completo.strip(),
        telefone=payload.telefone.strip(),
        email=payload.email.lower().strip(),
        senha_hash=hash_senha(payload.senha),
    )
    db.add(paciente)
    db.commit()
    return TokenOut(
        access_token=criar_token("paciente", paciente.id_p),
        role="paciente",
        user_id=paciente.id_p,
    )


@router.post("/auth/cadastro/medico", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def cadastrar_medico_etapa1(payload: CadastroMedicoEtapa1In, db: Session = Depends(get_db)):
    cpf_limpo = limpar_digitos(payload.cpf)
    if db.query(Medico).filter(Medico.id_m == cpf_limpo).first():
        raise HTTPException(status_code=400, detail="CPF já cadastrado no perfil de médico.")

    medico = Medico(
        id_m=cpf_limpo,
        cpf=cpf_limpo,
        crm=payload.crm.strip(),
        nome_completo=payload.nome_completo.strip(),
        telefone=payload.telefone.strip(),
        email=payload.email.lower().strip(),
        senha_hash=hash_senha(payload.senha),
        perfil_completo=False,
    )
    db.add(medico)
    db.commit()
    return TokenOut(
        access_token=criar_token("medico", medico.id_m),
        role="medico",
        user_id=medico.id_m,
        perfil_completo=False,
    )


@router.post("/auth/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    ident = payload.identificador.strip().lower()
    cpf_limpo = limpar_digitos(ident)

    if payload.perfil == "paciente":
        user = (
            db.query(Paciente)
            .filter((Paciente.email == ident) | (Paciente.id_p == cpf_limpo))
            .first()
        )
        if not user or not verificar_senha(payload.senha, user.senha_hash):
            raise HTTPException(status_code=401, detail="Credenciais inválidas para o perfil de paciente.")
        return TokenOut(
            access_token=criar_token("paciente", user.id_p),
            role="paciente",
            user_id=user.id_p,
        )

    user = (
        db.query(Medico)
        .filter((Medico.email == ident) | (Medico.id_m == cpf_limpo))
        .first()
    )
    if not user or not verificar_senha(payload.senha, user.senha_hash):
        raise HTTPException(status_code=401, detail="Credenciais inválidas para o perfil de médico.")
    return TokenOut(
        access_token=criar_token("medico", user.id_m),
        role="medico",
        user_id=user.id_m,
        perfil_completo=user.perfil_completo,
    )


@router.post("/auth/push-token")
def registrar_push_token(
    payload: dict,
    usuario: dict = Depends(get_usuario_atual),
    db: Session = Depends(get_db),
):
    """Associa o token de push do Expo ao usuário autenticado."""
    token = payload.get("push_token")
    if not token:
        raise HTTPException(status_code=400, detail="Push token ausente.")

    if usuario["role"] == "paciente":
        paciente = db.query(Paciente).filter(Paciente.id_p == usuario["id"]).first()
        if paciente:
            paciente.push_token = token
    else:
        medico = db.query(Medico).filter(Medico.id_m == usuario["id"]).first()
        if medico:
            medico.push_token = token

    db.commit()
    return {"status": "ok"}


# ==========================================
# Gestão de Perfil Unificada e Foto de Perfil
# ==========================================

@router.get("/usuarios/me")
def obter_meu_perfil(
    request: Request,
    usuario: dict = Depends(get_usuario_atual),
    db: Session = Depends(get_db),
):
    if usuario["role"] == "paciente":
        p = db.query(Paciente).filter(Paciente.id_p == usuario["id"]).first()
        if not p:
            raise HTTPException(status_code=404, detail="Paciente não encontrado.")
        return {
            "role": "paciente",
            "id": p.id_p,
            "cpf": p.cpf,
            "nome_completo": p.nome_completo,
            "email": p.email,
            "telefone": p.telefone,
            "foto_url": montar_url_arquivo(request, getattr(p, "foto_url", None)),
        }

    m = db.query(Medico).filter(Medico.id_m == usuario["id"]).first()
    if not m:
        raise HTTPException(status_code=404, detail="Médico não encontrado.")
    return {
        "role": "medico",
        "id": m.id_m,
        "cpf": m.cpf,
        "crm": m.crm,
        "nome_completo": m.nome_completo,
        "email": m.email,
        "telefone": m.telefone,
        "especialidade": m.especialidade,
        "rqe": m.rqe,
        "local_trabalho": m.local_trabalho,
        "descricao": m.descricao,
        "grade_horarios": m.grade_horarios,
        "perfil_completo": m.perfil_completo,
        "foto_url": montar_url_arquivo(request, getattr(m, "foto_url", None)),
    }


@router.put("/usuarios/me")
def atualizar_meu_perfil(
    payload: dict,
    usuario: dict = Depends(get_usuario_atual),
    db: Session = Depends(get_db),
):
    if usuario["role"] == "paciente":
        p = db.query(Paciente).filter(Paciente.id_p == usuario["id"]).first()
        if not p:
            raise HTTPException(status_code=404, detail="Paciente não encontrado.")
        if payload.get("nome_completo"):
            p.nome_completo = str(payload["nome_completo"]).strip()
        if payload.get("cpf"):
            p.cpf = limpar_digitos(str(payload["cpf"]))
        if payload.get("telefone"):
            p.telefone = str(payload["telefone"]).strip()
        db.commit()
        return {"status": "ok"}

    m = db.query(Medico).filter(Medico.id_m == usuario["id"]).first()
    if not m:
        raise HTTPException(status_code=404, detail="Médico não encontrado.")
    if payload.get("nome_completo"):
        m.nome_completo = str(payload["nome_completo"]).strip()
    if payload.get("cpf"):
        m.cpf = limpar_digitos(str(payload["cpf"]))
    if payload.get("crm"):
        m.crm = str(payload["crm"]).strip()
    if payload.get("telefone"):
        m.telefone = str(payload["telefone"]).strip()
    if "especialidade" in payload:
        m.especialidade = str(payload["especialidade"]).strip() if payload["especialidade"] else None
    if "rqe" in payload:
        m.rqe = str(payload["rqe"]).strip() if payload["rqe"] else None
    if "local_trabalho" in payload:
        m.local_trabalho = str(payload["local_trabalho"]).strip() if payload["local_trabalho"] else None
    if "descricao" in payload:
        m.descricao = str(payload["descricao"]) if payload["descricao"] else None
    if "grade_horarios" in payload:
        m.grade_horarios = payload["grade_horarios"]
    db.commit()
    return {"status": "ok"}


@router.post("/usuarios/me/foto")
async def upload_foto_perfil(
    request: Request,
    arquivo: UploadFile = File(...),
    usuario: dict = Depends(get_usuario_atual),
    db: Session = Depends(get_db),
):
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    ext = os.path.splitext(arquivo.filename or "perfil.jpg")[1] or ".jpg"
    nome_arquivo = f"perfil_{usuario['role']}_{usuario['id']}_{uuid.uuid4().hex[:8]}{ext}"
    caminho = os.path.join(settings.UPLOAD_DIR, nome_arquivo)

    conteudo = await arquivo.read()
    with open(caminho, "wb") as f:
        f.write(conteudo)

    if usuario["role"] == "paciente":
        user = db.query(Paciente).filter(Paciente.id_p == usuario["id"]).first()
    else:
        user = db.query(Medico).filter(Medico.id_m == usuario["id"]).first()

    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")

    user.foto_url = nome_arquivo
    db.commit()

    return {"foto_url": montar_url_arquivo(request, nome_arquivo)}


@router.get("/pacientes/me")
def obter_perfil_paciente(
    request: Request,
    usuario: dict = Depends(exigir_perfil("paciente")),
    db: Session = Depends(get_db),
):
    paciente = db.query(Paciente).filter(Paciente.id_p == usuario["id"]).first()
    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente não encontrado.")
    return {
        "id_p": paciente.id_p,
        "cpf": paciente.cpf,
        "nome_completo": paciente.nome_completo,
        "email": paciente.email,
        "telefone": paciente.telefone,
        "foto_url": montar_url_arquivo(request, getattr(paciente, "foto_url", None)),
    }


@router.put("/pacientes/me")
def atualizar_perfil_paciente(
    payload: dict,
    usuario: dict = Depends(exigir_perfil("paciente")),
    db: Session = Depends(get_db),
):
    paciente = db.query(Paciente).filter(Paciente.id_p == usuario["id"]).first()
    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente não encontrado.")

    if "nome_completo" in payload and payload["nome_completo"]:
        paciente.nome_completo = str(payload["nome_completo"]).strip()
    if "cpf" in payload and payload["cpf"]:
        paciente.cpf = limpar_digitos(str(payload["cpf"]))
    if "telefone" in payload and payload["telefone"]:
        paciente.telefone = str(payload["telefone"]).strip()

    db.commit()
    db.refresh(paciente)
    return {
        "id_p": paciente.id_p,
        "cpf": paciente.cpf,
        "nome_completo": paciente.nome_completo,
        "email": paciente.email,
        "telefone": paciente.telefone,
    }


@router.get("/medicos/me")
def obter_perfil_medico(
    request: Request,
    usuario: dict = Depends(exigir_perfil("medico")),
    db: Session = Depends(get_db),
):
    medico = db.query(Medico).filter(Medico.id_m == usuario["id"]).first()
    if not medico:
        raise HTTPException(status_code=404, detail="Médico não encontrado.")
    return {
        "id_m": medico.id_m,
        "cpf": medico.cpf,
        "crm": medico.crm,
        "nome_completo": medico.nome_completo,
        "email": medico.email,
        "telefone": medico.telefone,
        "especialidade": medico.especialidade,
        "rqe": medico.rqe,
        "local_trabalho": medico.local_trabalho,
        "descricao": medico.descricao,
        "grade_horarios": medico.grade_horarios,
        "perfil_completo": medico.perfil_completo,
        "foto_url": montar_url_arquivo(request, getattr(medico, "foto_url", None)),
    }


@router.put("/medicos/me")
def atualizar_perfil_medico(
    payload: dict,
    usuario: dict = Depends(exigir_perfil("medico")),
    db: Session = Depends(get_db),
):
    medico = db.query(Medico).filter(Medico.id_m == usuario["id"]).first()
    if not medico:
        raise HTTPException(status_code=404, detail="Médico não encontrado.")

    if "nome_completo" in payload and payload["nome_completo"]:
        medico.nome_completo = str(payload["nome_completo"]).strip()
    if "cpf" in payload and payload["cpf"]:
        medico.cpf = limpar_digitos(str(payload["cpf"]))
    if "crm" in payload and payload["crm"]:
        medico.crm = str(payload["crm"]).strip()
    if "telefone" in payload and payload["telefone"]:
        medico.telefone = str(payload["telefone"]).strip()
    if "especialidade" in payload:
        medico.especialidade = str(payload["especialidade"]).strip() if payload["especialidade"] else None
    if "rqe" in payload:
        medico.rqe = str(payload["rqe"]).strip() if payload["rqe"] else None
    if "local_trabalho" in payload:
        medico.local_trabalho = str(payload["local_trabalho"]).strip() if payload["local_trabalho"] else None
    if "descricao" in payload:
        medico.descricao = str(payload["descricao"]) if payload["descricao"] else None
    if "grade_horarios" in payload:
        medico.grade_horarios = payload["grade_horarios"]

    db.commit()
    db.refresh(medico)
    return {
        "id_m": medico.id_m,
        "cpf": medico.cpf,
        "crm": medico.crm,
        "nome_completo": medico.nome_completo,
        "email": medico.email,
        "telefone": medico.telefone,
        "especialidade": medico.especialidade,
        "rqe": medico.rqe,
        "local_trabalho": medico.local_trabalho,
        "descricao": medico.descricao,
        "grade_horarios": medico.grade_horarios,
    }


@router.put("/medicos/me/perfil-completo")
def completar_perfil_medico(
    payload: CompletarPerfilMedicoIn,
    usuario: dict = Depends(exigir_perfil("medico")),
    db: Session = Depends(get_db),
):
    medico = db.query(Medico).filter(Medico.id_m == usuario["id"]).first()
    if not medico:
        raise HTTPException(status_code=404, detail="Médico não encontrado.")

    especialidade_limpa = payload.especialidade.strip()
    rqe_limpo = payload.rqe.strip() if payload.rqe else None
    if rqe_limpo and not especialidade_limpa:
        raise HTTPException(status_code=400, detail="RQE só é válido quando há especialidade declarada.")

    medico.especialidade = especialidade_limpa
    medico.rqe = rqe_limpo
    medico.local_trabalho = payload.local_trabalho.strip()
    medico.descricao = payload.descricao
    medico.grade_horarios = payload.grade_horarios
    medico.perfil_completo = True
    db.commit()
    return {"status": "ok", "perfil_completo": True}


# ==========================================
# Busca e Solicitações de Consultas
# ==========================================

@router.get("/pacientes/medicos")
def buscar_medicos(
    request: Request,
    q: Optional[str] = None,
    usuario: dict = Depends(exigir_perfil("paciente")),
    db: Session = Depends(get_db),
):
    medicos = db.query(Medico).filter(Medico.perfil_completo.is_(True)).all()
    resultado = []
    termo = q.lower().strip() if q else ""

    for m in medicos:
        if (
            termo
            and termo not in m.nome_completo.lower()
            and termo not in (m.especialidade or "").lower()
            and termo not in (m.local_trabalho or "").lower()
        ):
            continue
        resultado.append({
            "id_m": m.id_m,
            "nome_completo": m.nome_completo,
            "especialidade": m.especialidade,
            "crm": m.crm,
            "rqe": m.rqe,
            "local_trabalho": m.local_trabalho,
            "descricao": m.descricao,
            "telefone": m.telefone,
            "email": m.email,
            "grade_horarios": m.grade_horarios,
            "em_horario_efetivo": esta_no_horario_efetivo(m.grade_horarios),
            "foto_url": montar_url_arquivo(request, getattr(m, "foto_url", None)),
        })
    return resultado


@router.post("/consultas", status_code=status.HTTP_201_CREATED)
def solicitar_consulta(
    payload: SolicitarConsultaIn,
    usuario: dict = Depends(exigir_perfil("paciente")),
    db: Session = Depends(get_db),
):
    medico = db.query(Medico).filter(Medico.id_m == payload.id_m, Medico.perfil_completo.is_(True)).first()
    if not medico:
        raise HTTPException(status_code=404, detail="Médico não encontrado ou perfil incompleto.")

    paciente = db.query(Paciente).filter(Paciente.id_p == usuario["id"]).first()
    nome_paciente = paciente.nome_completo if paciente else "Paciente"

    consulta = Consulta(
        id_p=usuario["id"],
        id_m=medico.id_m,
        status=StatusConsultaEnum.PENDENTE,
        mensagem_paciente=payload.mensagem.strip(),
    )
    db.add(consulta)
    db.flush()

    notificar_usuario(
        db,
        RoleEnum.MEDICO,
        medico.id_m,
        "Solicitação de Consulta",
        f"{nome_paciente} está solicitando uma consulta",
    )
    db.commit()
    db.refresh(consulta)
    return consulta


@router.get("/consultas")
def listar_consultas(
    request: Request,
    usuario: dict = Depends(get_usuario_atual),
    db: Session = Depends(get_db),
):
    if usuario["role"] == "paciente":
        consultas = db.query(Consulta).filter(Consulta.id_p == usuario["id"]).order_by(Consulta.id.desc()).all()
        resultado = []
        for c in consultas:
            medico = db.query(Medico).filter(Medico.id_m == c.id_m).first()
            resultado.append({
                "id": c.id,
                "id_p": c.id_p,
                "id_m": c.id_m,
                "status": c.status.value if hasattr(c.status, "value") else str(c.status),
                "mensagem_paciente": c.mensagem_paciente,
                "mensagem_medico": c.mensagem_medico,
                "modalidade": c.modalidade.value if c.modalidade and hasattr(c.modalidade, "value") else c.modalidade,
                "local_ou_link": c.local_ou_link,
                "data_hora_agendada": c.data_hora_agendada.isoformat() if c.data_hora_agendada else None,
                "criado_em": c.criado_em.isoformat() if hasattr(c, "criado_em") and c.criado_em else None,
                "medico_nome": medico.nome_completo if medico else "Médico",
                "medico_especialidade": medico.especialidade if medico else "Clínico Geral",
                "medico_foto_url": montar_url_arquivo(request, getattr(medico, "foto_url", None)) if medico else None,
            })
        return resultado

    # Perfil Médico
    consultas = db.query(Consulta).filter(Consulta.id_m == usuario["id"]).order_by(Consulta.id.desc()).all()
    resultado = []
    for c in consultas:
        paciente = db.query(Paciente).filter(Paciente.id_p == c.id_p).first()
        cpf_fmt = (
            f"{paciente.cpf[:3]}.{paciente.cpf[3:6]}.{paciente.cpf[6:9]}-{paciente.cpf[9:]}"
            if paciente and len(paciente.cpf) == 11
            else (paciente.cpf if paciente else c.id_p)
        )
        resultado.append({
            "id": c.id,
            "id_p": c.id_p,
            "id_m": c.id_m,
            "status": c.status.value if hasattr(c.status, "value") else str(c.status),
            "mensagem_paciente": c.mensagem_paciente,
            "mensagem_medico": c.mensagem_medico,
            "modalidade": c.modalidade.value if c.modalidade and hasattr(c.modalidade, "value") else c.modalidade,
            "local_ou_link": c.local_ou_link,
            "data_hora_agendada": c.data_hora_agendada.isoformat() if c.data_hora_agendada else None,
            "criado_em": c.criado_em.isoformat() if hasattr(c, "criado_em") and c.criado_em else None,
            "paciente_nome": paciente.nome_completo if paciente else "Paciente",
            "paciente_cpf": cpf_fmt,
            "paciente_email": paciente.email if paciente else "",
            "paciente_telefone": paciente.telefone if paciente else "",
            "paciente_foto_url": montar_url_arquivo(request, getattr(paciente, "foto_url", None)) if paciente else None,
            "diagnostico": c.diagnostico,
            "anotacoes_prontuario": c.anotacoes_prontuario,
        })
    return resultado


@router.post("/consultas/{consulta_id}/responder")
def responder_consulta(
    consulta_id: int,
    payload: ResponderConsultaIn,
    usuario: dict = Depends(exigir_perfil("medico")),
    db: Session = Depends(get_db),
):
    consulta = db.query(Consulta).filter(Consulta.id == consulta_id, Consulta.id_m == usuario["id"]).first()
    if not consulta:
        raise HTTPException(status_code=404, detail="Consulta não encontrada.")

    medico = db.query(Medico).filter(Medico.id_m == usuario["id"]).first()
    nome_medico = medico.nome_completo if medico else "Médico"

    consulta.mensagem_medico = payload.mensagem.strip()

    if not payload.aceitar:
        consulta.status = StatusConsultaEnum.RECUSADO
    else:
        consulta.status = StatusConsultaEnum.ACEITO
        if payload.modalidade:
            consulta.modalidade = ModalidadeEnum(payload.modalidade)
        if payload.local_ou_link:
            consulta.local_ou_link = payload.local_ou_link.strip()
        if payload.data_hora_agendada:
            consulta.data_hora_agendada = normalizar_dt(payload.data_hora_agendada)

    notificar_usuario(
        db,
        RoleEnum.PACIENTE,
        consulta.id_p,
        "Resposta de Consulta",
        f"{nome_medico} respondeu solicitação",
    )

    db.commit()
    db.refresh(consulta)
    return consulta


@router.post("/consultas/{consulta_id}/reagendar")
def propor_reagendamento(
    consulta_id: int,
    payload: ReagendarConsultaIn,
    usuario: dict = Depends(get_usuario_atual),
    db: Session = Depends(get_db),
):
    consulta = db.query(Consulta).filter(Consulta.id == consulta_id).first()
    if not consulta:
        raise HTTPException(status_code=404, detail="Consulta não encontrada.")
    if usuario["role"] == "paciente" and consulta.id_p != usuario["id"]:
        raise HTTPException(status_code=403, detail="Sem permissão.")
    if usuario["role"] == "medico" and consulta.id_m != usuario["id"]:
        raise HTTPException(status_code=403, detail="Sem permissão.")

    validar_antecedencia_24h(consulta.data_hora_agendada)
    consulta.status = StatusConsultaEnum.REAGENDAMENTO_PROPOSTO
    consulta.data_hora_proposta = normalizar_dt(payload.nova_data_hora)
    consulta.proposto_por = RoleEnum(usuario["role"])

    destino_role = RoleEnum.MEDICO if usuario["role"] == "paciente" else RoleEnum.PACIENTE
    destino_id = consulta.id_m if destino_role == RoleEnum.MEDICO else consulta.id_p
    notificar_usuario(
        db,
        destino_role,
        destino_id,
        "Novo horário proposto",
        "Há uma proposta de reagendamento aguardando sua confirmação.",
    )
    db.commit()
    db.refresh(consulta)
    return consulta


@router.post("/consultas/{consulta_id}/reagendar/responder")
def responder_reagendamento(
    consulta_id: int,
    payload: ResponderReagendamentoIn,
    usuario: dict = Depends(get_usuario_atual),
    db: Session = Depends(get_db),
):
    consulta = db.query(Consulta).filter(Consulta.id == consulta_id).first()
    if not consulta or consulta.status != StatusConsultaEnum.REAGENDAMENTO_PROPOSTO:
        raise HTTPException(status_code=400, detail="Não há proposta de reagendamento pendente.")
    if consulta.proposto_por == RoleEnum(usuario["role"]):
        raise HTTPException(status_code=400, detail="A outra parte deve responder à proposta de reagendamento.")

    if payload.aceitar and consulta.data_hora_proposta:
        consulta.data_hora_agendada = consulta.data_hora_proposta
        consulta.status = StatusConsultaEnum.ACEITO
    else:
        consulta.status = StatusConsultaEnum.ACEITO

    consulta.data_hora_proposta = None
    consulta.proposto_por = None
    db.commit()
    db.refresh(consulta)
    return consulta


@router.post("/consultas/{consulta_id}/cancelar")
def cancelar_consulta(
    consulta_id: int,
    usuario: dict = Depends(get_usuario_atual),
    db: Session = Depends(get_db),
):
    consulta = db.query(Consulta).filter(Consulta.id == consulta_id).first()
    if not consulta:
        raise HTTPException(status_code=404, detail="Consulta não encontrada.")
    if usuario["role"] == "paciente" and consulta.id_p != usuario["id"]:
        raise HTTPException(status_code=403, detail="Sem permissão.")
    if usuario["role"] == "medico" and consulta.id_m != usuario["id"]:
        raise HTTPException(status_code=403, detail="Sem permissão.")

    validar_antecedencia_24h(consulta.data_hora_agendada)
    consulta.status = StatusConsultaEnum.CANCELADO

    if usuario["role"] == "paciente":
        paciente = db.query(Paciente).filter(Paciente.id_p == usuario["id"]).first()
        nome_paciente = paciente.nome_completo if paciente else "Paciente"
        notificar_usuario(
            db,
            RoleEnum.MEDICO,
            consulta.id_m,
            "Consulta Cancelada",
            f"{nome_paciente} cancelou consulta",
        )
    else:
        medico = db.query(Medico).filter(Medico.id_m == usuario["id"]).first()
        nome_medico = medico.nome_completo if medico else "Médico"
        notificar_usuario(
            db,
            RoleEnum.PACIENTE,
            consulta.id_p,
            "Consulta Cancelada",
            f"Dr. {nome_medico} cancelou a consulta",
        )

    db.commit()
    return {"status": "cancelado"}


@router.post("/consultas/{consulta_id}/concluir")
def concluir_consulta(
    consulta_id: int,
    payload: ConcluirConsultaIn,
    usuario: dict = Depends(exigir_perfil("medico")),
    db: Session = Depends(get_db),
):
    consulta = db.query(Consulta).filter(Consulta.id == consulta_id, Consulta.id_m == usuario["id"]).first()
    if not consulta:
        raise HTTPException(status_code=404, detail="Consulta não encontrada.")
    if consulta.status != StatusConsultaEnum.ACEITO or not consulta.data_hora_agendada:
        raise HTTPException(status_code=400, detail="Apenas consultas aceitas e agendadas podem ser concluídas.")

    agora = datetime.now(timezone.utc)
    if agora < normalizar_dt(consulta.data_hora_agendada):
        raise HTTPException(
            status_code=400,
            detail="A consulta só pode ser concluída após o horário agendado.",
        )

    consulta.status = StatusConsultaEnum.CONCLUIDO
    consulta.anotacoes_prontuario = payload.anotacoes_prontuario
    consulta.diagnostico = payload.diagnostico
    notificar_usuario(
        db,
        RoleEnum.PACIENTE,
        consulta.id_p,
        "Consulta Concluída",
        "Seu prontuário foi atualizado e documentos podem ser emitidos.",
    )
    db.commit()
    return {"status": "concluido"}


# ==========================================
# Privacidade, Prontuário e Documentos
# ==========================================

@router.post("/pacientes/me/privacidade")
def definir_consentimento(
    payload: ConsentimentoIn,
    usuario: dict = Depends(exigir_perfil("paciente")),
    db: Session = Depends(get_db),
):
    registro = (
        db.query(ConsentimentoProntuario)
        .filter(ConsentimentoProntuario.id_p == usuario["id"], ConsentimentoProntuario.id_m == payload.id_m)
        .first()
    )
    if registro:
        registro.ativo = payload.ativo
    else:
        db.add(ConsentimentoProntuario(id_p=usuario["id"], id_m=payload.id_m, ativo=payload.ativo))
    db.commit()
    return {"id_m": payload.id_m, "ativo": payload.ativo}


@router.get("/prontuario/{id_p}")
def ler_prontuario(
    id_p: str,
    usuario: dict = Depends(get_usuario_atual),
    db: Session = Depends(get_db),
):
    if usuario["role"] == "paciente":
        if usuario["id"] != id_p:
            raise HTTPException(status_code=403, detail="Acesso negado.")
    else:
        consentimento = (
            db.query(ConsentimentoProntuario)
            .filter(
                ConsentimentoProntuario.id_p == id_p,
                ConsentimentoProntuario.id_m == usuario["id"],
                ConsentimentoProntuario.ativo.is_(True),
            )
            .first()
        )
        if not consentimento:
            raise HTTPException(status_code=403, detail="Paciente não concedeu consentimento ativo para este médico.")

    consultas_concluidas = (
        db.query(Consulta)
        .filter(Consulta.id_p == id_p, Consulta.status == StatusConsultaEnum.CONCLUIDO)
        .order_by(Consulta.id.desc())
        .all()
    )
    return consultas_concluidas


@router.post("/documentos", status_code=status.HTTP_201_CREATED)
async def enviar_documento(
    tipo: TipoDocumentoEnum = Form(...),
    titulo: str = Form(...),
    id_p: Optional[str] = Form(default=None),
    consulta_id: Optional[int] = Form(default=None),
    arquivo: UploadFile = File(...),
    usuario: dict = Depends(get_usuario_atual),
    db: Session = Depends(get_db),
):
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    ext = os.path.splitext(arquivo.filename or "doc.png")[1] or ".png"
    nome_arquivo = f"{uuid.uuid4().hex}{ext}"
    caminho = os.path.join(settings.UPLOAD_DIR, nome_arquivo)

    conteudo = await arquivo.read()
    with open(caminho, "wb") as f:
        f.write(conteudo)

    if usuario["role"] == "paciente":
        doc = Documento(
            id_p=usuario["id"],
            id_m=None,
            consulta_id=None,
            tipo=TipoDocumentoEnum.PESSOAL,
            origem="paciente",
            titulo=titulo.strip(),
            arquivo_path=caminho,
        )
    else:
        if not id_p or not consulta_id:
            raise HTTPException(status_code=400, detail="Médico deve informar id_p e consulta_id.")

        medico = db.query(Medico).filter(Medico.id_m == usuario["id"]).first()
        nome_medico = medico.nome_completo if medico else "Médico"

        doc = Documento(
            id_p=id_p,
            id_m=usuario["id"],
            consulta_id=consulta_id,
            tipo=tipo,
            origem="medico",
            titulo=titulo.strip(),
            arquivo_path=caminho,
        )
        notificar_usuario(
            db,
            RoleEnum.PACIENTE,
            id_p,
            "Novo Documento",
            f"{nome_medico} enviou documento",
        )

    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.get("/documentos")
def listar_documentos(
    request: Request,
    tipo: Optional[TipoDocumentoEnum] = None,
    usuario: dict = Depends(get_usuario_atual),
    db: Session = Depends(get_db),
):
    query = db.query(Documento)
    if usuario["role"] == "paciente":
        query = query.filter(Documento.id_p == usuario["id"])
    else:
        query = query.filter(Documento.id_m == usuario["id"])

    if tipo:
        query = query.filter(Documento.tipo == tipo)

    documentos = query.order_by(Documento.id.desc()).all()
    resultado = []

    for d in documentos:
        medico = db.query(Medico).filter(Medico.id_m == d.id_m).first() if d.id_m else None
        paciente = db.query(Paciente).filter(Paciente.id_p == d.id_p).first() if d.id_p else None

        cpf_fmt = (
            f"{paciente.cpf[:3]}.{paciente.cpf[3:6]}.{paciente.cpf[6:9]}-{paciente.cpf[9:]}"
            if paciente and len(paciente.cpf) == 11
            else (paciente.cpf if paciente else d.id_p)
        )

        nome_arquivo = os.path.basename(d.arquivo_path) if d.arquivo_path else "documento.png"
        url_arquivo = montar_url_arquivo(request, nome_arquivo)

        resultado.append({
            "id": d.id,
            "tipo": d.tipo.value if hasattr(d.tipo, "value") else str(d.tipo),
            "titulo": d.titulo,
            "arquivo_url": url_arquivo,
            "nome_arquivo": nome_arquivo,
            "medico_nome": medico.nome_completo if medico else "Médico",
            "medico_especialidade": medico.especialidade if medico else "Clínico Geral",
            "medico_foto_url": montar_url_arquivo(request, getattr(medico, "foto_url", None)) if medico else None,
            "paciente_nome": paciente.nome_completo if paciente else "Paciente",
            "paciente_cpf": cpf_fmt,
            "paciente_foto_url": montar_url_arquivo(request, getattr(paciente, "foto_url", None)) if paciente else None,
            "criado_em": d.criado_em.isoformat() if hasattr(d, "criado_em") and d.criado_em else None,
        })

    return resultado


@router.get("/notificacoes")
def listar_notificacoes(
    usuario: dict = Depends(get_usuario_atual),
    db: Session = Depends(get_db),
):
    return (
        db.query(Notificacao)
        .filter(Notificacao.role == RoleEnum(usuario["role"]), Notificacao.user_id == usuario["id"])
        .order_by(Notificacao.id.desc())
        .all()
    )