"""Configuration management for Timelock Ark backend."""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration class."""

    # Flask
    SECRET_KEY = os.environ.get("SECRET_KEY", "timelock-ark-dev-secret-key-change-in-production")

    # SQLAlchemy
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///timelock_ark.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = os.environ.get("SQL_ECHO", "false").lower() == "true"

    # CORS
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")

    # Blockchain (Hardhat local node)
    HARDHAT_URL = os.environ.get("HARDHAT_URL", "http://127.0.0.1:8545")
    HARDHAT_PRIVATE_KEY = os.environ.get(
        "HARDHAT_PRIVATE_KEY",
        "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",
    )

    # VDF Parameters (MVP: smaller values for faster testing)
    VDF_RSA_BITS = int(os.environ.get("VDF_RSA_BITS", "2048"))
    VDF_DIFFICULTY_DEFAULT = int(os.environ.get("VDF_DIFFICULTY_DEFAULT", "1000"))

    # Encryption
    AES_KEY_SIZE = 32  # 256 bits
    AES_NONCE_SIZE = 12  # 96 bits for GCM
    PBKDF2_ITERATIONS = int(os.environ.get("PBKDF2_ITERATIONS", "100000"))

    # Logging
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")

    # Sandbox
    SANDBOX_DEFAULT_CPU_QUOTA = float(os.environ.get("SANDBOX_DEFAULT_CPU_QUOTA", "80"))
    SANDBOX_DEFAULT_MEM_QUOTA = float(os.environ.get("SANDBOX_DEFAULT_MEM_QUOTA", "80"))
    SANDBOX_DEFAULT_NET_QUOTA = float(os.environ.get("SANDBOX_DEFAULT_NET_QUOTA", "50"))
    SANDBOX_DEFAULT_IO_QUOTA = float(os.environ.get("SANDBOX_DEFAULT_IO_QUOTA", "60"))
