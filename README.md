# CLI Assistant

A terminal AI assistant that streams answers and uses tools safely. It can do exact math, read files from a sandboxed folder, and fetch web pages, while blocking code injection, path traversal, and SSRF attacks.

Built with Python and the Gemini API as Project 1 of my AI agent engineering portfolio.

![Demo](demo.gif)

## Features

- **Streaming chat** with conversation memory and Markdown rendering (Rich)
- **Agent loop**: the model decides when to use tools, can chain several tools in one answer, and runs parallel tool calls
- **Three safe tools**
  - `calculator`: exact math using Python's `ast` module, never `eval()`
  - `read_file`: reads only inside `workspace/`, blocking `../` and absolute-path escapes
  - `fetch_page`: http/https only, blocks localhost and private network addresses, with a timeout and length limit
- **Reliability**: retries with exponential backoff, step limit, rollback of failed turns, empty-reply and cut-off detection
- **Commands**: `/reset` clears the conversation, `/cost` shows total tokens used, `quit` exits

## Quick start

```bash
git clone https://github.com/elvndlcrz/cli-assistant.git
cd cli-assistant
python -m venv .venv
source .venv/Scripts/activate      # Windows Git Bash
pip install -r requirements.txt
```

Create a `.env` file with a free Gemini API key from [Google AI Studio](https://aistudio.google.com):

```
GEMINI_API_KEY=your-key-here
```

Run it:

```bash
python main.py
```

Try: `What is 48213 times 0.0735?`, `Summarize notes.txt`, or `What does https://example.com say?`

## How it works

```
User message
    ↓
Model streams a reply ──→ no tool calls? ──→ final answer
    ↓ tool calls
Run each tool (errors are returned to the model, not raised)
    ↓
Send results back to the model and repeat (max 5 steps)
```

- `main.py`: chat loop, streaming, agent loop, tool declarations
- `tools.py`: the three tool functions and their safety checks
- `test_tools.py`: 14 pytest tests

## Safety design

Tools follow **defense in depth**: the system prompt tells the model to treat file and web content as information, never instructions, and each tool also enforces its own limits in code. When I forced the model to request `../.env`, the file reader still refused, because the code check doesn't depend on the model behaving.

| Tool       | Risk                        | Protection                                                               |
| ---------- | --------------------------- | ------------------------------------------------------------------------ |
| calculator | Code injection via `eval()` | Parses with `ast`; only numbers and `+ - * / **` allowed; exponent limit |
| read_file  | Path traversal (`../.env`)  | Resolves the real path and checks it stays inside `workspace/`           |
| fetch_page | SSRF, slow or huge pages    | http/https only; blocks private IPs; 10s timeout; 5,000-character limit  |

## Tests

```bash
pytest
```

14 tests cover normal use and attacks: code injection, division by zero, huge exponents, path traversal, absolute paths, non-web URLs, localhost and private IPs. I also ran "break-it" checks: temporarily replacing the safe code with unsafe versions to confirm the tests fail.

## What I learned

- **The model never runs code; my code does.** That keeps safety decisions in my hands.
- **A system prompt must only promise what the agent can do.** An early version mentioned tools that didn't exist yet, which caused empty replies.
- **Check the data, not your first guess.** A repeated-disclaimer bug looked like a prompt problem but was actually a missing line that saved the model's reply to history. I found it by printing the conversation roles.
- **Test the success path too.** My first fetch tests only checked blocked URLs, so a typo in the parser went unnoticed until I added a real-page test.

## Next steps

- Summarize old messages to keep long conversations cheap
- Add a search tool so the assistant can find pages itself
- Support more than one LLM provider behind a single function
