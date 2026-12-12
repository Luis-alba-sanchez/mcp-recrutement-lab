from datetime import datetime
from typing import Any

from psycopg import errors

from .db import get_db_connection


class ValidationError(Exception):
    pass


class NotFoundError(Exception):
    pass


class ConflictError(Exception):
    pass


def _parse_datetime(value: Any, field_name: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"Le champ '{field_name}' est obligatoire.")
    raw = value.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(raw)
    except ValueError:
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
            try:
                return datetime.strptime(raw, fmt)
            except ValueError:
                continue
    raise ValidationError(
        f"Le champ '{field_name}' doit être une date et heure valide (ex: 2026-12-01T14:30:00 ou 2026-12-01 14:30)."
    )


def _require_non_empty_str(data: dict[str, Any], field_name: str) -> str:
    val = data.get(field_name)
    if not isinstance(val, str) or not val.strip():
        raise ValidationError(f"Le champ '{field_name}' est obligatoire.")
    return val.strip()


def _optional_str(data: dict[str, Any], field_name: str) -> str | None:
    if field_name not in data or data[field_name] is None:
        return None
    val = data[field_name]
    if not isinstance(val, str):
        raise ValidationError(f"Le champ '{field_name}' doit être une chaîne de caractères.")
    cleaned = val.strip()
    return cleaned if cleaned else None


def _serialize_row(row: dict[str, Any]) -> dict[str, Any]:
    serialized = dict(row)
    for k, v in serialized.items():
        if isinstance(v, datetime):
            serialized[k] = v.isoformat()
    return serialized


def list_companies() -> list[dict[str, Any]]:
    with get_db_connection() as conn:
        rows = conn.execute(
            "SELECT id, title, description, created_at FROM companies ORDER BY id ASC"
        ).fetchall()
    return [_serialize_row(r) for r in rows]


def get_company(company_id: int) -> dict[str, Any]:
    with get_db_connection() as conn:
        row = conn.execute(
            "SELECT id, title, description, created_at FROM companies WHERE id = %s",
            (company_id,),
        ).fetchone()
    if not row:
        raise NotFoundError("Entreprise introuvable.")
    return _serialize_row(row)


def create_company(data: dict[str, Any]) -> dict[str, Any]:
    title = _require_non_empty_str(data, "title")
    description = _optional_str(data, "description")
    with get_db_connection() as conn:
        row = conn.execute(
            """
            INSERT INTO companies (title, description)
            VALUES (%s, %s)
            RETURNING id, title, description, created_at
            """,
            (title, description),
        ).fetchone()
    return _serialize_row(row)


def update_company(company_id: int, data: dict[str, Any]) -> dict[str, Any]:
    current = get_company(company_id)
    title = (
        _require_non_empty_str(data, "title")
        if "title" in data
        else current["title"]
    )
    description = (
        _optional_str(data, "description")
        if "description" in data
        else current["description"]
    )
    with get_db_connection() as conn:
        row = conn.execute(
            """
            UPDATE companies
            SET title = %s, description = %s
            WHERE id = %s
            RETURNING id, title, description, created_at
            """,
            (title, description, company_id),
        ).fetchone()
    if not row:
        raise NotFoundError("Entreprise introuvable.")
    return _serialize_row(row)


def delete_company(company_id: int) -> None:
    get_company(company_id)
    try:
        with get_db_connection() as conn:
            conn.execute("DELETE FROM companies WHERE id = %s", (company_id,))
    except errors.ForeignKeyViolation as exc:
        raise ConflictError(
            "Suppression impossible : des fiches de poste sont rattachées à cette entreprise."
        ) from exc


