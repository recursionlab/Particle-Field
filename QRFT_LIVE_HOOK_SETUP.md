# QRFT Live Hook Setup

This is the fastest way to use QRFT/MRCOS while chatting.

You have three options:

1. **Fastest now:** run `qrft_live.py` in a terminal, paste its output into the chat.
2. **Integrated:** connect it as a local MCP server in VS Code.
3. **Later:** turn it into a full plugin, web UI, or browser extension.

The key idea:

> The QRFT script calculates the symbolic field score.  
> You paste the result into the AI chat.  
> The AI then answers using the QRFT/MRCOS structure.

---

## Option 1 — CLI Hook

Run this from the root folder:

```powershell
python scripts/qrft_live.py --message "Your question here"
```

Then paste the QRFT output into the AI chat.

Example:

```powershell
python scripts/qrft_live.py --message "There should be many civilizations, but the universe is silent."
```

The script returns:

```text
QRFT/MRCOS HOOK OUTPUT
Turn: 2
Phase: Glitchon / mixed field
Symbolic Lagrangian L_t: -0.100
ΔΨ meaning drift: 1.000
ΔΞ recursion-depth change: 0.000
Dominant particle: Glitchon
Particle signatures: Glitchon=1.60
Trajectory: Glitchon trajectory: contradiction knot with collapse pressure
Total field tension: 1.000
Next move: Hold the contradiction open and extract the smallest stable residue without declaring a final truth.
```

Then paste this into the AI chat:

```text
Use this QRFT/MRCOS hook output as the field state before answering.

Do not collapse the contradiction too quickly.

QRFT/MRCOS HOOK OUTPUT
...
```

---

## Option 2 — Use It as a VS Code MCP Server

The MCP version exposes QRFT as a tool the AI can call.

### 1. Install the MCP SDK

The Python package has already been installed for this workspace:

```powershell
pip install mcp
```

### 2. Use this MCP config

A workspace config has been created:

```text
mcp.json
```

It points to:

```text
qrft_mcp_server.py
```

### 3. Restart VS Code or reload the window

After reload, VS Code should be able to discover the local QRFT MCP server.

### 4. Ask the AI to use the QRFT tool

You can say:

```text
Use the QRFT tool on my next message before answering.

Do not answer directly. First call qrft_analyze_turn, then answer using the QRFT/MRCOS structure.
```

Then send your question.

---

## Option 3 — Full Plugin Later

A full plugin could do this automatically:

1. Capture your message.
2. Run QRFT analysis.
3. Insert the QRFT hook into the prompt.
4. Send the enriched prompt to the AI.
5. Show the symbolic Lagrangian and particle trajectory beside the answer.

That is more work. For now, the MCP server is the best bridge.

---

## What the Hook Calculates

The hook calculates a symbolic Lagrangian:

```text
L_t = 0.5 ΔΨ² + 0.5 ΔΞ²
      - [contradiction cost + entropy cost + collapse risk]
      + [resonance reward + stability reward]
```

Plain English:

- `ΔΨ` = how much the meaning changed from the previous turn
- `ΔΞ` = how much recursion depth changed
- `contradiction cost` = unresolved paradox pressure
- `entropy cost` = confusion, drift, or semantic noise
- `collapse risk` = danger of resolving the question too quickly
- `resonance reward` = meaningful alignment between layers
- `stability reward` = whether the answer can hold the tension

---

## Current Files

| File | Purpose |
| --- | --- |
| `qrft_live.py` | Fast command-line QRFT hook |
| `qrft_mcp_server.py` | MCP server wrapper |
| `mcp.json` | VS Code MCP configuration |
| `qrft_live_state.json` | Conversation state created by `qrft_live.py` |
| `qrft_mcp_state.json` | Conversation state created by the MCP server |

---

## Reset State

If the conversation state feels stale, reset it:

```powershell
python qrft_live.py --reset
```

Or through MCP:

```text
Call qrft_reset_state.
```

---

## Best User Flow

Use this prompt:

```text
Use the QRFT/MRCOS hook before answering.

First, analyze my message as a symbolic field.

Return:
1. Phase
2. Dominant particle
3. Particle signatures
4. Symbolic Lagrangian
5. Trajectory
6. Next move
7. Then answer the question without collapsing the contradiction too early.
```

Your question:

```text
Your real question here
```
