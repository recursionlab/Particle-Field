/**
 * QRFT Typed Algebra Implementation – TypeScript Engine
 * Implements the full OFTM + Particle System specification with strict
 * separation: vectors = coordinates, semantics = typed graph rules.
 */

/* ----------------------------------------------------------------------
 * 0. Primitive numeric types
 * ---------------------------------------------------------------------- */
type Scalar = number;
type Vector4 = [number, number, number, number];
type VectorN = number[];
type MatrixN = number[][];

/* ----------------------------------------------------------------------
 * 1. Semantic types
 * ---------------------------------------------------------------------- */
type NodeType = "concept" | "claim" | "relation" | "contradiction" | "operator";
type EdgeType = "supports" | "contradicts" | "derives" | "composes" | "transforms";
type ParticleCategory =
  | "epistemic"
  | "ontic"
  | "semantic"
  | "morphic"
  | "paradox"
  | "lacuna"
  | "flow"
  | "collapse";

/* ----------------------------------------------------------------------
 * 2. Core data structures
 * ---------------------------------------------------------------------- */
interface Concept {
  id: string;
  label: string;
  node_type: NodeType;
  vector: Vector4;
  negated: boolean;
}

interface Relation {
  source: string;
  target: string;
  edge_type: EdgeType;
  weight: number;
}

interface SemanticState {
  concepts: Map<string, Concept>;
  relations: Relation[];
  entropy: number;
  curvature: number;
  stability: number;
  step: number;
}

interface Particle {
  id: string;
  symbol: string;
  category: ParticleCategory;
  vector: Vector4;
  torsion: number;
  alignment: number;
  entropy: number;
  stability: number;
}

/* ----------------------------------------------------------------------
 * 4. Shared math utilities
 * ---------------------------------------------------------------------- */
export function l2Distance(a: Vector4, b: Vector4): number {
  let sum = 0;
  for (let i = 0; i < 4; i++) sum += (a[i] - b[i]) ** 2;
  return Math.sqrt(sum);
}

export function cosineDistance(a: Vector4, b: Vector4): number {
  let dot = 0, na = 0, nb = 0;
  for (let i = 0; i < 4; i++) {
    dot += a[i] * b[i];
    na += a[i] ** 2;
    nb += b[i] ** 2;
  }
  const denom = Math.sqrt(na) * Math.sqrt(nb);
  return denom === 0 ? 1 : 1 - dot / denom;
}

export function normalize(v: Vector4): Vector4 {
  const norm = Math.sqrt(v.reduce((s, x) => s + x * x, 0));
  return norm === 0 ? v : v.map(x => x / norm) as Vector4;
}

export function clamp(x: number, lo: number = -1.0, hi: number = 1.0): number {
  return Math.max(lo, Math.min(hi, x));
}

/* ----------------------------------------------------------------------
 * 5. Semantic operators
 * ---------------------------------------------------------------------- */
export function distinction(
  state: SemanticState,
  entropyThreshold: number = 0.6,
  maxConcepts: number = 25
): SemanticState {
  const concepts = new Map(state.concepts);
  const relations = [...state.relations];
  let idCounter = Math.max(...[...concepts.values()].map(c => parseInt(c.id.slice(1))) + 1) || 0;

  for (const [cid, c] of concepts) {
    if (c.vector[2] > entropyThreshold && !c.negated) {
      if (concepts.size + 2 > maxConcepts) continue;
      const idA = `c${idCounter++}`;
      const idB = `c${idCounter++}`;
      concepts.set(idA, {
        id: idA,
        label: c.label + ".a",
        node_type: "concept",
        vector: [c.vector[0] + 0.05, c.vector[1] + 0.02, c.vector[2] - 0.25, c.vector[3] + 0.03] as Vector4,
        negated: false,
      });
      concepts.set(idB, {
        id: idB,
        label: c.label + ".b",
        node_type: "concept",
        vector: [c.vector[0] - 0.05, c.vector[1] - 0.02, c.vector[2] - 0.25, c.vector[3] + 0.03] as Vector4,
        negated: false,
      });
      relations.push({ source: idA, target: idB, edge_type: "derives", weight: 1.0 });
      concepts.delete(cid);
    }
  }
  return { ...state, concepts, relations };
}

export function recursion(state: SemanticState, W: MatrixN, b: VectorN): SemanticState {
  const concepts = new Map(state.concepts);
  for (const [cid, c] of concepts) {
    const newV = W.map((row, i) =>
      row.reduce((sum, w, j) => sum + w * c.vector[j], 0) + b[i]
    ) as Vector4;
    concepts.set(cid, { ...c, vector: newV });
  }
  return { ...state, concepts };
}

export function semanticNegate(
  state: SemanticState,
  conceptId: string,
  contradictionMap: Map<string, string>
): Concept | null {
  const c = state.concepts.get(conceptId);
  if (!c) return null;
  const targetId = contradictionMap.get(conceptId);
  if (targetId) {
    return state.concepts.get(targetId) ?? null;
  }
  return null;
}

