from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.state import APP_STATE
from app.main import app

client = TestClient(app)


def setup_function() -> None:
    APP_STATE.reset()


def test_upload_extracts_and_indexes_markdown() -> None:
    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "synthetic_policy.md",
                b"# Synthetic Policy\n\nArrive fifteen minutes early.",
            )
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["chunks_created"] == 1
    assert body["indexed_dense"] is True
    assert len(APP_STATE.documents) == 1


def test_upload_rejects_empty_file() -> None:
    response = client.post(
        "/api/documents/upload",
        files={"file": ("empty.txt", b"  \n")},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "uploaded file contains no text"


def test_upload_rejects_unsupported_file_type() -> None:
    response = client.post(
        "/api/documents/upload",
        files={"file": ("policy.pdf", b"%PDF synthetic")},
    )
    assert response.status_code == 415


def test_upload_rejects_malformed_utf8() -> None:
    response = client.post(
        "/api/documents/upload",
        files={"file": ("policy.txt", b"\xff\xfe\x00")},
    )
    assert response.status_code == 400


def test_upload_rejects_oversized_file() -> None:
    response = client.post(
        "/api/documents/upload",
        files={"file": ("large.txt", b"x" * 1_000_001)},
    )
    assert response.status_code == 413


def test_upload_rejects_duplicate_content() -> None:
    payload = {"file": ("policy.txt", b"Synthetic administrative policy.")}
    first = client.post("/api/documents/upload", files=payload)
    second = client.post("/api/documents/upload", files=payload)
    assert first.status_code == 200
    assert second.status_code == 409


def test_upload_rejects_path_in_filename() -> None:
    response = client.post(
        "/api/documents/upload",
        files={"file": ("../policy.txt", b"Synthetic policy.")},
    )
    assert response.status_code == 400
