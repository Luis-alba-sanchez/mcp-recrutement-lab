from flask import Blueprint, jsonify, request

from .models import (
    ConflictError,
    NotFoundError,
    ValidationError,
    create_company,
    create_interview,
    create_job_offer,
    delete_company,
    delete_interview,
    delete_job_offer,
    get_company,
    get_interview,
    get_job_offer,
    list_companies,
    list_interviews,
    list_job_offers,
    update_company,
    update_interview,
    update_job_offer,
)

api_bp = Blueprint("api", __name__)


def _json_body() -> dict:
    if not request.is_json:
        raise ValidationError("Le corps de la requête doit être au format JSON.")
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Le JSON envoyé doit être un objet.")
    return data


@api_bp.errorhandler(ValidationError)
def handle_validation(err: ValidationError):
    return jsonify({"error": str(err)}), 400


@api_bp.errorhandler(NotFoundError)
def handle_not_found(err: NotFoundError):
    return jsonify({"error": str(err)}), 404


@api_bp.errorhandler(ConflictError)
def handle_conflict(err: ConflictError):
    return jsonify({"error": str(err)}), 409


@api_bp.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


@api_bp.get("/companies")
def route_list_companies():
    return jsonify(list_companies()), 200


@api_bp.get("/companies/<int:company_id>")
def route_get_company(company_id: int):
    return jsonify(get_company(company_id)), 200


@api_bp.post("/companies")
def route_create_company():
    created = create_company(_json_body())
    return jsonify(created), 201


@api_bp.put("/companies/<int:company_id>")
@api_bp.patch("/companies/<int:company_id>")
def route_update_company(company_id: int):
    updated = update_company(company_id, _json_body())
    return jsonify(updated), 200


@api_bp.delete("/companies/<int:company_id>")
def route_delete_company(company_id: int):
    delete_company(company_id)
    return jsonify({"deleted": True, "id": company_id}), 200


@api_bp.get("/job-offers")
def route_list_job_offers():
    company_id_raw = request.args.get("company_id")
    company_id = None
    if company_id_raw is not None:
        try:
            company_id = int(company_id_raw)
        except ValueError as exc:
            raise ValidationError("Le paramètre 'company_id' doit être un entier.") from exc
    return jsonify(list_job_offers(company_id=company_id)), 200


@api_bp.get("/job-offers/<int:job_offer_id>")
def route_get_job_offer(job_offer_id: int):
    return jsonify(get_job_offer(job_offer_id)), 200


@api_bp.post("/job-offers")
def route_create_job_offer():
    created = create_job_offer(_json_body())
    return jsonify(created), 201


@api_bp.put("/job-offers/<int:job_offer_id>")
@api_bp.patch("/job-offers/<int:job_offer_id>")
def route_update_job_offer(job_offer_id: int):
    updated = update_job_offer(job_offer_id, _json_body())
    return jsonify(updated), 200


@api_bp.delete("/job-offers/<int:job_offer_id>")
def route_delete_job_offer(job_offer_id: int):
    delete_job_offer(job_offer_id)
    return jsonify({"deleted": True, "id": job_offer_id}), 200


@api_bp.get("/interviews")
def route_list_interviews():
    job_offer_id_raw = request.args.get("job_offer_id")
    job_offer_id = None
    if job_offer_id_raw is not None:
        try:
            job_offer_id = int(job_offer_id_raw)
        except ValueError as exc:
            raise ValidationError("Le paramètre 'job_offer_id' doit être un entier.") from exc
    return jsonify(list_interviews(job_offer_id=job_offer_id)), 200


@api_bp.get("/interviews/<int:interview_id>")
def route_get_interview(interview_id: int):
    return jsonify(get_interview(interview_id)), 200


@api_bp.post("/interviews")
def route_create_interview():
    created = create_interview(_json_body())
    return jsonify(created), 201


@api_bp.put("/interviews/<int:interview_id>")
@api_bp.patch("/interviews/<int:interview_id>")
def route_update_interview(interview_id: int):
    updated = update_interview(interview_id, _json_body())
    return jsonify(updated), 200


@api_bp.delete("/interviews/<int:interview_id>")
def route_delete_interview(interview_id: int):
    delete_interview(interview_id)
    return jsonify({"deleted": True, "id": interview_id}), 200
