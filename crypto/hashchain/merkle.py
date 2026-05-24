"""Merkle Tree for commitment and proof verification.

Supports:
- Building Merkle tree from a list of data elements
- Generating Merkle proofs for individual elements
- Verifying Merkle proofs
- Efficient commitment to multiple values with O(log n) proof size
"""

import hashlib
from typing import List, Optional, Tuple

from crypto.utils.hash import sha256_hash


class MerkleTree:
    """Binary Merkle tree for cryptographic commitments.

    Each leaf is the hash of a data element. Internal nodes are the hash
    of their concatenated children. The root is a compact commitment to
    all leaves.
    """

    def __init__(self, hash_func=sha256_hash):
        """Initialize Merkle tree.

        Args:
            hash_func: Hash function for node computation (default SHA-256).
        """
        self.hash_func = hash_func

    def build(self, data_items: List[bytes]) -> bytes:
        """Build Merkle tree and return the root hash.

        Args:
            data_items: List of data elements to include as leaves.

        Returns:
            Root hash of the Merkle tree (32 bytes for SHA-256).
        """
        if not data_items:
            return self.hash_func(b"")

        # Hash all data items to create leaves
        leaves = [self.hash_func(item) for item in data_items]
        self._leaves = leaves
        self._data_items = data_items

        # Build tree level by level
        level = leaves
        while len(level) > 1:
            level = self._build_level(level)

        return level[0]

    def build_with_leaves(self, leaves: List[bytes]) -> bytes:
        """Build Merkle tree from pre-hashed leaves.

        Args:
            leaves: List of already-hashed leaf values.

        Returns:
            Root hash.
        """
        if not leaves:
            return self.hash_func(b"")

        self._leaves = leaves
        self._data_items = None

        level = list(leaves)
        while len(level) > 1:
            level = self._build_level(level)

        return level[0]

    def generate_proof(self, data_items: List[bytes], index: int) -> dict:
        """Generate a Merkle proof for the element at given index.

        Args:
            data_items: Original data items.
            index: Index of the element to prove inclusion.

        Returns:
            Dict with: root, leaf_hash, proof_hashes, directions, index.
            directions[i] = 0 means proof_hashes[i] is LEFT sibling,
            directions[i] = 1 means proof_hashes[i] is RIGHT sibling.
        """
        if not data_items or index < 0 or index >= len(data_items):
            raise ValueError(f"Invalid index {index} for {len(data_items)} items")

        # Build leaves
        leaves = [self.hash_func(item) for item in data_items]

        # Collect proof hashes and directions
        proof_hashes = []
        directions = []  # 0=sibling is left, 1=sibling is right

        level = leaves
        current_index = index

        while len(level) > 1:
            # Determine sibling
            if current_index % 2 == 0:
                # Current is left child, sibling is right
                sibling_index = current_index + 1
                if sibling_index < len(level):
                    proof_hashes.append(level[sibling_index])
                    directions.append(1)  # sibling is on the right
                # else: no sibling (odd number of leaves at this level)
            else:
                # Current is right child, sibling is left
                sibling_index = current_index - 1
                proof_hashes.append(level[sibling_index])
                directions.append(0)  # sibling is on the left

            # Build next level
            level = self._build_level(level)
            current_index = current_index // 2

        return {
            "root": level[0],
            "leaf_hash": leaves[index],
            "proof_hashes": proof_hashes,
            "directions": directions,
            "index": index,
        }

    def verify_proof(self, proof: dict) -> bool:
        """Verify a Merkle proof.

        Args:
            proof: Proof dict from generate_proof().

        Returns:
            True if the proof is valid (leaf is in the tree with given root).
        """
        current = proof["leaf_hash"]
        proof_hashes = proof["proof_hashes"]
        directions = proof["directions"]

        for i, (sibling, direction) in enumerate(zip(proof_hashes, directions)):
            if direction == 0:
                # Sibling is left, current is right
                current = self.hash_func(sibling + current)
            else:
                # Sibling is right, current is left
                current = self.hash_func(current + sibling)

        return current == proof["root"]

    def _build_level(self, nodes: List[bytes]) -> List[bytes]:
        """Build the next level of the Merkle tree.

        Pairs up nodes and hashes them. If odd number, duplicates last node.
        """
        next_level = []
        i = 0
        while i < len(nodes):
            left = nodes[i]
            if i + 1 < len(nodes):
                right = nodes[i + 1]
            else:
                right = left  # Duplicate last node if odd
            next_level.append(self.hash_func(left + right))
            i += 2
        return next_level

    @staticmethod
    def hash_leaf(data: bytes, hash_func=sha256_hash) -> bytes:
        """Hash a single data item to create a leaf."""
        return hash_func(data)
