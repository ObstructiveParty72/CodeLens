"""Focused dashboard: repository status, useful metrics and primary actions."""

def render(context):
    st = context['st']
    SS = context['SS']
    H = context['H']
    COLLECTIONS = context['COLLECTIONS']
    html = context['html']
    Path = context['Path']
    is_local_q = context['is_local_q']

    st.title('CodeLens')
    st.caption('Repository intelligence · Explore source, understand architecture, and review code.')
    active = SS.collection or 'No repository mounted'
    st.markdown(f"**Active repository:** `{html.escape(str(active))}`")
    total_files = sum(int(p.get('files', 0)) for p in H.get('projects', []))
    total_chunks = sum(int(p.get('chunks', 0)) for p in H.get('projects', []))
    cols = st.columns(4)
    cols[0].metric('Repositories', len(H.get('projects', [])))
    cols[1].metric('Indexed files', total_files)
    cols[2].metric('Code chunks', total_chunks)
    cols[3].metric('Questions asked', len(H.get('qa', [])))

    st.subheader('Start working')
    actions = [
        ('Index repository', 'Index', 'Add a local or GitHub repository to the knowledge base.'),
        ('Ask about code', 'Ask', 'Ask natural-language questions and inspect source citations.'),
        ('Explore source', 'Code Explorer', 'Search files, symbols and matching lines.'),
        ('View architecture', 'Architecture', 'Inspect module and file dependencies.'),
        ('Review code', 'Code Review', 'Run evidence-bounded AI review on files or a repository.'),
    ]
    grid = st.columns(3)
    for i, (label, page, description) in enumerate(actions):
        with grid[i % 3]:
            with st.container(border=True):
                st.markdown(f'**{label}**')
                st.caption(description)
                if st.button('Open', key=f'dashboard_open_{page}', use_container_width=True):
                    SS.page = page
                    st.rerun()

    st.subheader('Repositories')
    projects = H.get('projects', [])
    if not projects:
        st.info('No indexed repositories yet. Start with Index repository.')
    else:
        for project in projects[:8]:
            name = Path(str(project.get('repo', 'Repository'))).name or str(project.get('repo'))
            a, b, c = st.columns([4, 2, 1])
            a.markdown(f"**{html.escape(name)}**  \n`{html.escape(str(project.get('collection', '')) )}`")
            b.caption(f"{project.get('files', 0)} files · {project.get('chunks', 0)} chunks")
            if c.button('Mount', key=f"dashboard_mount_{project.get('collection')}"):
                SS.collection = project.get('collection')
                SS.repository_path = project.get('repo')
                SS.chat = []
                st.rerun()

    st.caption(f"Vector store: {'local embedded Qdrant' if is_local_q else 'Qdrant cloud'} · {len(COLLECTIONS)} collections available")