export function counterfactual(
  state: SemanticState,
  conceptId: string,
  contradictionMap: Map<string, string>
): SemanticState {
  if (!state.concepts.has(conceptId) || state.concepts.size >= 25) return state;
  const c = state.concepts.get(conceptId)!;
  const hasNeg = state.relations.some(r => r.source === conceptId && r.edge_type === "contradicts");
  if (!hasNeg && contradictionMap.has(conceptId)) {
    const targetId = contradictionMap.get(conceptId)!;
    if (!state.concepts.has(targetId)) {
      state.concepts.set(targetId, {
        id: targetId,
        label: "~" + c.label,
        node_type: "concept",
        vector: c.vector,
        negated: true,
      });
      state.relations.push({ source: conceptId, target: targetId, edge_type: "contradicts", weight: 1.0 });
    }
  }
  return state;
}

export function contradiction(state: SemanticState, sourceId: string, targetId: string): number {
  if (!state.concepts.has(sourceId) || !state.concepts.has(targetId)) return 0;
  const hasEdge = state.relations.some(
    r => r.source === sourceId && r.target === targetId && r.edge_type === "contradicts"
  );
  if (hasEdge) {
    return l2Distance(state.concepts.get(sourceId)!.vector, state.concepts.get(targetId)!.vector);
  }
  return 0;
}

export function composition(
  state: SemanticState,
  sourceId: string,
  targetId: string,
  compatibilityThreshold: number = 0.25
): SemanticState {
  if (!state.concepts.has(sourceId) || !state.concepts.has(targetId)) return state;
  const a = state.concepts.get(sourceId)!;
  const b = state.concepts.get(targetId)!;
  if (a.node_type !== b.node_type || a.negated !== b.negated) return state;
  if (l2Distance(a.vector, b.vector) > compatibilityThreshold) return state;
  const wA = (a.vector[3] + 0.01) / (a.vector[3] + b.vector[3] + 0.02);
  const wB = 1 - wA;
  const mergedVec = a.vector.map((v, i) => wA * v + wB * b.vector[i]) as Vector4;
  const merged: Concept = {
    id: sourceId,
    label: a.label.length <= b.label.length ? a.label : b.label,
    node_type: a.node_type,
    vector: mergedVec,
    negated: a.negated,
  };
  const newConcepts = new Map(state.concepts);
  newConcepts.delete(targetId);
  newConcepts.set(sourceId, merged);
  const newRelations = state.relations
    .map(r => ({
      ...r,
      source: r.source === targetId ? sourceId : r.source,
      target: r.target === targetId ? sourceId : r.target,
    }))
    .filter(r => r.source !== r.target);
  const seen = new Set<string>();
  const deduped = newRelations.filter(r => {
    const k = `${r.source}|${r.target}|${r.edge_type}`;
    if (seen.has(k)) return false;
    seen.add(k);
    return true;
  });
  return { ...state, concepts: newConcepts, relations: deduped };
}

export function representation(
  state: SemanticState,
  projectionW: MatrixN,
  reconstructionW: MatrixN,
  blend: number = 0.8
): SemanticState {
  const epsProj = 0.20;
  const concepts = new Map(state.concepts);
  for (const [cid, c] of concepts) {
    const p = projectionW.map(row => row.reduce((s, w, j) => s + w * c.vector[j], 0)) as Vector4;
    const l = reconstructionW.map(row => row.reduce((s, w, j) => s + w * p[j], 0)) as Vector4;
    const blended = c.vector.map((v, i) => (1 - blend) * v + blend * l[i]) as Vector4;
    if (l2Distance(c.vector, blended) < epsProj) {
      concepts.set(cid, { ...c, vector: blended });
    }
  }
  return { ...state, concepts };
}

export function normalization(state: SemanticState, similarityThreshold: number = 0.98): SemanticState {
  const concepts = new Map(state.concepts);
  const ids = [...concepts.keys()];
  const removed = new Set<string>();
  for (let i = 0; i < ids.length; i++) {
    if (removed.has(ids[i])) continue;
    for (let j = i + 1; j < ids.length; j++) {
      if (removed.has(ids[j])) continue;
      const a = concepts.get(ids[i])!;
      const b = concepts.get(ids[j])!;
      if (a.negated === b.negated) {
        const sim = 1 - cosineDistance(a.vector, b.vector);
        if (sim > similarityThreshold) {
          const avgVec = a.vector.map((v, k) => (v + b.vector[k]) / 2) as Vector4;
          concepts.set(ids[i], { ...a, vector: avgVec });
          removed.add(ids[j]);
        }
      }
    }
  }
  for (const rid of removed) concepts.delete(rid);
  const relations = state.relations.filter(r => !removed.has(r.source) && !removed.has(r.target));
  return { ...state, concepts, relations };
}

