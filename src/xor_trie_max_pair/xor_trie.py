"""XOR trie - built from scratch - a binary trie over the bits of
non-negative integers, built to answer "what number in this set
XORs with `x` to give the largest possible value?" far faster than
checking every pair.

## One trie node per bit, most significant first

Each inserted number is walked bit by bit, most significant first,
down a binary trie: bit 0 goes left, bit 1 goes right (or vice
versa - the convention just has to be consistent). Every node
tracks how many currently-inserted numbers pass through it, which
is what makes `delete` possible without physically removing nodes
other numbers still share.

## Maximizing XOR greedily, one bit at a time

To maximize `x ^ y` over everything in the trie, each bit of the
result should be 1 if possible - and a 1 at a given bit position
only comes from two *different* bits of `x` and `y` there. So at
each level, the query always tries to step into the child whose
bit is the **opposite** of `x`'s bit at that position; only when no
such child exists (nothing in the trie can disagree there) does it
fall back to the same-bit child. This greedy choice is optimal
because higher bits dominate the final XOR value - no combination
of lower bits can ever outweigh getting a higher bit to 1.

## From "best XOR value" to "which pair achieved it"

The trie's query returns the XOR *value*, not the partner number
itself - but since `xor_value = x ^ y`, the partner is recovered
directly as `partner = x ^ xor_value`, with no extra bookkeeping.
"""

from __future__ import annotations

__all__ = ["XorTrie", "max_xor_pair"]

_BIT_WIDTH = 32


class _Node:
    __slots__ = ("children", "count")

    def __init__(self) -> None:
        self.children: list[_Node | None] = [None, None]
        self.count = 0


class XorTrie:
    """A multiset of non-negative integers (< 2**32), supporting
    insert, delete, and "find the stored value that maximizes XOR
    with a given number"."""

    def __init__(self) -> None:
        self._root = _Node()

    def insert(self, number: int) -> None:
        if number < 0 or number >= (1 << _BIT_WIDTH):
            raise ValueError(f"number must be in [0, 2**{_BIT_WIDTH}); got {number}")

        node = self._root
        for i in range(_BIT_WIDTH - 1, -1, -1):
            bit = (number >> i) & 1
            if node.children[bit] is None:
                node.children[bit] = _Node()
            node = node.children[bit]
            node.count += 1

    def delete(self, number: int) -> None:
        node = self._root
        path = []
        for i in range(_BIT_WIDTH - 1, -1, -1):
            bit = (number >> i) & 1
            child = node.children[bit]
            if child is None or child.count == 0:
                raise ValueError(f"{number} is not present in the trie")
            path.append(child)
            node = child

        for visited in path:
            visited.count -= 1

    def max_xor_with(self, number: int):
        """Returns the largest `number ^ y` over every `y`
        currently stored, or None if the trie is empty."""
        if self._root.children[0] is None and self._root.children[1] is None:
            return None

        node = self._root
        result = 0
        for i in range(_BIT_WIDTH - 1, -1, -1):
            bit = (number >> i) & 1
            desired = 1 - bit
            desired_child = node.children[desired]
            same_child = node.children[bit]

            if desired_child is not None and desired_child.count > 0:
                result |= 1 << i
                node = desired_child
            elif same_child is not None and same_child.count > 0:
                node = same_child
            else:
                return None

        return result


def max_xor_pair(numbers: list) -> tuple[int, tuple]:
    """Returns `(best_xor_value, (a, b))` for the pair of distinct
    positions in `numbers` whose XOR is largest."""
    if len(numbers) < 2:
        raise ValueError("need at least two numbers to form a pair")

    trie = XorTrie()
    for number in numbers:
        trie.insert(number)

    best_value = -1
    best_pair = None

    for value in numbers:
        trie.delete(value)
        xor_value = trie.max_xor_with(value)
        if xor_value is not None and xor_value > best_value:
            best_value = xor_value
            best_pair = (value, value ^ xor_value)
        trie.insert(value)

    return best_value, best_pair
