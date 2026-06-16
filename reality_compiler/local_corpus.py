"""
Single source of truth: MemoryLattice anchors = Documents + Chunks
"""

import uuid
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np
from sentence_transformers import SentenceTransformer

from reality_compiler.state import AsyncStateStore


async def anchor_document_chunk(
    store: AsyncStateStore, anchor_id: str, text: str, embedding: np.ndarray, metadata: dict
):
    """Binds text and vector into the local SQLite substrate."""
    # 1. Save semantic metadata and text to 'anchors' table
    anchor_payload = {
        "1_Tag": metadata.get("title", "Untitled"),
        "2_Track": text,
        "3_Relate": metadata.get("l_d_score", 0.0),
        "4_Locate": metadata.get("location", "index-0"),
        "field": embedding.tolist(),
    }
    await store.save_anchor(anchor_id, anchor_payload)

    # 2. Save vector to 'chunks_vec' for similarity search
    async with store.connection() as db:
        await db.execute(
            "INSERT INTO chunks_vec(anchor_id, embedding) VALUES (?, ?)",
            (anchor_id, embedding.tolist()),
        )
        await db.commit()


async def ingest_document(store: AsyncStateStore, file_path: str):
    """
    Extracts text from a PDF, generates local embeddings, and binds to the lattice.
    """
    # Initialize local model (e.g., all-MiniLM-L6-v2)
    model = SentenceTransformer("all-MiniLM-L6-v2")
    doc = fitz.open(file_path)
    filename = Path(file_path).name

    for i, page in enumerate(doc):
        text = page.get_text()
        if not text.strip():
            continue

        # Generate embedding and ensure dimension compatibility (pad to 1536 for the vec0 table)
        raw_emb = model.encode(text)
        embedding = np.zeros(1536)
        emb_size = raw_emb.size if hasattr(raw_emb, "size") else len(raw_emb)
        embedding[: min(emb_size, 1536)] = raw_emb[:1536]

        anchor_id = f"doc-{uuid.uuid4().hex[:8]}"
        metadata = {"title": filename, "location": f"page-{i + 1}"}
        await anchor_document_chunk(store, anchor_id, text, embedding, metadata)

    doc.close()
