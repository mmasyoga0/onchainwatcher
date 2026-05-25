"""Setup for OnchainWatcher."""

from setuptools import setup, find_packages

setup(
    name="onchainwatcher",
    version="1.0.0",
    description="AI-powered multi-chain token analysis agent system",
    author="OxNolan",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "click>=8.1.0",
        "rich>=13.0.0",
        "requests>=2.31.0",
        "pyyaml>=6.0",
        "fastapi>=0.104.0",
        "uvicorn>=0.24.0",
        "web3>=7.0.0",
    ],
    entry_points={
        "console_scripts": [
            "onchainwatcher=src.cli:cli",
        ],
    },
)
