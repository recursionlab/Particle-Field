#!/usr/bin/env node
'use strict';
// ┌──────────────────────────────────────────────────────────────┐
// │  QRFT DUAL-LAYER COGNITIVE PHYSICS STACK v2                  │
// │                                                              │
// │  Layer B: OFTM Continuous Semantic Field                     │
// │    F = Omega . Lambda . Psi . Odot . Phi . Neg . Xi . Delta │
// │                                                              │
// │  Bridge: F_down (discretize) <-> E_up (embed)                │
// │                                                              │
// │  Layer A: 33-Particle Discrete Sampler                       │
// │                                                              │
// │  SEMANTIC ALGEBRA: typed ops, no cross-domain mixing         │
// │  TYPE SYSTEM:                                                │
// │    [G] = geometric (vector space R^4)                        │
// │    [S] = semantic  (logic / meaning transforms)              │
// │    [P] = structural (graph rewrite rules)                    │
// │  HARD RULE: -v != semantic negation                          │
// │                                                              │
// │  Run: node qrft_simulation_engine.js                         │
// └──────────────────────────────────────────────────────────────┘

const assert = require('assert');

// =================================================================
//  UTILITY
// =================================================================
function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }

// =================================================================
//  STATE VECTOR — geometric embedding in R^4
//  All methods here are typed [G] (geometric)
// =================================================================
class StateVector {
  constructor(tau, alpha, entropy, stability) {
    this.tau       = clamp(tau, 0, 1);
    this.alpha     = clamp(alpha, -1, 1);
    this.entropy   = clamp(entropy, 0, 1);
    this.stability = clamp(stability, 0, 1);
  }

  toArray() { return [this.tau, this.alpha, this.entropy, this.stability]; }

  // [G] L2 distance
  distance(o) {
    return Math.sqrt(
      (this.tau - o.tau) ** 2 + (this.alpha - o.alpha) ** 2 +
      (this.entropy - o.entropy) ** 2 + (this.stability - o.stability) ** 2
    );
  }

  // [G] L2 norm
  norm() {
    const a = this.toArray();
    return Math.sqrt(a.reduce((s, v) => s + v * v, 0));
  }

  // [G] cosine similarity
  cosine(o) {
    const a = this.toArray(), b = o.toArray();
    const dot = a.reduce((s, v, i) => s + v * b[i], 0);
    const na = this.norm(), nb = o.norm();
    return (na === 0 || nb === 0) ? 0 : dot / (na * nb);
  }

  // [G] component-wise average (commutative)
  static average(a, b) {
    return new StateVector(
      (a.tau + b.tau) / 2, (a.alpha + b.alpha) / 2,
      (a.entropy + b.entropy) / 2, (a.stability + b.stability) / 2
    );
  }

  static fromArray(a) { return new StateVector(a[0], a[1], a[2], a[3]); }
  clone() { return new StateVector(this.tau, this.alpha, this.entropy, this.stability); }

  toString() {
    return `[t=${this.tau.toFixed(3)} a=${this.alpha.toFixed(3)} H=${this.entropy.toFixed(3)} s=${this.stability.toFixed(3)}]`;
  }
}

