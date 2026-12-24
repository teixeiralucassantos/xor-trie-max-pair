# xor-trie-max-pair

A binary trie over the bits of non-negative integers - built
entirely from scratch - built to answer "what number in this set
XORs with `x` to give the largest possible value?" in O(bit
width) instead of checking every other element.

## Decisions worth knowing

- **One trie node per bit, most significant first**: each number
  is walked bit by bit, MSB first, down a binary trie. Every node
  tracks how many currently-inserted numbers pass through it,
  which is what makes `delete` possible without physically
  removing nodes other numbers still share.
- **Maximizing XOR greedily, one bit at a time**: at each level the
  query steps into the child whose bit is the *opposite* of the
  query number's bit there, since a 1 in the result only comes
  from two different bits; it falls back to the same-bit child
  only when nothing in the trie can disagree. This greedy choice is
  optimal because higher bits dominate the final XOR value.
- **Recovering the partner, not just the value**: `max_xor_with`
  returns the XOR value, not the stored number that achieved it -
  but since `xor_value = x ^ y`, the partner is just
  `x ^ xor_value`, needing no extra bookkeeping in the trie.

## Usage

```python
from xor_trie_max_pair import max_xor_pair, XorTrie

max_xor_pair([1, 4, 5, 9])   # (13, (4, 9)) - 4^9=13 is the largest pairwise XOR

trie = XorTrie()
for n in [1, 4, 5, 9]:
    trie.insert(n)
trie.max_xor_with(5)          # 12 - best partner for 5 specifically is 9
```

## Tests

`pytest` (11 tests, including duplicate-value handling and an
absent-value delete) plus an end-to-end demo: a feature-hash-
dissimilarity scenario and a 500-step sliding window where the
best XOR partner for each new arrival is checked against brute
force as the window slides.

- `test_many_random_arrays_match_brute_force` is the strongest
  available correctness check - matching an O(n^2) brute-force
  scan over many random arrays, which is exactly what the greedy
  opposite-bit-first descent must guarantee.

## Known limitations

- Fixed at 32-bit non-negative integers (`0 <= n < 2**32`); no
  support for negative numbers or wider integers.
- `max_xor_pair` is O(n * bit width), not the O(n) a single linear
  pass with smarter incremental trie maintenance could achieve for
  this specific all-pairs variant.
