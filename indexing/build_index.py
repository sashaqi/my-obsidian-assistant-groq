"""Build or incrementally refresh the vector index over the Obsidian vault.

Safe to re-run any time (manually, or on a schedule): unchanged files are
skipped, changed/new files are re-embedded, and files removed from the vault
are dropped from the index.
"""

from llama_index.core import (
    SimpleDirectoryReader,
    StorageContext,
    VectorStoreIndex,
    load_index_from_storage,
)

import config
from llm_settings import configure_llama_index


def _load_documents(vault_path):
    documents = SimpleDirectoryReader(
        input_dir=str(vault_path),
        recursive=True,
        required_exts=[".md"],
        filename_as_id=True,
    ).load_data()

    if not documents:
        raise RuntimeError(f"No markdown files found under {vault_path}")
    return documents


def _prune_deleted(index, current_doc_ids):
    ref_doc_info = index.ref_doc_info or {}
    removed_ids = set(ref_doc_info.keys()) - current_doc_ids
    for doc_id in removed_ids:
        index.delete_ref_doc(doc_id, delete_from_docstore=True)
    return removed_ids


def build_or_refresh_index() -> VectorStoreIndex:
    configure_llama_index()
    vault_path = config.require_vault_path()
    documents = _load_documents(vault_path)
    current_doc_ids = {d.doc_id for d in documents}

    config.STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    docstore_file = config.STORAGE_DIR / "docstore.json"

    if docstore_file.exists():
        storage_context = StorageContext.from_defaults(persist_dir=str(config.STORAGE_DIR))
        index = load_index_from_storage(storage_context)

        removed = _prune_deleted(index, current_doc_ids)
        refreshed = index.refresh_ref_docs(documents)
        n_changed = sum(1 for r in refreshed if r)
        print(
            f"Refreshed index: {n_changed} file(s) added/changed, "
            f"{len(removed)} file(s) removed, {len(documents)} total scanned"
        )
    else:
        index = VectorStoreIndex.from_documents(documents, show_progress=True)
        print(f"Built new index from {len(documents)} file(s)")

    index.storage_context.persist(persist_dir=str(config.STORAGE_DIR))
    return index


if __name__ == "__main__":
    build_or_refresh_index()
