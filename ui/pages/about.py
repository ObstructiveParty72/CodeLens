"""About page extracted from the original CodeLens workbench."""

def render(context):
    st = context['st']

    st.markdown("""
    <div class='bento-hero' style='margin-bottom:1.5rem;'>
        <div class='bento-hero-title'>CodeLens AI <span>Engine Blueprint</span></div>
        <p class='bento-hero-sub'>
            High-performance Retrieval-Augmented Generation platform built specifically for AST-level understanding of complex software architectures.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ── Asymmetric Bento Features Grid (Unequal weights: 2:1 and 1:2) ────────
    st.markdown("<div class='sec-title'>Core Capabilities and Architecture</div>", unsafe_allow_html=True)
    f_row1_a, f_row1_b = st.columns([1.8, 1.2])
    with f_row1_a:
        st.markdown("""
        <div class='bento-card' style='height:100%;'>
            <div style='font-size:0.75rem; color:#907f82; font-weight:700; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:0.3rem;'>SYNTACTIC PARSING</div>
            <div style='font-size:1.05rem; font-weight:800; color:#382d30;'>Tree-sitter AST and Dense Semantic Retrieval</div>
            <div style='font-size:0.85rem; color:#65575a; margin-top:0.4rem; line-height:1.6;'>
                Unlike naive line chunkers that split functions in half, CodeLens inspects syntactic Abstract Syntax Trees (AST) to extract logical classes, functions, and module boundaries intact.
            </div>
        </div>
        """, unsafe_allow_html=True)
    with f_row1_b:
        st.markdown("""
        <div class='bento-card' style='height:100%;'>
            <div style='font-size:0.75rem; color:#907f82; font-weight:700; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:0.3rem;'>VECTOR TRANSFORM</div>
            <div style='font-size:1.05rem; font-weight:800; color:#382d30;'>Local Semantic Embeddings</div>
            <div style='font-size:0.85rem; color:#65575a; margin-top:0.4rem; line-height:1.6;'>
                Powered by <code>all-MiniLM-L6-v2</code> running locally on CPU or CUDA. Transforms code blocks into 384-dimensional dense vectors without sending source-code embeddings to a hosted embedding API.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

    f_row2_a, f_row2_b = st.columns([1.2, 1.8])
    with f_row2_a:
        st.markdown("""
        <div class='bento-card' style='height:100%;'>
            <div style='font-size:0.75rem; color:#907f82; font-weight:700; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:0.3rem;'>STORAGE TOPOLOGY</div>
            <div style='font-size:1.05rem; font-weight:800; color:#382d30;'>Local or Cloud Qdrant DB</div>
            <div style='font-size:0.85rem; color:#65575a; margin-top:0.4rem; line-height:1.6;'>
                Scalable vector database supporting in-memory, embedded disk persistence, or high-throughput remote cloud clusters.
            </div>
        </div>
        """, unsafe_allow_html=True)
    with f_row2_b:
        st.markdown("""
        <div class='bento-card' style='height:100%;'>
            <div style='font-size:0.75rem; color:#907f82; font-weight:700; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:0.3rem;'>INTELLIGENCE LAYER</div>
            <div style='font-size:1.05rem; font-weight:800; color:#382d30;'>Groq-Powered Code Intelligence</div>
            <div style='font-size:0.85rem; color:#65575a; margin-top:0.4rem; line-height:1.6;'>
                Retrieved code snippets are injected into strict prompt frames. The LLM generates verified answers and includes file citations and line ranges.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

    # ── Pipeline Architecture Terminal ────────────────────────────────────────
    st.markdown("<div class='sec-title'>Ingestion and Retrieval Pipeline</div>", unsafe_allow_html=True)
    st.markdown("""
    <div class='bento-card' style='padding: 1.4rem 1.6rem; background:#f7f2ef; border:1px solid #d9c4c1;'>
        <div style='display:flex; align-items:center; gap:0.4rem; margin-bottom: 0.8rem;'>
            <span class='dot-indicator red'></span>
            <span class='dot-indicator amber'></span>
            <span class='dot-indicator green'></span>
            <span style='font-size: 0.72rem; color: #65575a; font-family:"JetBrains Mono",monospace; font-weight:700; margin-left: 0.5rem;'>PIPELINE_SCHEMATIC.SYS</span>
        </div>
        <pre style='color: #382d30; font-family: "JetBrains Mono", monospace; font-size: 0.82rem; line-height: 1.7; margin:0; overflow-x:auto;'>
      Git Repository / Local Directory
        |
        v
      +--------------+     +--------------+     +-----------------+
      | GitHubLoader |---->| RepoScanner  |---->| CodeChunker     |
      | (git clone)  |     |(filter noise)|     |(AST + Fallback) |
      +--------------+     +--------------+     +--------+--------+
                                                     | code chunks
                                                     v
                                            +-----------------+
                                            | CodeEmbedder    |
                                            | (MiniLM-L6-v2)  |
                                            +--------+--------+
                                                     | 384d vectors
                                                     v
                                            +-----------------+
                                            | Qdrant DB       |
                                            | (Cosine Index)  |
                                            +--------+--------+
                                                     |
      User Prompt ----> MiniLM Embed ----> Similarity Search +
                                                     | top-k snippets
                                                     v
                                            +-----------------+
                                            | Context Builder |
                                            +--------+--------+
                                                     |
                                                     v
                                            +-----------------+
                                            | Groq LLM   |
                                            +--------+--------+
                                                     |
                                                     v
                                            Synthesized Answer + Citations
        </pre>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

    # ── Tech Stack Matrix ─────────────────────────────────────────────────────
    st.markdown("<div class='sec-title'>Technology Stack</div>", unsafe_allow_html=True)
    ts1, ts2, ts3, ts4 = st.columns([1, 1, 1, 1])
    with ts1:
        st.markdown("""
        <div class='bento-card'>
            <div style='font-weight:700; color:#382d30; font-size:0.9rem;'>Frontend Studio</div>
            <div style='font-size:0.78rem; color:#907f82; margin-top:0.3rem;'>
                Streamlit 1.41+<br>White Bento System<br>Plus Jakarta & JetBrains
            </div>
        </div>
        """, unsafe_allow_html=True)
    with ts2:
        st.markdown("""
        <div class='bento-card'>
            <div style='font-weight:700; color:#382d30; font-size:0.9rem;'>AI and Embeddings</div>
            <div style='font-size:0.78rem; color:#907f82; margin-top:0.3rem;'>
                Groq Chat Completions API<br>Groq Model Inference<br>sentence-transformers
            </div>
        </div>
        """, unsafe_allow_html=True)
    with ts3:
        st.markdown("""
        <div class='bento-card'>
            <div style='font-weight:700; color:#382d30; font-size:0.9rem;'>Vector Storage</div>
            <div style='font-size:0.78rem; color:#907f82; margin-top:0.3rem;'>
                Qdrant Vector DB<br>Local Embedded Engine<br>Cloud Cluster Client
            </div>
        </div>
        """, unsafe_allow_html=True)
    with ts4:
        st.markdown("""
        <div class='bento-card'>
            <div style='font-weight:700; color:#382d30; font-size:0.9rem;'>AST and Ingestion</div>
            <div style='font-size:0.78rem; color:#907f82; margin-top:0.3rem;'>
                Tree-sitter Language Pack<br>GitPython Core Loader<br>Pathlib & Regex
            </div>
        </div>
        """, unsafe_allow_html=True)
