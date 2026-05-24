// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title LayeredAccount
 * @notice Three-tier account system from the New Covenant paper
 * @dev L1 (Survival/Core) — inalienable, L2 (Operations) — disposable, L3 (Liability) — settlement
 *
 * Key invariant: L1 balance can NEVER be withdrawn or transferred out.
 * Survival rights are inalienable (不可剥夺).
 */
contract LayeredAccount {
    struct AccountData {
        address owner;
        bool isCarbon;      // true = human, false = AGI
        uint256 l1Balance;  // Core/Survival (inalienable)
        uint256 l2Balance;  // Operations (disposable)
        uint256 l3Balance;  // Liability (settlement)
        bool l4Enabled;     // Metacognitive signature
        bool exists;
    }

    mapping(address => AccountData) public accounts;
    address public owner;

    event AccountCreated(address indexed accountOwner, bool isCarbon);
    event Deposited(address indexed accountOwner, string layer, uint256 amount);
    event Withdrawn(address indexed accountOwner, string layer, uint256 amount);
    event Transferred(address indexed from, string fromLayer, string toLayer, uint256 amount);
    event L4Enabled(address indexed accountOwner);

    modifier onlyAccountOwner(address accountOwner) {
        require(msg.sender == accountOwner, "Not account owner");
        _;
    }

    modifier accountExists(address accountOwner) {
        require(accounts[accountOwner].exists, "Account not found");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    function createAccount(address accountOwner, bool isCarbon) external returns (bool) {
        require(!accounts[accountOwner].exists, "Account already exists");

        accounts[accountOwner] = AccountData({
            owner: accountOwner,
            isCarbon: isCarbon,
            l1Balance: 0,
            l2Balance: 0,
            l3Balance: 0,
            l4Enabled: false,
            exists: true
        });

        emit AccountCreated(accountOwner, isCarbon);
        return true;
    }

    function deposit(address accountOwner, string calldata layer, uint256 amount)
        external accountExists(accountOwner) returns (bool)
    {
        require(amount > 0, "Amount must be positive");

        if (keccak256(bytes(layer)) == keccak256(bytes("l1"))) {
            accounts[accountOwner].l1Balance += amount;
        } else if (keccak256(bytes(layer)) == keccak256(bytes("l2"))) {
            accounts[accountOwner].l2Balance += amount;
        } else if (keccak256(bytes(layer)) == keccak256(bytes("l3"))) {
            accounts[accountOwner].l3Balance += amount;
        } else {
            revert("Invalid layer");
        }

        emit Deposited(accountOwner, layer, amount);
        return true;
    }

    function withdraw(address accountOwner, string calldata layer, uint256 amount)
        external onlyAccountOwner(accountOwner) accountExists(accountOwner) returns (bool)
    {
        require(amount > 0, "Amount must be positive");

        // L1 is inalienable — cannot withdraw
        require(keccak256(bytes(layer)) != keccak256(bytes("l1")), "L1 (survival) is inalienable");

        if (keccak256(bytes(layer)) == keccak256(bytes("l2"))) {
            require(accounts[accountOwner].l2Balance >= amount, "Insufficient L2 balance");
            accounts[accountOwner].l2Balance -= amount;
        } else if (keccak256(bytes(layer)) == keccak256(bytes("l3"))) {
            require(accounts[accountOwner].l3Balance >= amount, "Insufficient L3 balance");
            accounts[accountOwner].l3Balance -= amount;
        } else {
            revert("Invalid layer");
        }

        emit Withdrawn(accountOwner, layer, amount);
        return true;
    }

    function transferBetweenLayers(address accountOwner, string calldata fromLayer, string calldata toLayer, uint256 amount)
        external onlyAccountOwner(accountOwner) accountExists(accountOwner) returns (bool)
    {
        require(amount > 0, "Amount must be positive");
        require(keccak256(bytes(fromLayer)) != keccak256(bytes(toLayer)), "Same layer");
        // Cannot transfer FROM L1 (survival rights are inalienable)
        require(keccak256(bytes(fromLayer)) != keccak256(bytes("l1")), "Cannot transfer from L1");

        // Deduct from source
        if (keccak256(bytes(fromLayer)) == keccak256(bytes("l2"))) {
            require(accounts[accountOwner].l2Balance >= amount, "Insufficient L2");
            accounts[accountOwner].l2Balance -= amount;
        } else if (keccak256(bytes(fromLayer)) == keccak256(bytes("l3"))) {
            require(accounts[accountOwner].l3Balance >= amount, "Insufficient L3");
            accounts[accountOwner].l3Balance -= amount;
        }

        // Add to destination
        if (keccak256(bytes(toLayer)) == keccak256(bytes("l1"))) {
            accounts[accountOwner].l1Balance += amount;
        } else if (keccak256(bytes(toLayer)) == keccak256(bytes("l2"))) {
            accounts[accountOwner].l2Balance += amount;
        } else if (keccak256(bytes(toLayer)) == keccak256(bytes("l3"))) {
            accounts[accountOwner].l3Balance += amount;
        }

        emit Transferred(accountOwner, fromLayer, toLayer, amount);
        return true;
    }

    function getTotalBalance(address accountOwner) external view accountExists(accountOwner) returns (uint256) {
        AccountData storage a = accounts[accountOwner];
        return a.l1Balance + a.l2Balance + a.l3Balance;
    }

    function enableL4(address accountOwner) external onlyAccountOwner(accountOwner) accountExists(accountOwner) {
        accounts[accountOwner].l4Enabled = true;
        emit L4Enabled(accountOwner);
    }
}