export function stabilization(
  state: SemanticState,
  previousState: SemanticState | null,
  epsilon: number = 1e-3
): [SemanticState, boolean] {
  if (!previousState) return [state, false];
  const dE = Math.abs(state.entropy - previousState.entropy);
  const dC = Math.abs(state.curvature - previousState.curvature);
  const dS = Math.abs(state.stability - previousState.stability);
  return [state, dE < epsilon && dC < epsilon && dS < epsilon];
}

/* ----------------------------------------------------------------------
 * 6. Full OFTM flow
 * ---------------------------------------------------------------------- */
export function oftmFlow(
  state: SemanticState,
  W: MatrixN,
  b: VectorN,
  contradictionMap: Map<string, string>,
  projectionW: MatrixN,
  reconstructionW: MatrixN,
  previousState: SemanticState | null = null
): [SemanticState, boolean] {
  let s = distinction(state);
  s = recursion(s, W, b);
  for (const cid of [...s.concepts.keys()]) {
    s = counterfactual(s, cid, contradictionMap);
  }
  for (const r of s.relations) {
    if (r.edge_type === "contradicts") {
      r.weight = contradiction(s, r.source, r.target);
    }
  }
  s = representation(s, projectionW, reconstructionW);
  s = normalization(s);
  return stabilization(s, previousState);
}

/* ----------------------------------------------------------------------
 * 7. Particle bridge
 * ---------------------------------------------------------------------- */
export function classifyParticle(vector: Vector4, particleDB: Particle[]): Particle {
  let best: Particle = particleDB[0];
  let bestDist = Infinity;
  for (const p of particleDB) {
    const d = l2Distance(vector, p.vector);
    if (d < bestDist) {
      bestDist = d;
      best = p;
    }
  }
  return best;
}

export function discretizeState(state: SemanticState, particleDB: Particle[]): Map<string, string> {
  const mapping = new Map<string, string>();
  for (const [cid, c] of state.concepts) {
    const p = classifyParticle(c.vector, particleDB);
    mapping.set(cid, p.id);
  }
  return mapping;
}

export function embedParticles(mapping: Map<string, string>, particleDB: Particle[]): SemanticState {
  const concepts = new Map<string, Concept>();
  for (const [cid, pid] of mapping) {
    const p = particleDB.find(pt => pt.id === pid);
    if (p) {
      concepts.set(cid, {
        id: cid,
        label: p.symbol,
        node_type: "concept",
        vector: p.vector,
        negated: false,
      });
    }
  }
  return {
    concepts,
    relations: [],
    entropy: 0,
    curvature: 0,
    stability: 1,
    step: 0,
  };
}

/* ----------------------------------------------------------------------
 * 8. Particle reaction algebra
 * ---------------------------------------------------------------------- */
export function particleReact(a: Particle, b: Particle, particleDB: Particle[]): Particle {
  const mergedVec = a.vector.map((v, i) => (v + b.vector[i]) / 2) as Vector4;
  return classifyParticle(mergedVec, particleDB);
}

export function particleCompose(a: Particle, b: Particle): Particle {
  const wA = (a.stability + 0.01) / (a.stability + b.stability + 0.02);
  const wB = 1 - wA;
  const mergedVec = a.vector.map((v, i) => wA * v + wB * b.vector[i]) as Vector4;
  return {
    id: `${a.id}_${b.id}`,
    symbol: `${a.symbol}⊙${b.symbol}`,
    category: a.category,
    vector: mergedVec,
    torsion: (a.torsion + b.torsion) / 2,
    alignment: (a.alignment + b.alignment) / 2,
    entropy: (a.entropy + b.entropy) / 2,
    stability: (a.stability + b.stability) / 2,
  };
}

/* ----------------------------------------------------------------------
 * 9. Engine-level API
 * ---------------------------------------------------------------------- */
export class QRFTSimulationEngine {
  private particleDB: Particle[];
  private W: MatrixN;
  private b: VectorN;
  private projectionW: MatrixN;
  private reconstructionW: MatrixN;
  private contradictionMap: Map<string, string>;

  constructor(particleDB: Particle[]) {
    this.particleDB = particleDB;
    this.W = [[0.99, 0, 0, 0], [0, 0.99, 0, 0], [0, 0, 0.99, 0], [0, 0, 0, 0.99]];
    this.b = [0, 0, 0, 0];
    this.projectionW = [[1, 0, 0, 0], [0, 1, 0, 0]];
    this.reconstructionW = [[1, 0], [0, 1], [0, 0], [0, 0]];
    this.contradictionMap = new Map();
  }

  step(state: SemanticState): SemanticState {
    return oftmFlow(
      state,
      this.W,
      this.b,
      this.contradictionMap,
      this.projectionW,
      this.reconstructionW
    )[0];
  }

  run(state: SemanticState, maxIters: number = 50): SemanticState {
    let prev: SemanticState | null = null;
    for (let i = 0; i < maxIters; i++) {
      const [next, converged] = oftmFlow(
        state,
        this.W,
        this.b,
        this.contradictionMap,
        this.projectionW,
        this.reconstructionW,
        prev
      );
      state = next;
      if (converged) break;
      prev = state;
    }
    return state;
  }
}
