"""VDF proof auxiliary functions."""

from typing import Dict, Any
from crypto.vdf.wesolowski import VDFParams, VDFProof, WesolowskiVDF


def serialize_proof(proof: VDFProof) -> Dict[str, Any]:
    """Serialize VDFProof to JSON-compatible dict."""
    return {
        "y": str(proof.y),
        "pi": str(proof.pi),
        "l": str(proof.l),
    }


def deserialize_proof(data: Dict[str, Any]) -> VDFProof:
    """Deserialize VDFProof from dict."""
    return VDFProof(
        y=int(data["y"]),
        pi=int(data["pi"]),
        l=int(data["l"]),
    )


def serialize_params(params: VDFParams) -> Dict[str, Any]:
    """Serialize VDFParams to JSON-compatible dict."""
    return {
        "N": str(params.N),
        "T": params.T,
        "bit_length": params.bit_length,
    }


def deserialize_params(data: Dict[str, Any]) -> VDFParams:
    """Deserialize VDFParams from dict."""
    return VDFParams(
        N=int(data["N"]),
        T=int(data["T"]),
        bit_length=int(data["bit_length"]),
    )


def estimate_eval_time(T: int, hash_per_sec: int = 10_000_000) -> float:
    """Estimate VDF evaluation time in seconds.

    Args:
        T: Number of sequential squarings.
        hash_per_sec: Estimated squarings per second (default 10M for modern CPU).

    Returns:
        Estimated time in seconds.
    """
    return T / hash_per_sec


def compute_difficulty_for_time(target_seconds: float, hash_per_sec: int = 10_000_000) -> int:
    """Compute required T (difficulty) for a target evaluation time.

    Args:
        target_seconds: Desired evaluation time.
        hash_per_sec: Estimated squarings per second.

    Returns:
        Required number of squarings T.
    """
    return max(1, int(target_seconds * hash_per_sec))