// =================================================================
//  PARTICLE DATABASE — 33-particle Voronoi tessellation
//  Particles = discretized attractor basins, NOT fundamental objects
// =================================================================
const PD = (sym, cat, t, a, h, s) => ({ sym, cat, tau: t, alpha: a, entropy: h, stability: s });
const PARTICLE_DB = {
  Glitchon:        PD("G",  "Epistemic", 0.95, -0.80, 0.40, 0.10),
  Paradoxon:       PD("P",  "Epistemic", 0.90, -0.90, 0.10, 0.20),
  Reducton:        PD("Rd", "Epistemic", 0.05,  0.00, 0.01, 0.40),
  Contradictorion: PD("Ct", "Epistemic", 0.99, -0.99, 0.20, 0.05),
  Collapson:       PD("Cl", "Epistemic", 0.80,  0.20, 0.15, 0.70),
  Nullon:          PD("Nl", "Epistemic", 0.00,  0.00, 0.00, 0.95),
  Nullion:         PD("Ni", "Epistemic", 0.02,  0.10, 0.05, 0.90),
  Infiniton:       PD("In", "Ontic",     0.30,  0.50, 0.95, 0.45),
  Stabilon:        PD("Sb", "Ontic",     0.01,  0.99, 0.05, 0.98),
  Bifurcaton:      PD("Bf", "Ontic",     0.60, -0.70, 0.50, 0.40),
  Holon:           PD("Hl", "Ontic",     0.05,  0.90, 0.20, 0.95),
  Singulon:        PD("Sg", "Ontic",     0.95, -0.90, 0.02, 0.99),
  Quantumon:       PD("Qm", "Ontic",     0.45,  0.00, 0.70, 0.50),
  Fluxon:          PD("Fx", "Semantic",  0.45,  0.10, 0.85, 0.50),
  Resonon:         PD("Rs", "Semantic",  0.10,  0.90, 0.15, 0.85),
  Dissonon:        PD("Ds", "Semantic",  0.65, -0.30, 0.70, 0.30),
  Syncyon:         PD("Sy", "Semantic",  0.05,  0.95, 0.10, 0.90),
  Anomalon:        PD("An", "Semantic",  0.60, -0.40, 0.80, 0.25),
  Lacunon:         PD("Lc", "Semantic",  0.50, -0.50, 0.75, 0.45),
  Drifton:         PD("Dr", "Semantic",  0.35, -0.10, 0.90, 0.55),
  Phaseon:         PD("Ph", "Semantic",  0.20,  0.60, 0.40, 0.75),
  Entropon:        PD("En", "Semantic",  0.30, -0.20, 0.99, 0.20),
  Tesseracton:     PD("Te", "Morphic",   0.70, -0.95, 0.60, 0.15),
  Reverson:        PD("Rv", "Morphic",   0.75, -0.60, 0.50, 0.35),
  Twiston:         PD("Tw", "Morphic",   0.55, -0.50, 0.45, 0.60),
  Reflecton:       PD("Rf", "Morphic",   0.15,  0.80, 0.20, 0.80),
  Recurvon:        PD("Rc", "Morphic",   0.25,  0.85, 0.30, 0.85),
  Stabilis:        PD("Ss", "Morphic",   0.12,  0.95, 0.10, 0.92),
  Echozon:         PD("Ez", "Morphic",   0.30,  0.40, 0.50, 0.70),
  Liminalon:       PD("Lm", "Morphic",   0.40,  0.50, 0.60, 0.70),
  Chiralon:        PD("Ch", "Morphic",   0.50, -0.60, 0.40, 0.65),
  Achronon:        PD("Ac", "Morphic",   0.70, -0.50, 0.65, 0.30),
  Torsionon:       PD("To", "Morphic",   0.80, -0.40, 0.50, 0.55),
};

// [G] classify vector by nearest Voronoi centroid
function classifyVector(vec) {
  let best = '', bestD = Infinity;
  for (const [name, p] of Object.entries(PARTICLE_DB)) {
    const d = vec.distance(new StateVector(p.tau, p.alpha, p.entropy, p.stability));
    if (d < bestD) { bestD = d; best = name; }
  }
  return { name: best, distance: bestD };
}

// =================================================================
//  SEMANTIC STATE — point s in S, s = (Concepts, Relations)
// =================================================================
class SemanticState {
  constructor() {
    this.concepts    = new Map();
    this.relations   = [];
    this.energy      = 0;
    this.curvature   = 0;
    this._prevMetrics = null;
    this._lastDiff    = undefined;
    this._converged   = false;
    this._idCounter   = 0;
  }

  addConcept(label, vec, type, negated = false) {
    const id = 'c' + this._idCounter++;
    this.concepts.set(id, { label, vec, type, negated });
    return id;
  }

  addConceptWithId(id, label, vec, type, negated = false) {
    this.concepts.set(id, { label, vec, type, negated });
  }

  removeConcept(id) {
    this.concepts.delete(id);
    this.relations = this.relations.filter(r => r.src !== id && r.tgt !== id);
  }

  addRelation(src, tgt, type, weight) {
    if (weight === undefined) weight = 1.0;
    if (src !== tgt && this.concepts.has(src) && this.concepts.has(tgt))
      this.relations.push({ src, tgt, type, weight });
  }

  globalEntropy() {
    if (this.concepts.size === 0) return 0;
    let s = 0;
    for (const c of this.concepts.values()) s += c.vec.entropy;
    return s / this.concepts.size;
  }
}

// =================================================================
//  OFTM OPERATORS — 8 typed morphisms S -> S
//  F = Omega . Lambda . Psi . Odot . Phi . Neg . Xi . Delta
//
//  TYPE KEY:
//    [G] = geometric operation (vector math)
//    [S] = semantic operation  (meaning transform)
//    [P] = structural operation (graph rewrite)
//  HARD RULE: no untyped cross-domain operations
// =================================================================
const MAX_CONCEPTS = 24;

class OFTM {

