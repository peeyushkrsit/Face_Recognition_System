from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="face_recognition_attendance",
    version="1.0.0",
    description="Face Recognition based Attendance System for ERPNext",
    author="Your Company",
    author_email="support@yourcompany.com",
    packages=find_packages(),
    zip_safe=False,
    include_package_data=True,
    install_requires=[
        "face-recognition",
        "opencv-python",
        "numpy",
        "pillow"
    ]
)
