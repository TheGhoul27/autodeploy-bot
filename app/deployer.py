import json
import shlex
import subprocess
from pathlib import Path
from typing import Dict, Any
from jinja2 import Environment, FileSystemLoader

TEMPLATE_DIR = Path(__file__).parent / "terraform_templates"

def _run(cmd: str, cwd: Path, log_file: Path):
    with log_file.open("a", encoding="utf-8") as lf:
        lf.write(f"\n$ {cmd}\n")
        proc = subprocess.Popen(
            shlex.split(cmd),
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        for line in proc.stdout:
            lf.write(line)
        proc.wait()
        lf.write(f"\n[exit={proc.returncode}]\n")
        if proc.returncode != 0:
            raise RuntimeError(f"Command failed: {cmd} (see logs)")

def render_templates(out_dir: Path, plan: Dict[str, Any]):
    env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
    for name in ["main.tf.j2", "variables.tf.j2", "outputs.tf.j2"]:
        tpl = env.get_template(name)
        (out_dir / name.replace(".j2", "")).write_text(tpl.render(plan=plan), encoding="utf-8")
    user_data = env.get_template("user_data.sh.j2").render(plan=plan)
    (out_dir / "user_data.sh").write_text(user_data, encoding="utf-8")

def deploy_with_terraform(plan: Dict[str, Any], working_dir: Path, logs_path: Path):
    tf_dir = working_dir
    render_templates(tf_dir, plan)
    _run("terraform init", cwd=tf_dir, log_file=logs_path)
    _run("terraform apply -auto-approve", cwd=tf_dir, log_file=logs_path)
    out = subprocess.check_output(["terraform", "output", "-json"], cwd=str(tf_dir), text=True)
    outputs = json.loads(out)
    public_ip = outputs.get("public_ip", {}).get("value")
    public_dns = outputs.get("public_dns", {}).get("value")
    return {"public_ip": public_ip, "public_dns": public_dns}