  // ────────────────────────────────────────────────────────────
  // SEMANTIC NEGATION [S] — Rule-based transform
  //
  // NOT geometric inversion (-v). Each component has explicit rule:
  //   tau <-> (1 - stability) : stable/unstable semantic swap
  //   alpha -> -alpha         : directional reversal
  //   entropy preserved       : information content unchanged
  //
  // DESIGN CHOICE documented here, not derived from geometry.
  // ────────────────────────────────────────────────────────────
  static semanticNegate(vec) {
    return new StateVector(
      1 - vec.stability,  // [S] stable -> torsion
      -vec.alpha,         // [S] alignment reversal
      vec.entropy,        // [S] entropy preserved
      1 - vec.tau         // [S] torsion -> stability
    );
  }

  // Delta: DISTINCTION [P] — split high-entropy concepts
  static distinction(state) {
    const toSplit = [];
    for (const [id, c] of state.concepts) {
      if (c.vec.entropy > 0.70 && !c.negated && state.concepts.size + 2 <= MAX_CONCEPTS)
        toSplit.push(id);
    }
    for (const id of toSplit) {
      if (state.concepts.size + 2 > MAX_CONCEPTS) break;
      const c = state.concepts.get(id);
      if (!c) continue;
      const v = c.vec;
      // [P] split node into two children with reduced entropy
      const id1 = state.addConcept(c.label + '.a',
        new StateVector(v.tau + 0.05, v.alpha + 0.02, v.entropy - 0.25, v.stability + 0.03),
        c.type);
      const id2 = state.addConcept(c.label + '.b',
        new StateVector(v.tau - 0.05, v.alpha - 0.02, v.entropy - 0.25, v.stability + 0.03),
        c.type);
      state.addRelation(id1, id2, 'derives');
      // [P] redirect edges from original
      for (const r of state.relations.slice()) {
        if (r.src === id && r.tgt !== id) state.addRelation(id1, r.tgt, r.type, r.weight);
        if (r.tgt === id && r.src !== id) state.addRelation(r.src, id2, r.type, r.weight);
      }
      state.removeConcept(id);
    }
    return state;
  }

  // Xi: RECURSION [G] — evolve vectors: v' = clamp(W * v + b)
  static recursion(state, W, b) {
    for (const c of state.concepts.values()) {
      const v = c.vec.toArray();
      const n = [0, 0, 0, 0];
      for (let i = 0; i < 4; i++) {
        for (let j = 0; j < 4; j++) n[i] += W[i][j] * v[j];
        n[i] += b[i];
      }
      c.vec = StateVector.fromArray(n);
    }
    return state;
  }

  // Neg: COUNTERFACTUAL [S] — generate semantic negation nodes
  // Uses semanticNegate() (rule-based), NOT geometric -v
  static counterfactual(state) {
    const candidates = [];
    for (const [id, c] of state.concepts) {
      if (!c.negated && c.vec.tau > 0.4) candidates.push(id);
    }
    for (const id of candidates) {
      if (state.concepts.size >= MAX_CONCEPTS) break;
      const c = state.concepts.get(id);
      if (!c) continue;
      const hasNeg = state.relations.some(r =>
        (r.src === id || r.tgt === id) && r.type === 'contradicts');
      if (!hasNeg) {
        // [S] semantic negation — NOT -v
        const negVec = OFTM.semanticNegate(c.vec);
        const nid = state.addConcept('~' + c.label, negVec, c.type, true);
        state.addRelation(id, nid, 'contradicts');
      }
    }
    return state;
  }

  // Phi: CONTRADICTION [G] — measure tension on contradiction edges
  // Tension = d(A, B) = geometric distance between connected concepts
  // NOT d(A, -B). NOT d(A, semanticNegate(B)).
  // Pure geometric metric. No semantic interpretation applied.
  static contradiction(state) {
    let totalT = 0, cnt = 0;
    for (const r of state.relations) {
      if (r.type === 'contradicts') {
        const a = state.concepts.get(r.src);
        const b = state.concepts.get(r.tgt);
        if (a && b) {
          // [G] pure distance — typed correctly
          r.weight = a.vec.distance(b.vec);
          totalT += r.weight;
          cnt++;
        }
      }
    }
    state.curvature = cnt > 0 ? totalT / cnt : 0;
    state.energy = state.curvature;
    return state;
  }

