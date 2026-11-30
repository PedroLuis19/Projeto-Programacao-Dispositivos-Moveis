from datetime import datetime, time
from zoneinfo import ZoneInfo
from app.core.config import settings


def agora_recife() -> datetime:
    return datetime.now(ZoneInfo(settings.TIMEZONE))


def esta_no_horario_efetivo(grade_horarios: dict | None, ref: datetime | None = None) -> bool:
    """
    Espera grade_horarios no formato:
    {"mon": ["07:00-14:30"], "tue": ["08:00-12:00", "14:00-18:00"], ...}
    """
    if not grade_horarios:
        return False

    atual = ref.astimezone(ZoneInfo(settings.TIMEZONE)) if ref else agora_recife()
    dias = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
    dia_key = dias[atual.weekday()]
    faixas = grade_horarios.get(dia_key, [])
    hora_atual = atual.time()

    for faixa in faixas:
        try:
            inicio_str, fim_str = faixa.split("-")
            h_ini, m_ini = map(int, inicio_str.split(":"))
            h_fim, m_fim = map(int, fim_str.split(":"))
            if time(h_ini, m_ini) <= hora_atual <= time(h_fim, m_fim):
                return True
        except ValueError:
            continue

    return False