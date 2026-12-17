import streamlit as st
from app import FlaskApiServiceError, FlaskDataClient
from app.tree import build_company_tree, format_date, to_dot

ALL_COMPANIES = "Toutes les entreprises"


def _load_tree(client: FlaskDataClient) -> list[dict]:
    if "company_tree" not in st.session_state:
        st.session_state.company_tree = build_company_tree(client.get_all_data())
    return st.session_state.company_tree


def _render_company(company: dict) -> None:
    offers = company["job_offers"]
    with st.expander(f"🏢 {company['title']} ({len(offers)} offre(s))", expanded=True):
        if company.get("description"):
            st.caption(company["description"])
        if not offers:
            st.info("Aucune fiche de poste pour cette entreprise.")
        for offer in offers:
            with st.container(border=True):
                st.markdown(f"**📄 Offre #{offer['id']}**")
                st.write(offer["job_description"])
                if not offer["interviews"]:
                    st.caption("Aucun entretien pour le moment.")
                for interview in offer["interviews"]:
                    conclusion = f" · ✅ {interview['conclusion']}" if interview.get("conclusion") else ""
                    st.markdown(
                        f"- **Étape {interview['step_order']}** · {interview['interview_type']} · "
                        f"{format_date(interview['interview_date'])} · contacts : {interview['contacts']}{conclusion}"
                    )


def run_tree_page() -> None:
    st.set_page_config(page_title="Arborescence - Recrutement MCP", layout="wide")
    st.title("Arborescence des candidatures")

    client = FlaskDataClient()

    if st.button("Rafraichir"):
        st.session_state.pop("company_tree", None)

    try:
        tree = _load_tree(client)
    except FlaskApiServiceError as exc:
        st.error(str(exc))
        return

    if not tree:
        st.info("Aucune entreprise en base pour le moment.")
        return

    choice = st.selectbox("Entreprise", [ALL_COMPANIES] + [c["title"] for c in tree])
    selected = tree if choice == ALL_COMPANIES else [c for c in tree if c["title"] == choice]

    st.graphviz_chart(to_dot(selected), use_container_width=True)

    for company in selected:
        _render_company(company)


if __name__ == "__main__":
    run_tree_page()
