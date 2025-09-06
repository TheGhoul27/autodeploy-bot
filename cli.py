import typer
from rich import print
from app.main import orchestrate_deploy

app = typer.Typer(help="Autodeploy Bot CLI")

@app.command()
def deploy(
    prompt: str = typer.Option(..., help="Natural language request, e.g., 'Deploy this Flask app on AWS in us-east-1'"),
    repo: str = typer.Option(..., help="Git repository URL (public)"),
    region: str = typer.Option(None, help="Cloud region override (e.g., us-east-1)"),
    instance_type: str = typer.Option(None, help="EC2 instance type override, e.g., t3.micro"),
):
    """Run a complete deploy from the CLI."""
    result = orchestrate_deploy(
        prompt=prompt,
        repo_url=repo,
        region_override=region,
        instance_type_override=instance_type,
    )
    print(result)

if __name__ == '__main__':
    app()