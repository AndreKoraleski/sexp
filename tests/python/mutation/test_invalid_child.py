"""Tests for inserting a node where it cannot go."""

from collections.abc import Callable

import pytest

import sexp

Insert = Callable[[sexp.SExp, sexp.SExp], None]

INSERTIONS = [
    pytest.param(lambda parent, child: parent.append(child), id="append"),
    pytest.param(lambda parent, child: parent.prepend(child), id="prepend"),
    pytest.param(lambda parent, child: parent.insert_after(None, child), id="insert_after"),
]


@pytest.mark.parametrize("insert", INSERTIONS)
class TestInvalidChild:
    def test_removed_node(self, insert: Insert) -> None:
        tree = sexp.parse("(a b)")
        removed = tree[0]
        removed.remove()
        with pytest.raises(RuntimeError, match="stale"):
            insert(tree, removed)
        assert repr(tree) == "(b)"

    def test_itself(self, insert: Insert) -> None:
        tree = sexp.parse("((a) b)")
        with pytest.raises(ValueError, match="itself"):
            insert(tree[0], tree[0])
        assert repr(tree) == "((a) b)"

    def test_ancestor(self, insert: Insert) -> None:
        tree = sexp.parse("(((a)) b)")
        with pytest.raises(ValueError, match="itself"):
            insert(tree[0][0], tree[0])
        assert repr(tree) == "(((a)) b)"

    def test_root(self, insert: Insert) -> None:
        tree = sexp.parse("((a) b)")
        with pytest.raises(ValueError, match="itself"):
            insert(tree[0], tree)
        assert repr(tree) == "((a) b)"

    def test_unattached_ancestor(self, insert: Insert) -> None:
        tree = sexp.SExp()
        outer, inner = tree.new_list(), tree.new_list()
        outer.append(inner)
        with pytest.raises(ValueError, match="itself"):
            insert(inner, outer)


def test_insert_after_itself() -> None:
    tree = sexp.parse("(a b)")
    with pytest.raises(ValueError, match="itself"):
        tree.insert_after(tree[0], tree[0])
    assert repr(tree) == "(a b)"
