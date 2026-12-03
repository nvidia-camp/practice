"""Day33의 구현 완료된 CRUD helper (TODO 없음)."""
def common_values(draft):
    return {'title':draft.title,'author':draft.author,'content':draft.content,'overview':draft.overview}
def next_revision(revision):
    return revision+1
def page_offset(page,page_size):
    return (page-1)*page_size
def next_prompt_version(active_version,changed):
    return active_version+1 if changed else active_version
