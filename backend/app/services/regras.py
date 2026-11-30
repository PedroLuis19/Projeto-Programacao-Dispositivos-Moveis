from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.entities import Notificacao, RoleEnum


def limpar_digitos(valor: str) -> str:
    return "".join(ch for ch in valor if ch.isdigit())


def normalizar_dt(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def validar_antecedencia_24h(data_agendada: datetime | None) -> None:
    if data_agendada is None:
        return
    alvo = normalizar_dt(data_agendada)
    agora = datetime.now(timezone.utc)
    if alvo - agora < timedelta(hours=settings.CANCEL_MIN_HOURS):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Cancelamento ou reagendamento exige no mínimo {settings.CANCEL_MIN_HOURS}h de antecedência. "
                "Entre em contato diretamente com a outra parte."
            ),
        )


def registrar_notificacao(db: Session, role: RoleEnum, user_id: str, titulo: str, mensagem: str) -> None:
    db.add(Notificacao(role=role, user_id=user_id, titulo=titulo, mensagem=mensagem))