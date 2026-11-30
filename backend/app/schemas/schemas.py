from datetime import datetime
from typing import Literal
from pydantic import BaseModel, EmailStr, Field


class CadastroPacienteIn(BaseModel):
    cpf: str = Field(min_length=11)
    nome_completo: str = Field(min_length=2)
    telefone: str = Field(min_length=8)
    email: EmailStr
    senha: str = Field(min_length=6)


class CadastroMedicoEtapa1In(BaseModel):
    cpf: str = Field(min_length=11)
    crm: str = Field(min_length=3)
    nome_completo: str = Field(min_length=2)
    telefone: str = Field(min_length=8)
    email: EmailStr
    senha: str = Field(min_length=6)


class CompletarPerfilMedicoIn(BaseModel):
    especialidade: str = Field(min_length=2)
    rqe: str | None = None
    local_trabalho: str = Field(min_length=3)
    descricao: str | None = None
    grade_horarios: dict[str, list[str]]


class LoginIn(BaseModel):
    perfil: Literal["paciente", "medico"]
    identificador: str  # CPF ou e-mail
    senha: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: Literal["paciente", "medico"]
    user_id: str
    perfil_completo: bool | None = None


class SolicitarConsultaIn(BaseModel):
    id_m: str
    mensagem: str = Field(min_length=3)


class ResponderConsultaIn(BaseModel):
    aceitar: bool
    mensagem: str = Field(min_length=1)
    modalidade: Literal["presencial", "online"] | None = None
    local_ou_link: str | None = None
    data_hora_agendada: datetime | None = None


class ReagendarConsultaIn(BaseModel):
    nova_data_hora: datetime


class ResponderReagendamentoIn(BaseModel):
    aceitar: bool


class ConcluirConsultaIn(BaseModel):
    anotacoes_prontuario: str | None = None
    diagnostico: str | None = None


class ConsentimentoIn(BaseModel):
    id_m: str
    ativo: bool