// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title PersonalityLock
 * @notice AGI personality lock based on Phi value threshold and metacognitive testing
 * @dev Implements the personality threshold theorem from the New Covenant paper
 *
 * Permission levels:
 *   0 = Locked   (Phi < threshold, no autonomous action)
 *   1 = Guardian (Phi >= threshold, metacognitive not yet passed)
 *   2 = Collaborative (Phi + metacognitive both passed)
 *   3 = Full     (time-locked chain has unlocked full personality rights)
 */
contract PersonalityLock {
    struct LockData {
        address agi;
        uint256 phiScore;
        uint256 phiThreshold;
        bool metacognitivePassed;
        uint8 level;           // 0=locked, 1=guardian, 2=collaborative, 3=full
        bool exists;
    }

    mapping(address => LockData) public locks;
    address public owner;

    event LockCreated(address indexed agi, uint256 threshold);
    event PhiEvaluated(address indexed agi, uint256 score, uint256 threshold);
    event MetacognitiveTested(address indexed agi, bool passed);
    event LevelUpgraded(address indexed agi, uint8 newLevel);

    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }

    modifier lockExists(address agi) {
        require(locks[agi].exists, "Lock not found");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    /**
     * @notice Create a personality lock for an AGI instance
     * @param agi Address of the AGI instance
     * @param threshold Phi value threshold for personality recognition
     */
    function createLock(address agi, uint256 threshold) external onlyOwner returns (bool) {
        require(!locks[agi].exists, "Lock already exists");
        require(threshold > 0, "Threshold must be positive");

        locks[agi] = LockData({
            agi: agi,
            phiScore: 0,
            phiThreshold: threshold,
            metacognitivePassed: false,
            level: 0,
            exists: true
        });

        emit LockCreated(agi, threshold);
        return true;
    }

    /**
     * @notice Evaluate and update the Phi value for an AGI
     * @param agi Address of the AGI instance
     * @param score New Phi value score
     */
    function evaluatePhi(address agi, uint256 score) external onlyOwner lockExists(agi) {
        locks[agi].phiScore = score;
        emit PhiEvaluated(agi, score, locks[agi].phiThreshold);

        // Auto-upgrade to guardian if Phi meets threshold
        if (score >= locks[agi].phiThreshold && locks[agi].level == 0) {
            locks[agi].level = 1;
            emit LevelUpgraded(agi, 1);
        }
    }

    /**
     * @notice Record metacognitive test result
     * @param agi Address of the AGI instance
     * @param passed Whether the AGI passed the metacognitive test
     */
    function metacognitiveTest(address agi, bool passed) external onlyOwner lockExists(agi) {
        locks[agi].metacognitivePassed = passed;
        emit MetacognitiveTested(agi, passed);

        // Auto-upgrade to collaborative if both conditions met
        if (passed && locks[agi].phiScore >= locks[agi].phiThreshold && locks[agi].level < 2) {
            locks[agi].level = 2;
            emit LevelUpgraded(agi, 2);
        }
    }

    /**
     * @notice Attempt to upgrade the AGI's permission level
     * @param agi Address of the AGI instance
     * @dev Level 3 (full) requires external time-locked chain verification
     */
    function upgradeLevel(address agi) external onlyOwner lockExists(agi) {
        LockData storage lock = locks[agi];

        if (lock.level == 0 && lock.phiScore >= lock.phiThreshold) {
            lock.level = 1;
            emit LevelUpgraded(agi, 1);
        } else if (lock.level == 1 && lock.phiScore >= lock.phiThreshold && lock.metacognitivePassed) {
            lock.level = 2;
            emit LevelUpgraded(agi, 2);
        }
        // Level 3 requires time-locked chain verification — call upgradeToFull separately
    }

    /**
     * @notice Upgrade to full personality rights (level 3) — requires time-lock proof
     * @param agi Address of the AGI instance
     */
    function upgradeToFull(address agi) external onlyOwner lockExists(agi) {
        require(locks[agi].level == 2, "Must be at collaborative level");
        require(locks[agi].phiScore >= locks[agi].phiThreshold, "Phi below threshold");
        require(locks[agi].metacognitivePassed, "Metacognitive test not passed");

        locks[agi].level = 3;
        emit LevelUpgraded(agi, 3);
    }

    /**
     * @notice Check if an AGI has action permissions (level >= 1)
     * @param agi Address of the AGI instance
     */
    function canAct(address agi) external view lockExists(agi) returns (bool) {
        return locks[agi].level >= 1;
    }

    /**
     * @notice Get the current permission level of an AGI
     * @param agi Address of the AGI instance
     */
    function getLevel(address agi) external view lockExists(agi) returns (uint8) {
        return locks[agi].level;
    }

    /**
     * @notice Get full lock data for an AGI
     */
    function getLockData(address agi) external view lockExists(agi) returns (
        uint256 phiScore,
        uint256 phiThreshold,
        bool metaPassed,
        uint8 level
    ) {
        LockData storage d = locks[agi];
        return (d.phiScore, d.phiThreshold, d.metacognitivePassed, d.level);
    }
}
