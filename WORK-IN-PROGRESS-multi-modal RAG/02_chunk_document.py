
"""
02_chunk_document.py

Load the intermediate Docling JSON and generate
structure-aware chunks in JSONL format.

Usage:
    uv run 02_chunk_document.py intermediate/handbook.json
"""

import argparse
import json
from pathlib import Path

from docling_core.types.doc import DoclingDocument
from docling.chunking import HybridChunker


def get_label(item):
    """Return a simple document element label."""

    label = getattr(item, "label", "unknown")

    return getattr(label, "value", str(label)).lower()


def extract_table_spans(table_item):
    """
    Extract table cell text and merged-cell information.

    Preserve row_span and col_span instead of relying
    exclusively on Markdown table serialization.
    """

    table_data = getattr(table_item, "data", None)

    if table_data is None:
        return []

    grid = getattr(table_data, "grid", [])
    cells = []

    for row_index, row in enumerate(grid):

        for column_index, cell in enumerate(row):

            cells.append({
                "row": getattr(
                    cell,
                    "start_row_offset_idx",
                    row_index
                ),
                "column": getattr(
                    cell,
                    "start_col_offset_idx",
                    column_index
                ),
                "text": getattr(cell, "text", ""),
                "row_span": getattr(cell, "row_span", 1),
                "col_span": getattr(cell, "col_span", 1),
            })

    return cells


def chunk_document(json_path: Path, output_path: Path):

    if not json_path.exists():
        raise FileNotFoundError(json_path)

    # Load the native intermediate representation.
    doc = DoclingDocument.load_from_json(json_path)

    # Load the image mapping created by File 1.
    manifest_path = json_path.parent / "image_manifest.json"

    if manifest_path.exists():

        with open(manifest_path, "r", encoding="utf-8") as f:
            image_manifest = json.load(f)

    else:
        image_manifest = {}

    # Create a lookup from document picture references to image paths.
    picture_paths = {}

    for picture in doc.pictures:

        image_path = image_manifest.get(picture.self_ref)

        if image_path:
            picture_paths[picture.self_ref] = image_path

    # Structure-aware, token-aware chunking.
    chunker = HybridChunker(
        merge_peers=True,
        repeat_table_header=True,
    )

    chunks = list(chunker.chunk(dl_doc=doc))

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as output_file:

        for index, chunk in enumerate(chunks, start=1):

            # Context-enriched text is preferable for embeddings.
            content = chunker.contextualize(chunk=chunk)

            metadata = {
                "chunk_id": f"chunk_{index:04d}",
                "source_file": json_path.stem,
                "headings": getattr(chunk.meta, "headings", []),
                "captions": getattr(chunk.meta, "captions", []),
                "content_types": [],
                "image_paths": [],
                "table_structures": [],
                "document_elements": [],
            }

            # Inspect original document elements contributing
            # to this chunk.
            for item in getattr(chunk.meta, "doc_items", []):

                label = get_label(item)
                self_ref = getattr(item, "self_ref", None)

                metadata["content_types"].append(label)

                metadata["document_elements"].append({
                    "self_ref": self_ref,
                    "label": label,
                })

                # Attach original screenshots.
                if self_ref in picture_paths:

                    metadata["image_paths"].append(
                        picture_paths[self_ref]
                    )

                # Preserve table structure and merged cells.
                if label == "table":

                    cells = extract_table_spans(item)

                    metadata["table_structures"].append({
                        "self_ref": self_ref,
                        "cells": cells,
                    })

                    # Add explicit span information to the
                    # searchable text representation.
                    span_text = []

                    for cell in cells:

                        if not cell["text"]:
                            continue

                        span_text.append(
                            f"Cell row={cell['row']}, "
                            f"column={cell['column']}: "
                            f"{cell['text']} "
                            f"(row_span={cell['row_span']}, "
                            f"col_span={cell['col_span']})"
                        )

                    if span_text:

                        content += (
                            "\n\nTable cell structure:\n"
                            + "\n".join(span_text)
                        )

            record = {
                "chunk_id": metadata["chunk_id"],
                "content": content,
                "metadata": metadata,
            }

            output_file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    print(f"Total chunks created: {len(chunks)}")
    print(f"Chunks saved to: {output_path}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "json",
        type=Path,
        help="Path to intermediate Docling JSON",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("output/chunks.jsonl"),
    )

    args = parser.parse_args()

    chunk_document(args.json, args.output)
