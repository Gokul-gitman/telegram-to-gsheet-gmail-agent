# Project: s8code - Reasoning-Driven AI Agent Framework

## Overview

`s8code` is a modular, reasoning-driven AI agent framework designed to solve complex tasks step-by-step by leveraging external tools and semantic memory. The agent, named **Cortex-R**, utilizes a configurable language model (LLM) for perception and planning, dispatching actions through a **Multi-tool Control Protocol (MCP)**.

## Key Features

*   **Modular Agent Architecture:** Clearly separated components for perception, planning, memory, and action.
*   **Configurable Agent Profiles:** Agent behavior, strategy, memory settings, and persona traits are defined in `config/profiles.yaml`.
*   **Dynamic Tool Integration:** Seamlessly integrates with external tools via MCP servers, allowing the agent to perform a wide range of tasks.
*   **Semantic Memory:** Employs an embedding-based memory system (FAISS) for efficient storage and retrieval of relevant information.
*   **Flexible LLM Integration:** Supports various LLM providers (e.g., Gemini, Ollama) for text generation and embeddings, configured in `config/models.json`.

## Architecture Overview

The project is structured into `core` and `modules` directories, each serving distinct purposes:

### `core` Directory

*   `context.py`: Manages the agent's session-wide state, including user input, agent profile, memory trace, and tool call history.
*   `loop.py`: Implements the main `AgentLoop` that orchestrates the entire agent's workflow, cycling through perception, memory retrieval, planning, and tool execution.
*   `session.py`: Provides functionality for interacting with MCP servers, including `MCP` for single tool calls and `MultiMCP` for dispatching calls across multiple registered servers.
*   `strategy.py`: Defines and applies the agent's planning strategy (e.g., `conservative`, `retry_once`), wrapping the decision-making logic with strategic control.

### `modules` Directory

*   `action.py`: Handles the parsing of LLM-generated function calls into executable tool names and arguments.
*   `decision.py`: Responsible for generating the agent's next plan of action, which can be either a `FUNCTION_CALL` to an external tool or a `FINAL_ANSWER`.
*   `memory.py`: Implements the `MemoryManager` for semantic memory operations, using FAISS to store and retrieve `MemoryItem` objects based on embeddings.
*   `model_manager.py`: Manages the integration and interaction with different LLM providers (e.g., Gemini, Ollama) for generating text and embeddings.
*   `perception.py`: Extracts structured information from user input, identifying intent, entities, and potential tool hints using an LLM.
*   `tools.py`: Contains utility functions for summarizing and filtering available tools, which are then injected into LLM prompts to guide planning.

## Configuration

*   `config/profiles.yaml`: Defines the agent's identity, strategy, memory settings, LLM preferences, and persona.
*   `config/models.json`: Configures the available language models, their types (Gemini, Ollama), and API endpoints.

## Dependencies

The project relies on a diverse set of Python libraries for its functionality, as defined in `pyproject.toml`. Key dependencies include:

*   `mcp`, `fastmcp`: For Multi-tool Control Protocol communication.
*   `google-genai`, `google-api-python-client`, `google-auth*`: For Google AI and API interactions.
*   `faiss-cpu`: For efficient similarity search in the memory module.
*   `pydantic`: For data validation and settings management.
*   `pyyaml`, `requests`, `beautifulsoup4`, `trafilatura`, `weasyprint`, `pillow`, `tqdm`, `markitdown`, `python-telegram-bot`, `pymupdf4llm`: Various utilities for web scraping, PDF processing, data manipulation, and integration with external services.

## Installation and Setup

1.  **Python Version:** This project requires Python 3.11 or higher. It is recommended to use `pyenv` to manage your Python versions.

    ```bash
    pyenv install 3.11
    pyenv local 3.11
    ```
    Ensure `pyenv` is initialized correctly in your shell profile (e.g., for PowerShell, add `pyenv init` to your `$PROFILE` file and restart your terminal).

2.  **Install Dependencies:**
    ```bash
    cd s8code
    uv sync
    ```
