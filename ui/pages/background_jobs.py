import streamlit as st
from ui.services.index_jobs import list_jobs, get_job


def render():
    st.title('Background Indexing Jobs')
    st.caption('Job metadata and queued work are stored in SQLite. Active indexing runs in this application process; jobs interrupted during shutdown must be resubmitted.')
    jobs = list_jobs()
    if not jobs:
        st.info('No indexing jobs have been recorded yet.')
        return
    for job in jobs:
        with st.container(border=True):
            st.markdown(f"**{job['collection']}** · `{job['job_id'][:10]}`")
            st.write(f"Status: **{job['status']}**")
            st.caption(job.get('repository', ''))
            if job.get('result'):
                result = job['result']
                st.session_state['repository_path'] = result.get('repository_path')
                st.session_state['collection'] = job.get('collection')
                st.json(result)
            if job.get('error'):
                st.error(job['error'])
    if any(j['status'] in {'queued','running'} for j in jobs):
        if st.button('Refresh job status'):
            st.rerun()