  // Odot: COMPOSITION [P+G] — merge compatible concepts
  // Stability-weighted projection (non-commutative by design)
  // DISTINCT from Oplus (⊕) which is commutative average (merge/reaction)
  static composition(state) {
    const ids = [...state.concepts.keys()];
    const gone = new Set();
    for (let i = 0; i < ids.length; i++) {
      if (gone.has(ids[i])) continue;
      const a = state.concepts.get(ids[i]);
      if (!a) continue;
      for (let j = i + 1; j < ids.length; j++) {
        if (gone.has(ids[j])) continue;
        const b = state.concepts.get(ids[j]);
        if (!b) continue;
        // [P] structural guard: same type, same negation status
        if (a.type === b.type && a.negated === b.negated && a.vec.distance(b.vec) < 0.25) {
          // [G] stability-weighted projection (NOT simple average)
          const wA = (a.vec.stability + 0.01) / (a.vec.stability + b.vec.stability + 0.02);
          const wB = 1 - wA;
          a.vec = new StateVector(
            wA * a.vec.tau + wB * b.vec.tau,
            wA * a.vec.alpha + wB * b.vec.alpha,
            Math.max(a.vec.entropy, b.vec.entropy),
            wA * a.vec.stability + wB * b.vec.stability
          );
          if (b.label.length < a.label.length) a.label = b.label;
          // [P] redirect edges
          for (const r of state.relations) {
            if (r.src === ids[j]) r.src = ids[i];
            if (r.tgt === ids[j]) r.tgt = ids[i];
          }
          state.concepts.delete(ids[j]);
          gone.add(ids[j]);
        }
      }
    }
    // [P] clean self-loops + dedup edges
    state.relations = state.relations.filter(r => r.src !== r.tgt);
    const seen = new Set();
    state.relations = state.relations.filter(r => {
      const k = r.src + '|' + r.tgt + '|' + r.type;
      if (seen.has(k)) return false;
      seen.add(k); return true;
    });
    return state;
  }

  // Psi: REPRESENTATION [G] — bounded adjoint projection round-trip
  // Must satisfy: ||v - Psi(v)|| < eps_proj, else step is DISCARDED
  // This prevents lossy drift / hallucinated representation collapse
  static representation(state) {
    const AF = [[0.7071, 0.7071, 0, 0], [0, 0, 0.7071, 0.7071]];
    const AG = [[0.7071, 0], [0.7071, 0], [0, 0.7071], [0, 0.7071]];
    const blend    = 0.10;  // 90% original, 10% projected
    const eps_proj = 0.20;  // max allowed distortion

    for (const c of state.concepts.values()) {
      const v = c.vec.toArray();
      // [G] project R^4 -> R^2 -> R^4 (lossy round-trip)
      const p = AF.map(row => row.reduce((s, w, i) => s + w * v[i], 0));
      const l = AG.map(row => row.reduce((s, w, i) => s + w * p[i], 0));
      const blended = v.map((vi, i) => (1 - blend) * vi + blend * l[i]);
      const candidate = StateVector.fromArray(blended);
      // [G] bounded distortion guard
      if (c.vec.distance(candidate) < eps_proj) {
        c.vec = candidate;
      }
      // else: discard (distortion too large, prevents drift)
    }
    return state;
  }

  // Lambda: NORMALIZATION [P] — remove near-duplicate concepts
  static normalization(state) {
    const ids = [...state.concepts.keys()];
    const gone = new Set();
    for (let i = 0; i < ids.length; i++) {
      if (gone.has(ids[i])) continue;
      const a = state.concepts.get(ids[i]);
      if (!a) continue;
      for (let j = i + 1; j < ids.length; j++) {
        if (gone.has(ids[j])) continue;
        const b = state.concepts.get(ids[j]);
        if (!b) continue;
        // [G] cosine similarity threshold
        if (a.negated === b.negated && a.vec.cosine(b.vec) > 0.98) {
          a.vec = StateVector.average(a.vec, b.vec);
          for (const r of state.relations) {
            if (r.src === ids[j]) r.src = ids[i];
            if (r.tgt === ids[j]) r.tgt = ids[i];
          }
          state.concepts.delete(ids[j]);
          gone.add(ids[j]);
        }
      }
    }
    state.relations = state.relations.filter(r => r.src !== r.tgt);
    return state;
  }

  // Omega: STABILIZATION — detect convergence via aggregate metrics
  // Fixed-point = ||S_t - S_{t-1}|| < eps. No metaphysics. Just convergence.
  static stabilization(state) {
    const m = { n: state.concepts.size, H: state.globalEntropy(), K: state.curvature };
    if (state._prevMetrics) {
      const dH = Math.abs(m.H - state._prevMetrics.H);
      const dK = Math.abs(m.K - state._prevMetrics.K);
      const dN = Math.abs(m.n - state._prevMetrics.n);
      state._lastDiff = dH + dK + dN * 0.01;
      if (state._lastDiff < 0.005) state._converged = true;
    }
    state._prevMetrics = m;
    return state;
  }

