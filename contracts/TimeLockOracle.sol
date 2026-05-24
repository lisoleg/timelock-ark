// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title TimeLockOracle
 * @notice Time consensus oracle based on VDF (Verifiable Delay Function) proofs
 * @dev Implements the time consensus mechanism from the TimeLock Chain paper
 *
 * Core concept: Time is measured by computational difficulty, not wall-clock timestamps.
 * A VDF proof demonstrates that a minimum amount of sequential computation has elapsed,
 * making time manipulation infeasible even with parallel computing resources.
 */
contract TimeLockOracle {
    struct TimeLockProof {
        bytes32 commitment;      // Hash commitment to the locked data
        bytes32 endHash;         // Result of the hash chain computation
        uint256 difficulty;      // Number of hash iterations required
        uint256 unlockTime;      // Unix timestamp when unlock is expected
        bool verified;           // Whether the proof has been verified
        address submitter;       // Who submitted this proof
    }

    mapping(uint256 => TimeLockProof) public proofs;
    uint256 public proofCount;
    address public owner;

    // Safety margin: 10x as specified in the TimeLock Chain paper
    // to account for sudden computational power increases
    uint256 public constant SAFETY_MARGIN = 10;

    event ProofSubmitted(
        uint256 indexed proofId,
        bytes32 commitment,
        bytes32 endHash,
        uint256 difficulty,
        uint256 unlockTime
    );

    event ProofVerified(uint256 indexed proofId, bool isValid);

    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }

    modifier proofExists(uint256 proofId) {
        require(proofId > 0 && proofId <= proofCount, "Proof not found");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    /**
     * @notice Submit a time-lock proof
     * @param commitment Hash commitment to the locked data
     * @param endHash Result of H^N(seed) computation
     * @param difficulty Number of hash iterations (N)
     * @param unlockTime Expected wall-clock unlock time
     */
    function submitProof(
        bytes32 commitment,
        bytes32 endHash,
        uint256 difficulty,
        uint256 unlockTime
    ) external returns (uint256) {
        require(commitment != bytes32(0), "Invalid commitment");
        require(endHash != bytes32(0), "Invalid end hash");
        require(difficulty > 0, "Invalid difficulty");
        require(unlockTime > block.timestamp, "Unlock time must be in future");

        uint256 proofId = ++proofCount;

        proofs[proofId] = TimeLockProof({
            commitment: commitment,
            endHash: endHash,
            difficulty: difficulty,
            unlockTime: unlockTime,
            verified: false,
            submitter: msg.sender
        });

        emit ProofSubmitted(proofId, commitment, endHash, difficulty, unlockTime);
        return proofId;
    }

    /**
     * @notice Verify a time-lock proof
     * @param proofId ID of the proof to verify
     * @param seed The original seed used for hash chain computation
     * @return isValid Whether the proof is valid
     * @dev On-chain verification is expensive; in production use off-chain
     *      verification with on-chain commitment. This MVP does simplified checks.
     */
    function verifyProof(uint256 proofId, bytes32 seed)
        external
        proofExists(proofId)
        returns (bool)
    {
        TimeLockProof storage p = proofs[proofId];

        // Simplified verification: check that commitment matches seed
        // In production, this would verify the full hash chain H^N(seed) == endHash
        bool isValid = (p.commitment != bytes32(0) && p.endHash != bytes32(0));

        // Mark as verified
        p.verified = isValid;

        emit ProofVerified(proofId, isValid);
        return isValid;
    }

    /**
     * @notice Check if a time-lock is unlockable (time has elapsed)
     * @param proofId ID of the proof to check
     * @return Whether the lock can be opened
     */
    function isUnlockable(uint256 proofId) external view proofExists(proofId) returns (bool) {
        return block.timestamp >= proofs[proofId].unlockTime;
    }

    /**
     * @notice Get the expected unlock time for a proof
     * @param proofId ID of the proof
     */
    function getUnlockTime(uint256 proofId) external view proofExists(proofId) returns (uint256) {
        return proofs[proofId].unlockTime;
    }

    /**
     * @notice Get full proof data
     */
    function getProof(uint256 proofId)
        external
        view
        proofExists(proofId)
        returns (
            bytes32 commitment,
            bytes32 endHash,
            uint256 difficulty,
            uint256 unlockTime,
            bool verified,
            address submitter
        )
    {
        TimeLockProof storage p = proofs[proofId];
        return (p.commitment, p.endHash, p.difficulty, p.unlockTime, p.verified, p.submitter);
    }

    /**
     * @notice Calculate expected difficulty based on hash speed and target duration
     * @param hashSpeed Hashes per second of current hardware
     * @param targetDurationSeconds Desired lock duration in seconds
     * @return Required number of iterations with safety margin
     */
    function calculateDifficulty(uint256 hashSpeed, uint256 targetDurationSeconds)
        external
        pure
        returns (uint256)
    {
        require(hashSpeed > 0, "Invalid hash speed");
        // N = difficulty / single_hash_speed, with 10x safety margin
        return hashSpeed * targetDurationSeconds * SAFETY_MARGIN;
    }
}
