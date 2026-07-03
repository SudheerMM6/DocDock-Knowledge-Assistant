from app.core.state import APP_STATE
from app.schemas import SourceMetadata


def index_document(title: str, text: str, metadata: SourceMetadata) -> tuple[str, int]:
    document_id, chunk_count = APP_STATE.add_document(title=title, text=text, metadata=metadata)
    from app.db.repository import persist_document

    persist_document(document_id)
    return document_id, chunk_count
