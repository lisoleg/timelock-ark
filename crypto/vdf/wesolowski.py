"""Wesolowski Verifiable Delay Function (VDF).

Implements the Wesolowski VDF protocol:
- Setup: Generate RSA modulus N (product of two safe primes)
- Eval: Compute y = x^(2^T) mod N, produce proof pi
- Verify: Check proof pi against (x, y, T)

MVP simplification: Uses smaller parameters for development speed.
Production should use 2048-bit RSA modulus.
"""

import hashlib
import math
import os
from dataclasses import dataclass
from typing import Optional, Tuple

from crypto.utils.hash import sha256_hash
from crypto.utils.random import secure_random_bytes


@dataclass
class VDFParams:
    """VDF parameters."""
    N: int  # RSA modulus
    T: int  # Time parameter (number of squarings)
    bit_length: int  # Original bit length of N


@dataclass
class VDFProof:
    """VDF proof."""
    y: int  # Evaluated value: x^(2^T) mod N
    pi: int  # Wesolowski proof
    l: int  # Hash-based parameter for proof verification


class WesolowskiVDF:
    """Wesolowski Verifiable Delay Function implementation.

    The VDF ensures that a computation took at least T sequential steps,
    providing a trustless time anchor based on computational difficulty.
    """

    # MVP: smaller bit length for faster testing
    DEFAULT_BIT_LENGTH = 512  # Production: 2048

    def __init__(self, bit_length: int = 512):
        """Initialize VDF with specified RSA modulus bit length.

        Args:
            bit_length: Bit length of RSA modulus. MVP uses 512, production 2048.
        """
        self.bit_length = bit_length

    # ---- Setup ----

    def setup(self, T: int) -> VDFParams:
        """Generate VDF parameters.

        Args:
            T: Time parameter — number of sequential squarings required.

        Returns:
            VDFParams with RSA modulus N and time T.
        """
        N = self._generate_rsa_modulus()
        return VDFParams(N=N, T=T, bit_length=self.bit_length)

    def setup_from_modulus(self, N: int, T: int) -> VDFParams:
        """Create VDFParams from existing RSA modulus."""
        return VDFParams(N=N, T=T, bit_length=N.bit_length())

    # ---- Eval ----

    def eval(self, params: VDFParams, x: int) -> Tuple[int, VDFProof]:
        """Evaluate the VDF: compute x^(2^T) mod N and generate proof.

        This is the time-consuming operation that must be done sequentially.

        Args:
            params: VDF parameters (N, T).
            x: Input value (must be in Z_N*).

        Returns:
            Tuple of (y, proof) where y = x^(2^T) mod N.
        """
        N, T = params.N, params.T

        # Ensure x is in Z_N*
        x = x % N
        if x == 0:
            x = 1

        # Compute y = x^(2^T) mod N by repeated squaring
        y = x
        for _ in range(T):
            y = (y * y) % N

        # Generate Wesolowski proof
        proof = self._generate_proof(params, x, y)

        return y, proof

    # ---- Verify ----

    def verify(self, params: VDFParams, x: int, y: int, proof: VDFProof) -> bool:
        """Verify a VDF proof.

        Verification is much faster than evaluation (O(log T) vs O(T)).

        Args:
            params: VDF parameters.
            x: Original input.
            y: Claimed output.
            proof: Wesolowski proof.

        Returns:
            True if the proof is valid.
        """
        N, T = params.N, params.T
        l = proof.l
        pi = proof.pi

        # Compute r = 2^T mod l
        r = pow(2, T, l)

        # Verify: pi^l * x^r == y mod N
        # Using two-step modular exponentiation to avoid overflow
        lhs = (pow(pi, l, N) * pow(x, r, N)) % N

        return lhs == y % N

    # ---- Internal ----

    def _generate_proof(self, params: VDFParams, x: int, y: int) -> VDFProof:
        """Generate Wesolowski proof for (x, y) with time T.

        The proof allows O(log T) verification instead of O(T) re-evaluation.
        """
        N, T = params.N, params.T

        # Hash to get l (prime for Fiat-Shamir)
        l = self._hash_to_prime(x, y, T)

        # Compute r = 2^T mod l
        r = pow(2, T, l)

        # Compute pi = x^((2^T - r) / l) mod N
        # Note: (2^T - r) is divisible by l by construction
        exponent = (pow(2, T) - r) // l
        pi = pow(x, exponent, N)

        return VDFProof(y=y, pi=pi, l=l)

    def _hash_to_prime(self, x: int, y: int, T: int) -> int:
        """Hash (x, y, T) to a prime number using Fiat-Shamir heuristic.

        Generates candidate integers from the hash and tests for primality.
        """
        # Concatenate inputs and hash
        data = f"{x}:{y}:{T}".encode("utf-8")
        h = hashlib.sha256(data).digest()

        # Convert to integer and find next prime
        candidate = int.from_bytes(h, "big")
        return self._next_prime(candidate)

    @staticmethod
    def _next_prime(n: int) -> int:
        """Find the smallest prime >= n using Miller-Rabin primality test."""
        if n < 2:
            return 2
        # Make odd
        if n % 2 == 0:
            n += 1
        while not WesolowskiVDF._is_prime(n):
            n += 2
        return n

    @staticmethod
    def _is_prime(n: int, k: int = 20) -> bool:
        """Miller-Rabin primality test.

        Args:
            n: Number to test.
            k: Number of rounds (higher = more certain).

        Returns:
            True if n is probably prime.
        """
        if n < 2:
            return False
        if n == 2 or n == 3:
            return True
        if n % 2 == 0:
            return False

        # Write n-1 as 2^r * d
        r, d = 0, n - 1
        while d % 2 == 0:
            r += 1
            d //= 2

        # Witness loop
        import random
        for _ in range(k):
            a = random.randrange(2, n - 1)
            x = pow(a, d, n)
            if x == 1 or x == n - 1:
                continue
            for _ in range(r - 1):
                x = pow(x, 2, n)
                if x == n - 1:
                    break
            else:
                return False
        return True

    def _generate_rsa_modulus(self) -> int:
        """Generate RSA modulus N = p * q where p, q are safe primes.

        Safe prime: p is prime and (p-1)/2 is also prime.
        MVP uses smaller bit length for speed.
        """
        half_bits = self.bit_length // 2
        p = self._generate_safe_prime(half_bits)
        q = self._generate_safe_prime(half_bits)
        return p * q

    def _generate_safe_prime(self, bits: int) -> int:
        """Generate a safe prime of specified bit length.

        Safe prime p: p and (p-1)/2 are both prime.
        MVP: uses smaller bit length.
        """
        while True:
            # Generate random odd number of correct bit length
            candidate = int.from_bytes(secure_random_bytes(bits // 8), "big")
            candidate |= (1 << (bits - 1)) | 1  # Ensure correct bit length and odd

            # Check if candidate is a safe prime
            if self._is_prime(candidate) and self._is_prime((candidate - 1) // 2):
                return candidate

    @staticmethod
    def generate_input(N: int) -> int:
        """Generate a random input x in Z_N* for VDF evaluation."""
        while True:
            x = int.from_bytes(secure_random_bytes(max(1, (N.bit_length() + 7) // 8)), "big")
            x = x % N
            if x > 1 and math.gcd(x, N) == 1:
                return x
