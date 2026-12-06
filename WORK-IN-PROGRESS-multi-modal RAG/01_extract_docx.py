
"""
01_extract_docx.py

Convert a DOCX document into:
1. A lossless Docling JSON representation.
2. Separate image assets.

Usage:
    python 01_extract_docx.py input/handbook.docx
"""

import argparse
from pathlib import Path

from docling.document_converter import DocumentConverter
from docling_core.types.doc import ImageRefMode


def extract_docx(docx_path: Path, output_dir: Path):

    if not docx_path.exists():
        raise FileNotFoundError(f"DOCX not found: {docx_path}")

    # Create output directories
    output_dir.mkdir(parents=True, exist_ok=True)

    images_dir = output_dir / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    # Convert DOCX into Docling's structured document
    print(f"Processing: {docx_path}")

    converter = DocumentConverter()
    result = converter.convert(source=docx_path)

    doc = result.document

    # Save the native document representation.
    # EMBEDDED keeps images inside JSON, making it reloadable
    # without depending on external image paths.
    json_path = output_dir / f"{docx_path.stem}.json"

    doc.save_as_json(
        filename=json_path,
        image_mode=ImageRefMode.EMBEDDED,
        indent=2,
    )

    print(f"Intermediate JSON saved: {json_path}")

    # Extract original images separately.
    # self_ref will be used later to associate images with chunks.
    image_count = 0
    image_manifest = {}

    for index, picture in enumerate(doc.pictures, start=1):

        image = picture.get_image(doc)

        if image is None:
            continue

        image_name = f"image_{index:04d}.png"
        image_path = images_dir / image_name

        image.save(image_path, format="PNG")

        image_manifest[picture.self_ref] = str(image_path)

        image_count += 1

    print(f"Extracted images: {image_count}")

    # Save the image-to-document-element mapping.
    # This helps the chunking stage attach images to their chunks.
    import json

    manifest_path = output_dir / "image_manifest.json"

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(image_manifest, f, indent=2)

    print(f"Image manifest saved: {manifest_path}")

    print("\nExtraction completed successfully!")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "docx",
        type=Path,
        help="Path to input DOCX file",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("intermediate"),
        help="Output directory",
    )

    args = parser.parse_args()

    extract_docx(args.docx, args.output)
