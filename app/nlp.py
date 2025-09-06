import re

DEFAULTS = {
    "provider": "aws",
    "region": "us-east-1",
    "deploy_type": "vm",  # vm | container | serverless | k8s (MVP uses vm)
    "instance_type": "t3.micro",
}

def parse_prompt(prompt: str) -> dict:
    p = prompt.lower()
    plan = dict(DEFAULTS)

    # Provider (MVP implements AWS; others are placeholders)
    if "gcp" in p or "google" in p:
        plan["provider"] = "gcp"
    elif "azure" in p:
        plan["provider"] = "azure"
    else:
        plan["provider"] = "aws"

    # Region
    m = re.search(r"\b(us-(east|west)-\d|eu-(central|west|north)-\d|ap-(south|southeast|northeast)-\d)\b", p)
    if m:
        plan["region"] = m.group(0)

    # Deploy type hints
    if any(k in p for k in ["kubernetes", "k8s"]):
        plan["deploy_type"] = "k8s"
    elif any(k in p for k in ["serverless", "lambda"]):
        plan["deploy_type"] = "serverless"
    elif any(k in p for k in ["container", "ecs", "fargate", "docker"]):
        plan["deploy_type"] = "container"
    else:
        plan["deploy_type"] = "vm"

    # Instance type hint
    m2 = re.search(r"\b(t3\.\w+|t2\.\w+|t4g\.\w+|m5\.\w+|c6g\.\w+)\b", p)
    if m2:
        plan["instance_type"] = m2.group(0)

    return plan