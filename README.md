# Agent Coder

Bootstrap developers for Claude Code with AWS Bedrock AgentCore in minutes.

## Quick Start

```bash
# 1. Clone and enter directory
git clone <repository-url>
cd agent-coder

# 2. Run bootstrap (sets up everything)
uv run bootstrap
```

That's it! The bootstrap handles AWS credentials, MCP server configuration, and agent deployment.

## What Gets Configured

- **AWS Credentials**: Interactive setup for Bedrock access
- **MCP Server**: Local Claude Code configuration with AgentCore tools
- **Work-Stream Agent**: Sample agent for managing developer workflows

## Step-by-Step Setup

If you prefer manual control:

### 1. Install Dependencies

```bash
uv sync
```

### 2. Configure AWS

```bash
# Option A: Use existing AWS credentials
cp ~/.aws/credentials .aws/credentials

# Option B: Manual configuration
# Edit .aws/credentials with your AWS access keys
```

### 3. Configure MCP Server

```bash
# Interactive selection of toolset
uv run setup-mcp

# Or specify toolset directly
uv run setup-mcp default
```

This will:
- List available MCP configurations
- Create `config/<toolset>/config.env` from template
- Prompt for required values (AWS region, profile, runtime ID)
- Generate `.claude/mcp.json` with your settings

### 4. Deploy Sample Agent

```bash
# Configure agent
agentcore configure --entrypoint main.py

# Deploy to AWS
agentcore launch

# Test it
agentcore invoke
```

## Configuration Toolsets

MCP configurations are organized in `config/` directory:

- `default/` - Basic AgentCore MCP server setup
- Add custom toolsets for different environments

Each toolset contains:
- `mcp-config.json` - MCP server configuration template
- `config.env.template` - Environment variable template (committed)
- `config.env` - Your actual values (**gitignored, never commit**)

See [config/README.md](config/README.md) for details.

## Work-Stream Agent

The included sample agent manages development work streams:

**Features:**
- Manage projects by simple string keys
- Each project maintains: `TODO.md`, `STATUS.md`, `PROMPT.md`
- List, retrieve, and summarize projects

**Usage:**
```bash
# After deployment
agentcore invoke --payload '{"action": "list"}'
agentcore invoke --payload '{"action": "get", "project": "my-feature"}'
```

## Development Commands

```bash
# Full bootstrap
uv run bootstrap

# Configure MCP only
uv run setup-mcp

# Deploy agent locally (for development)
agentcore launch --local

# Run tests
uv run pytest
```

## Security

**Never commit credentials or secrets!**

Protected files (all in `.gitignore`):
- `.aws/credentials` - AWS access keys
- `config/**/config.env` - Actual configuration values
- `.claude/mcp.json` - Resolved MCP config with credentials

Only commit templates (`.template` files).

## Documentation

- [MCP Configuration Guide](config/README.md) - Toolset setup details
- [docs/](docs/) - Additional guides (coming soon)

## Requirements

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) package manager
- AWS account with Bedrock access

## Support

For issues or questions, please see the project repository.
