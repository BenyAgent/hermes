from setuptools import setup, find_packages

setup(
    name="hermes-cli",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "click>=8.0.0",
    ],
    entry_points={
        "console_scripts": [
            "hermes=hermes:main",
        ],
    },
    author="BenyAgent",
    description="Hermes CLI - BenyAI 天团调度核心",
    python_requires=">=3.7",
)
