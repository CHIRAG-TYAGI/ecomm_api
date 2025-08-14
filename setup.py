from setuptools import setup, find_packages

setup(
    name="ecommerce-api",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.68.0",
        "uvicorn>=0.15.0",
        "pydantic>=2.0.0",
    ],
    extras_require={
        "test": [
            "pytest>=6.2.5",
            "httpx>=0.24.0",
            "pytest-asyncio>=0.15.1",
        ],
    },
)
