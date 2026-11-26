"""History page extracted from the original CodeLens workbench."""

def render(context):
    H = context['H']
    Path = context['Path']
    SS = context['SS']
    save_history = context['save_history']
    st = context['st']

    st.markdown("""
    <div style='margin-bottom: 1.4rem;'>
        <h2 style='color:#382d30; font-size:1.8rem; font-weight:800; letter-spacing:-0.03em; margin:0;'>
            Audit Archive and Knowledge Ledger
        </h2>
        <div style='color:#907f82; font-size:0.88rem; margin-top:0.25rem;'>
            Full chronological record of indexed repositories, vector dimensions, and Q&A dialogues.
        </div>
    </div>
    """, unsafe_allow_html=True)

    tab_proj, tab_qa = st.tabs(["  Indexed Repositories Ledger  ", "  Q&A Intelligence Records  "])

    with tab_proj:
        if not H.get("projects"):
            st.info("No repositories indexed yet.")
        else:
            for proj in H["projects"]:
                repo_name = proj["repo"].rstrip("/").split("/")[-1] if "/" in proj["repo"] else Path(proj["repo"]).name
                with st.expander(f"{repo_name}  |  {proj['date']}"):
                    c1, c2 = st.columns([3, 2])
                    with c1:
                        st.markdown(f"**Collection Identifier:** `{proj['collection']}`")
                        st.markdown(f"**Source Repository:** `{proj['repo']}`")
                    with c2:
                        st.metric("Files Scanned", proj["files"])
                        st.metric("Chunks Stored", proj["chunks"])

                    if SS.collection != proj["collection"]:
                        if st.button("Mount into Active Workspace ->", key=f"hist_load_{proj['id']}"):
                            SS.collection = proj["collection"]
                            SS.chat = []
                            SS.page = "Ask"
                            st.rerun()

    with tab_qa:
        qa_colls = list({q["collection"] for q in H["qa"]}) if H.get("qa") else []
        if qa_colls:
            fcoll = st.selectbox("Filter records by collection", ["All Collections"] + qa_colls, key="hist_filter_coll")
        else:
            fcoll = "All Collections"

        fqa = [q for q in H.get("qa", []) if fcoll == "All Collections" or q.get("collection") == fcoll]
        if not fqa:
            st.info("No recorded questions matching this filter.")
        else:
            for qa in fqa[:60]:
                q_preview = qa["question"][:85] + ("..." if len(qa["question"]) > 85 else "")
                with st.expander(f"Question: {q_preview}  |  {qa.get('date','')}"):
                    st.markdown(f"**Target Collection:** `{qa.get('collection','')}`")
                    st.markdown(f"**Question:** {qa['question']}")
                    st.divider()
                    st.markdown(qa["answer"])

    st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)
    if st.button("Purge Entire History Ledger"):
        SS.history = {"projects": [], "qa": []}
        save_history(SS.history)
        st.success("History purged.")
        st.rerun()
