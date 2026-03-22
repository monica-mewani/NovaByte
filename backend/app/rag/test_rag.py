import pytest


def test_rag_retrieval():

    from app.rag.retriever import retrieve_context

    result = retrieve_context("How to setup repository")

    assert result is not None