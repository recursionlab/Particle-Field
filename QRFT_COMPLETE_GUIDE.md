# QRFT Complete Guide: Quantum Recursive Field Theory at Chat Speed

## Overview

QRFT (Quantum Recursive Field Theory) is a **typed algebra** for tracking meaning dynamics in conversations. It treats concepts as oscillating phase states rather than collapsed nodes, preserving contradiction as productive tension.

## Core Architecture

### Two-Engine Stack

| Engine | Language | Purpose | Speed |
|--------|----------|---------|-------|
| `qrft_interface.py` | Python | Full symbolic analysis | ~100ms |
| `qrft_fast.py` | Python | Real-time phase tracking | ~0.15ms |
| `qrft_interface.ts` | TypeScript | Browser integration | ~0.1ms |

### Typed Algebra Separation

```
vectors = coordinates (4-D numpy arrays)
semantics = typed graph rules (TypedDict structures)
particles = discretized attractor labels (category tags)
```

## Key Concepts

### Phase States
- **Phase**: Oscillation state of a concept (0.0 to 2π)
- **Tension**: Phase difference between concepts (0 = aligned, 1 = opposite)
- **Coherence**: Variance of phases in conversation (1 = unified, 0 = scattered)

### Phase Signatures (Pre-computed)
```python
PHASE_SIGNATURES = {
    "drake": 0.3,        # Prediction phase
    "alien": 0.8,        # Existence phase  
    "silent": 0.1,       # Absence phase
    "simulation": 0.35,  # Meta-phase
    "filter": 1.2,       # Barrier phase
    "rare": 2.5,         # Low probability phase
}
```

## Operators

### Full Implementation (`qrft_interface.py`)

| Operator | Symbol | Function | Purpose |
|----------|--------|----------|---------|
| Distinction | Δ | `distinction()` | Split high-entropy concepts |
| Recursion | Ξ | `recursion()` | Linear transformation on vectors |
| Semantic Negate | ¬ | `semantic_negate()` | Rule-based negation |
| Counterfactual | - | `counterfactual()` | Generate alternatives |
| Contradiction | Φ | `contradiction()` | Measure contradiction |
| Composition | ⊙ | `composition()` | Merge compatible concepts |
| Representation | Ψ | `representation()` | Lossy projection |
| Normalization | Λ | `normalization()` | Deduplicate concepts |
| Stabilization | Ω | `stabilization()` | Detect convergence |

### Fast Implementation (`qrft_fast.py`)

| Method | Time | Purpose |
|--------|------|---------|
| `update_concept()` | O(1) | Hash lookup + cache |
| `compute_tension()` | O(1) | Phase difference |
| `get_coherence()` | O(n) | Variance calculation |

## Phase Field Theory (`qrft_phase_field.py`)

### Key Insight
**Contradictions don't collapse—they oscillate.**

```python
# Old model: contradiction → dead state (0)
# New model: contradiction → phase offset (π)

def phase_oscillate(phase: float, frequency: float, dt: float) -> float:
    return (phase + frequency * dt) % (2 * np.pi)
```

### Energy Metrics
- **Phase Tension**: Local disagreement between concepts
- **Field Energy**: Total oscillation energy in system
- **Phase Lock**: Stable oscillation pattern (NOT collapse)

## Chat Integration

### Pattern 1: System Prompt Enhancement
```python
def enhance_prompt(user_message: str) -> str:
    phase = tracker.update_concept(user_message)
    if phase > 1.0:
        return f"[Contradiction detected] {user_message}"
    return user_message
```

### Pattern 2: Response Style Selection
```python
def select_style(phase: float, tension: float) -> str:
    if tension > 0.5:
        return "explore_alternatives"
    elif phase < 0.2:
        return "acknowledge_absence"
    return "standard"
```

### Pattern 3: Conversation Memory
```python
def track_conversation(messages: List[str]) -> float:
    for msg in messages:
        tracker.update_concept(msg)
    return tracker.get_coherence(messages)
```

## Performance Benchmarks

| Operation | Full Engine | Fast Engine |
|-----------|-------------|-------------|
| Single message | ~100ms | ~0.15ms |
| Tension check | ~50ms | ~0.02ms |
| Coherence score | ~30ms | ~0.1ms |
| Memory usage | O(n²) vectors | O(n) floats |

## Real-World Deployment

### Browser Extension (Claude.com)
```javascript
// qrft_interface.ts
const tracker = new FastPhaseTracker();
const phase = tracker.update_concept(message);
// Inject into prompt before sending to Claude
```

### Server-Side (Custom LLM)
```python
# qrft_fast.py
tracker = FastPhaseTracker()
# Run in inference loop, weight attention by phase
```

### Plugin (ChatGPT)
```python
# qrft_chat_integration.py
class QRFTChatAssistant:
    def generate_response(self, user_message, context):
        insights = self.tracker.process_message(user_message)
        # Modify prompt based on insights
```

## Demo Results

### Fermi Paradox Analysis
```
Message: Drake equation predicts millions...
  Phase: 0.80

Message: But the universe is completely silent...
  Phase: 0.10
  Tension: 0.223

Message: Maybe it's a simulation...
  Phase: 0.35
  Tension: 0.143

Total tension: 0.812
```

### Simulation Hypothesis Coherence
- **Score**: 0.996 (highest among tested hypotheses)
- **Phase**: 0.35 (meta-level oscillation)
- **Tension**: Low with both existence and absence claims

## Key Insight

**Zero net tension ≠ no activity**

When opposing forces have symmetric phase offsets, they cancel in the sum but remain actively oscillating. This preserves the productive tension of contradictory ideas rather than prematurely resolving them.

## Files Reference

| File | Purpose |
|------|---------|
| `qrft_interface.py` | Full typed algebra implementation |
| `qrft_fast.py` | O(1) real-time tracker |
| `qrft_phase_field.py` | Oscillation-based phase theory |
| `qrft_interface.ts` | TypeScript version for browsers |
| `qrft_chat_integration.py` | Chat wrapper demo |
| `qrft_comparison_report.md` | Collapse vs phase field comparison |

## Next Steps

1. **Deploy fast tracker** to your chat backend
2. **Expand phase signatures** for your domain
3. **Add response modifiers** based on tension
4. **Measure user engagement** with phase-aware responses