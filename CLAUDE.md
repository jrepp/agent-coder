# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

This project bootstraps developers to use Claude Code with AWS Bedrock AgentCore. It automates:
- AWS credential configuration
- AgentCore MCP server setup
- Agent definition and deployment

Goal: Single-command setup for developers to get productive with Claude Code on Bedrock.

## Core Requirements

**CRITICAL: Never include AWS credentials, API keys, or secrets in code or commits. All credentials must be externalized.**

The `.aws/credentials` file is gitignored and must remain so.

## Architecture

### Bootstrap Flow
1. Configure AWS credentials (automated via script)
2. Install and configure AgentCore MCP server
3. Deploy sample work-stream agent
4. Verify end-to-end functionality

### Work-Stream Agent
A reference agent implementation that manages developer work streams:

**Data Model:**
- Projects identified by simple string keys
- Each project maintains 3 artifacts as markdown:
  - `TODO.md` - Task list
  - `STATUS.md` - Current state
  - `PROMPT.md` - Context/requirements

**Operations:**
- List all projects
- Retrieve project for local action
- Summarize/compact projects into data-driven summaries (no marketing language like "production-ready")

## Development Commands

### Environment Setup
```bash
# Install dependencies
uv sync

# Run the bootstrap script (single command setup)
python main.py
```

### AgentCore Commands
```bash
# Configure agent
agentcore configure --entrypoint main.py

# Deploy agent (uses CodeBuild)
agentcore launch

# Deploy locally for development
agentcore launch --local

# Test deployed agent
agentcore invoke
```

### Testing
```bash
# Run tests (when implemented)
uv run pytest

# Run single test
uv run pytest tests/test_specific.py::test_name
```

## Project Structure

- `main.py` - Bootstrap entry point and agent implementation
- `README.md` - Step-by-step getting started (concise)
- `docs/` - Supporting documentation (detailed guides)
- `.aws/` - AWS credentials (gitignored, never commit)
- `pyproject.toml` - Dependencies managed via uv

## Documentation Strategy

**README.md**: Clean, step-by-step instructions (not too long)
**docs/**: Detailed guides linked from README:
- AWS setup guide
- MCP server configuration
- Agent deployment guide
- Work-stream agent usage

## Key Dependencies

- `bedrock-agentcore-starter-toolkit>=0.1.19` - CLI for deploying to AgentCore
- Python 3.13+ required
- `uv` for dependency management

## Implementation Notes

- Use uv for all Python package management
- AWS credentials configured in `.aws/credentials` (never version controlled)
- Agent works with LangGraph, CrewAI, LlamaIndex, or custom frameworks
- CodeBuild handles container builds (no local Docker required unless using `--local`)

## Git Commit Best Practices

**Format**: `<action> <subject>` on first line, blank line, optional body

**Actions**: add, implement, update, fix, refactor, remove, document

**Structure**:
```
<Action> <concise subject without period>

<Optional: 1-2 sentence body explaining why>

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude <noreply@anthropic.com>
```

**Examples**:
- `Add MCP configuration toolset system`
- `Implement bootstrap workflow with AWS setup`
- `Fix credential file permissions`
- `Update README with security warnings`

**Rules**:
- Capitalize first word
- No period at end of subject
- Subject under 50 chars when possible
- Body wrapped at 72 chars
- Focus on what/why, not how
- Separate logical changes into distinct commits
