"""Settings page extracted from the original CodeLens workbench."""

def render(context):
    AUTH_FILE = context['AUTH_FILE']
    COLLECTIONS = context['COLLECTIONS']
    GROQ_MODELS = context['GROQ_MODELS']
    PROJECT_ROOT = context['PROJECT_ROOT']
    SS = context['SS']
    _client = context['_client']
    curr_user = context['curr_user']
    is_local_q = context['is_local_q']
    save_auth_profile = context['save_auth_profile']
    hash_password = context['hash_password']
    st = context['st']

    st.markdown("""
    <div style='margin-bottom: 1.4rem;'>
        <h2 style='color:#382d30; font-size:1.8rem; font-weight:800; letter-spacing:-0.03em; margin:0;'>
            Engine Configuration and Topology
        </h2>
        <div style='color:#907f82; font-size:0.88rem; margin-top:0.25rem;'>
            API authentication vaults, user profile management, default reasoning parameters, and vector database topology.
        </div>
    </div>
    """, unsafe_allow_html=True)

    env_path = PROJECT_ROOT / ".env"
    env_text = env_path.read_text() if env_path.exists() else ""

    def get_env_val(key):
        for line in env_text.splitlines():
            if line.startswith(f"{key}="):
                return line.split("=", 1)[1].strip()
        return ""

    # ── User Profile and Saved Credentials Bento Card ─────────────────────────
    st.markdown("<div class='sec-title'>User Profile & Saved Credentials</div>", unsafe_allow_html=True)
    st.markdown("<div class='bento-card' style='margin-bottom: 1.4rem;'>", unsafe_allow_html=True)

    prof_u1, prof_u2 = st.columns([1, 1])
    with prof_u1:
        edit_name = st.text_input("Profile Display Name", value=curr_user.get("name", ""), key="edit_prof_name")
        edit_email = st.text_input("User Email Address", value=curr_user.get("email", ""), key="edit_prof_email")
    with prof_u2:
        edit_role = st.text_input("Role / Title", value=curr_user.get("role", "Software Engineer"), key="edit_prof_role")
        new_local_password = st.text_input("Set / Change Local Password", type="password", key="edit_local_password", help="Required when converting a guest/demo profile into a personal account. Minimum 10 characters.")
        saved_status_desc = "Saved locally in data/auth_profile.json" if (AUTH_FILE.exists() and not curr_user.get("is_guest")) else "Temporary Guest Session"
        st.text_input("Profile Storage Status", value=saved_status_desc, disabled=True, key="edit_prof_status")

    prof_act1, prof_act2 = st.columns([2.5, 1])
    with prof_act1:
        if st.button("Update Profile and Save Credentials", key="btn_update_save_prof"):
            has_existing_password = bool(curr_user.get("password_hash"))
            if new_local_password and len(new_local_password) < 10:
                st.error("A new local password must contain at least 10 characters.")
            elif not has_existing_password and not new_local_password:
                st.error("Set a local password of at least 10 characters before converting a guest/demo session into a saved personal profile.")
            else:
                updated_profile = curr_user.copy()
                updated_profile["name"] = edit_name.strip() or curr_user.get("name", "Active User")
                updated_profile["email"] = edit_email.strip() or curr_user.get("email", "user@codelens.ai")
                updated_profile["role"] = edit_role.strip() or "Software Engineer"
                updated_profile["remember_me"] = True
                if new_local_password:
                    salt, digest = hash_password(new_local_password)
                    updated_profile["password_salt"] = salt
                    updated_profile["password_hash"] = digest
                    updated_profile["user_type"] = "member"
                updated_profile["is_guest"] = False
                save_auth_profile(updated_profile)
                st.session_state.user = updated_profile
                st.success("User profile and password hash saved locally.")
                st.rerun()
    with prof_act2:
        if st.button("Sign Out of Profile", key="btn_settings_signout", type="secondary"):
            st.session_state.authenticated = False
            st.session_state.user = None
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

    # ── Asymmetric 2-Column Settings Matrix ────────────────────────────────────
    set_col1, set_col2 = st.columns([1, 1])

    with set_col1:
        st.markdown("<div class='sec-title'>Authentication Vault</div>", unsafe_allow_html=True)
        st.markdown("<div class='bento-card'>", unsafe_allow_html=True)
        gr_key = st.text_input(
            "Groq API Key",
            value=get_env_val("GROQ_API_KEY"),
            type="password",
            key="cfg_groq",
            help="Used for all CodeLens answer generation and AI code review."
        )
        st.caption("Manage your API key at [console.groq.com](https://console.groq.com)")
        st.markdown("<div class='provider-note'>Groq is the only configured LLM provider. The default model is the supported GPT-OSS 20B replacement.</div>", unsafe_allow_html=True)

        api_access_key = st.text_input(
            "FastAPI Access Key", value=get_env_val("CODELENS_API_KEY"),
            type="password", key="cfg_api_key",
            help="Required for protected FastAPI endpoints. Use a long random secret."
        )
        allowed_roots = st.text_input(
            "Allowed Local Repository Roots",
            value=get_env_val("CODELENS_ALLOWED_ROOTS") or str(PROJECT_ROOT),
            key="cfg_allowed_roots",
            help="Use absolute paths; separate multiple roots with the OS path separator."
        )
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)

        st.markdown("<div class='sec-title'>Vector Store Topology</div>", unsafe_allow_html=True)
        st.markdown("<div class='bento-card'>", unsafe_allow_html=True)
        vs_mode = st.radio(
            "Storage Topology Mode",
            ["Local (Embedded disk DB)", "Cloud Cluster (Qdrant Cloud)"],
            index=0 if is_local_q else 1,
            key="cfg_vsmode"
        )
        if vs_mode == "Cloud Cluster (Qdrant Cloud)":
            qurl = st.text_input("Qdrant Cluster URL", value=get_env_val("QDRANT_URL"), placeholder="https://xxx.cloud.qdrant.io:6333")
            qkey = st.text_input("Qdrant Cluster API Key", value=get_env_val("QDRANT_API_KEY"), type="password")
        else:
            qurl = "local"
            qkey = ""
        st.markdown("</div>", unsafe_allow_html=True)

    with set_col2:
        st.markdown("<div class='sec-title'>Default Reasoning Models</div>", unsafe_allow_html=True)
        st.markdown("<div class='bento-card'>", unsafe_allow_html=True)
        allow_retired_model = st.checkbox(
            "Enable retired Llama model (eligible Enterprise accounts only)",
            value=get_env_val("GROQ_ALLOW_RETIRED_MODEL").lower() in {"1", "true", "yes"},
            key="cfg_allow_retired_model",
            help="Groq shut down this model for standard developer/free accounts. Only enable this if your eligible Enterprise agreement still grants access."
        )
        model_options = list(GROQ_MODELS)
        if allow_retired_model:
            model_options.append("llama-3.1-8b-instant")
        configured_model = get_env_val("GROQ_MODEL")
        if configured_model in model_options:
            default_index = model_options.index(configured_model)
        else:
            default_index = 0
        dm_gr = st.selectbox(
            "Default Groq Model",
            model_options,
            index=default_index,
            key="cfg_grmodel"
        )
        st.caption("The default is the currently supported GPT-OSS 20B model. The retired Llama option is shown only when the Enterprise override is enabled.")
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)

        st.markdown("<div class='sec-title' style='color:#9d626b !important;'>Collection Pruning Zone</div>", unsafe_allow_html=True)
        st.markdown("<div class='bento-card' style='border-color: #e7c9c6;'>", unsafe_allow_html=True)
        if COLLECTIONS:
            del_coll = st.selectbox("Select collection to permanently remove", COLLECTIONS, key="cfg_del_coll")
            if st.button("Permanently Delete Collection", type="secondary"):
                try:
                    _client.delete_collection(del_coll)
                    if SS.collection == del_coll:
                        SS.collection = None
                    st.success(f"Deleted {del_coll}.")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
        else:
            st.caption("No vector collections currently exist.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)
    if st.button("Save Environment Configuration"):
        # Remove legacy provider settings and persist a Groq-only configuration.
        managed = {
            "LLM_PROVIDER", "GROQ_API_KEY", "GROQ_MODEL", "GROQ_ALLOW_RETIRED_MODEL", "QDRANT_URL",
            "QDRANT_API_KEY", "CODELENS_API_KEY", "CODELENS_ALLOWED_ROOTS",
        }
        values = {
            "LLM_PROVIDER": "groq",
            "GROQ_API_KEY": gr_key,
            "GROQ_MODEL": dm_gr,
            "GROQ_ALLOW_RETIRED_MODEL": str(bool(allow_retired_model)).lower(),
            "QDRANT_URL": qurl,
            "QDRANT_API_KEY": qkey,
            "CODELENS_API_KEY": api_access_key,
            "CODELENS_ALLOWED_ROOTS": allowed_roots,
        }
        new_lines = [line for line in env_text.splitlines()
                     if line.strip()
                     and line.split("=", 1)[0].strip() not in managed
                     and not line.split("=", 1)[0].strip().startswith("GEMINI_")
                     and line.split("=", 1)[0].strip() != "GOOGLE_API_KEY"]
        new_lines.extend(f"{key}={value}" for key, value in values.items())

        env_path.write_text("\n".join(new_lines), encoding="utf-8")
        try:
            env_path.chmod(0o600)
        except OSError:
            pass
        from dotenv import load_dotenv
        load_dotenv(env_path, override=True)
        # Drop the cached Qdrant client so the selected local/cloud topology is applied.
        context["get_qdrant_client"].clear()
        st.success(".env updated. Reconnecting with the new configuration...")
        st.rerun()
