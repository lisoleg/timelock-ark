"""Iterative Hash Chain: H^N(seed) = H(H(H(...H(seed)...)))

The hash chain provides a sequentially-computed commitment that can only be
evaluated step by step. Each step requires one hash computation, making it
impossible to skip ahead — the basis for time-lock puzzles.

Properties:
- Forward: easy to compute H^k(x) from H^(k-1)(x) (one hash)
- Backward: hard to compute H^(k-1)(x) from H^k(x) (preimage resistance)
- Sequential: must compute each step in order
"""

from typing import List, Optional, Tuple

from crypto.utils.hash import sha256_hash
from crypto.utils.random import secure_random_bytes


class HashChain:
    """Iterative SHA-256 hash chain for time-lock puzzles.

    Computes H^N(seed) by applying SHA-256 N times sequentially.
    The final hash serves as a commitment, and intermediate hashes
    can be revealed incrementally to prove passage of time.
    """

    def __init__(self, hash_func=sha256_hash):
        """Initialize hash chain with a hash function.

        Args:
            hash_func: Hash function to use (default: SHA-256).
        """
        self.hash_func = hash_func

    def generate(self, seed: bytes, N: int) -> Tuple[bytes, List[bytes]]:
        """Generate a hash chain of length N from seed.

        Args:
            seed: Initial random seed.
            N: Number of hash iterations.

        Returns:
            Tuple of (final_hash, all_intermediate_hashes).
            final_hash = H^N(seed)
            intermediate_hashes[0] = seed, [1] = H(seed), ..., [N] = H^N(seed)
        """
        chain = [seed]
        current = seed
        for _ in range(N):
            current = self.hash_func(current)
            chain.append(current)
        return current, chain

    def compute_final(self, seed: bytes, N: int) -> bytes:
        """Compute only the final hash H^N(seed) without storing intermediates.

        More memory-efficient for large N.
        """
        current = seed
        for _ in range(N):
            current = self.hash_func(current)
        return current

    def verify_link(self, prev_hash: bytes, next_hash: bytes) -> bool:
        """Verify that next_hash = H(prev_hash)."""
        return self.hash_func(prev_hash) == next_hash

    def verify_chain(self, seed: bytes, final_hash: bytes, N: int) -> bool:
        """Verify that H^N(seed) == final_hash by recomputing."""
        computed = self.compute_final(seed, N)
        return computed == final_hash

    def verify_partial(self, start_hash: bytes, end_hash: bytes, steps: int) -> bool:
        """Verify that H^steps(start_hash) == end_hash."""
        computed = start_hash
        for _ in range(steps):
            computed = self.hash_func(computed)
        return computed == end_hash

    @staticmethod
    def generate_seed(length: int = 32) -> bytes:
        """Generate a random seed for the hash chain."""
        return secure_random_bytes(length)

    @staticmethod
    def compute_difficulty(
        target_seconds: float,
        hashes_per_sec: float = 1_000_000
    ) -> int:
        """Compute required chain length N for a target time.

        Args:
            target_seconds: Desired computation time.
            hashes_per_sec: Estimated hash rate (default 1M/s for SHA-256).

        Returns:
            Required number of hash iterations N.
        """
        return max(1, int(target_seconds * hashes_per_sec))

    @staticmethod
    def estimate_time(N: int, hashes_per_sec: float = 1_000_000) -> float:
        """Estimate computation time for N iterations.

        Args:
            N: Number of hash iterations.
            hashes_per_sec: Estimated hash rate.

        Returns:
            Estimated time in seconds.
        """
        return N / hashes_per_sec
