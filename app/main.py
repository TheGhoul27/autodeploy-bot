import time
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel, Field
from .nlp import parse_prompt
from .repo_analyzer import analyze_repo
from .deployer import deploy_with_terraform

app = FastAPI(title="Autodeploy Bot")

class DeployRequest(BaseModel):
    prompt: str = Field(..., description="Natural language instruction")
    repo_url: str = Field(..., description="HTTPS Git repository URL")
    region: Optional[str] = Field(None, description="Cloud region override")
    instance_type: Optional[str] = Field(None, description="EC2 instance type override")

class DeployResponse(BaseModel):
    status: str
    public_ip: Optional[str] = None
    public_dns: Optional[str] = None
    logs_path: str
    build_dir: str
    plan: dict

@app.post("/deploy", response_model=DeployResponse)
def api_deploy(req: DeployRequest):
    return orchestrate_deploy(
        prompt=req.prompt,
        repo_url=req.repo_url,
        region_override=req.region,
        instance_type_override=req.instance_type,
    )

def orchestrate_deploy(prompt: str, repo_url: str, region_override: Optional[str] = None, instance_type_override: Optional[str] = None):
    ts = time.strftime("%Y%m%d-%H%M%S")
    builds_root = Path("builds")
    builds_root.mkdir(exist_ok=True)
    build_dir = builds_root / ts
    build_dir.mkdir(parents=True, exist_ok=True)
    logs_path = build_dir / "deploy.log"

    # 1) Parse the prompt (rule-based for MVP)
    plan = parse_prompt(prompt)
    if region_override:
        plan["region"] = region_override
    if instance_type_override:
        plan["instance_type"] = instance_type_override
    plan["repo_url"] = repo_url

    # 2) Analyze the repository (framework, start_command, port hints)
    repo_info = analyze_repo(repo_url, build_dir=build_dir)
    plan["repo"] = repo_info

    # 3) Deploy with Terraform (render Jinja templates -> run terraform)
    result = deploy_with_terraform(plan, working_dir=build_dir, logs_path=logs_path)

    response = {
        "status": "ok" if result.get("public_ip") else "unknown",
        "public_ip": result.get("public_ip"),
        "public_dns": result.get("public_dns"),
        "logs_path": str(logs_path),
        "build_dir": str(build_dir),
        "plan": plan,
    }
    return response