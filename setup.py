from setuptools import setup

setup(
    name="file-aging-room",
    version="1.0.0",
    description="Make file metadata fun again!",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="IndraTensei",
    url="https://github.com/IndraTensei/file-aging-room",
    py_modules=["file_aging_room"],
    python_requires=">=3.6",
    entry_points={
        "console_scripts": [
            "file-aging-room=file_aging_room:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Utilities",
    ],
)
