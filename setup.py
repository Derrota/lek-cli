from setuptools import setup, find_packages

setup(
    name="lek-cli",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "requests>=2.28.0",
        "rich>=13.0.0",
        "click>=8.0.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "lek=lek.cli:main",
        ],
    },
    author="Lek",
    author_email="lek@flamengo.com",
    description="CLI unificada para automações do Lek",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/Derrota/lek-cli",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
)
