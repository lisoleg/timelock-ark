// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title ICarbonSiliconEntropy
 * @notice Interface for Carbon-Silicon Entropy Contract (M75)
 * @dev E_human <-> S_AGI exchange with Pareto improvement guarantee
 */
interface ICarbonSiliconEntropy {
    struct ExchangeRecord {
        uint256 energyAmount;    // E provided by human
        uint256 entropyAmount;   // S (negentropy) provided by AGI
        int256 humanUtilityDelta;
        int256 agiUtilityDelta;
        bool isParetoImprovement;
        uint256 timestamp;
    }

    event ContractDeployed(string name, address human, address agi);
    event ExchangeExecuted(uint256 indexed exchangeId, uint256 energy, uint256 entropy, bool pareto);
    event ExchangeRejected(uint256 indexed exchangeId, string reason);
    event ContractSuspended(string reason);
    event ContractResumed();

    function deploy(string calldata name, address agi) external returns (uint256);
    function executeExchange(uint256 contractId, uint256 energyAmount, uint256 entropyAmount, int256 humanDelta, int256 agiDelta) external returns (uint256);
    function verifyPareto(uint256 contractId) external view returns (bool);
    function getExchangeCount(uint256 contractId) external view returns (uint256);
    function getContractStatus(uint256 contractId) external view returns (string memory);
}