def list_job_offers(company_id: int | None = None) -> list[dict[str, Any]]:
    with get_db_connection() as conn:
        if company_id is not None:
            rows = conn.execute(
                """
                SELECT id, company_id, job_description, created_at
                FROM job_offers
                WHERE company_id = %s
                ORDER BY id ASC
                """,
                (company_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, company_id, job_description, created_at
                FROM job_offers
                ORDER BY id ASC
                """
            ).fetchall()
    return [_serialize_row(r) for r in rows]


def get_job_offer(job_offer_id: int) -> dict[str, Any]:
    with get_db_connection() as conn:
        row = conn.execute(
            """
            SELECT id, company_id, job_description, created_at
            FROM job_offers
            WHERE id = %s
            """,
            (job_offer_id,),
        ).fetchone()
    if not row:
        raise NotFoundError("Fiche de poste introuvable.")
    return _serialize_row(row)


def create_job_offer(data: dict[str, Any]) -> dict[str, Any]:
    company_id = data.get("company_id")
    if not isinstance(company_id, int) or isinstance(company_id, bool):
        raise ValidationError("Le champ 'company_id' doit être un entier.")
    job_description = _require_non_empty_str(data, "job_description")
    get_company(company_id)
    with get_db_connection() as conn:
        row = conn.execute(
            """
            INSERT INTO job_offers (company_id, job_description)
            VALUES (%s, %s)
            RETURNING id, company_id, job_description, created_at
            """,
            (company_id, job_description),
        ).fetchone()
    return _serialize_row(row)


def update_job_offer(job_offer_id: int, data: dict[str, Any]) -> dict[str, Any]:
    current = get_job_offer(job_offer_id)
    company_id = current["company_id"]
    if "company_id" in data:
        cid = data["company_id"]
        if not isinstance(cid, int) or isinstance(cid, bool):
            raise ValidationError("Le champ 'company_id' doit être un entier.")
        get_company(cid)
        company_id = cid
    job_description = (
        _require_non_empty_str(data, "job_description")
        if "job_description" in data
        else current["job_description"]
    )
    with get_db_connection() as conn:
        row = conn.execute(
            """
            UPDATE job_offers
            SET company_id = %s, job_description = %s
            WHERE id = %s
            RETURNING id, company_id, job_description, created_at
            """,
            (company_id, job_description, job_offer_id),
        ).fetchone()
    if not row:
        raise NotFoundError("Fiche de poste introuvable.")
    return _serialize_row(row)


def delete_job_offer(job_offer_id: int) -> None:
    get_job_offer(job_offer_id)
    try:
        with get_db_connection() as conn:
            conn.execute("DELETE FROM job_offers WHERE id = %s", (job_offer_id,))
    except errors.ForeignKeyViolation as exc:
        raise ConflictError(
            "Suppression impossible : des entretiens sont rattachés à cette fiche de poste."
        ) from exc


def list_interviews(job_offer_id: int | None = None) -> list[dict[str, Any]]:
    with get_db_connection() as conn:
        if job_offer_id is not None:
            rows = conn.execute(
                """
                SELECT id, job_offer_id, step_order, interview_date, contacts, interview_type, conclusion, created_at
                FROM interviews
                WHERE job_offer_id = %s
                ORDER BY step_order ASC, id ASC
                """,
                (job_offer_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, job_offer_id, step_order, interview_date, contacts, interview_type, conclusion, created_at
                FROM interviews
                ORDER BY job_offer_id ASC, step_order ASC, id ASC
                """
            ).fetchall()
    return [_serialize_row(r) for r in rows]


def get_interview(interview_id: int) -> dict[str, Any]:
    with get_db_connection() as conn:
        row = conn.execute(
            """
            SELECT id, job_offer_id, step_order, interview_date, contacts, interview_type, conclusion, created_at
            FROM interviews
            WHERE id = %s
            """,
            (interview_id,),
        ).fetchone()
    if not row:
        raise NotFoundError("Entretien introuvable.")
    return _serialize_row(row)


def create_interview(data: dict[str, Any]) -> dict[str, Any]:
    job_offer_id = data.get("job_offer_id")
    if not isinstance(job_offer_id, int) or isinstance(job_offer_id, bool):
        raise ValidationError("Le champ 'job_offer_id' doit être un entier.")
    get_job_offer(job_offer_id)

    interview_date = _parse_datetime(data.get("interview_date"), "interview_date")
    contacts = _require_non_empty_str(data, "contacts")
    interview_type = _require_non_empty_str(data, "interview_type")
    conclusion = _optional_str(data, "conclusion")

    with get_db_connection() as conn:
        conn.execute("SELECT pg_advisory_xact_lock(%s)", (job_offer_id,))
        next_step = conn.execute(
            """
            SELECT COALESCE(MAX(step_order), 0) + 1 AS next_order
            FROM interviews
            WHERE job_offer_id = %s
            """,
            (job_offer_id,),
        ).fetchone()["next_order"]
        row = conn.execute(
            """
            INSERT INTO interviews (job_offer_id, step_order, interview_date, contacts, interview_type, conclusion)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id, job_offer_id, step_order, interview_date, contacts, interview_type, conclusion, created_at
            """,
            (
                job_offer_id,
                next_step,
                interview_date,
                contacts,
                interview_type,
                conclusion,
            ),
        ).fetchone()
    return _serialize_row(row)


def update_interview(interview_id: int, data: dict[str, Any]) -> dict[str, Any]:
    current = get_interview(interview_id)

    interview_date = (
        _parse_datetime(data.get("interview_date"), "interview_date")
        if "interview_date" in data
        else datetime.fromisoformat(current["interview_date"])
    )
    contacts = (
        _require_non_empty_str(data, "contacts")
        if "contacts" in data
        else current["contacts"]
    )
    interview_type = (
        _require_non_empty_str(data, "interview_type")
        if "interview_type" in data
        else current["interview_type"]
    )
    conclusion = (
        _optional_str(data, "conclusion")
        if "conclusion" in data
        else current["conclusion"]
    )

    with get_db_connection() as conn:
        row = conn.execute(
            """
            UPDATE interviews
            SET interview_date = %s, contacts = %s, interview_type = %s, conclusion = %s
            WHERE id = %s
            RETURNING id, job_offer_id, step_order, interview_date, contacts, interview_type, conclusion, created_at
            """,
            (
                interview_date,
                contacts,
                interview_type,
                conclusion,
                interview_id,
            ),
        ).fetchone()
    if not row:
        raise NotFoundError("Entretien introuvable.")
    return _serialize_row(row)


def delete_interview(interview_id: int) -> None:
    get_interview(interview_id)
    with get_db_connection() as conn:
        conn.execute("DELETE FROM interviews WHERE id = %s", (interview_id,))