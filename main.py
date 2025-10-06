#!/usr/bin/env python3
"""
Agent Coder - Bootstrap developers for Claude Code with AWS Bedrock AgentCore
"""
import json
import os
import sys
from pathlib import Path
from typing import Optional


def list_toolsets() -> list[str]:
    """List available MCP configuration toolsets."""
    config_dir = Path(__file__).parent / "config"
    toolsets = [d.name for d in config_dir.iterdir() if d.is_dir() and not d.name.startswith('.')]
    return sorted(toolsets)


def get_claude_config_path() -> Path:
    """Get the local Claude Code MCP configuration path."""
    # Use local .claude directory to avoid polluting global config
    project_root = Path(__file__).parent
    claude_dir = project_root / ".claude"
    claude_dir.mkdir(exist_ok=True)
    return claude_dir / "mcp.json"


def load_env_file(env_path: Path) -> dict[str, str]:
    """Load environment variables from config.env file."""
    env_vars = {}
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
    return env_vars


def substitute_variables(config: dict, env_vars: dict[str, str]) -> dict:
    """Recursively substitute ${VAR} placeholders in config."""
    if isinstance(config, dict):
        return {k: substitute_variables(v, env_vars) for k, v in config.items()}
    elif isinstance(config, list):
        return [substitute_variables(item, env_vars) for item in config]
    elif isinstance(config, str):
        for key, value in env_vars.items():
            config = config.replace(f"${{{key}}}", value)
        return config
    return config


def setup_mcp(toolset: Optional[str] = None):
    """Configure MCP server for Claude Code."""
    toolsets = list_toolsets()

    if not toolsets:
        print("❌ No toolset configurations found in config/")
        return 1

    # List available toolsets
    print("📋 Available MCP toolset configurations:")
    for i, ts in enumerate(toolsets, 1):
        print(f"  {i}. {ts}")

    # Select toolset
    if toolset is None:
        choice = input(f"\nSelect toolset (1-{len(toolsets)}) [1]: ").strip() or "1"
        try:
            toolset = toolsets[int(choice) - 1]
        except (ValueError, IndexError):
            print(f"❌ Invalid selection: {choice}")
            return 1

    if toolset not in toolsets:
        print(f"❌ Toolset '{toolset}' not found")
        return 1

    print(f"\n🔧 Configuring MCP with toolset: {toolset}")

    # Load configuration
    config_dir = Path(__file__).parent / "config" / toolset
    template_path = config_dir / "config.env.template"
    env_path = config_dir / "config.env"
    mcp_template_path = config_dir / "mcp-config.json"

    # Create config.env from template if it doesn't exist
    if not env_path.exists() and template_path.exists():
        print(f"📝 Creating {env_path} from template...")
        template_path.read_text().replace("${", "$${")  # Escape for safety
        env_path.write_text(template_path.read_text())
        print(f"⚠️  Please edit {env_path} with your actual values")

    # Load environment variables
    env_vars = load_env_file(env_path)

    # Check for missing required variables
    if not env_vars:
        print(f"❌ No configuration found in {env_path}")
        print(f"   Please copy {template_path} to {env_path} and fill in values")
        return 1

    # Load and substitute MCP config
    with open(mcp_template_path) as f:
        mcp_config = json.load(f)

    resolved_config = substitute_variables(mcp_config, env_vars)

    # Write to local Claude Code config
    claude_config_path = get_claude_config_path()
    with open(claude_config_path, 'w') as f:
        json.dump(resolved_config, f, indent=2)

    print(f"✅ MCP configuration written to {claude_config_path}")
    print(f"\n📍 Using local project configuration (not global)")
    print(f"   To use this config, Claude Code must be run from this directory")

    return 0


def setup_aws():
    """Configure AWS credentials."""
    aws_dir = Path(__file__).parent / ".aws"
    aws_dir.mkdir(exist_ok=True)
    credentials_path = aws_dir / "credentials"

    print("🔐 AWS Credentials Setup\n")

    # Check if credentials already exist
    if credentials_path.exists():
        overwrite = input(f"AWS credentials already exist at {credentials_path}\nOverwrite? (y/N): ").strip().lower()
        if overwrite != 'y':
            print("✅ Using existing AWS credentials")
            return 0

    print("Choose configuration method:")
    print("  1. Use existing ~/.aws/credentials (copy)")
    print("  2. Enter credentials manually")
    print("  3. Skip (configure later)")

    choice = input("\nSelect option (1-3) [1]: ").strip() or "1"

    if choice == "1":
        home_aws = Path.home() / ".aws" / "credentials"
        if home_aws.exists():
            import shutil
            shutil.copy(home_aws, credentials_path)
            print(f"✅ Copied credentials from {home_aws}")
            return 0
        else:
            print(f"❌ No credentials found at {home_aws}")
            print("   Falling back to manual entry...")
            choice = "2"

    if choice == "2":
        print("\nEnter your AWS credentials:")
        access_key = input("AWS Access Key ID: ").strip()
        secret_key = input("AWS Secret Access Key: ").strip()
        region = input("Default region [us-east-1]: ").strip() or "us-east-1"

        if not access_key or not secret_key:
            print("❌ Access key and secret key are required")
            return 1

        credentials_content = f"""[default]
aws_access_key_id = {access_key}
aws_secret_access_key = {secret_key}
region = {region}
"""
        credentials_path.write_text(credentials_content)
        credentials_path.chmod(0o600)  # Secure permissions
        print(f"✅ AWS credentials saved to {credentials_path}")
        return 0

    elif choice == "3":
        print("⏭️  Skipping AWS setup - configure manually in .aws/credentials")
        return 0

    else:
        print(f"❌ Invalid choice: {choice}")
        return 1


