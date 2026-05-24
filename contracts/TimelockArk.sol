// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "./CarbonSiliconEntropy.sol";
import "./LayeredAccount.sol";
import "./PersonalityLock.sol";
import "./HumanVeto.sol";
import "./TimeLockOracle.sol";

/**
 * @title TimelockArk
 * @notice The Ark of Covenant — aggregation contract connecting all subsystems
 * @dev Implements the full carbon-silicon covenant system from the three papers
 *
 * This contract serves as the central hub for the Timelock Ark system,
 * connecting:
 *   - CarbonSiliconEntropy (M75: E↔S exchange)
 *   - LayeredAccount (L1/L2/L3 account tiers)
 *   - PersonalityLock (Φ value threshold + metacognitive test)
 *   - HumanVeto (M102: emergency human override)
 *   - TimeLockOracle (VDF-based time consensus)
 */
contract TimelockArk {
    CarbonSiliconEntropy public csContract;
    LayeredAccount public accountSystem;
    PersonalityLock public personalityLock;
    HumanVeto public vetoSystem;
    TimeLockOracle public timeOracle;

    address public owner;
    uint256 public deployedAt;

    struct SystemStats {
        uint256 contractCount;
        uint256 accountCount;
        uint256 lockCount;
        uint256 vetoCount;
        uint256 proofCount;
        bool operational;
    }

    event SystemDeployed(
        address csContract,
        address accountSystem,
        address personalityLock,
        address vetoSystem,
        address timeOracle
    );

    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    /**
     * @notice Deploy the full Timelock Ark system with all sub-contracts
     */
    function deployFullSystem() external onlyOwner returns (bool) {
        require(address(csContract) == address(0), "System already deployed");

        csContract = new CarbonSiliconEntropy();
        accountSystem = new LayeredAccount();
        personalityLock = new PersonalityLock();
        vetoSystem = new HumanVeto();
        timeOracle = new TimeLockOracle();

        deployedAt = block.timestamp;

        emit SystemDeployed(
            address(csContract),
            address(accountSystem),
            address(personalityLock),
            address(vetoSystem),
            address(timeOracle)
        );

        return true;
    }

    /**
     * @notice Get the current system status overview
     */
    function getSystemStatus() external view returns (SystemStats memory) {
        return SystemStats({
            contractCount: csContract.contractCount(),
            accountCount: 0, // LayeredAccount doesn't expose count in current impl
            lockCount: 0,    // PersonalityLock doesn't expose count in current impl
            vetoCount: vetoSystem.vetoCount(),
            proofCount: timeOracle.proofCount(),
            operational: address(csContract) != address(0)
        });
    }

    /**
     * @notice Check if an AGI is allowed to act (not vetoed + personality unlocked)
     * @param agi Address of the AGI instance
     */
    function canAgIAct(address agi) external view returns (bool) {
        // Must not be vetoed
        if (vetoSystem.isVetoed(agi)) {
            return false;
        }
        // Must have at least guardian-level personality
        if (!personalityLock.canAct(agi)) {
            return false;
        }
        return true;
    }

    /**
     * @notice Get all sub-contract addresses
     */
    function getContractAddresses() external view returns (
        address cs,
        address accounts,
        address locks,
        address vetoes,
        address oracle
    ) {
        return (
            address(csContract),
            address(accountSystem),
            address(personalityLock),
            address(vetoSystem),
            address(timeOracle)
        );
    }

    /**
     * @notice Check if the system has been deployed
     */
    function isDeployed() external view returns (bool) {
        return address(csContract) != address(0);
    }
}
