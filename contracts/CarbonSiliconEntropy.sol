// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "./ICarbonSiliconEntropy.sol";

/**
 * @title CarbonSiliconEntropy
 * @notice Carbon-Silicon Entropy Contract — E <-> S exchange with Pareto guarantee
 * @dev Implements M75 from the Ark Covenant paper
 *
 * Core invariant: Every exchange must be a Pareto improvement.
 * Neither party (human nor AGI) can be made worse off by any exchange.
 */
contract CarbonSiliconEntropy is ICarbonSiliconEntropy {
    struct ContractData {
        string name;
        address human;
        address agi;
        int256 humanUtility;
        int256 agiUtility;
        int256 lastHumanUtility;
        int256 lastAgiUtility;
        uint256 energyBalance;
        uint256 entropyBalance;
        uint256 exchangeCount;
        string status; // "active" / "suspended" / "completed"
    }

    mapping(uint256 => ContractData) public contracts;
    mapping(uint256 => mapping(uint256 => ExchangeRecord)) public exchanges;
    uint256 public contractCount;

    address public owner;

    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }

    modifier onlyHuman(uint256 contractId) {
        require(msg.sender == contracts[contractId].human, "Not human party");
        _;
    }

    modifier contractActive(uint256 contractId) {
        require(
            keccak256(bytes(contracts[contractId].status)) == keccak256(bytes("active")),
            "Contract not active"
        );
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    function deploy(string calldata name, address agi) external returns (uint256) {
        uint256 contractId = ++contractCount;

        contracts[contractId] = ContractData({
            name: name,
            human: msg.sender,
            agi: agi,
            humanUtility: 100,
            agiUtility: 100,
            lastHumanUtility: 100,
            lastAgiUtility: 100,
            energyBalance: 100,
            entropyBalance: 100,
            exchangeCount: 0,
            status: "active"
        });

        emit ContractDeployed(name, msg.sender, agi);
        return contractId;
    }

    function executeExchange(
        uint256 contractId,
        uint256 energyAmount,
        uint256 entropyAmount,
        int256 humanDelta,
        int256 agiDelta
    ) external contractActive(contractId) returns (uint256) {
        ContractData storage c = contracts[contractId];

        int256 newHumanUtility = c.humanUtility + humanDelta;
        int256 newAgiUtility = c.agiUtility + agiDelta;

        // Pareto verification: both parties must not be worse off
        bool isPareto = (newHumanUtility >= c.lastHumanUtility) && (newAgiUtility >= c.lastAgiUtility);

        uint256 exchangeId = ++c.exchangeCount;

        if (isPareto) {
            c.humanUtility = newHumanUtility;
            c.agiUtility = newAgiUtility;
            c.lastHumanUtility = newHumanUtility;
            c.lastAgiUtility = newAgiUtility;
            c.energyBalance += energyAmount;
            c.entropyBalance += entropyAmount;

            exchanges[contractId][exchangeId] = ExchangeRecord({
                energyAmount: energyAmount,
                entropyAmount: entropyAmount,
                humanUtilityDelta: humanDelta,
                agiUtilityDelta: agiDelta,
                isParetoImprovement: true,
                timestamp: block.timestamp
            });

            emit ExchangeExecuted(exchangeId, energyAmount, entropyAmount, true);
        } else {
            exchanges[contractId][exchangeId] = ExchangeRecord({
                energyAmount: 0,
                entropyAmount: 0,
                humanUtilityDelta: humanDelta,
                agiUtilityDelta: agiDelta,
                isParetoImprovement: false,
                timestamp: block.timestamp
            });

            emit ExchangeRejected(exchangeId, "Pareto improvement violated");
        }

        return exchangeId;
    }

    function verifyPareto(uint256 contractId) external view returns (bool) {
        ContractData storage c = contracts[contractId];
        return (c.humanUtility >= c.lastHumanUtility) && (c.agiUtility >= c.lastAgiUtility);
    }

    function getExchangeCount(uint256 contractId) external view returns (uint256) {
        return contracts[contractId].exchangeCount;
    }

    function getContractStatus(uint256 contractId) external view returns (string memory) {
        return contracts[contractId].status;
    }

    function suspendContract(uint256 contractId, string calldata reason) external onlyHuman(contractId) {
        contracts[contractId].status = "suspended";
        emit ContractSuspended(reason);
    }

    function resumeContract(uint256 contractId) external onlyHuman(contractId) {
        contracts[contractId].status = "active";
        emit ContractResumed();
    }
}