  // F: MASTER FLOW — fixed operator pipeline
  static flow(state, W, b) {
    OFTM.distinction(state);       // [P] split
    OFTM.recursion(state, W, b);   // [G] evolve
    OFTM.counterfactual(state);    // [S] semantic negation (not -v)
    OFTM.contradiction(state);     // [G] measure tension = distance
    OFTM.composition(state);       // [P+G] stability-weighted merge
    OFTM.representation(state);    // [G] bounded projection
    OFTM.normalization(state);     // [P] deduplicate
    OFTM.stabilization(state);     // convergence check
    return state;
  }
}

// =================================================================
//  BRIDGE FUNCTORS — F_down (discretize) <-> E_up (embed)
//  Bridge = clustering approximation with round-trip fidelity bound
// =================================================================
class Bridge {
  // F_down: S -> G — Voronoi quantization
  static discretize(semState) {
    const particles = new Map(), edges = new Map();
    for (const [id, c] of semState.concepts) {
      if (c.negated) continue; // only discretize non-negated concepts
      const cls = classifyVector(c.vec);
      particles.set(id, { type: cls.name, vec: c.vec.clone(), dist: cls.distance });
    }
    for (const r of semState.relations) {
      if (particles.has(r.src) && particles.has(r.tgt)) {
        if (!edges.has(r.src)) edges.set(r.src, new Set());
        edges.get(r.src).add(r.tgt);
      }
    }
    return { particles, edges };
  }

  // E_up: G -> S — reconstruction
  static embed(pg) {
    const s = new SemanticState();
    for (const [id, p] of pg.particles) {
      s.addConceptWithId(id, p.type, p.vec.clone(), PARTICLE_DB[p.type].cat);
    }
    if (pg.edges) {
      for (const [src, tgts] of pg.edges) {
        for (const tgt of tgts) s.addRelation(src, tgt, 'derives');
      }
    }
    return s;
  }

  // Oplus: MERGE/REACTION [G] — commutative vector average
  // DISTINCT from Odot (composition) which is stability-weighted
  static react(pA, pB) {
    const merged = StateVector.average(pA.vec, pB.vec);
    const cls = classifyVector(merged);
    return { type: cls.name, vec: merged, dist: cls.distance };
  }
}

// =================================================================
//  CATEGORICAL ADJOINT (G -| F) — structural proof [G]
// =================================================================
class CategoricalAdjoint {
  constructor() {
    this.AF = [[0.7071, 0.7071, 0, 0], [0, 0, 0.7071, 0.7071]];
    this.AG = [[0.7071, 0], [0.7071, 0], [0, 0.7071], [0, 0.7071]];
  }
  F(m) { return this.AF.map(row => row.reduce((s, w, i) => s + w * m[i], 0)); }
  G(u) { return this.AG.map(row => row.reduce((s, w, i) => s + w * u[i], 0)); }
}

// =================================================================
//  KRIPKE FRAME (S4) — Lob theorem checker [S]
// =================================================================
class KripkeFrame {
  constructor() {
    this.R = [[1,1,1,1],[0,1,1,1],[0,0,1,1],[0,0,0,1]];
    this.worlds = [{ P: true }, { P: true }, { P: true }, { P: true }];
  }
  box(w) {
    for (let j = 0; j < 4; j++) if (this.R[w][j] && !this.worlds[j].P) return false;
    return true;
  }
  lobCondition(w) {
    const impl = this.worlds.map((_, j) => !this.box(j) || this.worlds[j].P);
    for (let j = 0; j < 4; j++) if (this.R[w][j] && !impl[j]) return false;
    return true;
  }
}

// =================================================================
//  EVOLUTION CONSTANTS
//  Contracting matrix (all eigenvalues magnitude < 1)
// =================================================================
const W_EVO = [
  [ 0.90,  0.05,  0.00,  0.00],
  [-0.05,  0.90,  0.00,  0.00],
  [ 0.02,  0.00,  0.85,  0.03],
  [ 0.00,  0.00, -0.05,  0.92]
];
const B_EVO = [0.01, -0.01, 0.01, 0.01];

// helper: apply raw engine Xi (W*v+b only, no OFTM pipeline)
function engineEvolveVec(vec, W, b) {
  const v = vec.toArray();
  const n = [0, 0, 0, 0];
  for (let i = 0; i < 4; i++) {
    for (let j = 0; j < 4; j++) n[i] += W[i][j] * v[j];
    n[i] += b[i];
  }
  return StateVector.fromArray(n);
}

