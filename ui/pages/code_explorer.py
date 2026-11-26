"""Syntax-aware, read-only source browser with symbol and text search."""
from pathlib import Path
import re
import streamlit as st
from ingestion.file_filter import should_ignore
from ui.services.code_symbols import _symbols

EXTENSIONS = {'.py','.js','.jsx','.ts','.tsx','.java','.cpp','.c','.h','.go','.rs','.php','.rb','.html','.css','.md','.json','.yaml','.yml'}


def render(repository: str | None):
    st.title('Code Explorer')
    st.caption('Browse source, jump to symbols, and search code by exact text or regular expression. Files are read-only.')
    if not repository or not Path(repository).is_dir():
        st.info('Select an available local repository in the Index page first.')
        return
    root = Path(repository).resolve()
    files = []
    for p in root.rglob('*'):
        try:
            if p.is_file() and not p.is_symlink() and p.suffix.lower() in EXTENSIONS and not should_ignore(p.relative_to(root)) and p.stat().st_size <= 500_000:
                files.append(p)
        except OSError:
            continue
    files.sort(key=lambda p: p.relative_to(root).as_posix().lower())
    if not files:
        st.warning('No supported source files found.')
        return
    rels = [p.relative_to(root).as_posix() for p in files]
    preferred = st.session_state.get('code_explorer_file') or st.session_state.get('review_file')
    default_idx = rels.index(preferred) if preferred in rels else 0
    left, right = st.columns([1.6, 3.4])
    with left:
        selected = st.selectbox('Source file', rels, index=default_idx, key='explorer_file_picker')
        if st.session_state.get('_explorer_previous_file') != selected:
            st.session_state['explorer_line'] = 1
            st.session_state['_explorer_previous_file'] = selected
        st.session_state['code_explorer_file'] = selected
    path = root / selected
    try:
        source = path.read_text(encoding='utf-8')
    except (OSError, UnicodeError) as exc:
        st.error(f'Unable to read file: {exc}')
        return
    lines = source.splitlines()
    symbols = _symbols(source, path.suffix.lower())
    with left:
        st.caption(f'{len(lines)} lines · {len(source):,} characters · {len(symbols)} symbols')
        if symbols:
            options = [f"{s['kind']} · {s['name']} · L{s['line']}" for s in symbols]
            selected_symbol = st.selectbox('Jump to symbol', ['(entire file)'] + options)
            if selected_symbol != '(entire file)':
                symbol = symbols[options.index(selected_symbol)]
                st.session_state['explorer_line'] = symbol['line']
        else:
            st.caption('No symbols detected for this language or file.')
    with right:
        st.markdown('**Search within repository**')
        query_col, mode_col = st.columns([3, 1])
        query = query_col.text_input('Search code', placeholder='function name, API route, TODO...')
        regex_mode = mode_col.checkbox('Regex')
        if query:
            try:
                pattern = re.compile(query if regex_mode else re.escape(query), re.IGNORECASE)
                matches = []
                for file_path in files:
                    try:
                        for line_no, line in enumerate(file_path.read_text(encoding='utf-8').splitlines(), 1):
                            if pattern.search(line):
                                matches.append((file_path.relative_to(root).as_posix(), line_no, line.strip()))
                                if len(matches) >= 200: break
                    except (OSError, UnicodeError):
                        continue
                    if len(matches) >= 200: break
                st.caption(f'{len(matches)} matches shown (maximum 200)')
                for i, (file_name, line_no, text) in enumerate(matches):
                    if st.button(f'{file_name}:{line_no}  ·  {text[:110]}', key=f'search_hit_{i}', use_container_width=True):
                        st.session_state['code_explorer_file'] = file_name
                        st.session_state['explorer_line'] = line_no
                        st.rerun()
            except re.error as exc:
                st.error(f'Invalid regular expression: {exc}')
    jump_line = int(st.session_state.get('explorer_line', 1))
    start = max(1, jump_line - 8)
    end = min(len(lines), jump_line + 20)
    if jump_line > 1:
        st.caption(f'Showing lines {start}–{end} around line {jump_line}. Clear the symbol/search selection by choosing the first file option and reopening the file.')
        displayed = '\n'.join(f'{i}: {lines[i-1]}' for i in range(start, end + 1))
    else:
        displayed = source
    st.code(displayed, language=path.suffix.lstrip('.') or 'text', line_numbers=False)
    st.session_state['review_file'] = selected
    if st.button('Review this file', type='primary'):
        st.session_state['page'] = 'Code Review'
        st.rerun()
