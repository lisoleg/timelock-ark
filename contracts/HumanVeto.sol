// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title HumanVeto
 * @notice Human veto power (M102) — emergency override for AGI outputs
 * @dev Implements the human veto mechanism from the Ark Covenant paper
 *
 * Core principle: Human guardians retain emergency veto power over
 * any AGI output or action. This right is inalienable and cannot
 * be transferred to AGI instances.
 */
contract HumanVeto {
    struct VetoRecord {
        uint256 id;
        address vetoer;
        address target;
        string reason;
        uint256 timestamp;
        bool isActive;
    }

    mapping(uint256 => VetoRecord) public vetoes;
    mapping(address => bool) public isVetoer;
    mapping(address => uint256[]) public targetVetoIds;

    uint256 public vetoCount;
    address public owner;

    event VetoExecuted(uint256 indexed vetoId, address indexed vetoer, address indexed target, string reason);
    event VetoRevoked(uint256 indexed vetoId);
    event VetoerAdded(address indexed vetoer);
    event VetoerRemoved(address indexed vetoer);
    event BatchVetoExecuted(address indexed vetoer, address[] targets, string reason);

    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }

    modifier onlyVetoer() {
        require(isVetoer[msg.sender], "Not a vetoer");
        _;
    }

    constructor() {
        owner = msg.sender;
        isVetoer[msg.sender] = true;
        emit VetoerAdded(msg.sender);
    }

    /**
     * @notice Add a new vetoer (human guardian)
     * @param vetoer Address to grant veto power
     */
    function addVetoer(address vetoer) external onlyOwner {
        require(!isVetoer[vetoer], "Already a vetoer");
        require(vetoer != address(0), "Invalid address");

        isVetoer[vetoer] = true;
        emit VetoerAdded(vetoer);
    }

    /**
     * @notice Remove a vetoer
     * @param vetoer Address to revoke veto power from
     */
    function removeVetoer(address vetoer) external onlyOwner {
        require(isVetoer[vetoer], "Not a vetoer");
        require(vetoer != owner, "Cannot remove owner veto power");

        isVetoer[vetoer] = false;
        emit VetoerRemoved(vetoer);
    }

    /**
     * @notice Emergency veto an AGI output/action
     * @param target Address of the AGI being vetoed
     * @param reason Human-readable reason for the veto
     */
    function veto(address target, string calldata reason) external onlyVetoer returns (uint256) {
        require(target != address(0), "Invalid target");

        uint256 vetoId = ++vetoCount;

        vetoes[vetoId] = VetoRecord({
            id: vetoId,
            vetoer: msg.sender,
            target: target,
            reason: reason,
            timestamp: block.timestamp,
            isActive: true
        });

        targetVetoIds[target].push(vetoId);

        emit VetoExecuted(vetoId, msg.sender, target, reason);
        return vetoId;
    }

    /**
     * @notice Batch veto multiple AGI instances
     * @param targets Array of AGI addresses to veto
     * @param reason Human-readable reason for the batch veto
     */
    function batchVeto(address[] calldata targets, string calldata reason) external onlyVetoer {
        require(targets.length > 0, "Empty targets");
        require(targets.length <= 50, "Too many targets at once");

        for (uint256 i = 0; i < targets.length; i++) {
            require(targets[i] != address(0), "Invalid target in batch");

            uint256 vetoId = ++vetoCount;

            vetoes[vetoId] = VetoRecord({
                id: vetoId,
                vetoer: msg.sender,
                target: targets[i],
                reason: reason,
                timestamp: block.timestamp,
                isActive: true
            });

            targetVetoIds[targets[i]].push(vetoId);

            emit VetoExecuted(vetoId, msg.sender, targets[i], reason);
        }

        emit BatchVetoExecuted(msg.sender, targets, reason);
    }

    /**
     * @notice Revoke a previously issued veto
     * @param vetoId ID of the veto to revoke
     */
    function revokeVeto(uint256 vetoId) external onlyOwner {
        require(vetoes[vetoId].isActive, "Veto not active or not found");

        vetoes[vetoId].isActive = false;
        emit VetoRevoked(vetoId);
    }

    /**
     * @notice Check if an AGI is currently vetoed
     * @param target Address to check
     */
    function isVetoed(address target) external view returns (bool) {
        uint256[] storage ids = targetVetoIds[target];
        for (uint256 i = ids.length; i > 0; i--) {
            if (vetoes[ids[i - 1]].isActive) {
                return true;
            }
        }
        return false;
    }

    /**
     * @notice Get all active vetoes
     */
    function getActiveVetoes() external view returns (VetoRecord[] memory) {
        // Count active vetoes first
        uint256 activeCount = 0;
        for (uint256 i = 1; i <= vetoCount; i++) {
            if (vetoes[i].isActive) {
                activeCount++;
            }
        }

        VetoRecord[] memory active = new VetoRecord[](activeCount);
        uint256 idx = 0;
        for (uint256 i = 1; i <= vetoCount; i++) {
            if (vetoes[i].isActive) {
                active[idx] = vetoes[i];
                idx++;
            }
        }

        return active;
    }

    /**
     * @notice Get veto history for a specific target
     */
    function getTargetVetoes(address target) external view returns (VetoRecord[] memory) {
        uint256[] storage ids = targetVetoIds[target];
        VetoRecord[] memory result = new VetoRecord[](ids.length);

        for (uint256 i = 0; i < ids.length; i++) {
            result[i] = vetoes[ids[i]];
        }

        return result;
    }
}