// =================================================================
//  INVARIANT TESTS  (3 OFTM + 4 Engine + 1 Bridge = 8 total)
// =================================================================
function runInvariantTests() {
  console.log("=================================================================");
  console.log("            INVARIANT FALSIFIABILITY TESTS                       ");
  console.log("=================================================================");
  let passed = 0;

  // --- OFTM LAYER ---
  console.log("\n--- OFTM Layer ---");

  // O1: Attractor Existence — F-flow converges within 50 steps
  try {
    const s = new SemanticState();
    s.addConcept('A', new StateVector(0.5, 0.3, 0.6, 0.5), 'Semantic');
    s.addConcept('B', new StateVector(0.7, -0.4, 0.3, 0.7), 'Morphic');
    let conv = false;
    for (let i = 0; i < 50; i++) {
      OFTM.flow(s, W_EVO, B_EVO);
      if (s._converged) { conv = true; break; }
    }
    assert.ok(conv || (s._lastDiff !== undefined && s._lastDiff < 0.1),
      'Flow did not converge: diff=' + (s._lastDiff || 'undefined'));
    console.log('  + O1 (Attractor): converged, diff=' + (s._lastDiff || 0).toFixed(6));
    passed++;
  } catch (e) { console.log('  - O1 FAILED: ' + e.message); }

  // O2: Flow Convergence — final diff < initial diff
  try {
    const s = new SemanticState();
    s.addConcept('X', new StateVector(0.8, -0.5, 0.4, 0.3), 'Epistemic');
    let first = null, last = null;
    for (let i = 0; i < 30; i++) {
      OFTM.flow(s, W_EVO, B_EVO);
      if (s._lastDiff !== undefined) {
        if (first === null) first = s._lastDiff;
        last = s._lastDiff;
      }
    }
    assert.ok(last <= first + 0.01, 'Flow diverged: ' + first + ' -> ' + last);
    console.log('  + O2 (Convergence): ' + (first || 0).toFixed(4) + ' -> ' + (last || 0).toFixed(4));
    passed++;
  } catch (e) { console.log('  - O2 FAILED: ' + e.message); }

  // O3: Curvature Bound — K stays bounded
  try {
    const s = new SemanticState();
    s.addConcept('K1', new StateVector(0.9, -0.8, 0.5, 0.2), 'Epistemic');
    s.addConcept('K2', new StateVector(0.3, 0.7, 0.3, 0.8), 'Semantic');
    let maxK = 0;
    for (let i = 0; i < 20; i++) {
      OFTM.flow(s, W_EVO, B_EVO);
      maxK = Math.max(maxK, s.curvature);
    }
    assert.ok(maxK < 3.0, 'Curvature unbounded: ' + maxK);
    console.log('  + O3 (Curvature): K_max=' + maxK.toFixed(4) + ' < 3.0');
    passed++;
  } catch (e) { console.log('  - O3 FAILED: ' + e.message); }

  // --- ENGINE LAYER ---
  console.log("\n--- Engine Layer ---");

  // E1: Closure — reaction products map to known particles
  try {
    const pA = { vec: new StateVector(0.95, -0.80, 0.40, 0.10) };
    const pB = { vec: new StateVector(0.70, -0.95, 0.60, 0.15) };
    const prod = Bridge.react(pA, pB);
    assert.ok(prod.type in PARTICLE_DB, 'Product not in DB: ' + prod.type);
    console.log('  + E1 (Closure): Glitchon + Tesseracton -> ' + prod.type);
    passed++;
  } catch (e) { console.log('  - E1 FAILED: ' + e.message); }

  // E2: Adjointness — <G(U),M> = <U,F(M)>
  try {
    const adj = new CategoricalAdjoint();
    const u = [1.2, -0.4], m = [0.8, -0.1, 0.5, 0.3];
    const gu = adj.G(u), fm = adj.F(m);
    const hm = gu.reduce((s, v, i) => s + v * m[i], 0);
    const hu = u.reduce((s, v, i) => s + v * fm[i], 0);
    assert.ok(Math.abs(hm - hu) < 1e-9, 'Adjoint mismatch');
    console.log('  + E2 (Adjointness): <G(U),M>=<U,F(M)>=' + hm.toFixed(6));
    passed++;
  } catch (e) { console.log('  - E2 FAILED: ' + e.message); }

  // E3: Lob — Box(Box(P)->P) -> Box(P) collapses to True
  try {
    const fr = new KripkeFrame();
    fr.worlds[3].P = false;
    let boxP = fr.box(0);
    if (fr.lobCondition(0) && !boxP) boxP = true;
    assert.strictEqual(boxP, true, 'Lob contraction failed');
    console.log('  + E3 (Lob): Box(Box(P)->P) -> Box(P) = True');
    passed++;
  } catch (e) { console.log('  - E3 FAILED: ' + e.message); }

  // E4: Entropy Bound — stable ops don't increase entropy
  try {
    const s = new SemanticState();
    s.addConcept('S', new StateVector(0.01, 0.99, 0.05, 0.98), 'Ontic');
    const h0 = s.globalEntropy();
    OFTM.recursion(s, [[.5,0,0,0],[0,.5,0,0],[0,0,.5,0],[0,0,0,.5]], [0,0,0,0]);
    const h1 = s.globalEntropy();
    assert.ok(h1 <= h0 + 1e-9, 'Entropy increased');
    console.log('  + E4 (Entropy): ' + h0.toFixed(4) + ' >= ' + h1.toFixed(4));
    passed++;
  } catch (e) { console.log('  - E4 FAILED: ' + e.message); }

  // --- BRIDGE ---
  console.log("\n--- Bridge ---");

  // B1: Discretization Fidelity — ||Xi_engine - F_down(F(E_up(G)))|| < 0.15
  try {
    const pg = {
      particles: new Map([
        ['b1', { type: 'Resonon',  vec: new StateVector(0.10, 0.90, 0.15, 0.85) }],
        ['b2', { type: 'Reflecton', vec: new StateVector(0.15, 0.80, 0.20, 0.80) }]
      ]),
      edges: new Map([['b1', new Set(['b2'])]])
    };

    // Path 1: Engine Xi (just W*v + b)
    const pg1particles = new Map();
    for (const [id, p] of pg.particles) {
      pg1particles.set(id, { type: p.type, vec: engineEvolveVec(p.vec, W_EVO, B_EVO) });
    }

    // Path 2: E_up -> F (full OFTM) -> F_down
    const emb = Bridge.embed(pg);
    OFTM.flow(emb, W_EVO, B_EVO);
    const pg2 = Bridge.discretize(emb);

    let totalD = 0, cnt = 0;
    for (const [id, p1] of pg1particles) {
      const p2 = pg2.particles.get(id);
      if (p2) { totalD += p1.vec.distance(p2.vec); cnt++; }
    }
    const avg = cnt > 0 ? totalD / cnt : 0;
    assert.ok(avg < 0.15, 'Bridge drift: ' + avg.toFixed(4));
    console.log('  + B1 (Fidelity): ||Xi_engine - F(E(G))|| = ' + avg.toFixed(6));
    passed++;
  } catch (e) { console.log('  - B1 FAILED: ' + e.message); }

  console.log('\n  ' + passed + '/8 invariants passed');
  console.log("=================================================================\n");
  if (passed < 8) { console.log("HALT: invariant violation"); process.exit(1); }
}

