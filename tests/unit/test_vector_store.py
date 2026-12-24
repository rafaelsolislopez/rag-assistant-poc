"""Tests unitarios del almacén vectorial en memoria."""

import pytest

from app.agent.tools.vector_store import InMemoryVectorStore

pytestmark = pytest.mark.unit


def test_add_query_count_reset() -> None:
    """Ciclo básico: añadir, consultar, contar y resetear."""
    store = InMemoryVectorStore()

    store.add(
        "c",
        ["a", "b"],
        [[1.0, 0.0], [0.0, 1.0]],
        ["texto a", "texto b"],
        [{"i": 0}, {"i": 1}],
    )
    assert store.count("c") == 2

    results = store.query("c", [1.0, 0.0], top_k=1)
    assert len(results) == 1
    assert results[0]["id"] == "a"
    assert results[0]["text"] == "texto a"
    assert results[0]["metadata"] == {"i": 0}
    assert results[0]["score"] > 0.0

    store.reset()
    assert store.count("c") == 0
    assert store.query("c", [1.0, 0.0], top_k=5) == []


def test_query_empty_collection_returns_empty_list() -> None:
    """Consultar una colección sin datos devuelve una lista vacía."""
    store = InMemoryVectorStore()
    assert store.query("missing", [1.0, 0.0], top_k=4) == []


def test_query_orders_by_similarity() -> None:
    """Los resultados deben ordenarse por similitud descendente."""
    store = InMemoryVectorStore()
    store.add(
        "c",
        ["lejano", "cercano"],
        [[0.1, 0.9], [0.9, 0.1]],
        ["doc lejano", "doc cercano"],
        [{}, {}],
    )

    results = store.query("c", [1.0, 0.0], top_k=2)
    assert [r["id"] for r in results] == ["cercano", "lejano"]
    assert results[0]["score"] > results[1]["score"]
