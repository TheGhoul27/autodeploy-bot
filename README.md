# Autodeploy Bot — Minimal MVP (AWS + Terraform)

This is a working **MVP** for the Arvo "Autodeployment Chat System". It takes a **natural language prompt** and a **Git repository URL**, infers how to deploy the app, **provisions AWS** with **Terraform**, and runs the app on an **EC2** instance with minimal intervention.

> MVP scope: AWS EC2 (Ubuntu) via Terraform + cloud-init `user_data` that clones the repo and runs the app. Frameworks covered in the bootstrap: Python (Flask/Django/FastAPI), Node.js, or Dockerfile-based apps. The script attempts to set `PORT=80` and bind the app to `0.0.0.0` so it's reachable via the instance public IP.

## Quick Start

### 0) Prereqs
- Terraform installed (`terraform -version`)
- AWS credentials configured locally (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and `AWS_DEFAULT_REGION` or `~/.aws/credentials`)
- Python 3.10+

### 1) Install Python deps
```bash
pip install -r requirements.txt
```

### 2) CLI: Deploy an app
```bash
python cli.py deploy   --prompt "Deploy this Flask app on AWS in us-east-1"   --repo https://github.com/Arvo-AI/hello_world
```
The CLI will:
1. Parse the prompt to infer provider/region and hints.
2. Analyze the repo (basic heuristics).
3. Render Terraform + `user_data` (cloud-init) to provision and run.
4. Run `terraform init && terraform apply -auto-approve`.
5. Emit logs and print the public IP for access.

> By default, it deploys to `t3.micro` in `us-east-1`. You can override with `--region` / `--instance-type`.

### 3) API server (optional)
```bash
uvicorn app.main:app --reload
```
Then POST JSON to `http://127.0.0.1:8000/deploy` with:
```json
{
  "prompt": "Deploy this Node app on AWS",
  "repo_url": "https://github.com/Arvo-AI/hello_world"
}
```

## Project Layout

```
autodeploy-bot/
├─ app/
│  ├─ main.py                # FastAPI API
│  ├─ nlp.py                 # Prompt parser (rule-based + regex)
│  ├─ repo_analyzer.py       # Detects framework, start command, port
│  ├─ deployer.py            # Renders TF + runs Terraform
│  └─ terraform_templates/
│     ├─ main.tf.j2
│     ├─ variables.tf.j2
│     ├─ outputs.tf.j2
│     └─ user_data.sh.j2     # Cloud-init: clones, installs, runs
├─ cli.py                    # Typer CLI
├─ requirements.txt
├─ README.md
└─ .gitignore
```

## Clean up

To destroy resources for a previous deployment (from the `builds/<timestamp>` folder printed in logs):

```bash
cd builds/<timestamp>
terraform destroy -auto-approve
```

> Note: Each deployment runs in an isolated `builds/<timestamp>` folder, preserving logs and state.

## Notes / Limitations

- This is an MVP focused on EC2. It picks generic defaults and tries best-effort fixes (e.g., replacing `localhost`, forcing `PORT=80`).
- If your app only listens on a custom port, the script attempts to expose it at 80 via environment variables or reverse-proxy fallback.
- You can extend the decision engine to target ECS Fargate, Lambda, or Kubernetes by adding new Terraform templates and branching in `deployer.py`.

## Security

- No inbound SSH is opened by default. You can enable it by setting `open_ssh=True` in the code or adding the rule to the template (for debugging).

## License
MIT