# MCP Configuration Toolsets

This directory contains MCP server configuration profiles for different development scenarios.

## Directory Structure

Each subdirectory represents a toolset configuration:
- `default/` - Basic AgentCore MCP server setup
- Add more toolsets as needed (e.g., `development/`, `production/`, `custom/`)

## Configuration Files

Each toolset directory contains:
- `mcp-config.json` - MCP server configuration with template variables
- `config.env.template` - Template for environment variables (commit this)
- `config.env` - Actual values (gitignored, never commit)

## Usage

```bash
# List available toolset configurations
uv run setup-mcp

# Select a toolset interactively
uv run setup-mcp

# Or specify directly
uv run setup-mcp --toolset default
```

## How It Works

1. Choose a toolset configuration
2. Script copies `config.env.template` to `config.env` (if not exists)
3. Prompts for missing environment variables
4. Substitutes variables in `mcp-config.json`
5. Writes to local Claude Code config (`.claude/mcp.json` or OS-specific location)

## Local vs Global Configuration

Claude Code supports local project configuration:
- **Local**: `.claude/mcp.json` in project root (gitignored)
- **Global**: OS-specific location (macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`)

This project uses local configuration to avoid polluting global settings and to keep credentials project-specific.

## Security

**NEVER commit:**
- `config.env` files with actual values
- `.claude/mcp.json` with resolved credentials
- Any files containing AWS keys, tokens, or secrets

All sensitive files are in `.gitignore`.