def get_agentcore_runtime_id() -> Optional[str]:
    """Try to get AgentCore runtime ID from AWS."""
    try:
        import subprocess
        result = subprocess.run(
            ["agentcore", "list-runtimes"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0 and result.stdout.strip():
            # Parse runtime IDs from output (simplified)
            lines = result.stdout.strip().split('\n')
            for line in lines:
                if 'runtime' in line.lower():
                    # This is a simplified parser - actual format may vary
                    return None  # Let user enter manually for now
        return None
    except Exception:
        return None


def bootstrap():
    """Full bootstrap: AWS + MCP + Agent setup."""
    print("🚀 Bootstrapping Agent Coder Environment\n")
    print("=" * 60)
    print("This will configure:")
    print("  1. AWS credentials for Bedrock access")
    print("  2. MCP server for Claude Code")
    print("  3. AgentCore runtime configuration")
    print("=" * 60)
    print()

    # Step 1: AWS Credentials
    print("Step 1/3: AWS Credentials")
    print("-" * 60)
    if setup_aws() != 0:
        print("\n❌ AWS setup failed - aborting bootstrap")
        return 1
    print()

    # Step 2: MCP Configuration
    print("Step 2/3: MCP Server Configuration")
    print("-" * 60)

    # Auto-detect or prompt for configuration values
    config_dir = Path(__file__).parent / "config" / "default"
    env_path = config_dir / "config.env"
    template_path = config_dir / "config.env.template"

    # Create config.env if it doesn't exist
    if not env_path.exists():
        print(f"📝 Creating configuration file from template...")
        env_path.write_text(template_path.read_text())

    # Load existing values
    env_vars = load_env_file(env_path)

    # Prompt for missing values
    print("\nEnter configuration values (press Enter to keep existing):")

    region = input(f"AWS Region [{env_vars.get('AWS_REGION', 'us-east-1')}]: ").strip()
    if region:
        env_vars['AWS_REGION'] = region
    elif 'AWS_REGION' not in env_vars:
        env_vars['AWS_REGION'] = 'us-east-1'

    profile = input(f"AWS Profile [{env_vars.get('AWS_PROFILE', 'default')}]: ").strip()
    if profile:
        env_vars['AWS_PROFILE'] = profile
    elif 'AWS_PROFILE' not in env_vars:
        env_vars['AWS_PROFILE'] = 'default'

    # Try to get runtime ID
    current_runtime = env_vars.get('AGENTCORE_RUNTIME_ID', '')
    print(f"\nTo get your AgentCore Runtime ID, run: agentcore list-runtimes")
    runtime_id = input(f"AgentCore Runtime ID [{current_runtime}]: ").strip()
    if runtime_id:
        env_vars['AGENTCORE_RUNTIME_ID'] = runtime_id
    elif not current_runtime:
        print("⚠️  Warning: No runtime ID provided. You can add it later to config/default/config.env")
        env_vars['AGENTCORE_RUNTIME_ID'] = ''

    # Write config.env
    config_lines = []
    config_lines.append("# AWS Configuration")
    config_lines.append(f"AWS_REGION={env_vars['AWS_REGION']}")
    config_lines.append(f"AWS_PROFILE={env_vars['AWS_PROFILE']}")
    config_lines.append("")
    config_lines.append("# AgentCore Runtime ID (obtain from: agentcore list-runtimes)")
    config_lines.append(f"AGENTCORE_RUNTIME_ID={env_vars['AGENTCORE_RUNTIME_ID']}")
    config_lines.append("")

    env_path.write_text('\n'.join(config_lines))
    print(f"✅ Configuration saved to {env_path}")

    # Apply MCP configuration
    print("\nApplying MCP configuration...")
    if setup_mcp("default") != 0:
        print("\n❌ MCP setup failed - aborting bootstrap")
        return 1
    print()

    # Step 3: Agent Setup
    print("Step 3/3: Agent Configuration")
    print("-" * 60)
    print("To deploy the sample work-stream agent, run:")
    print("  1. agentcore configure --entrypoint main.py")
    print("  2. agentcore launch")
    print("  3. agentcore invoke")
    print()

    print("=" * 60)
    print("✅ Bootstrap Complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("  • Claude Code will use the local .claude/mcp.json configuration")
    print("  • Deploy your agent with: agentcore configure && agentcore launch")
    print("  • Credentials are stored locally and gitignored")
    print()

    return 0


def main():
    """Main entry point."""
    if len(sys.argv) > 1 and sys.argv[1] == "setup-mcp":
        toolset = sys.argv[2] if len(sys.argv) > 2 else None
        return setup_mcp(toolset)
    elif len(sys.argv) > 1 and sys.argv[1] == "bootstrap":
        return bootstrap()
    else:
        print("Hello from agent-coder!")
        print("\nCommands:")
        print("  uv run python main.py bootstrap   - Full setup")
        print("  uv run python main.py setup-mcp   - Configure MCP server")
        return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
