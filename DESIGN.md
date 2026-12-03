# CLI Assistant - Design

## What it does
A terminal AI assistant that chats with streaming and can use tools.

## Tools
- calculator: safe math, no eval()
- read_file: reads files only inside workspace/
- fetch_page: gets the text of a web page

## Files
- main.py: chat loop and agent loop
- tools.py: tool functions
- test_tools.py: pytest tests

## Safety
- Tools can't run arbitrary code or read outside workspace
- Step limit on the agent loop
- Errors go back to the model instead of crashing