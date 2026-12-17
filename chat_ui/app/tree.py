from datetime import datetime
from typing import Any

LABEL_MAX_LENGTH = 40


def build_company_tree(data: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    interviews_by_offer: dict[int, list[dict[str, Any]]] = {}
    for interview in data.get("interviews", []):
        interviews_by_offer.setdefault(interview["job_offer_id"], []).append(interview)

    offers_by_company: dict[int, list[dict[str, Any]]] = {}
    for offer in data.get("job_offers", []):
        steps = sorted(interviews_by_offer.get(offer["id"], []), key=lambda i: i["step_order"])
        offers_by_company.setdefault(offer["company_id"], []).append({**offer, "interviews": steps})

    return [
        {**company, "job_offers": offers_by_company.get(company["id"], [])}
        for company in sorted(data.get("companies", []), key=lambda c: c["title"].lower())
    ]


def shorten(text: str | None, max_length: int = LABEL_MAX_LENGTH) -> str:
    cleaned = " ".join((text or "").split())
    if len(cleaned) <= max_length:
        return cleaned
    return cleaned[: max_length - 1].rstrip() + "…"


def format_date(iso_value: str) -> str:
    return datetime.fromisoformat(iso_value).strftime("%d/%m/%Y %H:%M")


def _dot_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def _label(*lines: str) -> str:
    return "\\n".join(_dot_escape(line) for line in lines if line)


def to_dot(tree: list[dict[str, Any]]) -> str:
    lines = [
        "digraph candidatures {",
        "  rankdir=LR;",
        '  node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=10];',
    ]
    for company in tree:
        company_node = f"c{company['id']}"
        lines.append(f'  {company_node} [label="{_label(company["title"])}", fillcolor="#cfe2ff"];')
        for offer in company["job_offers"]:
            offer_node = f"o{offer['id']}"
            label = _label(f"Offre #{offer['id']}", shorten(offer["job_description"]))
            lines.append(f'  {offer_node} [label="{label}", fillcolor="#fff3cd"];')
            lines.append(f"  {company_node} -> {offer_node};")
            previous_node = offer_node
            for interview in offer["interviews"]:
                interview_node = f"i{interview['id']}"
                color = "#d1e7dd" if interview.get("conclusion") else "#f8f9fa"
                label = _label(
                    f"Étape {interview['step_order']} · {interview['interview_type']}",
                    format_date(interview["interview_date"]),
                )
                lines.append(f'  {interview_node} [label="{label}", fillcolor="{color}"];')
                lines.append(f"  {previous_node} -> {interview_node};")
                previous_node = interview_node
    lines.append("}")
    return "\n".join(lines)
