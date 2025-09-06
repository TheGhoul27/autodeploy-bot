#!/usr/bin/env bash
set -euo pipefail
conda create -n autodeploy python=3.10 -y
conda activate autodeploy
pip install -r requirements.txt
python cli.py deploy   --prompt "Deploy this Flask app on AWS in us-east-1 on t3.micro"   --repo https://github.com/Arvo-AI/hello_world