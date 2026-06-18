# STATE_INDEX.md
**Category**: Cross-reference (Internal)  
**Prefix**: `STATE_`  
**Last Updated**: June 2026  

---

## Files

| File | State System | Description |
|------|--------------|-------------|
| `reality_compiler/state.py` | AsyncStateStore | SQLite WAL, anchors, ghost traces |
| `reality_compiler/memory/lattice.py` | MemoryLattice | Transient anchor cache |
| `reality_compiler/memory/ghost_trace.py` | GhostTraceManager | Ghost trace persistence |

---

## State Systems

| System | File | Purpose |
|--------|------|---------|
| **AsyncStateStore** | `state.py` | SQLite WAL, anchors, runs, events |
| **MemoryLattice** | `memory/lattice.py` | Transient anchor cache |
| **GhostTraceManager** | `memory/ghost_trace.py` | Ghost trace persistence |
| **TorsionRegistry** | `state.py` | Torsion residue persistence |

---

## Cross-References
- [COMPILER_INDEX.md](./COMPILER_INDEX.md) - Compiler state
- [MEMORY_INDEX.md](./MEMORY_INDEX.md) - Memory systems
- [GHOST_INDEX.md](./GHOST_INDEX.md) - Ghost traces