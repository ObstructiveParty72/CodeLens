"""Ask page extracted from the original CodeLens workbench."""

def render(context):
    GROQ_MODELS = context['GROQ_MODELS']
    H = context['H']
    Path = context['Path']
    RAGPipeline = context['RAGPipeline']
    SS = context['SS']
    _client = context['_client']
    add_qa = context['add_qa']
    os = context['os']
    st = context['st']

    ctrl_c1, ctrl_c2, ctrl_c3, ctrl_c4 = st.columns([2.5, 2.2, 1.3, 1.2])

    provider = "Groq"
    with ctrl_c1:
        st.markdown("<div class='engine-chip'><span class='engine-chip-dot'></span> GROQ INFERENCE</div>", unsafe_allow_html=True)
    with ctrl_c2:
        models = GROQ_MODELS
        default_m = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
        idx = models.index(default_m) if default_m in models else 0
        model = st.selectbox("Groq Model", models, index=idx, key="ask_model", label_visibility="collapsed")
    with ctrl_c3:
        top_k = st.number_input("Top-K Snippets", min_value=1, max_value=20, value=SS.top_k, key="ask_top_k", label_visibility="collapsed")
    with ctrl_c4:
        if st.button("Clear Session", use_container_width=True):
            SS.chat = []
            st.rerun()

    st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

    # ── Asymmetric IDE Layout: Left Context Inspector (1) : Right Canvas (2.8) ─
    ask_left, ask_right = st.columns([1.0, 2.8])

    with ask_left:
        st.markdown("<div class='sec-title'>Context Inspector</div>", unsafe_allow_html=True)
        st.markdown(f"""
        <div class='bento-card' style='padding: 1rem 1.15rem; margin-bottom: 0.9rem;'>
            <div style='font-size: 0.68rem; color: #907f82; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em;'>Active Knowledge Base</div>
            <div style='font-size: 0.92rem; color: #382d30; font-family:"JetBrains Mono",monospace; font-weight: 700; margin-top: 0.25rem; word-break:break-all;'>
                {SS.collection if SS.collection else "None Mounted"}
            </div>
            <div style='margin-top: 0.8rem; font-size: 0.76rem; color: #65575a; line-height: 1.8;'>
                <div>Engine: <span style='color:#382d30; font-weight:700;'>{provider} ({model})</span></div>
                <div>Retriever: <span style='color:#a66d75; font-weight:700;'>K={top_k} vectors</span></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Quick Prompt Inspiration Chips
        st.markdown("<div class='sec-title'>Prompt Inspiration</div>", unsafe_allow_html=True)
        preset_prompts = [
            ("System Architecture", "Explain the high-level architecture and component flow."),
            ("Authentication and Security", "How does authentication, auth middleware, and token validation work?"),
            ("Performance Hotspots", "Identify computational bottlenecks or optimization points."),
            ("Test Coverage and Mocks", "How are unit tests structured and how are external dependencies mocked?"),
            ("Data Flow and Pipeline", "Trace the end-to-end data ingestion and vector indexing pipeline.")
        ]
        for label, p_text in preset_prompts:
            if st.button(label, key=f"pchip_{label}", use_container_width=True):
                SS.q_preset = p_text
                st.rerun()

    with ask_right:
        if not SS.collection:
            st.markdown("""
            <div class='bento-card' style='text-align:center; padding: 4rem 1.5rem;'>
                <div style='font-size: 1.15rem; font-weight: 800; color: #382d30;'>No Repository Mounted</div>
                <div style='color: #907f82; font-size: 0.88rem; max-width: 440px; margin: 0.5rem auto 1.4rem;'>
                    Mount an existing collection from the sidebar, or navigate to Index to ingest a new codebase.
                </div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Go to Ingestion Reactor", use_container_width=True):
                SS.page = "Index"
                st.rerun()
        else:
            # Welcome banner if empty chat
            if not SS.chat:
                st.markdown(f"""
                <div class='bento-card' style='padding: 1.8rem 2rem; margin-bottom: 1.2rem; border-left: 3px solid #382d30;'>
                    <div style='font-size: 1.1rem; font-weight: 800; color: #382d30;'>Querying {SS.collection}</div>
                    <div style='color: #907f82; font-size: 0.88rem; margin-top: 0.4rem;'>
                        Ask targeted questions about architecture, functions, logic, dependencies, or edge cases.
                        Every answer retrieves verified code snippets with exact line citations.
                    </div>
                </div>
                """, unsafe_allow_html=True)

            # Chat Message Stream
            for msg in SS.chat:
                if msg["role"] == "user":
                    st.markdown(f"""
                    <div class='chat-q-box'>
                        <div class='chat-role-badge'>DEVELOPER INQUIRY</div>
                        {msg['content']}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class='chat-a-box'>
                        <div class='chat-role-badge'>CODELENS REASONING ENGINE</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.markdown(msg['content'])
                    audit = msg.get('citation_audit') or {}
                    if audit:
                        st.caption(f"Citation audit: {audit.get('valid_count', 0)} supported · {audit.get('invalid_count', 0)} unmatched")
                        for warning in audit.get('warnings', []):
                            st.warning(warning)

                    if msg.get("sources"):
                        with st.expander(f"Verified Source Citations ({len(msg['sources'])} snippets)"):
                            for s in msg["sources"]:
                                score = f"{s.get('score', 0):.3f}" if isinstance(s.get("score"), (int, float)) else "--"
                                fpath = s.get('file_path', 'unknown')
                                st.markdown(f"""
                                <div class='source-item'>
                                    <div style='display:flex; justify-content:space-between; align-items:center;'>
                                        <div>
                                            <span class='chip-pill'>{fpath}</span>
                                            <span style='color: #907f82; font-size: 0.75rem; margin-left: 0.4rem;'>
                                                {s.get('type','snippet')} &bull; {s.get('name','')} &bull; L{s.get('start_line','?')}--{s.get('end_line','?')}
                                            </span>
                                        </div>
                                        <span class='score-badge'>Score: {score}</span>
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)
                                source_col, open_col = st.columns([5, 1])
                                if source_col.button(f"Open {fpath}", key=f"ask_source_{len(SS.chat)}_{fpath}_{s.get('start_line')}"):
                                    SS.page = "Code Explorer"
                                    SS.code_explorer_file = fpath
                                    SS.explorer_line = int(s.get("start_line") or 1)
                                    st.rerun()
                                if s.get("content"):
                                    ext = Path(fpath).suffix.lstrip(".")
                                    st.code(s["content"], language=ext or "python")

            # Input Console Form
            st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)
            with st.form("ask_form", clear_on_submit=False):
                preset_val = SS.q_preset
                q_text = st.text_input(
                    "Query Input",
                    value=preset_val,
                    placeholder="E.g., How does the token refresher work? / Explain the index_repository pipeline.",
                    label_visibility="collapsed"
                )

                f_c1, f_c2 = st.columns([5, 1])
                with f_c1:
                    st.caption("Press Enter or click Submit to query hybrid retrieval and generate cited answer.")
                with f_c2:
                    submitted = st.form_submit_button("Ask ->", use_container_width=True)

            if submitted and q_text.strip():
                SS.q_preset = ""  # reset preset
                key_needed = "GROQ_API_KEY"
                has_key = bool(os.getenv("GROQ_API_KEY"))
                if not has_key:
                    st.error(f"Missing Groq API key: Please add `{key_needed}` in your `.env` file.")
                else:
                    with st.spinner(f"Retrieving context and generating answer with {provider}..."):
                        try:
                            rag = RAGPipeline(
                                collection_name=SS.collection,
                                model=model,
                                provider=provider.lower(),
                                client=_client
                            )
                            res = rag.answer(question=q_text, top_k=int(top_k))
                            SS.top_k = int(top_k)
                            SS.chat.append({"role": "user", "content": q_text})
                            SS.chat.append({"role": "assistant", "content": res["answer"], "sources": res["sources"], "citation_audit": res.get("citation_audit")})
                            add_qa(H, SS.collection, q_text, res["answer"])
                            st.rerun()
                        except Exception as e:
                            st.error(f"{provider} API request failed: {e}")
                            with st.expander("Details"):
                                import traceback
                                st.code(traceback.format_exc())
