import enum
from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Enum as SQLEnum, ForeignKey, Integer, JSON, String, Text
from app.db.session import Base


class RoleEnum(str, enum.Enum):
    PACIENTE = "paciente"
    MEDICO = "medico"


class StatusConsultaEnum(str, enum.Enum):
    PENDENTE = "pendente"
    ACEITO = "aceito"
    RECUSADO = "recusado"
    REAGENDAMENTO_PROPOSTO = "reagendamento_proposto"
    CONCLUIDO = "concluido"
    CANCELADO = "cancelado"


class ModalidadeEnum(str, enum.Enum):
    PRESENCIAL = "presencial"
    ONLINE = "online"


class TipoDocumentoEnum(str, enum.Enum):
    ATESTADO = "atestado"
    RECEITA = "receita"
    RECOMENDACAO = "recomendacao"
    PESSOAL = "pessoal"


class Paciente(Base):
    __tablename__ = "pacientes"

    id_p = Column(String, primary_key=True, index=True)  # CPF normalizado no espaço paciente
    cpf = Column(String, index=True, nullable=False)
    nome_completo = Column(String, nullable=False)
    telefone = Column(String, nullable=False)
    email = Column(String, index=True, nullable=False)
    senha_hash = Column(String, nullable=False)
    foto_url = Column(String, nullable=True)


class Medico(Base):
    __tablename__ = "medicos"

    id_m = Column(String, primary_key=True, index=True)  # CPF normalizado no espaço médico
    cpf = Column(String, index=True, nullable=False)
    crm = Column(String, nullable=False)
    nome_completo = Column(String, nullable=False)
    telefone = Column(String, nullable=False)
    email = Column(String, index=True, nullable=False)
    senha_hash = Column(String, nullable=False)
    foto_url = Column(String, nullable=True)

    # Etapa 2 do cadastro médico
    perfil_completo = Column(Boolean, default=False, nullable=False)
    especialidade = Column(String, nullable=True)
    rqe = Column(String, nullable=True)  # Opcional; exige especialidade declarada
    local_trabalho = Column(String, nullable=True)  # Endereço ou link
    descricao = Column(Text, nullable=True)
    grade_horarios = Column(JSON, nullable=True)


class Consulta(Base):
    __tablename__ = "consultas"

    id = Column(Integer, primary_key=True, index=True)
    id_p = Column(String, ForeignKey("pacientes.id_p"), nullable=False, index=True)
    id_m = Column(String, ForeignKey("medicos.id_m"), nullable=False, index=True)
    status = Column(SQLEnum(StatusConsultaEnum), default=StatusConsultaEnum.PENDENTE, nullable=False)

    mensagem_paciente = Column(Text, nullable=False)
    mensagem_medico = Column(Text, nullable=True)
    modalidade = Column(SQLEnum(ModalidadeEnum), nullable=True)
    local_ou_link = Column(String, nullable=True)
    data_hora_agendada = Column(DateTime(timezone=True), nullable=True)

    data_hora_proposta = Column(DateTime(timezone=True), nullable=True)
    proposto_por = Column(SQLEnum(RoleEnum), nullable=True)

    anotacoes_prontuario = Column(Text, nullable=True)
    diagnostico = Column(Text, nullable=True)
    criado_em = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)


class ConsentimentoProntuario(Base):
    __tablename__ = "consentimentos_prontuario"

    id = Column(Integer, primary_key=True, index=True)
    id_p = Column(String, ForeignKey("pacientes.id_p"), nullable=False, index=True)
    id_m = Column(String, ForeignKey("medicos.id_m"), nullable=False, index=True)
    ativo = Column(Boolean, default=True, nullable=False)


class Documento(Base):
    __tablename__ = "documentos"

    id = Column(Integer, primary_key=True, index=True)
    id_p = Column(String, ForeignKey("pacientes.id_p"), nullable=False, index=True)
    id_m = Column(String, ForeignKey("medicos.id_m"), nullable=True, index=True)
    consulta_id = Column(Integer, ForeignKey("consultas.id"), nullable=True)
    tipo = Column(SQLEnum(TipoDocumentoEnum), nullable=False)
    origem = Column(String, nullable=False)  # "medico" ou "paciente"
    titulo = Column(String, nullable=False)
    arquivo_path = Column(String, nullable=False)
    criado_em = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)


class Notificacao(Base):
    __tablename__ = "notificacoes"

    id = Column(Integer, primary_key=True, index=True)
    role = Column(SQLEnum(RoleEnum), nullable=False)
    user_id = Column(String, nullable=False, index=True)
    titulo = Column(String, nullable=False)
    mensagem = Column(Text, nullable=False)
    lida = Column(Boolean, default=False, nullable=False)
    criado_em = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)