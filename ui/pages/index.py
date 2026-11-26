"""Index page extracted from the original CodeLens workbench."""

def render(context):
    H = context['H']
    Path = context['Path']
    RepositoryIndexer = context['RepositoryIndexer']
    SS = context['SS']
    _client = context['_client']
    add_project = context['add_project']
    sanitize_collection_name = context['sanitize_collection_name']
    st = context['st']
    html = context['html']

    st.markdown("""
    <div style='margin-bottom: 1.4rem;'>
        <h2 style='color:#382d30; font-size:1.8rem; font-weight:800; letter-spacing:-0.03em; margin:0;'>
            Repository Ingestion Reactor
        </h2>
        <div style='color:#907f82; font-size:0.88rem; margin-top:0.25rem;'>
            Clone, filter, AST-chunk, embed, and upload source code into dense Qdrant vector spaces.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Asymmetric Ingestion Layout: Left Ingestion Deck (5.5) / Right Vault (4.5)
    idx_col1, idx_col2 = st.columns([5.5, 4.5])

    with idx_col1:
        st.markdown("<div class='sec-title'>Reactor Controls</div>", unsafe_allow_html=True)
        st.markdown("<div class='bento-card'>", unsafe_allow_html=True)

        repo_input = st.text_input(
            "Source Repository URL or Local Directory Path",
            placeholder="https://github.com/fastapi/fastapi  or  /path/to/project",
            help="Supports GitHub URLs (cloned via GitPython) and local folders."
        )

        auto_name = ""
        if repo_input.strip():
            stem = Path(repo_input.rstrip("/\\")).stem
            auto_name = sanitize_collection_name(f"{stem}_codebase")

        col_name = st.text_input(
            "Target Vector Collection Name",
            value=auto_name,
            placeholder="auto-generated identifier",
            help="Alphanumeric, underscores, and hyphens only."
        )

        opt_c1, opt_c2 = st.columns([3, 2])
        with opt_c1:
            recreate = st.checkbox("Overwrite if collection exists", value=False)
        with opt_c2:
            st.markdown("<div style='height:0.1rem'></div>", unsafe_allow_html=True)

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
        action_col1, action_col2 = st.columns(2)
        with action_col1:
            go_btn = st.button("Initialize and Index Repository", use_container_width=True)
        with action_col2:
            queue_btn = st.button("Queue Background Indexing", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

        if queue_btn:
            if not repo_input.strip():
                st.warning("Please specify a valid repository URL or local directory path.")
            else:
                try:
                    from ui.services.index_jobs import submit_index_job
                    target = sanitize_collection_name(col_name.strip() or auto_name or "codebase")
                    job_id = submit_index_job(repo_input.strip(), target, recreate, client=_client)
                    SS.repository_path = repo_input.strip()
                    st.success(f"Background indexing queued. Job ID: {job_id}")
                    st.info("Open Jobs in the sidebar to inspect its status.")
                except Exception as exc:
                    st.error(f"Unable to queue indexing: {exc}")

        if go_btn:
            if not repo_input.strip():
                st.warning("Please specify a valid repository URL or local directory path.")
            else:
                target = sanitize_collection_name(col_name.strip() or auto_name or "codebase")
                bar = st.progress(0, text="Initializing clone and AST engine...")
                try:
                    bar.progress(15, text="Cloning and scanning filesystem...")
                    indexer = RepositoryIndexer(collection_name=target, client=_client)
                    bar.progress(35, text="Parsing AST grammar and segmenting code chunks...")
                    result = indexer.index_repository(repo_input.strip(), recreate_collection=recreate)
                    bar.progress(80, text="Generating embeddings and pushing to Qdrant...")
                    SS.collection = target
                    SS.repository_path = result.get("repository_path", repo_input.strip())
                    SS.chat = []
                    add_project(H, result.get("repository_path", repo_input.strip()), target, result["files"], result["chunks"])
                    bar.progress(100, text="Knowledge Ingestion Complete!")

                    st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)
                    st.success(f"Indexed {target} into vector memory successfully.")

                    # Ingestion Telemetry Bento
                    st.markdown(f"""
                    <div style='display:grid; grid-template-columns: 1fr 1fr 1.5fr; gap: 10px; margin: 0.8rem 0;'>
                        <div class='stat-tile' style='padding:0.9rem;'>
                            <div class='stat-tile-num' style='font-size:1.6rem;'>{result["files"]}</div>
                            <div class='stat-tile-lbl'>Files Scanned</div>
                        </div>
                        <div class='stat-tile' style='padding:0.9rem;'>
                            <div class='stat-tile-num cyan' style='font-size:1.6rem;'>{result["chunks"]}</div>
                            <div class='stat-tile-lbl'>Chunks Embedded</div>
                        </div>
                        <div class='stat-tile' style='padding:0.9rem;'>
                            <div style='font-family:"JetBrains Mono",monospace; font-weight:700; color:#382d30; font-size:0.95rem; word-break:break-all;'>{target}</div>
                            <div class='stat-tile-lbl'>Active Target</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    if result["chunks"] == 0:
                        st.warning("0 chunks indexed: Verify repo contains supported source files (.py, .js, .ts, .md, .go, etc.).")

                    if st.button("Open in Query Studio ->", key="jump_to_ask"):
                        SS.page = "Ask"
                        st.rerun()

                except Exception as e:
                    bar.empty()
                    import traceback
                    st.error(f"Ingestion failed: {e}")
                    with st.expander("Diagnostic Traceback"):
                        st.code(traceback.format_exc())

    with idx_col2:
        st.markdown("<div class='sec-title'>Knowledge Bank Vault</div>", unsafe_allow_html=True)
        if not H.get("projects"):
            st.markdown("""
            <div class='bento-card' style='text-align:center; padding: 3rem 1rem;'>
                <div style='color:#907f82; font-size:0.88rem;'>No previously indexed repositories found.</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            for proj in H["projects"][:8]:
                repo_short = html.escape(proj["repo"].rstrip("/").split("/")[-1] if "/" in proj["repo"] else Path(proj["repo"]).name)
                is_active = (SS.collection == proj["collection"])
                border_style = "border-color: #382d30; background: #ffffff;" if is_active else ""

                st.markdown(f"""
                <div class='bento-card' style='padding: 0.9rem 1.1rem; margin-bottom: 0.6rem; {border_style}'>
                    <div style='display:flex; justify-content:space-between; align-items:center;'>
                        <div class='repo-name-badge'>
                            {repo_short}
                        </div>
                        <span class='chip-pill'>{html.escape(str(proj["collection"]))}</span>
                    </div>
                    <div style='font-size:0.75rem; color:#907f82; margin-top:0.45rem;'>
                        {proj["files"]} files &bull; {proj["chunks"]} chunks &bull; {proj["date"]}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                if not is_active:
                    if st.button("Mount & Query", key=f"idx_load_{proj['id']}", use_container_width=True):
                        SS.collection = proj["collection"]
                        SS.chat = []
                        SS.page = "Ask"
                        st.rerun()
