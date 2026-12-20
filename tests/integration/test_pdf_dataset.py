
import hashlib
from collections import defaultdict
from pathlib import Path

import pymupdf


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
MAX_FILE_SIZE = 10 * 1024 * 1024


def calculate_file_hash(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(8192), b""):
            sha256.update(block)

    return sha256.hexdigest()


def test_pdf_dataset():

    pdf_files = [
        path for path in RAW_DATA_DIR.rglob("*")
        if path.is_file() and path.suffix.lower() == ".pdf"
    ]

    assert pdf_files, f"No PDF files found in {RAW_DATA_DIR}"

    department_report = defaultdict(
        lambda: {
            "total": 0,
            "readable": 0,
            "needs_ocr": 0,
            "unreadable": 0,
            "oversized": 0,
        }
    )

    hash_groups = defaultdict(list)
    unreadable_files = []
    oversized_files = []

    print("\n========== PDF DATASET VALIDATION ==========")

    for file_path in pdf_files:

        department = file_path.parent.name
        report = department_report[department]

        report["total"] += 1

        file_size = file_path.stat().st_size
        file_hash = calculate_file_hash(file_path)

        hash_groups[file_hash].append(file_path)

        if file_size > MAX_FILE_SIZE:
            report["oversized"] += 1
            oversized_files.append(file_path)

        try:
            with pymupdf.open(file_path) as pdf:

                page_count = len(pdf)
                extracted_text = []

                for page in pdf:
                    extracted_text.append(page.get_text("text").strip())

                has_text = any(extracted_text)

                if has_text:
                    report["readable"] += 1
                    status = "READABLE"
                else:
                    report["needs_ocr"] += 1
                    status = "NEEDS OCR"

                print(
                    f"\nFile: {file_path.name}"
                    f"\nDepartment: {department}"
                    f"\nPages: {page_count}"
                    f"\nSize: {file_size / 1024:.2f} KB"
                    f"\nSHA-256: {file_hash}"
                    f"\nStatus: {status}"
                )

        except Exception as error:
            report["unreadable"] += 1
            unreadable_files.append(file_path)

            print(f"\nUNREADABLE: {file_path.name}")
            print(f"Error: {error}")

    duplicates = {
        file_hash: files
        for file_hash, files in hash_groups.items()
        if len(files) > 1
    }

    print("\n========== DEPARTMENT SUMMARY ==========")

    for department, report in sorted(department_report.items()):
        print(f"\n{department}: {dict(report)}")

    print("\n========== DATASET SUMMARY ==========")
    print(f"Total PDFs: {len(pdf_files)}")
    print(f"Readable PDFs: {sum(r['readable'] for r in department_report.values())}")
    print(f"PDFs needing OCR: {sum(r['needs_ocr'] for r in department_report.values())}")
    print(f"Unreadable PDFs: {len(unreadable_files)}")
    print(f"Oversized PDFs: {len(oversized_files)}")
    print(f"Duplicate groups: {len(duplicates)}")

    assert not unreadable_files, (
        f"Unreadable PDFs found: {unreadable_files}"
    )

    assert not oversized_files, (
        f"PDFs exceed the 10 MB limit: {oversized_files}"
    )
