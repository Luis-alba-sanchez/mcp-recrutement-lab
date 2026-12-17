import streamlit as st
from app import FlaskApiServiceError, FlaskDataClient


def _load_tables(client: FlaskDataClient) -> dict[str, list[dict]]:
    if "db_snapshot" not in st.session_state:
        st.session_state.db_snapshot = client.get_all_data()
    return st.session_state.db_snapshot


def run_db_page() -> None:
    st.set_page_config(page_title="Base de donnees - Recrutement MCP", layout="wide")
    st.title("Contenu de la base de donnees")

    client = FlaskDataClient()

    if st.button("Rafraichir"):
        try:
            st.session_state.db_snapshot = client.get_all_data()
        except FlaskApiServiceError as exc:
            st.error(str(exc))

    try:
        data = _load_tables(client)
    except FlaskApiServiceError as exc:
        st.error(str(exc))
        return

    companies = data.get("companies", [])
    job_offers = data.get("job_offers", [])
    interviews = data.get("interviews", [])

    col1, col2, col3 = st.columns(3)
    col1.metric("Entreprises", len(companies))
    col2.metric("Fiches de poste", len(job_offers))
    col3.metric("Entretiens", len(interviews))

    st.subheader("Entreprises (`companies`)")
    st.dataframe(companies, use_container_width=True)

    st.subheader("Fiches de poste (`job_offers`)")
    st.dataframe(job_offers, use_container_width=True)

    st.subheader("Entretiens (`interviews`)")
    st.dataframe(interviews, use_container_width=True)


if __name__ == "__main__":
    run_db_page()
