import { ethers } from "hardhat";

async function main() {
  const [deployer] = await ethers.getSigners();
  console.log("Deploying contracts with account:", deployer.address);
  console.log("Account balance:", ethers.formatEther(await ethers.provider.getBalance(deployer.address)));

  // Deploy TimelockArk (which deploys all sub-contracts)
  console.log("\n--- Deploying TimelockArk (Full System) ---");
  const TimelockArk = await ethers.getContractFactory("TimelockArk");
  const ark = await TimelockArk.deploy();
  await ark.waitForDeployment();
  const arkAddress = await ark.getAddress();
  console.log("TimelockArk deployed to:", arkAddress);

  // Deploy the full system
  console.log("\n--- Deploying Sub-Systems ---");
  const tx = await ark.deployFullSystem();
  await tx.wait();
  console.log("Full system deployed!");

  // Get sub-contract addresses
  const [csAddr, accountAddr, lockAddr, vetoAddr, oracleAddr] = await ark.getContractAddresses();
  console.log("\n--- Sub-Contract Addresses ---");
  console.log("CarbonSiliconEntropy:", csAddr);
  console.log("LayeredAccount:", accountAddr);
  console.log("PersonalityLock:", lockAddr);
  console.log("HumanVeto:", vetoAddr);
  console.log("TimeLockOracle:", oracleAddr);

  // Verify system status
  const stats = await ark.getSystemStatus();
  console.log("\n--- System Status ---");
  console.log("Operational:", stats.operational);
  console.log("Contract Count:", stats.contractCount.toString());
  console.log("Veto Count:", stats.vetoCount.toString());
  console.log("Proof Count:", stats.proofCount.toString());
  console.log("Deployed At:", new Date(Number(stats.deployedAt) * 1000).toISOString());

  console.log("\n=== Deployment Complete ===");
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
