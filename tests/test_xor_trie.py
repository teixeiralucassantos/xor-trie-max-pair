import itertools
import random

import pytest

from xor_trie_max_pair import XorTrie, max_xor_pair


def _brute_force_max_xor_pair(numbers):
    best = -1
    best_pair = None
    for a, b in itertools.combinations(numbers, 2):
        if a ^ b > best:
            best = a ^ b
            best_pair = (a, b)
    return best, best_pair


class TestXorTrie:
    def test_an_empty_trie_returns_none(self):
        trie = XorTrie()
        assert trie.max_xor_with(5) is None

    def test_rejects_a_negative_number(self):
        trie = XorTrie()
        with pytest.raises(ValueError):
            trie.insert(-1)

    def test_finds_the_best_xor_partner(self):
        trie = XorTrie()
        for n in [1, 4, 5, 9]:
            trie.insert(n)
        # 5 ^ 9 = 12, the largest among 5^1=4, 5^4=1, 5^9=12
        assert trie.max_xor_with(5) == 12

    def test_delete_removes_a_number_from_consideration(self):
        trie = XorTrie()
        for n in [1, 4, 5, 9]:
            trie.insert(n)
        trie.delete(9)
        # remaining {1, 4, 5}: 5^1=4 beats 5^4=1
        assert trie.max_xor_with(5) == 4

    def test_delete_on_an_absent_number_raises(self):
        trie = XorTrie()
        trie.insert(5)
        with pytest.raises(ValueError):
            trie.delete(6)

    def test_duplicate_insertions_are_tracked_independently(self):
        trie = XorTrie()
        trie.insert(5)
        trie.insert(5)
        trie.delete(5)
        assert trie.max_xor_with(5) == 0


class TestMaxXorPair:
    def test_rejects_fewer_than_two_numbers(self):
        with pytest.raises(ValueError):
            max_xor_pair([5])

    def test_a_simple_pair(self):
        # among 1,4,5,9: 4^9=13 is the largest pairwise XOR
        value, pair = max_xor_pair([1, 4, 5, 9])
        assert value == 13
        assert set(pair) == {4, 9}

    def test_duplicate_values_can_form_a_zero_xor_pair(self):
        value, pair = max_xor_pair([3, 3])
        assert value == 0
        assert pair == (3, 3)

    def test_matches_brute_force_on_a_small_known_case(self):
        numbers = [8, 1, 2, 12, 7, 6]
        expected_value, _ = _brute_force_max_xor_pair(numbers)
        value, pair = max_xor_pair(numbers)
        assert value == expected_value
        assert pair[0] ^ pair[1] == value


class TestRandomStressAgainstBruteForce:
    def test_many_random_arrays_match_brute_force(self):
        """The core correctness property: the best XOR value found
        via the trie must match an O(n^2) brute-force check over
        every pair, across many random arrays - exactly what the
        greedy opposite-bit-first descent must guarantee, since
        higher bits always dominate lower ones in the final value."""
        rng = random.Random(0)
        for _ in range(300):
            n = rng.randint(2, 30)
            numbers = [rng.randint(0, 2**16 - 1) for _ in range(n)]
            expected_value, _ = _brute_force_max_xor_pair(numbers)
            value, pair = max_xor_pair(numbers)
            assert value == expected_value
            assert pair[0] ^ pair[1] == value
            assert pair[0] in numbers and pair[1] in numbers