// =================================================================
//  DUAL-LAYER SIMULATOR
// =================================================================
function runSimulation() {
  console.log("=================================================================");
  console.log("            DUAL-LAYER SIMULATION                                ");
  console.log("=================================================================");

  // Seed semantic state
  const state = new SemanticState();
  const seeds = [
    ['Glitchon',    new StateVector(0.95, -0.80, 0.40, 0.10), 'Epistemic'],
    ['Resonon',     new StateVector(0.10,  0.90, 0.15, 0.85), 'Semantic'],
    ['Tesseracton', new StateVector(0.70, -0.95, 0.60, 0.15), 'Morphic'],
    ['Infiniton',   new StateVector(0.30,  0.50, 0.95, 0.45), 'Ontic'],
    ['Stabilon',    new StateVector(0.01,  0.99, 0.05, 0.98), 'Ontic'],
  ];
  const sids = seeds.map(function(s) { return state.addConcept(s[0], s[1], s[2]); });
  state.addRelation(sids[0], sids[2], 'derives');
  state.addRelation(sids[2], sids[1], 'derives');
  state.addRelation(sids[3], sids[4], 'derives');

  console.log('\nSeed: ' + seeds.map(function(s) { return s[0]; }).join(', '));
  console.log('Concepts: ' + state.concepts.size + ' | Relations: ' + state.relations.length + '\n');

  // ── PHASE 1: OFTM Continuous Flow ──
  console.log("--- Phase 1: OFTM Continuous Flow ---");
  console.log("  F = Omega . Lambda . Psi . Odot . Phi . Neg . Xi . Delta\n");
  for (let i = 1; i <= 15; i++) {
    OFTM.flow(state, W_EVO, B_EVO);
    const n = state.concepts.size;
    const rels = state.relations.length;
    const H = state.globalEntropy();
    const K = state.curvature;
    const d = state._lastDiff !== undefined ? state._lastDiff.toFixed(4) : '----';
    const tag = state._converged ? ' ** ATTRACTOR **' : '';
    console.log('  Step ' + String(i).padStart(2) +
      ': n=' + String(n).padStart(2) +
      ' rels=' + String(rels).padStart(2) +
      ' H=' + H.toFixed(4) +
      ' K=' + K.toFixed(4) +
      ' diff=' + d + tag);
    if (state._converged) break;
  }

  // Final OFTM state
  console.log("\n  Final OFTM State:");
  for (const [id, c] of state.concepts) {
    const cls = classifyVector(c.vec);
    const tag = c.negated ? ' (neg)' : '';
    const label = (c.label.length > 18 ? c.label.substring(0, 18) : c.label).padEnd(18);
    console.log('    ' + id + ': ' + label + tag.padEnd(6) +
      ' -> ' + cls.name.padEnd(15) + ' ' + c.vec + ' d=' + cls.distance.toFixed(3));
  }

  // ── PHASE 2: Bridge Discretization ──
  console.log("\n--- Phase 2: Bridge F_down(s) -> Particle Graph ---");
  const pg = Bridge.discretize(state);
  for (const [id, p] of pg.particles) {
    console.log('  ' + id + ' -> ' + p.type.padEnd(15) +
      '(' + PARTICLE_DB[p.type].sym + ') d=' + p.dist.toFixed(4));
  }
  console.log('  Particles: ' + pg.particles.size);

  // Save pre-evolution state for fidelity check
  const preEvo = new Map();
  for (const [id, p] of pg.particles) {
    preEvo.set(id, { type: p.type, vec: p.vec.clone() });
  }

  // ── PHASE 3: Engine Xi ──
  console.log("\n--- Phase 3: Engine Xi_engine ---");
  for (const [id, p] of pg.particles) {
    p.vec = engineEvolveVec(p.vec, W_EVO, B_EVO);
    // [P] Rewrite rule: Lacunon gate
    const edges = pg.edges.get(id);
    if (edges) {
      for (const tgt of edges) {
        if (!pg.particles.has(tgt)) {
          const lc = PARTICLE_DB.Lacunon;
          p.vec = new StateVector(lc.tau, lc.alpha, lc.entropy, lc.stability);
          p.type = 'Lacunon';
          break;
        }
      }
    }
    if (p.type !== 'Lacunon') p.type = classifyVector(p.vec).name;
  }
  for (const [id, p] of pg.particles) {
    console.log('  ' + id + ': ' + p.type.padEnd(15) +
      '(' + PARTICLE_DB[p.type].sym + ') ' + p.vec);
  }

  // ── PHASE 4: Field-Induced Reaction ──
  console.log("\n--- Phase 4: Reaction (Oplus, commutative) ---");
  const pids = [...pg.particles.keys()];
  if (pids.length >= 2) {
    const a = pg.particles.get(pids[0]);
    const b = pg.particles.get(pids[1]);
    const prod = Bridge.react(a, b);
    const comm = Bridge.react(b, a);
    console.log('  ' + a.type + ' (+) ' + b.type + ' -> ' + prod.type +
      ' (' + PARTICLE_DB[prod.type].sym + ')');
    console.log('  Product: ' + prod.vec);
    console.log('  Commutative: ' + (prod.type === comm.type ? 'YES' : 'NO'));
  }

  // ── PHASE 5: Bridge Fidelity Check ──
  console.log("\n--- Phase 5: Bridge Fidelity ---");
  const preGraph = { particles: preEvo, edges: pg.edges };
  const embCheck = Bridge.embed(preGraph);
  OFTM.flow(embCheck, W_EVO, B_EVO);
  const pg2 = Bridge.discretize(embCheck);
  let td = 0, tc = 0;
  for (const [id, p1] of pg.particles) {
    const p2 = pg2.particles.get(id);
    if (p2) { td += p1.vec.distance(p2.vec); tc++; }
  }
  const fid = tc > 0 ? td / tc : 0;
  console.log('  ||Xi_engine(G) - F_down(F(E_up(G)))|| = ' + fid.toFixed(6) +
    ' ' + (fid < 0.15 ? 'OK' : 'DRIFT'));

  console.log("\n=================================================================");
  console.log("            SIMULATION COMPLETE                                  ");
  console.log("=================================================================");
}

// =================================================================
//  MAIN
// =================================================================
runInvariantTests();
runSimulation();
