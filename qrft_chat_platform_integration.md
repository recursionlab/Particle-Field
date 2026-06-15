# QRFT Chat Platform Integration - Practical Guide

## For Claude.com Users (Browser Extension)

### Installation
1. Install the QRFT browser extension
2. It injects a content script that intercepts messages
3. Runs `FastPhaseTracker` locally in JavaScript

### Code Integration
```javascript
// content.js - runs in browser
import { FastPhaseTracker } from './qrft_interface.js';

const tracker = new FastPhaseTracker();

// Intercept message before sending
document.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && e.target.matches('[data-testid="send-button"]')) {
        const message = document.activeElement.value;
        const phase = tracker.updateConcept(message);
        
        // Add phase hint to prompt
        if (phase > 1.0) {
            // Inject into system prompt
            console.log('[QRFT] Contradiction detected');
        }
    }
});
```

## For ChatGPT (Plugin)

### Plugin Manifest
```json
{
  "name": "QRFT Phase Tracker",
  "description": "Tracks meaning dynamics in conversations",
  "functions": [{
    "name": "get_phase_insights",
    "parameters": {
      "type": "object",
      "properties": {
        "message": {"type": "string"},
        "context": {"type": "array", "items": {"type": "string"}}
      }
    }
  }]
}
```

### Plugin Handler
```python
# plugin.py
from qrft_fast import FastPhaseTracker

tracker = FastPhaseTracker()

def get_phase_insights(message, context):
    phase = tracker.update_concept(message)
    tensions = [tracker.compute_tension(message, ctx) for ctx in context[-3:]]
    
    return {
        "phase": phase,
        "tensions": tensions,
        "coherence": tracker.get_coherence(context + [message]),
        "modifier": "explore_alternatives" if sum(tensions) > 0.5 else "standard"
    }
```

## For Custom LLM Backends

### FastAPI Endpoint
```python
# api.py
from fastapi import FastAPI
from qrft_fast import FastPhaseTracker

app = FastAPI()
tracker = FastPhaseTracker()

@app.post("/phase")
async def analyze_phase(message: str, context: list[str]):
    phase = tracker.update_concept(message)
    return {
        "phase": phase,
        "tension": tracker.compute_tension(message, context[-1] if context else ""),
        "coherence": tracker.get_coherence(context + [message])
    }
```

### Inference Loop Integration
```python
# inference.py
def generate_with_phase(prompt, context):
    # Get phase insights
    insights = phase_api.analyze_phase(prompt, context)
    
    # Modify attention weights
    if insights["tension"] > 0.5:
        # Boost attention to contradictory context
        attention_boost = 1.5
    else:
        attention_boost = 1.0
    
    # Generate response
    return llm.generate(prompt, attention_multiplier=attention_boost)
```

## Performance Characteristics

| Platform | Latency | Memory | Notes |
|----------|---------|--------|-------|
| Browser Extension | ~0.1ms | ~1KB | No server calls |
| ChatGPT Plugin | ~50ms | ~10KB | API overhead |
| Custom Backend | ~0.15ms | ~1KB | Direct integration |

## Response Modifiers

| Condition | Modifier | Effect |
|-----------|----------|--------|
| High tension (>0.5) | `[Explore alternatives]` | LLM considers multiple perspectives |
| Low coherence (<0.3) | `[Hold contradictions]` | LLM preserves opposing ideas |
| Phase-lock detected | `[Synthesize]` | LLM summarizes emerging consensus |
| Default | `[Standard]` | Normal response |

## Deployment Checklist

- [ ] Add `qrft_fast.py` to your backend
- [ ] Initialize `FastPhaseTracker` per session
- [ ] Call `update_concept()` on each message
- [ ] Use `compute_tension()` for context weighting
- [ ] Inject phase insights into prompts
- [ ] Log phase dynamics for analytics
- [ ] Expand `PHASE_SIGNATURES` for your domain