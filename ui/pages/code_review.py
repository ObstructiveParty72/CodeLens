from pathlib import Path
import json
import streamlit as st
from ui.services.code_review import review_source, review_repository, discover_review_files


def _show_findings(findings):
    for i, finding in enumerate(findings, 1):
        severity = str(finding.get('severity', 'low')).upper()
        location = finding.get('location', 'Location unavailable')
        file_name = finding.get('file')
        title = f"{i}. [{severity}] {finding.get('title', 'Finding')} · {file_name + ' · ' if file_name else ''}{location}"
        with st.expander(title, expanded=i == 1):
            st.write(finding.get('why_it_matters', 'No explanation supplied.'))
            st.markdown('**Suggested fix**')
            st.write(finding.get('recommendation', 'No remediation supplied.'))
            if file_name and st.button('Open in Code Explorer', key=f"review_open_{i}_{file_name}"):
                st.session_state['code_explorer_file'] = file_name
                st.session_state['page'] = 'Code Explorer'
                st.rerun()


def render(repository: str | None):
    st.title('AI Code Review')
    st.caption('Evidence-bounded Groq review. Source is analyzed, never executed; findings are suggestions, not proof of exploitability.')
    if not repository or not Path(repository).is_dir():
        st.info('Select an available local repository in the Index page first.')
        return
    root = Path(repository).resolve()
    files = discover_review_files(str(root))
    if not files:
        st.warning('No reviewable source files under the 80 KB per-file limit were found.')
        return
    rels = [p.relative_to(root).as_posix() for p in files]
    mode = st.radio('Review scope', ['Entire repository (bounded batch)', 'Selected files', 'Single file'], horizontal=True)
    if mode == 'Single file':
        default = st.session_state.get('review_file')
        selected = st.selectbox('File to review', rels, index=rels.index(default) if default in rels else 0)
        selected_files = [selected]
    elif mode == 'Selected files':
        selected_files = st.multiselect('Choose files (maximum 40)', rels, default=rels[:min(5, len(rels))])
    else:
        selected_files = rels
        st.caption(f'{len(rels)} reviewable files discovered. Each run is limited to 40 files and 250 KB total; use Selected files for larger repositories.')
    total_bytes = sum((root / p).stat().st_size for p in selected_files)
    st.caption(f'{len(selected_files)} selected · {total_bytes:,} bytes · Groq inference · automatic batches of up to 40 files / 250 KB · 160-file run cap')
    if st.button('Run repository review' if mode != 'Single file' else 'Run AI review', type='primary', disabled=not selected_files):
        try:
            with st.spinner(f'Reviewing {len(selected_files)} source file(s)...'):
                if mode == 'Single file':
                    raw = review_source((root / selected_files[0]).read_text(encoding='utf-8'), selected_files[0])
                    result = json.loads(raw)
                    result['files_reviewed'] = 1
                    result['reports'] = [{'file': selected_files[0], **result}]
                else:
                    result = review_repository(str(root), selected_files=selected_files)
            st.session_state['repository_review_result'] = result
            st.session_state['repository_review_scope'] = mode
        except Exception as exc:
            st.error(f'Review failed: {exc}')
    result = st.session_state.get('repository_review_result')
    if result:
        st.subheader('Review results')
        st.write(result.get('summary', 'Review completed.'))
        reports = result.get('reports', [])
        metric_a, metric_b = st.columns(2)
        metric_a.metric('Files reviewed', result.get('files_reviewed', len(reports)))
        metric_b.metric('Batches', result.get('batches', 1))
        findings = result.get('findings')
        if findings is None:
            findings = [f for report in reports for f in report.get('findings', [])]
        if findings:
            _show_findings(findings)
        else:
            st.success('No actionable issues were identified in the reviewed files.')
        with st.expander('Per-file review status'):
            for report in reports:
                st.markdown(f"**{report.get('file')}** — {report.get('summary', 'Completed')}")
