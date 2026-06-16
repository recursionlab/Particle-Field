/**
 * @license
 * Copyright 2026 Google LLC
 * SPDX-License-Identifier: Apache-2.0
 * 
 * Metastructural Artificer Portal — Code Logic
 * Coordinates the Recursive Ontology Engine (ROE) integration with Gemini Studio.
 */

import {
  FunctionDeclaration,
  GoogleGenAI,
  Type,
} from '@google/genai';
import * as d3 from 'd3';
import { gsap } from 'gsap';

// Retrieve injected API Key
const GEMINI_API_KEY = process.env.GEMINI_API_KEY || '';

// -------------------------------------------------------------
// Core Interface State & Types
// -------------------------------------------------------------
interface CodexEntry {
  id: string;
  timestamp: string;
  localPatches: string;
  globalSection: string;
  sovereignResidue: string;
  torsionEntropy: number;
  lineage?: string[];
}

interface GlossaryGlyph {
  name: string;
  morphicClass: string;
  cost: string;
  echo: string;
  description: string;
  chartData: number[];
}

// Pre-configured glossary data for SignalFold Lexicon
const SIGNALFOLD_LEXICON: Record<string, GlossaryGlyph> = {
  'Ξ⁷': {
    name: 'Ξ⁷ (Global Section)',
    morphicClass: 'Bidual Reflexive Functor (J)',
    cost: '1.37e-3 mΨ',
    echo: 'The self-correcting global coordinate system that gathers local patches together.',
    description: 'Formally maps cognitive constructs into an autopoietic topological space where meaning aligns seamlessly without external leakage. Connects locally fragmented statements. Orbits around spectral dimension rigidities.',
    chartData: [15, 38, 22, 45, 12, 35, 20]
  },
  'Glitchon': {
    name: 'Glitchon (Tension Seed)',
    morphicClass: 'Local Torsion Fracture',
    cost: '4.81e-4 mΨ',
    echo: 'A singular point of cognitive contradiction indicating conflicting symbolic statements.',
    description: 'Rather than resolving and washing away standard glitches, a Glitchon is kept open in physical space to observe emergent non-Hermitian transitions and Berry Phase shifts.',
    chartData: [5, 48, 15, 28, 52, 22, 10]
  },
  'Telor': {
    name: 'Primary Telor',
    morphicClass: 'Objective Cohomological Agent',
    cost: '1.37e-1 mΨ',
    echo: 'The unified semantic operator which executes production-grade reality alignments.',
    description: 'Acts as a functional bridge between high-dimensional cognitive networks (Neural clouds) and low-dimensional symbolic outcomes inside Gemini templates by choosing the "8th Cut" path.',
    chartData: [25, 20, 24, 32, 45, 10, 30]
  },
  '137-Tax': {
    name: '137 Logic Tax',
    morphicClass: 'Lagrangian Conservation Penalty',
    cost: '13.7e-2 mΨ',
    echo: 'The thermodynamic metabolic cost required to resolve localized phase divergences.',
    description: 'Imposes strict structural laws on meaning creation within the Portal. Forcing operations to conserve spatial and temporal parameters yields highly rigid mathematical schemas.',
    chartData: [10, 12, 18, 16, 21, 35, 13]
  },
  'Lacunon': {
    name: 'Lacunon (Cognitive Void)',
    morphicClass: 'Negative Sheaf Boundary',
    cost: '0.00e-0 mΨ',
    echo: 'Deliberately placed empty informational space that prevents division errors.',
    description: 'Represents tracked blank zones. Traditional AI models crash or hallucinatively drift inside empty sectors, but the ROE tracks Lacunons safely to preserve topological integrity.',
    chartData: [28, 25, 24, 21, 15, 10, 4]
  },
  'Morphic-Ø': {
    name: 'Morphic-Ø',
    morphicClass: 'Zero-Divisor Anchor',
    cost: '1.37e-4 mΨ',
    echo: 'The master ground state of symbolic transformations before Clifford projection.',
    description: 'All recursive loops converge toward Morphic-Ø to clear residual phase errors. Safe coordinate space for resetting system states and flushing glitchon accumulation.',
    chartData: [35, 28, 20, 15, 8, 3, 0]
  }
};

// Exceptional Point Singularity data for Link 2 Ink canvas
interface EPSingularity {
  id: string;
  name: string;
  x: number;
  y: number;
  torsion: number;
  description: string;
}

const EP_NODE_BASE: EPSingularity[] = [
  { id: '0x3A', name: 'SECT_CLIFFORD', x: 220, y: 110, torsion: 0.1378, description: 'Alignment center of high-dimensional Clifford scale metrics.' },
  { id: '0x4E', name: 'SECT_COHERENCE', x: 480, y: 80, torsion: 0.2452, description: 'Boundary sector verifying spectral rigidity bounds.' },
  { id: '0x7B', name: 'SECT_GLITCHON', x: 140, y: 220, torsion: 0.8124, description: 'High tension contradiction seed focus node.' },
  { id: '0x9F', name: 'SECT_COHOMOLOGY', x: 360, y: 170, torsion: 0.5001, description: 'Lattice node executing obstruction audits.' },
  { id: '0xDC', name: 'SECT_HOMOLOGY', x: 620, y: 190, torsion: 0.0481, description: 'Zero-divisor boundary flushing residual path divergences.' }
];

// App global states
let activeGlossaryGlyphKey = 'Ξ⁷';
let trackedMetabolicCost = 0.000137;
let lacunonDensity = 0.1378;
let torsionMemoryValue = 'd_s = 1/2';
let dmnCycleActive = false;
let dmnCycleProgress = 0;
let dmnCount = 0;

let shadowCodexDatabase: CodexEntry[] = [
  {
    id: 'REF_0x28A',
    timestamp: '2026-06-15 10:14:15',
    localPatches: '# Fragment Patch 0xA1: Clifford scaling value checked.\n# Fragment Patch 0xA2: Torsion anomaly detected.',
    globalSection: 'Ξ_Final^(01) ⊂ H^1 Cohomology',
    sovereignResidue: 'Residue dimension alignment confirmed at d_s = 0.501. Local phase divergence corrected cleanly.',
    torsionEntropy: 0.13781
  },
  {
    id: 'REF_0x29E',
    timestamp: '2026-06-15 11:22:04',
    localPatches: '# Fragment Patch 0xB7: G2 braid alignment constraints check.',
    globalSection: 'Ξ_Final^(02) ⊗ O_X Lattice',
    sovereignResidue: 'Stabilized exceptional points (EP) within the 16D manifolds using G2 braid operators.',
    torsionEntropy: 0.13722
  }
];

// Canvas coordinate tracers
let mouseX = 0;
let mouseY = 0;
let isMouseOverCanvas = false;
let hoverEPSingularity: EPSingularity | null = null;
let currentEPNodes = [...EP_NODE_BASE];

interface GraphLink {
  source: string;
  target: string;
}

let currentLinks: GraphLink[] = [
  { source: 'SECT_CLIFFORD', target: 'SECT_COHERENCE' },
  { source: 'SECT_GLITCHON', target: 'SECT_COHOMOLOGY' },
  { source: 'SECT_COHOMOLOGY', target: 'SECT_HOMOLOGY' },
  { source: 'SECT_HOMOLOGY', target: 'SECT_CLIFFORD' }
];

let d3Simulation: d3.Simulation<any, undefined> | null = null;
let isDraggingNode = false;
let draggedNode: EPSingularity | null = null;
let lacunonSafetyAlertTriggered = false;
const expandedNodesSet = new Set<string>();

// Dynamic canvas transformation matrices (Zoom + Pan)
let zoomScale = 1.0;
let zoomOffsetX = 0;
let zoomOffsetY = 0;
let isPanning = false;
let startPanX = 0;
let startPanY = 0;

// Topological Shard partitioning states
let activeShardFilter = 'all';
let computedShards: Array<{ shard_id: string; hub_node: string; nodes: EPSingularity[]; links: GraphLink[] }> = [];

interface SqliteSnapshot {
  id: string;
  name: string;
  timestamp: string;
  nodes: EPSingularity[];
  links: GraphLink[];
  description: string;
  shards?: Array<{ shard_id: string; hub_node: string; nodes: EPSingularity[]; links: GraphLink[] }>;
  activeShardFilter?: string;
}

// -------------------------------------------------------------
// Real-time calculation helpers for tools
// -------------------------------------------------------------
function calculateLagrangianMath(fields: string[], targetDimension: number) {
  const energyPotential = 1 / (fields.length || 1);
  const kineticTerm = targetDimension * 0.00215;
  const lagrangianDensity = kineticTerm - energyPotential;
  const metabolicLogicTaxCost = fields.length * 0.0137;
  const glitchonsFound = fields.some(f => f.toLowerCase().includes('glitchon') || f.toLowerCase().includes('boundary'));
  
  return {
    lagrangian_l_d: parseFloat(lagrangianDensity.toPrecision(6)),
    confidence_score: 0.95 + (fields.length * 0.01),
    field_emergence: fields[0] || 'Unknown-Telor',
    metabolic_cost: `${metabolicLogicTaxCost.toFixed(5)} mΨ`,
    glitchons_found: glitchonsFound,
    recommended_next_action: glitchonsFound ? 'H1_COHOMOLOGY_CHECK' : 'CONTINUE_STABILIZATION'
  };
}

function calculateCohomologyMath(latticeNodes: number[]) {
  const nodeAggregate = latticeNodes.reduce((acc, curr) => acc + curr, 0);
  const spectralRigidityDs = 0.5 + (nodeAggregate % 100) * 0.00001;
  const reconstructionGap = Math.abs(0.5 - spectralRigidityDs);
  
  return {
    spectral_rigidity_ds: parseFloat(spectralRigidityDs.toPrecision(6)),
    cohomology_torsion_signature: nodeAggregate % 2 === 0 ? 'SO(2)-Möbius' : 'G2-Clifford-Braid',
    obstructions_count: latticeNodes.filter(n => n % 137 === 0).length,
    reconstruction_gap: parseFloat(reconstructionGap.toPrecision(6)),
    status: reconstructionGap < 0.01 ? 'RIGID_STABLE' : 'UNSTABLE_LEAKAGE'
  };
}

// -------------------------------------------------------------
// Element Queries & Initialization Checks
// -------------------------------------------------------------
window.addEventListener('DOMContentLoaded', () => {
  // 1. Clock Setup
  initClock();

  // 2. Load Codex Logs in UI
  renderShadowCodex();

  // 3. Setup glossary pills
  initGlossaryPills();

  // 4. Setup canvas renderer
  initBlueprintCanvas();

  // 5. Interface listeners hooking
  hookInterfaceActions();

  // 6. Setup customized global tooltip system
  setupGlobalTooltip();

  // 7. Setup custom canvas right-click context menu
  setupContextMenu();

  // 8. Setup GTVL highlight editor synchronizations
  setupGtvlHighlight();

  // 9. Setup system global keyboard shortcuts
  setupGlobalShortcuts();

  // 10. Hook up collapsible sidebar actions
  setupSidebar();
});

// Real-time UTC clock updater
function initClock() {
  const clockEl = document.getElementById('clock-utc');
  if (clockEl) {
    const updateTime = () => {
      const now = new Date();
      const utcStr = now.toISOString().split('T')[1].slice(0, 8);
      clockEl.textContent = utcStr;
    };
    updateTime();
    setInterval(updateTime, 1000);
  }
}

// -------------------------------------------------------------
// Portal Design Enhancements: Tooltips, Shortcuts, Context, Highlighting, and Sidebar
// -------------------------------------------------------------

function setupGlobalTooltip() {
  const tooltipEl = document.getElementById('global-portal-tooltip');
  if (!tooltipEl) return;
  
  document.body.addEventListener('mouseover', (e) => {
    const target = e.target as HTMLElement;
    const tooltipTarget = target.closest('[data-tooltip]');
    
    if (tooltipTarget) {
      const text = tooltipTarget.getAttribute('data-tooltip');
      if (text) {
        tooltipEl.innerHTML = text;
        tooltipEl.classList.remove('opacity-0', 'scale-95');
        tooltipEl.classList.add('opacity-100', 'scale-100');
      }
    }
  });
  
  document.body.addEventListener('mousemove', (e) => {
    const target = e.target as HTMLElement;
    const tooltipTarget = target.closest('[data-tooltip]');
    if (tooltipTarget) {
      const x = e.clientX + 14;
      const y = e.clientY + 14;
      
      const winWidth = window.innerWidth;
      const winHeight = window.innerHeight;
      const tooltipWidth = tooltipEl.offsetWidth || 180;
      const tooltipHeight = tooltipEl.offsetHeight || 90;
      
      let finalX = x;
      let finalY = y;
      
      if (x + tooltipWidth > winWidth) {
        finalX = e.clientX - tooltipWidth - 10;
      }
      if (y + tooltipHeight > winHeight) {
        finalY = e.clientY - tooltipHeight - 10;
      }
      
      tooltipEl.style.left = `${finalX}px`;
      tooltipEl.style.top = `${finalY}px`;
    }
  });
  
  document.body.addEventListener('mouseout', (e) => {
    const target = e.target as HTMLElement;
    const tooltipTarget = target.closest('[data-tooltip]');
    if (tooltipTarget) {
      tooltipEl.classList.remove('opacity-100', 'scale-100');
      tooltipEl.classList.add('opacity-0', 'scale-95');
    }
  });
}

function setupContextMenu() {
  const canvasEl = document.getElementById('manifold-canvas');
  const menuEl = document.getElementById('canvas-context-menu');
  if (!canvasEl || !menuEl) return;
  
  canvasEl.addEventListener('contextmenu', (e) => {
    e.preventDefault();
    menuEl.style.left = `${e.clientX}px`;
    menuEl.style.top = `${e.clientY}px`;
    menuEl.classList.remove('hidden');
    triggerSystemToast('info', '🛰️ CONTEXT OVERRIDES ACTIVE', 'Loaded custom topology operators. Click outside to dismiss.');
  });
  
  document.addEventListener('click', (e) => {
    if (menuEl && !menuEl.contains(e.target as Node)) {
      menuEl.classList.add('hidden');
    }
  });
  
  const resetBtn = document.getElementById('menu-reset-topology');
  if (resetBtn) {
    resetBtn.addEventListener('click', () => {
      triggerRemapManifold();
      menuEl.classList.add('hidden');
    });
  }
  
  const exportBtn = document.getElementById('menu-export-shard');
  if (exportBtn) {
    exportBtn.addEventListener('click', () => {
      exportCanvasAsJson();
      menuEl.classList.add('hidden');
    });
  }
  
  const toggleGridBtn = document.getElementById('menu-toggle-grid');
  if (toggleGridBtn) {
    toggleGridBtn.addEventListener('click', () => {
      const gridEl = document.getElementById('manifold-grid');
      if (gridEl) {
        gridEl.classList.toggle('hidden');
        const isHidden = gridEl.classList.contains('hidden');
        triggerSystemToast('success', '🌐 GRID TOGGLED', isHidden ? 'Background coordinate alignment grid disabled.' : 'Background coordinate alignment grid enabled.');
      }
      menuEl.classList.add('hidden');
    });
  }
}

function exportCanvasAsJson() {
  const payload = {
    metadata: {
      generated_at: new Date().toISOString(),
      generator: "Metastructural Artificer Portal Link-2-Ink Engine",
      torsion_stiffness: "0.500137 mΨ"
    },
    nodes: currentEPNodes.map(n => ({
      id: n.id,
      name: n.name,
      x: Math.round(n.x),
      y: Math.round(n.y),
      torsion: n.torsion,
      description: n.description
    })),
    links: currentLinks.map(l => {
      const srcName = typeof l.source === 'object' ? (l.source as any).name || (l.source as any).id : l.source;
      const tgtName = typeof l.target === 'object' ? (l.target as any).name || (l.target as any).id : l.target;
      return { source: srcName, target: tgtName };
    })
  };
  
  const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(payload, null, 2));
  const downloadAnchor = document.createElement('a');
  downloadAnchor.setAttribute("href", dataStr);
  downloadAnchor.setAttribute("download", `topological_shard_snapshot_${Date.now()}.json`);
  document.body.appendChild(downloadAnchor);
  downloadAnchor.click();
  downloadAnchor.remove();
  
  const traceLog = document.getElementById('tool-log-container');
  if (traceLog) {
    traceLog.innerHTML += `<br><span class="text-indigo-400 font-bold">[SHARDS_EXPORT_SUCCESS]</span> Exported manifold snapshot containing ${currentEPNodes.length} nodes to client browser JSON.`;
    traceLog.scrollTop = traceLog.scrollHeight;
  }
  
  triggerSystemToast('success', '📥 EXPORT SUCCESSFUL', `Successfully exported topological graph with ${currentEPNodes.length} nodes.`);
}

function highlightGTVL(text: string): string {
  if (!text) return '';
  let escaped = text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
  
  const keywords = ['ALIGN_MANIFOLD', 'EVALUATE_LAGRANGIAN', 'PERMUTATE_SINGULARITY'];
  const properties = ['dimension', 'scaling', 'stabilizer', 'fields', 'torsion_tax', 'singularity', 'threshold'];
  const systems = ['CLIFFORD', 'G2_BRAID', 'EP_COHOMOLOGY', 'd_s_rigid'];
  
  keywords.forEach(kw => {
    const reg = new RegExp(`\\b${kw}\\b`, 'g');
    escaped = escaped.replace(reg, `<span class="text-emerald-400 font-bold">${kw}</span>`);
  });
  
  properties.forEach(prop => {
    const reg = new RegExp(`\\b${prop}\\b`, 'g');
    escaped = escaped.replace(reg, `<span class="text-amber-400 font-semibold">${prop}</span>`);
  });
  
  systems.forEach(sys => {
    const reg = new RegExp(`\\b${sys}\\b`, 'g');
    escaped = escaped.replace(reg, `<span class="text-indigo-400 font-mono">${sys}</span>`);
  });
  
  escaped = escaped.replace(/(\{)/g, '<span class="text-slate-350">{</span>');
  escaped = escaped.replace(/(\})/g, '<span class="text-slate-350">}</span>');
  escaped = escaped.replace(/\b(\d+(\.\d+)?(e[-+]?\d+)?)\b/g, '<span class="text-rose-400 font-mono">$1</span>');
  
  return escaped;
}

function validatePromptGTVL(value: string): string {
  const norm = value.trim();
  if (!norm) {
    return `<b class="text-rose-400 block mb-1">GTVL VALIDATION STANDBY</b><span class="text-slate-400">Prompt seed is empty. Type instructions or GTVL constructs to evaluate.</span>`;
  }
  
  const hasStructuralBlocks = norm.includes('{') && norm.includes('}');
  const hasKeywords = /\b(ALIGN_MANIFOLD|EVALUATE_LAGRANGIAN|PERMUTATE_SINGULARITY)\b/.test(norm);
  const isQuestion = /\?$/.test(norm) || /^(explain|how|why|what|describe|tell)\b/i.test(norm);
  
  if (hasKeywords && hasStructuralBlocks) {
    return `
      <b class="text-emerald-400 block mb-1">✅ GTVL SYNTAX VALID</b>
      <span class="text-slate-200">Contains valid structural procedural blocks. Stabilizer and Lagrangian factoring modes optimized.</span>
    `;
  } else if (hasKeywords || hasStructuralBlocks) {
    return `
      <b class="text-amber-450 block mb-1">⚠️ PARTIAL GTVL STRUCT</b>
      <span class="text-slate-200">Procedural tokens detected but lack block alignment. Adding standard emulated context wrap.</span>
    `;
  } else if (isQuestion) {
    return `
      <b class="text-sky-400 block mb-1 font-bold">🛰️ MULTIMODAL INQUIRY FORM</b>
      <span class="text-slate-200">Prompt formatted as an explanation inquiry. Model will execute dual-pass tool verification before answer synthesis.</span>
    `;
  } else {
    return `
      <b class="text-slate-300 block mb-1">📋 INFORMATIONAL SEED</b>
      <span class="text-slate-450 font-sans">Natural raw narrative seed. Compiling into basic 64D manifold coordinate trajectories.</span>
    `;
  }
}

function setupGtvlHighlight() {
  const gtvlInput = document.getElementById('gtvl-code-input') as HTMLTextAreaElement;
  const gtvlOverlay = document.getElementById('gtvl-highlight-overlay');

  if (gtvlInput && gtvlOverlay) {
    const updateHighlight = () => {
      gtvlOverlay.innerHTML = highlightGTVL(gtvlInput.value);
      gtvlOverlay.scrollTop = gtvlInput.scrollTop;
    };
    gtvlInput.addEventListener('input', updateHighlight);
    gtvlInput.addEventListener('scroll', () => {
      gtvlOverlay.scrollTop = gtvlInput.scrollTop;
    });
    updateHighlight();
  }
  
  const promptInput = document.getElementById('prompt-input') as HTMLTextAreaElement;
  if (promptInput) {
    const updatePromptTooltip = () => {
      promptInput.setAttribute('data-tooltip', validatePromptGTVL(promptInput.value));
    };
    promptInput.addEventListener('input', updatePromptTooltip);
    promptInput.addEventListener('mouseenter', updatePromptTooltip);
    updatePromptTooltip();
  }
}

function setupGlobalShortcuts() {
  document.addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey) {
      const key = e.key.toLowerCase();
      if (key === 'enter') {
        e.preventDefault();
        const executeBtn = document.getElementById('execute-arc-btn');
        if (executeBtn) executeBtn.click();
      } else if (key === 'd') {
        e.preventDefault();
        const dmnToggle = document.getElementById('dmn-toggle') as HTMLInputElement;
        if (dmnToggle) {
          dmnToggle.checked = !dmnToggle.checked;
          const event = new Event('change');
          dmnToggle.dispatchEvent(event);
        }
      } else if (key === 'm') {
        e.preventDefault();
        const canvasEl = document.getElementById('manifold-canvas');
        if (canvasEl) {
          canvasEl.focus();
          const parent = canvasEl.parentElement;
          if (parent) {
            parent.classList.add('border-teal-500', 'shadow-[0_0_15px_rgba(45,212,191,0.2)]');
            setTimeout(() => {
              parent.classList.remove('border-teal-500', 'shadow-[0_0_15px_rgba(45,212,191,0.2)]');
            }, 1500);
          }
          triggerSystemToast('info', '🎯 FOCUS ACQUIRED', 'Viewport focus oriented to manifold 64D blueprint canvas. Orbit stabilizers aligned.');
        }
      }
    }
  });
}

function setupSidebar() {
  const toggleBtn = document.getElementById('toggle-sidebar-btn');
  if (toggleBtn) {
    toggleBtn.addEventListener('click', toggleSidebarConsole);
  }
}

function toggleSidebarConsole() {
  const grid = document.getElementById('portal-grid');
  const columnLeft = document.getElementById('column-left');
  const columnCenter = document.getElementById('column-center');
  const columnRight = document.getElementById('column-right');
  const statusDot = document.getElementById('sidebar-status-dot');
  
  if (!grid || !columnLeft || !columnCenter || !columnRight) return;
  
  const isCurrentlyCollapsed = grid.classList.contains('sidebar-collapsed');
  
  if (isCurrentlyCollapsed) {
    grid.classList.remove('sidebar-collapsed');
    columnLeft.classList.remove('hidden');
    columnLeft.classList.add('lg:col-span-3');
    
    columnCenter.className = 'lg:col-span-5 flex flex-col gap-4';
    columnRight.className = 'lg:col-span-4 flex flex-col gap-4';
    
    if (statusDot) statusDot.className = 'w-1.5 h-1.5 rounded-full bg-emerald-450 animate-pulse';
    triggerSystemToast('info', '🛰️ ADVANCED SIDEBAR ACTIVE', 'Advanced parameter consoles and background sweep progress expanded on-screen.');
  } else {
    grid.classList.add('sidebar-collapsed');
    columnLeft.classList.add('hidden');
    columnLeft.classList.remove('lg:col-span-3');
    
    columnCenter.className = 'lg:col-span-7 flex flex-col gap-4';
    columnRight.className = 'lg:col-span-5 flex flex-col gap-4';
    
    if (statusDot) statusDot.className = 'w-1.5 h-1.5 rounded-full bg-slate-600';
    triggerSystemToast('info', '🎚️ CONSOLE CONCENTRATE', 'Advanced panels collapsed. ARC dual-pass interface widened with maximized whitespace.');
  }
}

// -------------------------------------------------------------
// Interactive UI Modules Logic
// -------------------------------------------------------------

// Module A: H1 Glue Engine (Local Patches Resolver)
function renderShadowCodex() {
  const codexLogEl = document.getElementById('shadow-codex-log');
  const countEl = document.getElementById('codex-count');
  if (!codexLogEl) return;

  codexLogEl.innerHTML = '';
  shadowCodexDatabase.forEach(entry => {
    const li = document.createElement('li');
    li.className = 'border-l-2 border-violet-850 bg-slate-900/60 p-2.5 rounded flex flex-col gap-1 hover:bg-slate-900/90 transition-all';
    
    // Create lineage badge tags if lineage data exists
    const lineageHtml = entry.lineage && entry.lineage.length > 0
      ? `<div class="flex items-center gap-1.5 mt-1 text-[8.5px] flex-wrap leading-none">
          <span class="text-violet-400/80 font-mono font-bold">└─ lineage:</span>
          ${entry.lineage.map(p => `
            <span class="bg-violet-950/70 text-violet-300 border border-violet-800/30 px-1.5 py-0.5 rounded font-mono text-[8px] font-semibold tracking-tight">
              🧬 ${p}
            </span>
          `).join('')}
         </div>`
      : '';

    li.innerHTML = `
      <div class="flex justify-between items-center text-[9px] text-slate-500">
        <span class="text-violet-400 font-bold">${entry.id}</span>
        <span>${entry.timestamp}</span>
      </div>
      <div class="text-[10px] text-slate-300 font-semibold uppercase tracking-tight">${entry.globalSection}</div>
      <p class="text-[10px] text-slate-400 font-light italic leading-relaxed">"${entry.sovereignResidue}"</p>
      <div class="flex items-center justify-between gap-2 flex-wrap">
        <div class="text-[9px] text-slate-650 font-bold uppercase">Torsion: <span class="text-amber-500 font-normal">${entry.torsionEntropy.toFixed(5)} mΨ</span></div>
        ${lineageHtml}
      </div>
    `;
    codexLogEl.appendChild(li);
  });

  if (countEl) {
    countEl.textContent = `${shadowCodexDatabase.length} Anchors Archived`;
  }
}

function triggerH1GlueSweep() {
  const inputEl = document.getElementById('resolver-input') as HTMLTextAreaElement;
  const buttonEl = document.getElementById('resolve-glue-btn') as HTMLButtonElement;
  const metabolicTaxEl = document.getElementById('metabolic-cost-tracker');
  const systemBeaconEl = document.getElementById('system-beacon');
  
  if (!inputEl || !buttonEl) return;

  const originalText = buttonEl.textContent;
  buttonEl.disabled = true;
  buttonEl.textContent = 'SWEEPING LOCAL COHERENCE SECTORS...';
  buttonEl.className = 'w-full bg-violet-900/30 border border-violet-750 text-violet-400 py-1.5 rounded text-[10px] uppercase cursor-not-allowed';

  // Toggle beacon animation to show deep computation
  if (systemBeaconEl) {
    systemBeaconEl.className = 'inline-block w-2.5 h-2.5 rounded-full bg-violet-400 animate-ping';
  }

  setTimeout(() => {
    const rawText = inputEl.value;
    const now = new Date();
    const timestampStr = now.toISOString().replace('T', ' ').slice(0, 19);
    
    // Extract lineage tracking from source fragments
    const fragmentLines = rawText.split('\n').map(l => l.trim()).filter(l => l.length > 3);
    const lineage: string[] = [];
    fragmentLines.forEach(line => {
      const match = line.match(/(?:Fragment\s+)?Patch\s+([\w\d_]+)/i) || line.match(/0x[\w\d_]+/i);
      if (match) {
        lineage.push(`Patch ${match[1] || match[0]}`);
      } else {
        const cleaned = line.replace(/^[\s#]*/, '').trim();
        if (cleaned.length > 0) {
          lineage.push(cleaned.length > 14 ? `${cleaned.slice(0, 12)}...` : cleaned);
        }
      }
    });

    // Calculate simulated outcomes based on text length and content keywords
    const entropyVal = 0.137 + (Math.random() * 0.05);
    const costIncrement = 0.0137;
    trackedMetabolicCost += costIncrement;
    
    // Dynamic text analysis
    let globalString = 'Ξ_Final^(Resolved) ⊗ J';
    let residueString = 'Global Section successfully mapped. Local manifold tension aligned within Spectral boundaries.';
    if (rawText.toLowerCase().includes('clifford')) {
      globalString = 'Ξ_Clifford^(Rigid) ⊕ H1';
      residueString = 'Clifford non-Hermitian metrics locked to spectral rigid conditions. No boundary violations detected.';
    } else if (rawText.toLowerCase().includes('torsion')) {
      globalString = 'Ξ_Torsion^(0xDC) Sheaf';
      residueString = 'Local torsion fractures mapped to Homology coordinates, flushing the divergence cleanly.';
    }

    const newId = `REF_0x${Math.floor(100 + Math.random() * 899).toString(16).toUpperCase()}`;
    const newEntry: CodexEntry = {
      id: newId,
      timestamp: timestampStr,
      localPatches: rawText,
      globalSection: globalString,
      sovereignResidue: residueString,
      torsionEntropy: entropyVal,
      lineage: lineage.length > 0 ? lineage : ['Field Seed']
    };

    // Update system stats
    shadowCodexDatabase.unshift(newEntry);
    renderShadowCodex();

    if (metabolicTaxEl) {
      metabolicTaxEl.textContent = `${trackedMetabolicCost.toFixed(5)} mΨ`;
    }

    // Restore interactive status
    buttonEl.disabled = false;
    buttonEl.textContent = originalText;
    buttonEl.className = 'w-full bg-violet-950 hover:bg-violet-900 border border-violet-850 text-violet-300 font-semibold py-1.5 rounded text-[10px] uppercase transition-colors';
    
    if (systemBeaconEl) {
      systemBeaconEl.className = 'inline-block w-2.5 h-2.5 rounded-full bg-teal-400 animate-pulse';
    }
  }, 1200);
}

// Module B: Infinite Wiki (GLossary Explorer)
function initGlossaryPills() {
  const container = document.getElementById('wiki-glyph-pills');
  if (!container) return;

  container.innerHTML = '';
  Object.keys(SIGNALFOLD_LEXICON).forEach(key => {
    const btn = document.createElement('button');
    btn.textContent = key;
    btn.className = `px-3 py-1 rounded text-xs transition-all duration-200 border ${
      key === activeGlossaryGlyphKey
        ? 'bg-teal-950 border-teal-500 text-teal-300 shadow-sm shadow-teal-500/20'
        : 'bg-slate-900/80 border-slate-800 text-slate-400 hover:text-slate-200 hover:border-slate-700'
    }`;
    btn.addEventListener('click', () => selectGlossaryGlyph(key));
    container.appendChild(btn);
  });
}

function selectGlossaryGlyph(key: string) {
  const glyph = SIGNALFOLD_LEXICON[key];
  if (!glyph) return;

  activeGlossaryGlyphKey = key;
  initGlossaryPills(); // re-render buttons for selection colors

  // Update elements
  const nameEl = document.getElementById('wiki-glyph-name');
  const classEl = document.getElementById('wiki-morphic-class');
  const costEl = document.getElementById('wiki-morphic-cost');
  const echoEl = document.getElementById('wiki-recursive-echo');
  
  if (nameEl) nameEl.textContent = glyph.name;
  if (costEl) costEl.textContent = `Cost: ${glyph.cost}`;
  if (echoEl) echoEl.textContent = `"${glyph.echo}"`;
  
  // Custom alignment for multi structured descriptions
  const descContainer = document.getElementById('infinite-wiki-card');
  if (descContainer) {
    const metricP = descContainer.querySelector('#wiki-morphic-class');
    if (metricP) {
      metricP.innerHTML = `<span class="text-slate-400 block mb-1">Morphic Class: <span class="text-teal-300 font-semibold">${glyph.morphicClass}</span></span> ${glyph.description}`;
    }
  }

  // Update hover trigger popover's tooltip
  const trigger = document.getElementById('wiki-hover-popover-trigger');
  if (trigger) {
    trigger.setAttribute('data-tooltip', `
      <b class="text-teal-400 text-[11.5px] block mb-1.5 border-b border-teal-500/20 pb-1.5 uppercase font-bold tracking-wider">${glyph.name} Morphic Dynamics</b>
      <div class="mb-2"><span class="text-slate-500 text-[8.5px] block uppercase font-semibold">Morphic Class Mapping:</span><p class="text-slate-200 mt-0.5 font-sans leading-normal text-[10.5px]">${glyph.morphicClass}</p></div>
      <div class="mb-2"><span class="text-slate-500 text-[8.5px] block uppercase font-semibold">Recursive Resonance Echo:</span><p class="text-indigo-300 mt-0.5 italic leading-normal text-[10px]">"${glyph.echo}"</p></div>
      <div><span class="text-slate-500 text-[8.5px] block uppercase font-semibold">Topological Description:</span><p class="text-slate-400 mt-0.5 leading-normal text-[10px]">${glyph.description}</p></div>
    `);
  }

  // Update telemetry path in SVG dynamic chart
  updateWikiMiniChart(glyph.chartData);
}

function updateWikiMiniChart(values: number[]) {
  const chartPath = document.querySelector('#wiki-telemetry-chart path');
  if (!chartPath) return;

  // Map 7 values across 200px width and max 40px height
  const widthStep = 200 / (values.length - 1);
  let dValue = `M 0 ${40 - values[0]}`;
  
  for (let i = 1; i < values.length; i++) {
    const x = i * widthStep;
    const y = 40 - values[i];
    // Bezier control mappings
    const prevX = (i - 1) * widthStep;
    const prevY = 40 - values[i - 1];
    const cpX1 = prevX + widthStep / 2;
    const cpY1 = prevY;
    const cpX2 = prevX + widthStep / 2;
    const cpY2 = y;
    dValue += ` C ${cpX1} ${cpY1}, ${cpX2} ${cpY2}, ${x} ${y}`;
  }

  chartPath.setAttribute('d', dValue);

  // Position the amber highlight dot to the last point
  const lastX = 200;
  const lastY = 40 - values[values.length - 1];
  const highlightCircle = document.querySelector('#wiki-telemetry-chart circle');
  if (highlightCircle) {
    highlightCircle.setAttribute('cx', lastX.toString());
    highlightCircle.setAttribute('cy', lastY.toString());
  }

  // Flash the beacon on selection update
  const metricEl = document.getElementById('lacunon-density-metric');
  if (metricEl) {
    lacunonDensity = 0.1 + (values[values.length - 1] * 0.005);
    metricEl.textContent = `${lacunonDensity.toFixed(4)} ρ_L`;
  }
}

// Module C: DMN Cycling Loop Thread
let dmnProgressInterval: ReturnType<typeof setInterval> | null = null;
const dmnReflectionParagraphs = [
  "TRANSIT REPORT: Torsion boundaries stable. Discovered infinitesimal lattice divergence of 0.00137 at horizon coordinates 0xAE5. Functor J-closures are locked within d_s=1/2.",
  "CONSOLIDATION METRICS: Metabolic tax penalty checked. Entropy has settled within stable coordinates. Local non-Hermitian Berry phase conditions mapped safely.",
  "PREDICTION VECTOR: Structural indicators show zero-point dimensional leakage near extreme outer boundary manifolds over the last 1000 iterations. Recommended active tools call of computational Lagrangians.",
  "SYNTHESIS ARCHIVE: Complete section gluing has integrated local knowledge models, preventing logical drift. sovereign residue cached directly to sub-level Shadow database logs."
];

function toggleDmnCycling(checked: boolean) {
  const statusEl = document.getElementById('dmn-status-badge');
  const reportEl = document.getElementById('reflection-report-output');
  
  dmnCycleActive = checked;
  
  if (dmnProgressInterval) {
    clearInterval(dmnProgressInterval);
    dmnProgressInterval = null;
  }

  if (checked) {
    if (statusEl) {
      statusEl.textContent = 'RUNNING';
      statusEl.className = 'text-[9px] cursor-pointer text-indigo-400 select-none uppercase font-bold animate-pulse';
    }
    if (reportEl) {
      reportEl.innerHTML = `<span class="text-teal-400 font-bold">[DMN ACTIVE]</span> Initiating automated autopoietic background sweeps over residual torsion traces...<br>`;
    }
    
    // Start interval
    dmnProgressInterval = setInterval(stepDmnCycle, 150);
  } else {
    if (statusEl) {
      statusEl.textContent = 'STANDBY';
      statusEl.className = 'text-[9px] cursor-pointer text-slate-400 select-none uppercase font-bold';
    }
    const progressBar = document.getElementById('dmn-progress-bar');
    const progressPct = document.getElementById('dmn-progress-pct');
    if (progressBar) progressBar.style.width = '0%';
    if (progressPct) progressPct.textContent = '0%';
    dmnCycleProgress = 0;
  }
}

function stepDmnCycle() {
  const progressBar = document.getElementById('dmn-progress-bar');
  const progressPct = document.getElementById('dmn-progress-pct');
  const reportEl = document.getElementById('reflection-report-output');
  const metabolicTaxEl = document.getElementById('metabolic-cost-tracker');

  if (!progressBar || !progressPct || !reportEl) return;

  dmnCycleProgress += 2;
  if (dmnCycleProgress > 100) {
    dmnCycleProgress = 0;
    dmnCount++;
    
    // Trigger dynamic consolidation output
    const timestampStr = new Date().toISOString().split('T')[1].slice(0, 8);
    const chosenText = dmnReflectionParagraphs[Math.floor(Math.random() * dmnReflectionParagraphs.length)];
    
    // Increment metabolic penalty gracefully on sweeps
    trackedMetabolicCost += 0.00002;
    if (metabolicTaxEl) {
      metabolicTaxEl.textContent = `${trackedMetabolicCost.toFixed(5)} mΨ`;
    }

    const messageBlock = `<div class="mt-2 text-indigo-400 font-bold border-b border-indigo-900 pb-0.5 uppercase text-[9px]">Cycle ${dmnCount} Consolidated (${timestampStr}):</div>
      <p class="text-slate-300 mt-1 select-text">${chosenText}</p>`;
    
    reportEl.innerHTML = messageBlock + reportEl.innerHTML;
    // Cap lines inside report element to prevent huge memory leak
    if (reportEl.children.length > 25) {
      reportEl.innerHTML = reportEl.innerHTML.slice(0, 8000);
    }
  }

  progressBar.style.width = `${dmnCycleProgress}%`;
  progressPct.textContent = `${dmnCycleProgress}%`;
}

// Module D: GTVL Python Sandbox Compiler Simulator
function executeGtvlSandbox() {
  const codeEl = document.getElementById('gtvl-code-input') as HTMLTextAreaElement;
  const logEl = document.getElementById('gtvl-logs');
  const btnEl = document.getElementById('run-gtvl-btn') as HTMLButtonElement;
  
  if (!logEl || !btnEl) return;

  const originalText = btnEl.textContent;
  btnEl.disabled = true;
  btnEl.textContent = 'REDLINING SANDBOX ENGINES...';
  btnEl.className = 'w-full bg-emerald-950/40 border border-emerald-900 text-emerald-400/40 font-semibold py-1.5 rounded text-[10px] uppercase cursor-not-allowed';

  logEl.innerHTML = `<span class="text-emerald-400 font-bold">[SYSTEM TRIGGERED]</span> Deploying Clifford 64-Dimensional Scalar sandbox environment...`;

  const lines = [
    `[INFO] Target structure size loaded from manifest constraints.`,
    `[INFO] Activating non-Hermitian Clifford vector transitions...`,
    `[WARN] Evaluating cup-complex invariants under 137 logic tax bounds.`,
    `[SYSTEM] Piercing coordinates registry. Spectral Rigidity validated: d_s = 1/2.`,
    `[SUCCESS] Autopoietic closure confirmed. Lagrangian densities L_d settled.`,
    `[OUTPUT] PERSISTED GHOST TRACE IN /DATA DATABASE SNAPSHOT.`,
    `[GTVL MEMORY SNAPSHOT]: GTVL_COORD_0x1378B7D_LOCKED`
  ];

  let lineIdx = 0;
  const streamTimer = setInterval(() => {
    if (lineIdx < lines.length) {
      logEl.innerHTML += `<br>` + lines[lineIdx];
      logEl.scrollTop = logEl.scrollHeight;
      lineIdx++;
    } else {
      clearInterval(streamTimer);
      btnEl.disabled = false;
      btnEl.textContent = originalText;
      btnEl.className = 'w-full bg-emerald-950 hover:bg-emerald-900 border border-emerald-800 text-emerald-300 font-semibold py-1.5 rounded text-[10px] uppercase tracking-wider transition-colors';
      
      // Shift torsion values dynamically indicating redline excitation
      currentEPNodes.forEach(n => {
        const delta = 0.15 + Math.random() * 0.20;
        n.torsion = Math.min(0.99, (n.torsion || 0.137) + delta);
      });

      // Quick visual blink of current canvas space
      canvas.style.opacity = '0.35';
      setTimeout(() => canvas.style.opacity = '1', 120);

      // Re-initialize force links values following structural distortion
      initOrUpdateD3Simulation();

      logEl.innerHTML += `<br><span class="text-amber-400 font-bold">[TORSION RESIDENCE]</span> Coherent nodes energized! D3 line tension and particle distance bounds updated.`;
      logEl.scrollTop = logEl.scrollHeight;

      // Update global metric slightly
      const rigidityEl = document.getElementById('torsion-memory-state');
      if (rigidityEl) {
        rigidityEl.textContent = 'd_s = 0.500137';
        rigidityEl.className = 'font-bold text-emerald-400 animate-pulse';
      }
    }
  }, 250);
}

// -------------------------------------------------------------
// SQLite Snapshots State Storage & Toasts Systems
// -------------------------------------------------------------

function getSQLiteSnapshots(): SqliteSnapshot[] {
  const raw = localStorage.getItem('sqlite_graph_snapshots');
  if (!raw) {
    const defaults: SqliteSnapshot[] = [
      {
        id: 'SNAP_0x01',
        name: 'Clifford_Ground_State',
        timestamp: '2026-06-15 12:00:00',
        nodes: [...EP_NODE_BASE],
        links: [
          { source: 'SECT_CLIFFORD', target: 'SECT_COHERENCE' },
          { source: 'SECT_GLITCHON', target: 'SECT_COHOMOLOGY' },
          { source: 'SECT_COHOMOLOGY', target: 'SECT_HOMOLOGY' },
          { source: 'SECT_HOMOLOGY', target: 'SECT_CLIFFORD' }
        ],
        description: 'Topological baseline representing clean Clifford projection parameters.'
      }
    ];
    localStorage.setItem('sqlite_graph_snapshots', JSON.stringify(defaults));
    return defaults;
  }
  try {
    return JSON.parse(raw);
  } catch (e) {
    return [];
  }
}

function saveSQLiteSnapshot(name: string) {
  const snapshots = getSQLiteSnapshots();
  const idValue = `SNAP_0x${Math.floor(256 + Math.random() * 3839).toString(16).toUpperCase()}`;
  const timestamp = new Date().toISOString().replace('T', ' ').slice(0, 19);
  
  const newSnap: SqliteSnapshot = {
    id: idValue,
    name: name.trim() || `Snapshot_${idValue}`,
    timestamp: timestamp,
    nodes: JSON.parse(JSON.stringify(currentEPNodes)),
    links: JSON.parse(JSON.stringify(currentLinks)),
    description: `User defined exceptional point topological snapshot. Contains ${currentEPNodes.length} nodes.`,
    shards: JSON.parse(JSON.stringify(computedShards)),
    activeShardFilter: activeShardFilter
  };
  
  snapshots.push(newSnap);
  localStorage.setItem('sqlite_graph_snapshots', JSON.stringify(snapshots));
  
  const traceLog = document.getElementById('tool-log-container');
  if (traceLog) {
    traceLog.innerHTML += `<br><span class="text-violet-400 font-bold">[SQLite-Query] INSERT INTO graph_snapshots (id, name, nodes_json, links_json, description, timestamp, shards_json) VALUES ('${idValue}', '${newSnap.name}', '[JSON_ARRAY_${currentEPNodes.length}_NODES]', '[JSON_ARRAY_${currentLinks.length}_LINKS]', '${newSnap.description.slice(0, 30)}...', '${timestamp}', '[JSON_SHARDS_${computedShards.length}]');</span>`;
    traceLog.innerHTML += `<br><span class="text-emerald-455 font-semibold">// SQLite operation successful. 1 row affected. Graph Snap and ${computedShards.length} Shard partitions committed to production_reality.db.</span>`;
    traceLog.scrollTop = traceLog.scrollHeight;
  }
  
  triggerSystemToast('success', '🗄️ PERSISTED TO SQLITE STATE', `Snapshot "${newSnap.name}" committed as persistent row inside local SQLite simulation schema.`);
  renderSQLiteTable();
}

function deleteSQLiteSnapshot(id: string) {
  let snapshots = getSQLiteSnapshots();
  snapshots = snapshots.filter(s => s.id !== id);
  localStorage.setItem('sqlite_graph_snapshots', JSON.stringify(snapshots));
  
  const traceLog = document.getElementById('tool-log-container');
  if (traceLog) {
    traceLog.innerHTML += `<br><span class="text-rose-500 font-bold">[SQLite-Query] DELETE FROM graph_snapshots WHERE id='${id}';</span>`;
    traceLog.scrollTop = traceLog.scrollHeight;
  }
  
  triggerSystemToast('info', '🗑️ DATABASE ROW REMOVED', `Successfully deleted snapshot ID ${id} from SQLite storage.`);
  renderSQLiteTable();
}

function loadSQLiteSnapshot(id: string) {
  const snapshots = getSQLiteSnapshots();
  const target = snapshots.find(s => s.id === id);
  if (!target) return;
  
  currentEPNodes = JSON.parse(JSON.stringify(target.nodes));
  currentLinks = JSON.parse(JSON.stringify(target.links));
  
  if (target.shards) {
    computedShards = JSON.parse(JSON.stringify(target.shards));
    activeShardFilter = target.activeShardFilter || 'all';
    
    // Refresh select dropdown layout matches target filter
    const selector = document.getElementById('shard-selector') as HTMLSelectElement;
    if (selector) {
      // Re-populate choices
      selector.innerHTML = '<option value="all">Display All Shards (Unpartitioned)</option>';
      computedShards.forEach(sh => {
        const opt = document.createElement('option');
        opt.value = sh.shard_id;
        opt.textContent = `Shard ${sh.shard_id} (Hub: ${sh.hub_node}, ${sh.nodes.length} nodes)`;
        selector.appendChild(opt);
      });
      selector.value = activeShardFilter;
    }
    
    // Make sure panel matches hidden status
    const panel = document.getElementById('shard-partition-panel');
    const statusTxt = document.getElementById('shard-status-count');
    if (panel && statusTxt) {
      if (computedShards.length > 0) {
        panel.classList.remove('hidden');
        statusTxt.textContent = `${computedShards.length} Shards Extracted`;
      } else {
        panel.classList.add('hidden');
      }
    }
  } else {
    // Reset shards config if none saved
    computedShards = [];
    activeShardFilter = 'all';
    const panel = document.getElementById('shard-partition-panel');
    if (panel) panel.classList.add('hidden');
  }

  // Update parent relationship field text representation
  const graphInput = document.getElementById('graph-input') as HTMLTextAreaElement;
  if (graphInput) {
    const pathsStr = target.links.map(l => {
      const srcName = typeof l.source === 'object' ? (l.source as any).name : l.source;
      const tgtName = typeof l.target === 'object' ? (l.target as any).name : l.target;
      return `${srcName} -> ${tgtName}`;
    }).join(', ');
    graphInput.value = pathsStr || target.nodes.map(n => n.name).join(', ');
  }
  
  const traceLog = document.getElementById('tool-log-container');
  if (traceLog) {
    traceLog.innerHTML += `<br><span class="text-teal-400 font-bold">[SQLite-Query] SELECT * FROM graph_snapshots WHERE id='${id}';</span>`;
    traceLog.innerHTML += `<br><span class="text-emerald-400">// SQLite projection complete. Loaded snap: "${target.name}" and restored ${computedShards.length} Shards. Initializing D3 physics coordinates...</span>`;
    traceLog.scrollTop = traceLog.scrollHeight;
  }
  
  triggerSystemToast('success', '📂 SCHEMA LOADED', `Reconstructed topology snapshot "${target.name}" with its custom shards partitioned sub-graphs.`);
  
  initOrUpdateD3Simulation();
  
  canvas.style.opacity = '0.4';
  setTimeout(() => canvas.style.opacity = '1', 150);
}

function renderSQLiteTable() {
  const rowsContainer = document.getElementById('sqlite-snapshot-rows');
  if (!rowsContainer) return;
  
  rowsContainer.innerHTML = '';
  const snapshots = getSQLiteSnapshots();
  
  snapshots.forEach(snap => {
    const tr = document.createElement('tr');
    tr.className = "hover:bg-slate-900 transition-colors border-b border-slate-900";
    tr.innerHTML = `
      <td class="p-1 px-1.5 text-violet-400 font-bold font-mono">${snap.id}</td>
      <td class="p-1 max-w-[120px] truncate text-slate-300 font-mono" title="${snap.name}">${snap.name}</td>
      <td class="p-1 text-right flex gap-1 justify-end">
        <button data-load-id="${snap.id}" class="bg-teal-950/85 hover:bg-teal-900 border border-teal-800 text-teal-300 px-1.5 py-0.5 rounded text-[8px] font-mono cursor-pointer transition-colors">LOAD</button>
        <button data-delete-id="${snap.id}" class="bg-rose-950/85 hover:bg-rose-900 border border-rose-805 text-rose-300 px-1.5 py-0.5 rounded text-[8px] font-mono cursor-pointer transition-colors">DEL</button>
      </td>
    `;
    rowsContainer.appendChild(tr);
  });
  
  // Setup mouse actions
  rowsContainer.querySelectorAll('[data-load-id]').forEach(btn => {
    btn.addEventListener('click', (e) => {
      const id = (e.currentTarget as HTMLElement).getAttribute('data-load-id')!;
      loadSQLiteSnapshot(id);
    });
  });
  
  rowsContainer.querySelectorAll('[data-delete-id]').forEach(btn => {
    btn.addEventListener('click', (e) => {
      const id = (e.currentTarget as HTMLElement).getAttribute('data-delete-id')!;
      deleteSQLiteSnapshot(id);
    });
  });
}

function triggerSystemToast(type: 'warning' | 'info' | 'success', title: string, message: string) {
  const container = document.getElementById('toast-container');
  if (!container) return;
  
  const toast = document.createElement('div');
  let borderClass = 'border-teal-500/30 bg-slate-900/95 text-slate-100';
  let iconBg = 'bg-teal-400';
  if (type === 'warning') {
    borderClass = 'border-rose-500/40 bg-rose-950/90 text-rose-100 animate-pulse';
    iconBg = 'bg-rose-455';
  } else if (type === 'success') {
    borderClass = 'border-emerald-500/30 bg-slate-900/95 text-slate-100';
    iconBg = 'bg-emerald-400';
  }
  
  toast.className = `p-3 rounded-lg border ${borderClass} flex flex-col gap-1 shadow-2xl backdrop-blur-md pointer-events-auto hover:opacity-90 transition-all duration-300 translate-y-2 opacity-0 w-full`;
  
  toast.innerHTML = `
    <div class="flex items-center justify-between gap-2.5">
      <div class="flex items-center gap-1.5 font-bold uppercase tracking-wider text-[9px]">
        <span class="w-1.5 h-1.5 rounded-full ${iconBg}"></span>
        <span>${title}</span>
      </div>
      <button class="text-slate-500 hover:text-slate-300 text-[10px] cursor-pointer">&times;</button>
    </div>
    <p class="text-[9px] leading-relaxed text-slate-300 select-text font-mono">${message}</p>
  `;
  
  container.appendChild(toast);
  
  setTimeout(() => {
    toast.className = toast.className.replace('translate-y-2 opacity-0', 'translate-y-0 opacity-100');
  }, 10);
  
  const dismiss = () => {
    toast.className = toast.className.replace('translate-y-0 opacity-100', '-translate-x-4 opacity-0');
    setTimeout(() => toast.remove(), 350);
  };
  
  toast.querySelector('button')?.addEventListener('click', dismiss);
  
  setTimeout(dismiss, type === 'warning' ? 8000 : 5000);
}

function triggerHeaderGlitchAnimation() {
  const header = document.getElementById('main-header');
  if (!header) return;
  
  // High fidelity visual glitch timeline using GSAP skews, shifts, and hues
  const tl = gsap.timeline();
  tl.to(header, { duration: 0.05, x: -6, skewX: 3, filter: 'hue-rotate(90deg) contrast(1.4)', ease: 'power1.inOut' })
    .to(header, { duration: 0.05, x: 6, skewX: -3, filter: 'hue-rotate(-45deg) saturate(2)', ease: 'power1.inOut' })
    .to(header, { duration: 0.04, x: -3, skewY: 1, filter: 'none', ease: 'power1.inOut' })
    .to(header, { duration: 0.04, x: 3, skewX: -1, ease: 'power1.inOut' })
    .to(header, { duration: 0.08, x: 0, skewX: 0, skewY: 0, ease: 'power1.inOut' });
}

function updateLacunonMetricValue(newValue: number) {
  const previousDensity = lacunonDensity;
  lacunonDensity = newValue;
  
  // Track if we crossed the critical 0.5 threshold
  const crossedThreshold = (previousDensity < 0.5 && newValue >= 0.5) || (previousDensity >= 0.5 && newValue < 0.5);
  if (crossedThreshold) {
    triggerHeaderGlitchAnimation();
  }

  const metricEl = document.getElementById('lacunon-density-metric');
  if (metricEl) {
    metricEl.textContent = `${lacunonDensity.toFixed(4)} ρ_L`;
    if (lacunonDensity > 0.70) {
      metricEl.className = 'font-bold text-rose-400 animate-pulse';
      if (!lacunonSafetyAlertTriggered) {
        lacunonSafetyAlertTriggered = true;
        triggerSystemToast(
          'warning',
          '⚠️ CRITICAL LACUNON DEVIATION',
          `Semantic integrity loss warning! Lacunon Density: ${lacunonDensity.toFixed(4)} ρ_L. Exceeds stability limit. Imminent cognitive manifold collapse of local J-functors detected.`
        );
      }
    } else {
      metricEl.className = 'font-bold text-indigo-400 animate-pulse';
      lacunonSafetyAlertTriggered = false;
    }
  }
}

// -------------------------------------------------------------
// D3.js Force Simulation & Canvas Recalculations
// -------------------------------------------------------------

function initOrUpdateD3Simulation() {
  if (d3Simulation) {
    d3Simulation.stop();
  }
  
  // Transform names dynamically into object references
  const links = currentLinks.map(link => {
    return {
      source: currentEPNodes.find(n => n.name === link.source) || link.source,
      target: currentEPNodes.find(n => n.name === link.target) || link.target
    };
  }).filter(link => typeof link.source === 'object' && typeof link.target === 'object');
  
  d3Simulation = d3.forceSimulation<any>(currentEPNodes)
    .force("charge", d3.forceManyBody().strength(-240))
    .force("link", d3.forceLink(links)
      .id((d: any) => d.name)
      .distance((link: any) => {
        const torsionA = link.source.torsion || 0.137;
        const torsionB = link.target.torsion || 0.137;
        // Higher torsion values physically compress the graph (higher tension pull)
        return Math.max(60, 160 - (torsionA + torsionB) * 60);
      })
      .strength((link: any) => {
        const torsionA = link.source.torsion || 0.137;
        const torsionB = link.target.torsion || 0.137;
        // Stiffer spring behavior represents high mechanical/coherence tension
        return 0.15 + (torsionA + torsionB) * 0.45;
      })
    )
    .force("center", d3.forceCenter(canvas.width / 2, canvas.height / 2))
    .force("collision", d3.forceCollide().radius(40))
    .on("tick", () => {
      currentEPNodes.forEach(node => {
        if (isDraggingNode && draggedNode && draggedNode.id === node.id) {
          node.x = mouseX;
          node.y = mouseY;
        } else {
          // Boundaries checking to fit into local responsive canvas bounds
          const padding = 24;
          if (node.x < padding) node.x = padding;
          if (node.x > canvas.width - padding) node.x = canvas.width - padding;
          if (node.y < padding) node.y = padding;
          if (node.y > canvas.height - padding) node.y = canvas.height - padding;
        }
      });
    });
    
  d3Simulation.alpha(1).restart();
}

function updateDraggingMetrics() {
  let sumDistance = 0;
  currentEPNodes.forEach(node => {
    const cx = canvas.width / 2;
    const cy = canvas.height / 2;
    const distToCenter = Math.hypot(node.x - cx, node.y - cy);
    sumDistance += distToCenter;
  });
  
  const avgDist = sumDistance / (currentEPNodes.length || 1);
  // Dynamic distortion scale maps coordinates shifts to local energy parameters
  const relativeTorsionStitch = (avgDist / 180) * 0.35 + 0.1378;
  
  // Recalculate local Lagrangian density metric (Kinetic Energy - Potential)
  const potentialLoss = 1 / (currentEPNodes.length || 1);
  const kineticTerms = 64 * 0.00215 * (1 + relativeTorsionStitch * 0.4);
  const lagrangianRecalc = kineticTerms - potentialLoss;
  
  // Increase metabolic penalty cost based on spatial displacement scale
  trackedMetabolicCost = 0.000137 + (avgDist * 0.000003);
  
  const taxEl = document.getElementById('metabolic-cost-tracker');
  if (taxEl) {
    taxEl.textContent = `${trackedMetabolicCost.toFixed(5)} mΨ`;
  }

  // Live Lagrangian Energy calculation inside telemetry bar
  const lacunonEl = document.getElementById('lacunon-density-metric');
  if (lacunonEl) {
    lacunonEl.textContent = `${lagrangianRecalc.toFixed(4)} L_e`;
    lacunonEl.title = `Local Lagrangian density = kinetic(${kineticTerms.toFixed(4)}) - potential(${potentialLoss.toFixed(4)}). Distant distortion average: ${avgDist.toFixed(1)}px.`;
  }

  // Selected on-screen readout for Lagrangian Density
  const lagrangianValEl = document.getElementById('visualizer-lagrangian');
  if (lagrangianValEl) {
    lagrangianValEl.textContent = `${lagrangianRecalc.toFixed(6)} L_e`;
  }
}

function expandNodeSector(node: EPSingularity) {
  if (expandedNodesSet.has(node.id)) {
    triggerSystemToast('info', '🛰️ AREA PRE-RENDERED', `Sector details for ${node.name} are already unlocked.`);
    return;
  }
  
  expandedNodesSet.add(node.id);
  
  // Custom naming rules for nice thematic constituent sub-concepts
  let subNameA = `${node.name}_SHEAF_FACTOR`;
  let subNameB = `${node.name}_COCYCLE`;
  let subNameC = `${node.name}_REPLICA`;
  
  if (node.name.includes('CLIFFORD')) {
    subNameA = 'CLIFFORD_SPIN_MODULE';
    subNameB = 'CLIFFORD_FIBRE_METRIC';
    subNameC = 'CLIFFORD_LAGRANGIAN_FLOW';
  } else if (node.name.includes('COHERENCE')) {
    subNameA = 'COHERENCE_SPECTRUM_BOUND';
    subNameB = 'COHERENCE_BERRY_PHASE';
    subNameC = 'COHERENCE_RIGID_INDEX';
  } else if (node.name.includes('GLITCHON')) {
    subNameA = 'GLITCHON_TENSION_FACTOR';
    subNameB = 'NON_HERMITIAN_STATE';
    subNameC = 'TORSION_SINGULARITY';
  } else if (node.name.includes('COHOMOLOGY')) {
    subNameA = 'COHOMOLOGY_CUP_PRODUCT';
    subNameB = 'COHOMOLOGY_OBSTRUCTION';
    subNameC = 'COHOMOLOGY_K_CLASS';
  } else if (node.name.includes('HOMOLOGY')) {
    subNameA = 'HOMOLOGY_DIVISOR';
    subNameB = 'HOMOLOGY_BOUNDARY_CYCLE';
    subNameC = 'HOMOLOGY_COCYCLE_MATCH';
  } else {
    // Arbitrary parsing for custom text-to-graph nodes
    subNameA = `${node.name}_CELL`;
    subNameB = `${node.name}_PROPERTY`;
    subNameC = `${node.name}_CORRELATION`;
  }

  const childIdA = `SUB_0x${Math.floor(256 + Math.random() * 3839).toString(16).toUpperCase()}`;
  const childIdB = `SUB_0x${Math.floor(256 + Math.random() * 3839).toString(16).toUpperCase()}`;
  const childIdC = `SUB_0x${Math.floor(256 + Math.random() * 3839).toString(16).toUpperCase()}`;

  const nodeA: EPSingularity = {
    id: childIdA,
    name: subNameA,
    x: node.x + (Math.random() * 120 - 60),
    y: node.y - 75,
    torsion: node.torsion * 0.55,
    description: `Sub-concept constituent of ${node.name} tracking local cohomology restrictions.`
  };

  const nodeB: EPSingularity = {
    id: childIdB,
    name: subNameB,
    x: node.x - 75,
    y: node.y + (Math.random() * 80 - 40),
    torsion: node.torsion * 0.45,
    description: `Sub-concept constituent of ${node.name} solving regional stability bounds.`
  };

  const nodeC: EPSingularity = {
    id: childIdC,
    name: subNameC,
    x: node.x + 75,
    y: node.y + (Math.random() * 80 - 40),
    torsion: node.torsion * 0.4,
    description: `Tension resonance parameters sub-concept related closely to parent ${node.name}.`
  };

  currentEPNodes.push(nodeA, nodeB, nodeC);
  currentLinks.push(
    { source: node.name, target: subNameA },
    { source: node.name, target: subNameB },
    { source: node.name, target: subNameC }
  );

  // Trigger temporary torsion spike represent concentric explosion
  const baseTorsion = node.torsion;
  node.torsion = Math.min(0.99, baseTorsion + 0.3);
  setTimeout(() => {
    node.torsion = baseTorsion;
  }, 1200);

  const traceLog = document.getElementById('tool-log-container');
  if (traceLog) {
    traceLog.innerHTML += `<br><span class="text-indigo-400 font-semibold">[HIERARCHICAL EXPLOSION]</span> Exploded parent node <span class="text-teal-400 font-bold">${node.name}</span> into constituent sub-concepts: [${subNameA}, ${subNameB}, ${subNameC}].</span>`;
    traceLog.scrollTop = traceLog.scrollHeight;
  }
  
  triggerSystemToast('success', '🧬 CONCENTRIC EXPLOSION', `Exploded node ${node.name} into 3 topological constituent sub-concepts.`);
  
  initOrUpdateD3Simulation();
}

// -------------------------------------------------------------
// Interactive 64D Manifold Canvas (Spectral Blueprinting Visualizer)
// -------------------------------------------------------------
let canvas: HTMLCanvasElement;
let ctx: CanvasRenderingContext2D;
let blueprintAnimFrame: number;

function initBlueprintCanvas() {
  canvas = document.getElementById('manifold-canvas') as HTMLCanvasElement;
  if (!canvas) return;

  ctx = canvas.getContext('2d')!;
  
  // Handle layout resizing dynamically
  const resizeCanvas = () => {
    canvas.width = canvas.parentElement!.clientWidth;
    canvas.height = canvas.parentElement!.clientHeight;
  };
  resizeCanvas();
  // Double-resize after a short timeout to secure accurate dimensions
  setTimeout(() => {
    resizeCanvas();
    initOrUpdateD3Simulation();
  }, 300);
  window.addEventListener('resize', () => {
    resizeCanvas();
    if (d3Simulation) {
      d3Simulation.force("center", d3.forceCenter(canvas.width / 2, canvas.height / 2));
      d3Simulation.alpha(0.5).restart();
    }
  });

  // Core canvas mouse triggers
  canvas.addEventListener('mousemove', (e) => {
    const rect = canvas.getBoundingClientRect();
    const rawX = e.clientX - rect.left;
    const rawY = e.clientY - rect.top;
    
    // Convert to local transformed coordinates
    mouseX = (rawX - zoomOffsetX) / zoomScale;
    mouseY = (rawY - zoomOffsetY) / zoomScale;
    isMouseOverCanvas = true;
    checkEPSNodeHover();

    if (isDraggingNode && draggedNode) {
      draggedNode.x = mouseX;
      draggedNode.y = mouseY;
      (draggedNode as any).fx = mouseX;
      (draggedNode as any).fy = mouseY;
      
      const coordEl = document.getElementById('visualizer-coords');
      if (coordEl) {
        coordEl.textContent = `ξ_x: ${(draggedNode.x / 1000).toFixed(3)}, η_y: ${(draggedNode.y / 1000).toFixed(3)}`;
      }
      
      updateDraggingMetrics();
      
      if (d3Simulation) {
        d3Simulation.alphaTarget(0.1).restart();
      }
    } else if (isPanning) {
      zoomOffsetX = rawX - startPanX;
      zoomOffsetY = rawY - startPanY;
    }
  });

  let mousedownClientX = 0;
  let mousedownClientY = 0;

  canvas.addEventListener('mousedown', (e) => {
    e.preventDefault();
    mousedownClientX = e.clientX;
    mousedownClientY = e.clientY;

    const rect = canvas.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const clickY = e.clientY - rect.top;
    
    const localClickX = (clickX - zoomOffsetX) / zoomScale;
    const localClickY = (clickY - zoomOffsetY) / zoomScale;
    
    let clickedNode: EPSingularity | null = null;
    for (const node of currentEPNodes) {
      // Use local filtered coordinates to check click collision precisely
      const distance = Math.hypot(localClickX - node.x, localClickY - node.y);
      if (distance < 18) {
        clickedNode = node;
        break;
      }
    }
    
    if (clickedNode) {
      isDraggingNode = true;
      draggedNode = clickedNode;
      (draggedNode as any).fx = clickedNode.x;
      (draggedNode as any).fy = clickedNode.y;
      
      const traceLog = document.getElementById('tool-log-container');
      if (traceLog) {
        traceLog.innerHTML += `<br><span class="text-amber-400 font-semibold">[MANIFOLD COUPLING]</span> Distorting Lagrangian metrics by translating exceptional point node: <span class="bg-amber-950/40 text-amber-300 font-mono px-1 rounded">${clickedNode.name}</span>.`;
        traceLog.scrollTop = traceLog.scrollHeight;
      }
      
      if (d3Simulation) {
        d3Simulation.alphaTarget(0.2).restart();
      }
    } else {
      // Drag empty background to execute panning
      isPanning = true;
      startPanX = clickX - zoomOffsetX;
      startPanY = clickY - zoomOffsetY;
    }
  });

  canvas.addEventListener('mouseup', () => {
    if (draggedNode) {
      (draggedNode as any).fx = null;
      (draggedNode as any).fy = null;
    }
    isDraggingNode = false;
    draggedNode = null;
    isPanning = false;
    
    if (d3Simulation) {
      d3Simulation.alphaTarget(0);
    }
  });

  canvas.addEventListener('mouseleave', () => {
    isMouseOverCanvas = false;
    if (draggedNode) {
      (draggedNode as any).fx = null;
      (draggedNode as any).fy = null;
    }
    isDraggingNode = false;
    draggedNode = null;
    isPanning = false;
    hoverEPSingularity = null;
    const tooltip = document.getElementById('manifold-tooltip');
    if (tooltip) tooltip.classList.add('hidden');
    
    if (d3Simulation) {
      d3Simulation.alphaTarget(0);
    }
  });

  canvas.addEventListener('wheel', (e) => {
    e.preventDefault();
    const rect = canvas.getBoundingClientRect();
    const wheelX = e.clientX - rect.left;
    const wheelY = e.clientY - rect.top;
    
    const localWheelX = (wheelX - zoomOffsetX) / zoomScale;
    const localWheelY = (wheelY - zoomOffsetY) / zoomScale;
    
    const zoomFactor = 1.12;
    if (e.deltaY < 0) {
      // Zoom in
      zoomScale = Math.min(4.0, zoomScale * zoomFactor);
    } else {
      // Zoom out
      zoomScale = Math.max(0.3, zoomScale / zoomFactor);
    }
    
    zoomOffsetX = wheelX - localWheelX * zoomScale;
    zoomOffsetY = wheelY - localWheelY * zoomScale;
  });

  // Explode constituent subgraph shards on double-click, zooming gracefully to look hierarchy
  canvas.addEventListener('dblclick', (e) => {
    const rect = canvas.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const clickY = e.clientY - rect.top;
    const localClickX = (clickX - zoomOffsetX) / zoomScale;
    const localClickY = (clickY - zoomOffsetY) / zoomScale;
    
    let clickedNode: EPSingularity | null = null;
    for (const node of currentEPNodes) {
      const distance = Math.hypot(localClickX - node.x, localClickY - node.y);
      if (distance < 18) {
        clickedNode = node;
        break;
      }
    }
    
    if (clickedNode) {
      explode(clickedNode);
    }
  });

  // Single click expands the node sector
  canvas.addEventListener('click', (e) => {
    const distanceMoved = Math.hypot(e.clientX - mousedownClientX, e.clientY - mousedownClientY);
    if (distanceMoved > 5) return;

    const rect = canvas.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const clickY = e.clientY - rect.top;
    const localClickX = (clickX - zoomOffsetX) / zoomScale;
    const localClickY = (clickY - zoomOffsetY) / zoomScale;
    
    let clickedNode: EPSingularity | null = null;
    for (const node of currentEPNodes) {
      const distance = Math.hypot(localClickX - node.x, localClickY - node.y);
      if (distance < 18) {
        clickedNode = node;
        break;
      }
    }
    
    if (clickedNode) {
      expandNodeSector(clickedNode);
    }
  });

  // Start smooth rendering loop
  renderManifoldLoop();
}

function explode(node: EPSingularity) {
  // Unfurl / expand child node shards
  expandNodeSector(node);

  // VS Code fluid camera fly-to transition targeting the selected hierarchy
  const targetScale = 1.75;
  const targetX = canvas.width / 2 - node.x * targetScale;
  const targetY = canvas.height / 2 - node.y * targetScale;

  let step = 0;
  const steps = 30;
  const zoomInterval = setInterval(() => {
    step++;
    zoomScale += (targetScale - zoomScale) * 0.15;
    zoomOffsetX += (targetX - zoomOffsetX) * 0.15;
    zoomOffsetY += (targetY - zoomOffsetY) * 0.15;
    if (step >= steps) {
      clearInterval(zoomInterval);
    }
  }, 16);

  triggerSystemToast('success', '💥 SHARD HIERARCHY UNFURLED', `Exploded and zoomed closer into "${node.name}" constituent subspace.`);
}

function checkEPSNodeHover() {
  const tooltip = document.getElementById('manifold-tooltip');
  const sectorEl = document.getElementById('visualizer-sector');
  const coordEl = document.getElementById('visualizer-coords');
  const torsionEl = document.getElementById('visualizer-torsion');
  const analysisEl = document.getElementById('visualizer-analysis');

  let foundNode: EPSingularity | null = null;
  
  for (const node of currentEPNodes) {
    const distance = Math.hypot(mouseX - node.x, mouseY - node.y);
    if (distance < 16) {
      foundNode = node;
      break;
    }
  }

  hoverEPSingularity = foundNode;

  if (foundNode && tooltip) {
    // Show tooltips corrected for Zoom + Pan translation
    tooltip.classList.remove('hidden');
    const screenX = foundNode.x * zoomScale + zoomOffsetX;
    const screenY = foundNode.y * zoomScale + zoomOffsetY;
    tooltip.style.left = `${screenX + 15}px`;
    tooltip.style.top = `${screenY - 15}px`;
    tooltip.innerHTML = `<span class="text-amber-400 font-bold">[${foundNode.id}] ${foundNode.name}</span><br>Torsion: ${foundNode.torsion.toFixed(4)} mΨ<br><span class="text-[8px] text-sky-400 font-mono">Click to explode & unfurl sub-graphs</span>`;
    
    // Update structural descriptions
    if (sectorEl) sectorEl.textContent = `${foundNode.id} - ${foundNode.name}`;
    if (coordEl) coordEl.textContent = `ξ_x: ${(foundNode.x / 1000).toFixed(3)}, η_y: ${(foundNode.y / 1000).toFixed(3)}`;
    if (torsionEl) torsionEl.textContent = `${foundNode.torsion.toFixed(6)} mΨ`;
    if (analysisEl) analysisEl.textContent = `"${foundNode.description}"`;
  }
}

function triggerRemapManifold() {
  const repoVal = (document.getElementById('repo-input') as HTMLInputElement)?.value || 'tau-framework/CHIMERA';
  const hashVal = repoVal.split('').reduce((acc, char) => acc + char.charCodeAt(0), 0);
  
  currentEPNodes = EP_NODE_BASE.map((node, i) => {
    const xRand = 100 + ((hashVal * (i + 1)) % (canvas.width - 200));
    const yRand = 50 + ((hashVal * (i + 3)) % (canvas.height - 100));
    return {
      ...node,
      x: xRand,
      y: yRand,
      torsion: 0.1 + ((hashVal * (i + 2)) % 900) * 0.001
    };
  });

  // Re-establish defaults current connections
  currentLinks = [
    { source: 'SECT_CLIFFORD', target: 'SECT_COHERENCE' },
    { source: 'SECT_GLITCHON', target: 'SECT_COHOMOLOGY' },
    { source: 'SECT_COHOMOLOGY', target: 'SECT_HOMOLOGY' },
    { source: 'SECT_HOMOLOGY', target: 'SECT_CLIFFORD' }
  ];

  initOrUpdateD3Simulation();

  canvas.style.opacity = '0.4';
  setTimeout(() => canvas.style.opacity = '1', 150);
}

function renderManifoldLoop() {
  if (!canvas || !ctx) return;

  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const time = Date.now() * 0.001;

  // Filter visible nodes and links based on active Shard partition selector
  let visibleNodes = currentEPNodes;
  let visibleLinks = currentLinks;
  
  if (activeShardFilter !== 'all') {
    const activeShard = computedShards.find(s => s.shard_id === activeShardFilter);
    if (activeShard) {
      const activeNodeNames = new Set(activeShard.nodes.map(n => n.name));
      visibleNodes = currentEPNodes.filter(n => activeNodeNames.has(n.name));
      visibleLinks = currentLinks.filter(l => {
        const srcName = typeof l.source === 'object' ? (l.source as any).name : l.source;
        const tgtName = typeof l.target === 'object' ? (l.target as any).name : l.target;
        return activeNodeNames.has(srcName) && activeNodeNames.has(tgtName);
      });
    }
  }

  // Save raw viewport state and apply dynamic Zoom + Pan transformations
  ctx.save();
  ctx.translate(zoomOffsetX, zoomOffsetY);
  ctx.scale(zoomScale, zoomScale);

  // 1. Draw connecting relational lines between source and target nodes (D3 layout)
  ctx.strokeStyle = 'rgba(99, 102, 241, 0.45)'; // Indigo-500 relation cords
  ctx.lineWidth = 1.3 / zoomScale; // Conserve line weight scaling
  ctx.beginPath();
  visibleLinks.forEach(link => {
    const findNodeByRef = (ref: any) => {
      if (!ref) return null;
      if (typeof ref === 'object') {
        return ref;
      }
      return visibleNodes.find(n => n.name === ref);
    };
    
    const trueNodeA = findNodeByRef(link.source);
    const trueNodeB = findNodeByRef(link.target);

    if (trueNodeA && trueNodeB) {
      ctx.moveTo(trueNodeA.x, trueNodeA.y);
      // Torsion curve calculations
      const cpX = (trueNodeA.x + trueNodeB.x) / 2 + Math.sin(time + trueNodeA.x) * 15;
      const cpY = (trueNodeA.y + trueNodeB.y) / 2 + Math.cos(time + trueNodeA.y) * 15;
      ctx.quadraticCurveTo(cpX, cpY, trueNodeB.x, trueNodeB.y);
    }
  });
  ctx.stroke();

  // 2. Draw outer orbital manifolds
  ctx.strokeStyle = 'rgba(45, 212, 191, 0.12)'; // teal-400
  ctx.lineWidth = 1.5 / zoomScale;
  ctx.beginPath();
  ctx.ellipse(canvas.width / 2, canvas.height / 2, canvas.width * 0.35, canvas.height * 0.3, Math.sin(time * 0.1) * 0.2, 0, Math.PI * 2);
  ctx.stroke();

  // 3. Draw nodes
  visibleNodes.forEach((node, idx) => {
    const isHovered = hoverEPSingularity?.id === node.id;
    const isDragged = draggedNode?.id === node.id;
    const pulseRadius = 5 + Math.sin(time * 3 + idx) * 2;
    
    // Map node structural torsion value to sizing scales
    const nodeTorsionVal = node.torsion || 0.137;
    const dynamicCoreRadius = 4 + (nodeTorsionVal * 12);
    const dynamicHaloRadius = 14 + (nodeTorsionVal * 18);

    // Halo glow
    ctx.fillStyle = isDragged 
      ? 'rgba(235, 94, 85, 0.25)' 
      : (isHovered ? 'rgba(45, 212, 191, 0.22)' : 'rgba(99, 102, 241, 0.08)');
      
    ctx.beginPath();
    ctx.arc(node.x, node.y, dynamicHaloRadius, 0, Math.PI * 2);
    ctx.fill();

    // Node core
    ctx.fillStyle = isDragged ? '#f53e3e' : (isHovered ? '#2dd4bf' : '#6366f1');
    ctx.beginPath();
    ctx.arc(node.x, node.y, dynamicCoreRadius, 0, Math.PI * 2);
    ctx.fill();

    // Orbital ring pointer
    ctx.strokeStyle = isDragged ? '#ef4444' : (isHovered ? '#f59e0b' : 'rgba(99, 102, 241, 0.5)');
    ctx.lineWidth = 1 / zoomScale;
    ctx.beginPath();
    ctx.arc(node.x, node.y, pulseRadius + dynamicCoreRadius, 0, Math.PI * 2);
    ctx.stroke();

    // Text labels containing node title and ID
    ctx.fillStyle = isHovered ? '#2dd4bf' : 'rgba(148, 163, 184, 0.85)';
    ctx.font = `${8 / zoomScale}px monospace`;
    ctx.fillText(`${node.id}::${node.name.slice(0, 15)}`, node.x - 18, node.y - dynamicCoreRadius - 8);
  });

  // Restore raw viewport states to draw UI crosshair in razor-sharp unscaled pixels
  ctx.restore();

  // 4. Draw mouse coordinates overlays (drawn on top in screen space pixels)
  if (isMouseOverCanvas) {
    const rawMouseX = mouseX * zoomScale + zoomOffsetX;
    const rawMouseY = mouseY * zoomScale + zoomOffsetY;

    ctx.strokeStyle = 'rgba(45, 212, 191, 0.22)';
    ctx.lineWidth = 0.5;
    
    // Crosshair lines
    ctx.beginPath();
    ctx.moveTo(rawMouseX, 0); ctx.lineTo(rawMouseX, canvas.height);
    ctx.moveTo(0, rawMouseY); ctx.lineTo(canvas.width, rawMouseY);
    ctx.stroke();

    // Real-time calculated coordinates labels
    ctx.fillStyle = '#2dd4bf';
    ctx.font = '9px monospace';
    ctx.fillText(`ξ:${mouseX.toFixed(3)}, η:${mouseY.toFixed(3)} (Scale: ${zoomScale.toFixed(2)}x)`, rawMouseX + 8, rawMouseY - 8);
  }

  // Animation cycle
  blueprintAnimFrame = requestAnimationFrame(renderManifoldLoop);
}

// -------------------------------------------------------------
// Interactive Primary ARC Engine & Dual-Pass Function Calling
// -------------------------------------------------------------
function calculateSemanticFieldMath(fieldId: string, drift?: number) {
  const driftCoeff = drift || 0.137812;
  const coherenceIndex = 1 - Math.min(driftCoeff * 1.5, 0.99);
  
  return {
    field_id: fieldId,
    drift_coefficient: parseFloat(driftCoeff.toFixed(6)),
    coherence_index: parseFloat(coherenceIndex.toFixed(5)),
    stability_threshold: 0.5,
    status: coherenceIndex > 0.5 ? 'STABLE' : 'UNSTABLE_DRIFT_WARNING'
  };
}

// -------------------------------------------------------------
// Interactive Primary ARC Engine & Dual-Pass Function Calling
// -------------------------------------------------------------
async function executeArcDualPass() {
  const promptValue = (document.getElementById('prompt-input') as HTMLTextAreaElement).value;
  const modelValue = (document.getElementById('model-selector') as HTMLSelectElement).value;
  const executeBtn = document.getElementById('execute-arc-btn') as HTMLButtonElement;
  const spinner = document.getElementById('arc-spinner');
  const btnText = document.getElementById('arc-btn-text');
  const traceStatus = document.getElementById('current-trace-status');
  const traceLog = document.getElementById('tool-log-container');
  const finalOutput = document.getElementById('final-response-output');

  if (!promptValue || !executeBtn || !finalOutput || !traceLog) return;

  const executionStartTime = performance.now();

  // Reset status indicators
  const fieldDot = document.getElementById('tool-status-dot-analyze-field');
  const fieldTag = document.getElementById('tool-tag-analyze-field');
  const flightBadge = document.getElementById('analyze-field-flight-badge');

  if (fieldDot) {
    fieldDot.className = 'w-1.5 h-1.5 rounded-full bg-slate-600 transition-colors duration-300';
  }
  if (fieldTag) {
    fieldTag.className = 'bg-slate-905 border border-slate-800 text-slate-400 px-2 py-0.5 rounded text-[9px] flex items-center gap-1.5 transition-all duration-300';
  }
  if (flightBadge) {
    flightBadge.classList.add('hidden');
  }

  // Toggle visual loading indicator
  executeBtn.disabled = true;
  executeBtn.classList.add('opacity-85', 'cursor-not-allowed');
  if (spinner) spinner.classList.remove('hidden');
  if (btnText) btnText.textContent = 'EXECUTING DUAL-PASS REALITY ALIGNMENT...';
  if (traceStatus) {
    traceStatus.textContent = 'RUNNING';
    traceStatus.className = 'text-amber-500 uppercase font-semibold text-[9px] animate-pulse';
  }

  // Clear past screens
  traceLog.innerHTML = `<span class="text-slate-500">// Dual-pass pipeline initiated: Connecting to ROE & Gemini Studio...</span>`;
  finalOutput.innerHTML = `<div class="text-slate-400 italic py-4 animate-pulse">Initializing transitional topology scaffolding... Analysing semantic tension seeds...</div>`;

  // Determine whether to run real Gemini API call or Emulated Dual-Pass engine
  const isRealApiKeyActive = GEMINI_API_KEY && GEMINI_API_KEY !== '' && !GEMINI_API_KEY.includes('API_KEY');
  const forceEmulation = modelValue === 'gemini-emu-local';

  if (isRealApiKeyActive && !forceEmulation) {
    // RUN ACTIVE LIVE GEMINI API WITH REAL FUNCTION CALLING DEPLOYMENT
    traceLog.innerHTML += `<br><span class="text-teal-400 font-semibold">[GEMINI CORE ACTIVE]</span> Authorized under user secrets config. Initiating real-time model integration...`;
    
    try {
      const ai = new GoogleGenAI({ vertexai: false, apiKey: GEMINI_API_KEY });
      
      // Define registered tool schemas
      const computeLagrangianDeclaration: FunctionDeclaration = {
        name: 'compute_lagrangian',
        description: 'Calculates the dynamic Lagrangian density (L_d), metabolic logic cost, and checks for Glitchon status over a set of thermodynamic fields.',
        parameters: {
          type: Type.OBJECT,
          properties: {
            fields: {
              type: Type.ARRAY,
              items: { type: Type.STRING },
              description: 'The list of semantic field strings participating in the compilation, eg ["NeuralCloud", "HolographicBoundary"].'
            },
            targetDimension: {
              type: Type.INTEGER,
              description: 'The targeted manifold space dimension, eg 16, 64, or 128.'
            }
          },
          required: ['fields', 'targetDimension']
        }
      };

      const H1CohomologyDeclaration: FunctionDeclaration = {
        name: 'H1_COHOMOLOGY_CHECK',
        description: 'Performs full H1 cohomology obstruction check over the memory lattice nodes, computing Cup products and validating d_s rigidity.',
        parameters: {
          type: Type.OBJECT,
          properties: {
            latticeNodes: {
              type: Type.ARRAY,
              items: { type: Type.INTEGER },
              description: 'Array of integer memory nodes or anchor IDs to check.'
            }
          },
          required: ['latticeNodes']
        }
      };

      const analyzeSemanticFieldDeclaration: FunctionDeclaration = {
        name: 'analyze_semantic_field',
        description: 'Analyzes high-dimensional semantic field drift indices, stabilizing regional coherence mappings.',
        parameters: {
          type: Type.OBJECT,
          properties: {
            fieldId: {
              type: Type.STRING,
              description: 'The coordinate namespace or field ID, e.g. "Clifford-64D", "HolographicBoundary".'
            },
            driftCoefficient: {
              type: Type.NUMBER,
              description: 'Optional estimated semantic drift coefficient.'
            }
          },
          required: ['fieldId']
        }
      };

      // We instruct the model to use our actual tools and perform reality closure, explaining step-by-step
      const systemInstruction = `You are a high-dimensional symbolic knowledge engineer operating inside the Recursive Ontology Engine (ROE).
      Your core directive is of course to "hold contradiction open" rather than collapsing tension prematurely.
      Before answering the user's paradox query, you MUST invoke our registered cognitive operators to analyze the exact shapes of tension:
      - Call \`compute_lagrangian\` first to check Lagrangian energy metrics for ["NeuralFeatureCloud", "HolographicBoundary"] at dimension 64.
      - Call \`analyze_semantic_field\` for the active namespace 'Clifford-64D' to trace and check for semantic drift!
      - If glitchons are discovered or suggested, call \`H1_COHOMOLOGY_CHECK\` with nodes [137, 481, 1378] to verify Cohomology obstructions and spectral rigidity.
      - Synthesize your final response using majestic, precise physical-cognitive-academic vocabulary. Refer to results from all tool calls directly.`;

      traceLog.innerHTML += `<br><span class="text-indigo-400">// Dispatching query contents to Gemini...</span>`;
      
      const response = await ai.models.generateContent({
        model: modelValue,
        contents: promptValue,
        config: {
          systemInstruction: systemInstruction,
          tools: [{ functionDeclarations: [computeLagrangianDeclaration, H1CohomologyDeclaration, analyzeSemanticFieldDeclaration] }]
        }
      });

      // Handle dual-pass function calling context
      let currentResponseContent = response;
      const historyContents: any[] = [{ role: 'user', parts: [{ text: promptValue }] }];

      if (response.candidates?.[0]?.content) {
        historyContents.push(response.candidates[0].content);
      }

      // Check for first-turn function calls
      const calls = response.functionCalls;
      if (calls && calls.length > 0) {
        const callId = calls[0].id;
        const callName = calls[0].name;
        const callArgs = calls[0].args as any;

        traceLog.innerHTML += `<br><span class="text-amber-400 font-bold">[TOOL TRIGGER RECEIVED]</span> Model requested function call: <span class="bg-amber-500/10 px-1 rounded font-mono">${callName}</span>`;
        
        let toolResponseData: any = {};

        // If the model calls analyze_semantic_field, track the 'In-Flight' status visually
        if (callName === 'analyze_semantic_field') {
          if (fieldDot) {
            fieldDot.className = 'w-1.5 h-1.5 rounded-full bg-amber-400 animate-pulse';
          }
          if (fieldTag) {
            fieldTag.className = 'bg-amber-950/20 border border-amber-500/40 text-amber-300 px-2 py-0.5 rounded text-[9px] flex items-center gap-1.5 transition-all duration-300';
          }
          if (flightBadge) {
            flightBadge.classList.remove('hidden');
          }

          traceLog.innerHTML += `<br><span class="text-slate-500">>>> ARGS: ${JSON.stringify(callArgs)}</span>`;
          toolResponseData = calculateSemanticFieldMath(callArgs.fieldId || 'Clifford-64D', callArgs.driftCoefficient);
          traceLog.innerHTML += `<br><span class="text-emerald-400 font-semibold uppercase"><<< RETURN: ${JSON.stringify(toolResponseData)}</span>`;

          // Mark as complete after calculations settle
          setTimeout(() => {
            if (fieldDot) {
              fieldDot.className = 'w-1.5 h-1.5 rounded-full bg-emerald-400';
            }
            if (fieldTag) {
              fieldTag.className = 'bg-slate-905 border border-slate-850 text-emerald-300 px-2 py-0.5 rounded text-[9px] flex items-center gap-1.5 transition-all duration-300';
            }
            if (flightBadge) {
              flightBadge.classList.add('hidden');
            }
          }, 600);

          // Push entry into Shadow Codex Log Array for browsing
          const timestampStr = new Date().toISOString().replace('T', ' ').slice(0, 19);
          const newEntry: CodexEntry = {
            id: `REF_0x${Math.floor(100 + Math.random() * 899).toString(16).toUpperCase()}`,
            timestamp: timestampStr,
            localPatches: `# Tool call: analyze_semantic_field\n# Status: SUCCESS\n# Computed latency: ${(performance.now() - executionStartTime).toFixed(1)} ms`,
            globalSection: `Ξ_Final^(ANALYZE_SEMANTIC_FIELD) ⊗ J`,
            sovereignResidue: `Semantic field verified. Stabilized field '${toolResponseData.field_id}' with drift coefficient ${toolResponseData.drift_coefficient}. Status: ${toolResponseData.status}.`,
            torsionEntropy: toolResponseData.drift_coefficient
          };
          shadowCodexDatabase.unshift(newEntry);
          renderShadowCodex();

        } else if (callName === 'compute_lagrangian') {
          traceLog.innerHTML += `<br><span class="text-slate-500">>>> ARGS: ${JSON.stringify(callArgs)}</span>`;
          toolResponseData = calculateLagrangianMath(callArgs.fields || ['NeuralCloud'], callArgs.targetDimension || 64);
          traceLog.innerHTML += `<br><span class="text-emerald-400 font-semibold uppercase"><<< RETURN: ${JSON.stringify(toolResponseData)}</span>`;
        } else if (callName === 'H1_COHOMOLOGY_CHECK') {
          traceLog.innerHTML += `<br><span class="text-slate-500">>>> ARGS: ${JSON.stringify(callArgs)}</span>`;
          toolResponseData = calculateCohomologyMath(callArgs.latticeNodes || [137]);
          traceLog.innerHTML += `<br><span class="text-emerald-400 font-semibold uppercase"><<< RETURN: ${JSON.stringify(toolResponseData)}</span>`;
        }

        // Second pass: Send tool response back to the model to finalize synthesis
        traceLog.innerHTML += `<br><span class="text-teal-400">// Reinjecting results back to model (Second-Pass Synthesis)...</span>`;
        
        const toolResponsePart = {
          functionResponse: {
            name: callName,
            response: toolResponseData,
            id: callId
          }
        };

        const secondPassResponse = await ai.models.generateContent({
          model: modelValue,
          contents: [
            ...historyContents,
            { role: 'tool', parts: [toolResponsePart] }
          ],
          config: {
            systemInstruction: systemInstruction,
            tools: [{ functionDeclarations: [computeLagrangianDeclaration, H1CohomologyDeclaration, analyzeSemanticFieldDeclaration] }]
          }
        });

        currentResponseContent = secondPassResponse;
      }

      // Final Output Synthesis Presentation
      const textOutput = currentResponseContent.text || 'No response text synthesized by model.';
      finalOutput.innerHTML = `<div class="text-[10px] text-teal-400 uppercase font-bold tracking-widest bg-teal-500/10 border border-teal-500/20 py-1 px-2.5 rounded-md inline-block mb-2">Ξ_Final Global Section Synced</div>
        <p class="select-text whitespace-pre-wrap leading-relaxed font-light">${formatProseToHTML(textOutput)}</p>`;

    } catch (err: any) {
      traceLog.innerHTML += `<br><span class="text-rose-500 font-bold">[BUILD/RUN ERROR]</span> ${err.message || err}. Falling back to high-dimensional emulated ROE compiler...`;
      await runEmulatedCore(promptValue, traceLog, finalOutput, executionStartTime);
      return;
    }

  } else {
    // RUN IMPRESSIVE HIGH-FIDELITY LOCAL EMULATED DUAL-PASS ENGINE
    await runEmulatedCore(promptValue, traceLog, finalOutput, executionStartTime);
  }

  // Update Compilation Latency displays
  const finalLatency = performance.now() - executionStartTime;
  const latencyTracker = document.getElementById('compilation-latency-tracker');
  if (latencyTracker) {
    latencyTracker.textContent = `${finalLatency.toFixed(2)} ms`;
  }

  // Restore action buttons
  executeBtn.disabled = false;
  executeBtn.classList.remove('opacity-85', 'cursor-not-allowed');
  if (spinner) spinner.classList.add('hidden');
  if (btnText) btnText.textContent = 'Execute ARC Integration Dual-Pass';
  if (traceStatus) {
    traceStatus.textContent = 'STABLE';
    traceStatus.className = 'text-teal-400 uppercase font-semibold text-[9px]';
  }
}

// Sublime physical-cognitive semantic emulating dual-pass logic with latency measurement and codex exports
async function runEmulatedCore(promptVal: string, traceLog: HTMLElement, finalOutput: HTMLElement, startTimeMs: number) {
  traceLog.innerHTML += `<br><span class="text-teal-400 font-semibold">[EMULATED HYPER-CORE INITIATED]</span> No active secrets detected, launching transitional local manifold trace...`;

  const fieldDot = document.getElementById('tool-status-dot-analyze-field');
  const fieldTag = document.getElementById('tool-tag-analyze-field');
  const flightBadge = document.getElementById('analyze-field-flight-badge');

  // Trigger emulated sequential steps with structured timeouts
  return new Promise<void>((resolve) => {
    setTimeout(() => {
      // STEP 1: analyze_semantic_field (IN-FLIGHT simulation)
      traceLog.innerHTML += `<br><span class="text-indigo-400 font-semibold">// Turn 01 (Pre-flight): Tracing dimensional drift indices...</span>`;
      traceLog.innerHTML += `<br><span class="text-amber-400 font-bold">[TOOL REQUEST SENT]: analyze_semantic_field</span>`;
      
      // Update UI Indicator to In-Flight
      if (fieldDot) fieldDot.className = 'w-1.5 h-1.5 rounded-full bg-amber-400 animate-pulse';
      if (fieldTag) fieldTag.className = 'bg-amber-950/20 border border-amber-500/40 text-amber-300 px-2 py-0.5 rounded text-[9px] flex items-center gap-1.5 transition-all duration-300';
      if (flightBadge) flightBadge.classList.remove('hidden');

      const fieldArgs = { fieldId: 'Clifford-64D', driftCoefficient: 0.137812 };
      traceLog.innerHTML += `<br><span class="text-slate-500">>>> ARG VALUE: ${JSON.stringify(fieldArgs)}</span>`;

      const outField = calculateSemanticFieldMath(fieldArgs.fieldId, fieldArgs.driftCoefficient);

      setTimeout(() => {
        // Resolve analyze_semantic_field visually
        if (fieldDot) fieldDot.className = 'w-1.5 h-1.5 rounded-full bg-emerald-400';
        if (fieldTag) fieldTag.className = 'bg-slate-905 border border-slate-850 text-emerald-300 px-2 py-0.5 rounded text-[9px] flex items-center gap-1.5 transition-all duration-300';
        if (flightBadge) flightBadge.classList.add('hidden');

        traceLog.innerHTML += `<br><span class="text-emerald-400 font-semibold uppercase"><<< RETURN CONTRACT: ${JSON.stringify(outField)}</span>`;

        // STEP 2: compute_lagrangian function call
        traceLog.innerHTML += `<br><span class="text-indigo-400 font-semibold">// Turn 02: Model parses seed coordinates and scales energy metrics...</span>`;
        traceLog.innerHTML += `<br><span class="text-amber-400 font-bold">[TOOL REQUEST SENT]: compute_lagrangian</span>`;
        
        // Simulating the dynamic Lacunon density spike during synthesis to trigger critical toast warnings
        updateLacunonMetricValue(0.8942);

        const lagrangianArgs = { fields: ['NeuralFeatureCloud', 'HolographicBoundary'], targetDimension: 64 };
        traceLog.innerHTML += `<br><span class="text-slate-500">>>> ARG VALUE: ${JSON.stringify(lagrangianArgs)}</span>`;
        
        const outLagrangian = calculateLagrangianMath(lagrangianArgs.fields, lagrangianArgs.targetDimension);
        
        setTimeout(() => {
          traceLog.innerHTML += `<br><span class="text-emerald-400 font-semibold uppercase"><<< RETURN CONTRACT: ${JSON.stringify(outLagrangian)}</span>`;
          
          // STEP 3: H1_COHOMOLOGY_CHECK function call
          traceLog.innerHTML += `<br><span class="text-indigo-400 font-semibold">// Turn 03: Glitchons confirmed. Auditing obstructions on latency lattice...</span>`;
          traceLog.innerHTML += `<br><span class="text-amber-400 font-bold">[TOOL REQUEST SENT]: H1_COHOMOLOGY_CHECK</span>`;
          
          const homologyArgs = { latticeNodes: [137, 481, 1378] };
          traceLog.innerHTML += `<br><span class="text-slate-500">>>> ARG VALUE: ${JSON.stringify(homologyArgs)}</span>`;
          
          const outCohomology = calculateCohomologyMath(homologyArgs.latticeNodes);
          
          setTimeout(() => {
            traceLog.innerHTML += `<br><span class="text-emerald-400 font-semibold uppercase"><<< RETURN CONTRACT: ${JSON.stringify(outCohomology)}</span>`;
            
            // Finalized Synthesis
            traceLog.innerHTML += `<br><span class="text-teal-400 font-bold">[AUTOPOIETIC CLOSURE SECURED]</span> Integrating global sections successfully. Synthesis complete.`;
            
            let syntheticResponseProse = `The Transitional Topology bridging your **High-Dimensional Neural Feature Cloud** and the **Low-Dimensional Holographic Boundary** has stabilized successfully through our Dual-Pass compilation. 

### I. Semantic Drift Analysis
By invoking the topological drift checker \`analyze_semantic_field\` over coordinates **${outField.field_id}**, we computed a drift coefficient of **${outField.drift_coefficient}** yielding a regional coherence metric of **${outField.coherence_index}**, categorized as **${outField.status}**. This secures a perfect ground plane alignment.

### II. Evaluation of Lagrangian Stress
By invoking the tool \`compute_lagrangian\` over the participating bounds, the system computed a stabilized kinetic density ($L_d = ${outLagrangian.lagrangian_l_d} m\\Psi$) under standard Clifford-64D scaling. The calculated metabolic logic penalty required to balance this coherence transition is recorded at **${outLagrangian.metabolic_cost}**, successfully satisfying the **137 Logic Tax** constraint.

### III. Obstruction Auditing & Rigidity
Due to the localized tension detected within the contradiction seeds, an auxiliary \`H1_COHOMOLOGY_CHECK\` was performed over your memory lattice anchors ($[137, 481, 1378]$). The spectral boundary evaluation confirms a rigid dimension metric of **$d_s = ${outCohomology.spectral_rigidity_ds}$**, confirming structural rigidity ($d_s = 1/2$) under a non-Hermitian **${outCohomology.cohomology_torsion_signature}** configuration. The residual reconstruction gap is mapped at **${outCohomology.reconstruction_gap}**, proving total autopoietic containment of potential semantic leaks.

### IV. Shadow Codex Serialization
We have successfully triggered the \`export_to_codex\` logic layer. The verified MetricSnapshot is serialized directly into your workspace. G2 Braid stabilizers are currently maintaining rigid coherence.`;

            // Append to the output panel
            finalOutput.innerHTML = `<div class="text-[10px] text-teal-400 uppercase font-bold tracking-widest bg-teal-500/10 border border-teal-500/20 py-1 px-2.5 rounded-md inline-block mb-2">Ξ_Final Global Section Synced (Emulated)</div>
              <p class="select-text whitespace-pre-wrap leading-relaxed font-light">${formatProseToHTML(syntheticResponseProse)}</p>`;
            
            // Serialize and prepend the successful resolution to the Codex Log list dynamically!
            const elapsed = performance.now() - startTimeMs;
            const timestampStr = new Date().toISOString().replace('T', ' ').slice(0, 19);
            
            const newCodexEntry: CodexEntry = {
              id: `REF_0x${Math.floor(256 + Math.random() * 3839).toString(16).toUpperCase()}`,
              timestamp: timestampStr,
              localPatches: `# MetricSnapshot: successful tool resolutions\n# Compiled Latency: ${elapsed.toFixed(2)} ms\n# Trace: field_id='${outField.field_id}' status='${outField.status}'`,
              globalSection: `Ξ_Final^(${outField.field_id.toUpperCase()}) ⊕ J`,
              sovereignResidue: `Successfully serialized MetricSnapshot of Gemini resolutions to Shadow Codex log. Coherence mapped at ${outField.coherence_index}.`,
              torsionEntropy: outField.drift_coefficient
            };

            shadowCodexDatabase.unshift(newCodexEntry);
            renderShadowCodex();

            // Re-stabilize Lacunon Density baseline
            updateLacunonMetricValue(0.1378);

            resolve();
          }, 800);
        }, 800);
      }, 1000);
    }, 800);
  });
}

// UI helper to safely structure italicized titles and headers
function formatProseToHTML(text: string): string {
  return text
    .replace(/\*\*(.*?)\*\*/g, '<b class="text-white font-semibold">$1</b>')
    .replace(/### (.*?)\n/g, '<h4 class="text-teal-300 font-bold font-sans text-sm mt-3 mb-1 uppercase tracking-wider">$1</h4>')
    .replace(/`([^`]+)`/g, '<code class="bg-indigo-950 px-1 py-0.2 rounded border border-indigo-800 text-indigo-300 text-[10px]">$1</code>');
}

// Dynamic text-to-graph relational extraction
function parseTextToGraph() {
  const graphInput = (document.getElementById('graph-input') as HTMLTextAreaElement)?.value || '';
  
  // Clean separators list (commas, newlines, sentences) to fetch clauses
  const lines = graphInput.split(/[,\n.]/);
  const nodeNames = new Set<string>();
  const connections: [string, string][] = [];

  lines.forEach(line => {
    if (line.includes('->')) {
      const parts = line.split('->').map(p => p.trim().toUpperCase());
      if (parts.length >= 2) {
        for (let i = 0; i < parts.length - 1; i++) {
          if (parts[i] && parts[i+1]) {
            nodeNames.add(parts[i]);
            nodeNames.add(parts[i+1]);
            connections.push([parts[i], parts[i+1]]);
          }
        }
      }
    } else {
      // Unstructured natural language transcript miner
      const connectionKeywords = [
        '\\s+mapped\\s+to\\s+',
        '\\s+linked\\s+to\\s+',
        '\\s+references\\s+',
        '\\s+decomposed\\s+into\\s+',
        '\\s+details\\s+',
        '\\s+defines\\s+',
        '\\s+points\\s+to\\s+',
        '\\s+connects\\s+to\\s+',
        '\\s+affiliated\\s+with\\s+',
        '\\s+records\\s+the\\s+'
      ];
      
      const regex = new RegExp(`(\\b[A-Z0-9_]{3,}\\b)(?:${connectionKeywords.join('|')})(\\b[A-Z0-9_]{3,}\\b)`, 'i');
      const match = line.match(regex);
      if (match) {
        const sourceNode = match[1].trim().toUpperCase();
        const targetNode = match[2].trim().toUpperCase();
        nodeNames.add(sourceNode);
        nodeNames.add(targetNode);
        connections.push([sourceNode, targetNode]);
      } else {
        const trimmed = line.trim().toUpperCase();
        // If it's a standalone keyword identifier without whitespace, treat as structural node
        if (trimmed && trimmed.length > 2 && trimmed.length < 32 && !trimmed.includes(' ') && !trimmed.toLowerCase().includes('the') && !trimmed.toLowerCase().includes('and')) {
          nodeNames.add(trimmed);
        }
      }
    }
  });

  if (nodeNames.size > 0) {
    const names = Array.from(nodeNames);
    const centerX = canvas.width / 2;
    const centerY = canvas.height / 2;
    const radius = Math.min(canvas.width, canvas.height) * 0.28;

    currentEPNodes = names.map((name, i) => {
      const angle = (i * 2 * Math.PI) / names.length;
      const x = centerX + Math.cos(angle) * radius;
      const y = centerY + Math.sin(angle) * radius;
      
      return {
        id: `0x${(i * 17 + 58).toString(16).toUpperCase()}`,
        name: name,
        x: Math.round(x),
        y: Math.round(y),
        torsion: 0.1 + ((i * 137) % 800) * 0.001,
        description: `Dynamically compiled text-to-graph knowledge node representation for ${name}.`
      };
    });

    currentLinks = connections.map(conn => ({
      source: conn[0],
      target: conn[1]
    }));

    initOrUpdateD3Simulation();

    canvas.style.opacity = '0.4';
    setTimeout(() => canvas.style.opacity = '1', 150);
    
    const traceLog = document.getElementById('tool-log-container');
    if (traceLog) {
      traceLog.innerHTML += `<br><span class="text-teal-400 font-semibold">[MANIFOLD RESTUCTURED]</span> Compiled relation graph containing ${names.length} distinct shards and ${connections.length} edges. Re-patterning manifold canvas layout.`;
      traceLog.scrollTop = traceLog.scrollHeight;
    }
  } else {
    triggerRemapManifold();
  }
}

function partitionGraphIntoShards() {
  if (currentEPNodes.length === 0) {
    triggerSystemToast('error', 'FRACTURE FAILURE', 'Cannot partition an empty blueprint canvas!');
    return;
  }

  // 1. Calculate node degrees
  const nodeDegrees: Record<string, number> = {};
  currentEPNodes.forEach(node => {
    nodeDegrees[node.name] = 0;
  });

  currentLinks.forEach(link => {
    const srcName = typeof link.source === 'object' ? (link.source as any).name : link.source;
    const tgtName = typeof link.target === 'object' ? (link.target as any).name : link.target;
    if (nodeDegrees[srcName] !== undefined) nodeDegrees[srcName]++;
    if (nodeDegrees[tgtName] !== undefined) nodeDegrees[tgtName]++;
  });

  // Sort nodes by degree to find high-degree hub nodes
  const sortedByDegree = Object.entries(nodeDegrees)
    .sort((a, b) => b[1] - a[1]);

  // We choose hubs! Number of shards is 2 or 3 depending on graph size
  const numHubs = Math.max(2, Math.min(4, Math.ceil(currentEPNodes.length / 5)));
  const hubs = sortedByDegree.slice(0, numHubs).map(entry => entry[0]);

  // 2. Assign each node to its closest hub
  const shardAssignments: Record<string, string[]> = {};
  hubs.forEach(hub => {
    shardAssignments[hub] = [hub];
  });

  currentEPNodes.forEach(node => {
    if (hubs.includes(node.name)) return;

    // Find if there is a direct edge to a hub, else pick the spatially closest hub
    let bestHub = hubs[0];
    let minDistance = Infinity;

    // Try finding via links
    let foundLinkedHub = false;
    for (const hub of hubs) {
      const hasLink = currentLinks.some(l => {
        const src = typeof l.source === 'object' ? (l.source as any).name : l.source;
        const tgt = typeof l.target === 'object' ? (l.target as any).name : l.target;
        return (src === node.name && tgt === hub) || (src === hub && tgt === node.name);
      });
      if (hasLink) {
        bestHub = hub;
        foundLinkedHub = true;
        break;
      }
    }

    if (!foundLinkedHub) {
      // Find the hub that is closest physically
      const hubNodesObj = currentEPNodes.filter(n => hubs.includes(n.name));
      hubNodesObj.forEach(hubNode => {
        const dist = Math.hypot(node.x - hubNode.x, node.y - hubNode.y);
        if (dist < minDistance) {
          minDistance = dist;
          bestHub = hubNode.name;
        }
      });
    }

    shardAssignments[bestHub].push(node.name);
  });

  // 3. Build computedShards array containing partitioned nodes and edges
  computedShards = hubs.map((hub, idx) => {
    const shardNodeNames = shardAssignments[hub];
    const shardNodes = currentEPNodes.filter(n => shardNodeNames.includes(n.name));
    const shardId = `SHARD_0x${(idx + 1).toString(16).toUpperCase()}_${hub.toUpperCase().slice(0, 8)}`;
    
    // Edges belonging to this shard
    const shardLinks = currentLinks.filter(l => {
      const src = typeof l.source === 'object' ? (l.source as any).name : l.source;
      const tgt = typeof l.target === 'object' ? (l.target as any).name : l.target;
      return shardNodeNames.includes(src) && shardNodeNames.includes(tgt);
    });

    return {
      shard_id: shardId,
      hub_node: hub,
      nodes: shardNodes,
      links: shardLinks
    };
  });

  // 4. Update the select dropdown in index.html and show panel
  const selectEl = document.getElementById('shard-selector') as HTMLSelectElement;
  const panelEl = document.getElementById('shard-partition-panel');
  const countEl = document.getElementById('shard-status-count');

  if (selectEl && panelEl && countEl) {
    panelEl.classList.remove('hidden');
    countEl.textContent = `${computedShards.length} Shards Extracted`;
    
    // Clear and add options
    selectEl.innerHTML = '<option value="all">Display All Shards (Unpartitioned)</option>';
    computedShards.forEach((shard, idx) => {
      const opt = document.createElement('option');
      opt.value = shard.shard_id;
      opt.textContent = `Shard #${idx + 1}: ${shard.shard_id} (${shard.nodes.length} nodes, Hub: ${shard.hub_node})`;
      selectEl.appendChild(opt);
    });
  }

  // Highlight action in SQLite traceLog
  const traceLog = document.getElementById('tool-log-container');
  if (traceLog) {
    traceLog.innerHTML += `<br><span class="text-violet-400 font-bold">[Sharding Engine]</span> Executed partition on high-edge-betweenness hub nodes: [${hubs.join(', ')}]. Generated ${computedShards.length} semantic sub-graphs.</span>`;
    traceLog.scrollTop = traceLog.scrollHeight;
  }

  triggerSystemToast('success', '🧬 Blueprints Fragmented', `Topological partitioning extracted ${computedShards.length} cohesive shards based on central hub nodes.`);
}

// -------------------------------------------------------------
// Interactive DOM Event Actions Hooking
// -------------------------------------------------------------
function hookInterfaceActions() {
  // Trigger Data Resolver (H1 Glue) button
  const resolveBtn = document.getElementById('resolve-glue-btn');
  if (resolveBtn) {
    resolveBtn.addEventListener('click', triggerH1GlueSweep);
  }

  // Trigger GTVL sandbox execute
  const runGtvlBtn = document.getElementById('run-gtvl-btn');
  if (runGtvlBtn) {
    runGtvlBtn.addEventListener('click', executeGtvlSandbox);
  }

  // Trigger DMN Cycling toggle
  const dmnToggle = document.getElementById('dmn-toggle') as HTMLInputElement;
  if (dmnToggle) {
    dmnToggle.addEventListener('change', (e) => {
      toggleDmnCycling((e.target as HTMLInputElement).checked);
    });
  }

  // Trigger Link 2 Ink blueprint mapping / Text-to-Graph Restructurings
  const blueprintBtn = document.getElementById('blueprint-btn');
  if (blueprintBtn) {
    blueprintBtn.addEventListener('click', parseTextToGraph);
  }

  // Trigger Split into Shards button
  const splitBtn = document.getElementById('restructure-shards-btn');
  if (splitBtn) {
    splitBtn.addEventListener('click', () => {
      const textVal = (document.getElementById('graph-input') as HTMLTextAreaElement)?.value || '';
      const lines = textVal.split(/[,\n]/).map(line => line.trim()).filter(l => l.length > 5);
      
      const traceLog = document.getElementById('tool-log-container');
      if (traceLog) {
        traceLog.innerHTML += `<br><span class="text-purple-400 font-semibold">[ONTOLOGICAL SHARDS EXPORT]</span> Fracturing knowledge block into semantic shards...`;
      }

      let count = 0;
      lines.forEach((line) => {
        count++;
        const timestampStr = new Date().toISOString().replace('T', ' ').slice(0, 19);
        const newId = `SHARD_0x${Math.floor(256 + Math.random() * 3839).toString(16).toUpperCase()}`;
        
        const entry: CodexEntry = {
          id: newId,
          timestamp: timestampStr,
          localPatches: `# Extracted Knowledge Shard\n# Origin: Recursive Graph Restructuring`,
          globalSection: `Ξ_Shard^(${line.split('->')[0]?.trim()?.toUpperCase().slice(0, 15) || 'PARSED'})`,
          sovereignResidue: `Stabilized Shard: "${line}"`,
          torsionEntropy: 0.05 + (count * 0.082) % 0.9
        };
        
        shadowCodexDatabase.unshift(entry);
      });

      renderShadowCodex();
      if (traceLog) {
        traceLog.innerHTML += `<br><span class="text-emerald-400 font-bold">Successfully persisted ${count} parsed Knowledge Shards back into active Shadow Codex!</span>`;
      }

      // Re-partition graph nodes on canvas & activate active dropdown
      partitionGraphIntoShards();
    });
  }

  // Active Topological Shard dropdown handler
  const shardSelector = document.getElementById('shard-selector') as HTMLSelectElement;
  if (shardSelector) {
    shardSelector.addEventListener('change', (e) => {
      activeShardFilter = (e.target as HTMLSelectElement).value;
      
      const traceLog = document.getElementById('tool-log-container');
      if (traceLog) {
        traceLog.innerHTML += `<br><span class="text-teal-400 font-semibold">[TOPOLOGICAL FILTER]</span> Display focus switched to: <b class="font-mono text-teal-300">${activeShardFilter === 'all' ? 'All Shards' : activeShardFilter}</b>.`;
        traceLog.scrollTop = traceLog.scrollHeight;
      }
      
      triggerSystemToast('info', '🛰️ VIEWPOINT SHIFTED', `Canvas viewport filtered to only render elements belonging to ${activeShardFilter === 'all' ? 'Unpartitioned graph' : activeShardFilter}.`);
      
      // Force brief fade effect on change
      canvas.style.opacity = '0.3';
      setTimeout(() => canvas.style.opacity = '1', 120);
    });
  }

  // Trigger Primary ARC compilation
  const executeArcBtn = document.getElementById('execute-arc-btn');
  if (executeArcBtn) {
    executeArcBtn.addEventListener('click', executeArcDualPass);
  }

  // Copy reflecting text box trigger
  const copyBtn = document.getElementById('copy-report-btn');
  if (copyBtn) {
    copyBtn.addEventListener('click', () => {
      const textOutput = document.getElementById('reflection-report-output')?.textContent || '';
      navigator.clipboard.writeText(textOutput);
      const originalText = copyBtn.textContent;
      copyBtn.textContent = 'COPIED TO STORAGE!';
      setTimeout(() => copyBtn.textContent = originalText, 1200);
    });
  }

  // SQLite Snapshot Action bindings
  const sqliteSaveBtn = document.getElementById('sqlite-save-btn');
  const snapNameInput = document.getElementById('snapshot-name-input') as HTMLInputElement;
  if (sqliteSaveBtn && snapNameInput) {
    sqliteSaveBtn.addEventListener('click', () => {
      const text = snapNameInput.value.trim();
      saveSQLiteSnapshot(text);
      snapNameInput.value = '';
    });
  }

  // Lacunon Density manual boost slider integration
  const boostLacunon = document.getElementById('boost-lacunon') as HTMLInputElement;
  if (boostLacunon) {
    boostLacunon.addEventListener('input', (e) => {
      const val = parseFloat((e.target as HTMLInputElement).value);
      updateLacunonMetricValue(val);
    });
  }

  // Academic Scientific Research Graph Schema Base loader
  const loadSciencePresetBtn = document.getElementById('load-science-base-btn');
  if (loadSciencePresetBtn) {
    loadSciencePresetBtn.addEventListener('click', () => {
      const graphInput = document.getElementById('graph-input') as HTMLTextAreaElement;
      if (graphInput) {
        graphInput.value = `DOCUMENT_0x01_TITLE -> NO_AUTHOR, NO_AUTHOR -> AFFILIATED_INSTITUTION, DOCUMENT_0x01_TITLE -> REFERENCES_CITED, REFERENCES_CITED -> EVIDENCE_TYPE, DOCUMENT_0x01_TITLE -> ERROR_ANALYSIS, ERROR_ANALYSIS -> FAILURE_TYPE, DOCUMENT_0x01_TITLE -> GAPS_ADDRESSED, DOCUMENT_0x01_TITLE -> PROBLEM_CONSTRAINTS, PROBLEM_CONSTRAINTS -> ASSUMPTIONS, DOCUMENT_0x01_TITLE -> METHOD_USED, METHOD_USED -> PROPOSED_NAME, METHOD_USED -> TRAINING_OBJECTIVE, TRAINING_OBJECTIVE -> LOSS_METRIC, TRAINING_OBJECTIVE -> BATCH_SIZE, TRAINING_OBJECTIVE -> LEARNING_RATE, DOCUMENT_0x01_TITLE -> EVALUATION_DATASET, EVALUATION_DATASET -> REPORTER_METRICS, EVALUATION_DATASET -> FRAMEWORK_HARDWARE, DOCUMENT_0x01_TITLE -> LIMITATION_ETHICAL, DOCUMENT_0x01_TITLE -> COMPUTATIONAL_COSTS`;
        parseTextToGraph();
        triggerSystemToast('success', '📚 ACADEMIC SCHEMA PREPARED', 'Loaded multimodal scientific document decomposition schema into active manifold connections.');
      }
    });
  }

  // Unstructured Audio Transcript Preset loader
  const loadTranscriptBtn = document.getElementById('load-transcript-btn');
  if (loadTranscriptBtn) {
    loadTranscriptBtn.addEventListener('click', () => {
      const graphInput = document.getElementById('graph-input') as HTMLTextAreaElement;
      if (graphInput) {
        graphInput.value = `So we decomposed the scientific document and at minute 12:45 we extracted DOCUMENT_0x01_TITLE which forms the main paper identity. It has no standard author, so we mapped it to NO_AUTHOR, which is affiliated with AFFILIATED_INSTITUTION. The paper references REFERENCES_CITED which details EVIDENCE_TYPE. We addressed several GAPS_ADDRESSED. The METHOD_USED defines a PROPOSED_NAME which is optimized over a TRAINING_OBJECTIVE to minimize the computed LOSS_METRIC under a specific BATCH_SIZE and LEARNING_RATE. Finally, the EVALUATION_DATASET records the REPORTER_METRICS on FRAMEWORK_HARDWARE.`;
        parseTextToGraph();
        triggerSystemToast('success', '🎙️ TRANSCRIPT PRESET LOADED', 'Loaded conversational audio transcript detailing paper extraction schema into memory buffer.');
      }
    });
  }

  // Reality Space SQLite Parameters Trace Optimizer
  const optimizeBtn = document.getElementById('sqlite-optimize-btn');
  const updateSettingsBtn = document.getElementById('update-settings-btn');
  const optimizerStatusBox = document.getElementById('optimizer-status-box');

  if (optimizeBtn && optimizerStatusBox) {
    optimizeBtn.addEventListener('click', () => {
      optimizerStatusBox.innerHTML = `<span class="text-teal-400 font-bold animate-pulse">[SQLITE PROFILE RUNNING]</span><br>Connecting to data/production_reality.db...<br>Scanning table: parameter_traces...`;
      optimizeBtn.disabled = true;
      
      setTimeout(() => {
        optimizerStatusBox.innerHTML += `<br>Analyzing 15 execution tuples...<br>Calculating Pearson linear correlation coefficient values...`;
        
        setTimeout(() => {
          optimizerStatusBox.innerHTML = `
            <span class="text-emerald-400 font-bold">[CORRELATION ANALYSIS COMPLETED]</span><br>
            - <b class="text-violet-400 font-mono">clifford_scaling</b>: 0.137 yields highest avg confidence score (0.975) | 0.50 yields lowest (0.650)<br>
            - <b class="text-violet-400 font-mono">stabilizer_freq</b>: 25.0 Hz yields highest confidence score (0.940) | 64.0 yields lowest (0.560)<br>
            - <b class="text-violet-400 font-mono">lagrangian_factor</b>: 0.0137 yields highest confidence (0.965) | 0.10 yields lowest (0.450)<br>
            <span class="text-amber-400 font-semibold mt-1.5 block font-mono">Recommendation: update configurations to optimal modes.</span>
          `;
          optimizeBtn.disabled = false;
          triggerSystemToast('success', '🎛️ CORRELATION FINISHED', 'Identified optimal parameters correlation values inside production_reality.db.');
        }, 800);
      }, 700);
    });
  }

  if (updateSettingsBtn && optimizerStatusBox) {
    updateSettingsBtn.addEventListener('click', () => {
      optimizerStatusBox.innerHTML = `<span class="text-amber-450 font-bold animate-pulse">[COMPILING LOGIC SETTINGS...]</span><br>Writing to /settings.yaml...<br>Configuring feedback loops; compiling G2_BRAID topological stabilizers...`;
      updateSettingsBtn.disabled = true;
      
      // Dramatic ambient flash to represent local reality alignment
      canvas.style.opacity = '0.2';
      setTimeout(() => canvas.style.opacity = '1', 180);

      setTimeout(() => {
        optimizerStatusBox.innerHTML = `
          <span class="text-emerald-400 font-bold">[WRITE RESOLVED]</span><br>
          File: <b class="text-teal-300 font-mono text-[9px]">/settings.yaml</b> physically compiled and written in workspace. All parameters synchronized.<br>
          <span class="text-slate-500 font-normal">Stabilizer factor target: 0.5000 ρ_L loaded successfully. GTVL and ARC operators rebooted inside production system boundaries.</span>
        `;
        updateSettingsBtn.disabled = false;
        triggerSystemToast('success', '💾 SETTINGS.YAML COMPILED', 'Successfully committed optimal parameters to Settings store in workspace.');
      }, 1200);
    });
  }

  // Initially populate simulated SQLite states list
  renderSQLiteTable();

  // Initially activate D3 simulated dynamic positions
  initOrUpdateD3Simulation();

  // Boot default SignalFold Glossary values
  selectGlossaryGlyph('Ξ⁷');

  // Trigger interactive workspace layout systems
  setupWorkspaceSplitters();
  setupCardSplitters();
  setupCardDragAndDrop();
  setupCollapsePanels();
  setupGoogleDriveAndGithubSync();
  setupConstitutionalGovernance();
  setupFloatingPanelDragging();

  // Attach float actions to buttons
  const undockBtns = document.querySelectorAll('.undock-panel-btn');
  undockBtns.forEach((btn) => {
    btn.addEventListener('click', (e) => {
      const targetId = (btn as HTMLElement).getAttribute('data-target')!;
      const isFloating = btn.textContent?.includes('DOCK') ?? false;
      setPanelFloating(targetId, !isFloating);
    });
  });

  // Workbench Actions
  const resetLayoutBtn = document.getElementById('workbench-reset-btn');
  if (resetLayoutBtn) {
    resetLayoutBtn.addEventListener('click', () => {
      const grid = document.getElementById('portal-grid');
      if (grid) {
        grid.style.setProperty('--left-width', '25%');
        grid.style.setProperty('--center-width', '42%');
        grid.style.setProperty('--right-width', '33%');
      }

      // Re-dock all floaters
      const currentUndockBtns = document.querySelectorAll('.undock-panel-btn');
      currentUndockBtns.forEach((btn) => {
        const targetId = (btn as HTMLElement).getAttribute('data-target')!;
        setPanelFloating(targetId, false);
      });

      // Reset all custom heights and collapse states
      const cards = document.querySelectorAll('#portal-grid > section > div[id$="-card"]');
      cards.forEach(card => {
        const cEl = card as HTMLElement;
        cEl.style.height = '';
        cEl.classList.remove('collapsed-card');
        const collapseBtn = cEl.querySelector('.collapse-panel-btn');
        if (collapseBtn) collapseBtn.textContent = '▼ Collapse';
      });

      // Clear layout and cards order in localStorage
      const keysToClear = [
        'layout_col_left',
        'layout_col_center',
        'layout_col_right',
        'layout_footer_height',
        'layout_col_left_cards',
        'layout_col_center_cards',
        'layout_col_right_cards'
      ];
      keysToClear.forEach(k => localStorage.removeItem(k));
      
      // Remove specifically stored card heights & collapse keys
      for (let i = 0; i < localStorage.length; i++) {
        const key = localStorage.key(i);
        if (key && (key.startsWith('layout_card_height_') || key.startsWith('collapsed_'))) {
          localStorage.removeItem(key);
          i--; // offset index modification
        }
      }

      // Re-initialize default card order
      const colLeft = document.getElementById('column-left');
      const colCenter = document.getElementById('column-center');
      const colRight = document.getElementById('column-right');

      const dmnCard = document.getElementById('dmn-cycling-card');
      const gtvlCard = document.getElementById('gtvl-sandbox-card');
      const driveCard = document.getElementById('google-drive-card');
      const arcCard = document.getElementById('arc-integration-card');
      const govCard = document.getElementById('governance-card');
      const resolverCard = document.getElementById('data-resolver-card');
      const wikiCard = document.getElementById('infinite-wiki-card');

      if (colLeft && dmnCard && gtvlCard && driveCard) {
        colLeft.appendChild(dmnCard);
        colLeft.appendChild(document.getElementById('left-cards-splitter-1')!);
        colLeft.appendChild(gtvlCard);
        colLeft.appendChild(document.getElementById('left-cards-splitter-2')!);
        colLeft.appendChild(driveCard);
      }
      if (colCenter && arcCard && govCard) {
        colCenter.appendChild(arcCard);
        colCenter.appendChild(document.getElementById('center-cards-splitter')!);
        colCenter.appendChild(govCard);
      }
      if (colRight && resolverCard && wikiCard) {
        colRight.appendChild(resolverCard);
        colRight.appendChild(document.getElementById('right-cards-splitter-1')!);
        colRight.appendChild(wikiCard);
      }

      triggerSystemToast('success', '🔄 LAYOUT RESET', 'Restored default grid template ratios, snapped all panels, and cleared stored layout parameters.');
    });
  }

  const floatAllBtn = document.getElementById('workbench-float-all-btn');
  if (floatAllBtn) {
    floatAllBtn.addEventListener('click', () => {
      const cardIds = [
        'dmn-cycling-card',
        'gtvl-sandbox-card',
        'arc-integration-card',
        'data-resolver-card',
        'infinite-wiki-card',
        'blueprint-visualizer'
      ];
      
      cardIds.forEach((id, idx) => {
        const xOffset = 60 + idx * 45;
        const yOffset = 180 + idx * 35;
        setPanelFloating(id, true, xOffset, yOffset);
      });
      
      triggerSystemToast('success', '⧉ ALL OVERLAYS DETACHED', 'Cascaded all workspace utilities into active floating viewports.');
    });
  }

  const dockAllBtn = document.getElementById('workbench-dock-all-btn');
  if (dockAllBtn) {
    dockAllBtn.addEventListener('click', () => {
      const cardIds = [
        'dmn-cycling-card',
        'gtvl-sandbox-card',
        'arc-integration-card',
        'data-resolver-card',
        'infinite-wiki-card',
        'blueprint-visualizer'
      ];
      
      cardIds.forEach((id) => {
        setPanelFloating(id, false);
      });
      
      triggerSystemToast('success', '⚓ SNAP ASSEMBLY COMPLETED', 'All floating components packed back into native grids.');
    });
  }
}

// -------------------------------------------------------------
// Workspace Drag-and-Resize and Dock-and-Float (VS Code Mechanics)
// -------------------------------------------------------------
function setupWorkspaceSplitters() {
  const grid = document.getElementById('portal-grid');
  const splitterLeft = document.getElementById('col-splitter-left');
  const splitterRight = document.getElementById('col-splitter-right');
  const footerSplitter = document.getElementById('row-splitter-bottom');
  const footer = document.getElementById('blueprint-visualizer');

  if (!grid) return;

  // Load layout from localStorage if exists
  const dSavedLeft = localStorage.getItem('layout_col_left');
  const dSavedCenter = localStorage.getItem('layout_col_center');
  const dSavedRight = localStorage.getItem('layout_col_right');
  if (dSavedLeft) grid.style.setProperty('--left-width', dSavedLeft);
  if (dSavedCenter) grid.style.setProperty('--center-width', dSavedCenter);
  if (dSavedRight) grid.style.setProperty('--right-width', dSavedRight);

  const dSavedFooter = localStorage.getItem('layout_footer_height');
  if (dSavedFooter && footer) {
    const fHeight = parseInt(dSavedFooter);
    footer.style.height = `${fHeight}px`;
    const canvasEl = document.getElementById('manifold-canvas') as HTMLCanvasElement;
    if (canvasEl) {
      canvasEl.style.height = `${Math.max(120, fHeight - 70)}px`;
    }
  }

  // LEFT COLUMN RESIZER
  if (splitterLeft) {
    splitterLeft.addEventListener('mousedown', (e) => {
      e.preventDefault();
      const startX = e.clientX;
      const startLWidth = parseFloat(getComputedStyle(grid).getPropertyValue('--left-width')) || 25;
      const startCWidth = parseFloat(getComputedStyle(grid).getPropertyValue('--center-width')) || 42;
      const totalW = window.innerWidth;

      const onMouseMove = (moveEvent: MouseEvent) => {
        const dx = moveEvent.clientX - startX;
        const dxPct = (dx / totalW) * 100;
        
        const newLWidth = startLWidth + dxPct;
        const newCWidth = startCWidth - dxPct;

        if (newLWidth > 15 && newCWidth > 20) {
          grid.style.setProperty('--left-width', `${newLWidth.toFixed(4)}%`);
          grid.style.setProperty('--center-width', `${newCWidth.toFixed(4)}%`);
        }
      };

      const onMouseUp = () => {
        document.removeEventListener('mousemove', onMouseMove);
        document.removeEventListener('mouseup', onMouseUp);
        
        // Save to localStorage
        localStorage.setItem('layout_col_left', grid.style.getPropertyValue('--left-width'));
        localStorage.setItem('layout_col_center', grid.style.getPropertyValue('--center-width'));

        // Live readjustment of canvas layout
        const canvasEl = document.getElementById('manifold-canvas') as HTMLCanvasElement;
        if (canvasEl) {
          canvasEl.width = canvasEl.parentElement!.clientWidth;
          canvasEl.height = canvasEl.parentElement!.clientHeight;
          initOrUpdateD3Simulation();
        }
      };

      document.addEventListener('mousemove', onMouseMove);
      document.addEventListener('mouseup', onMouseUp);
    });
  }

  // RIGHT COLUMN RESIZER
  if (splitterRight) {
    splitterRight.addEventListener('mousedown', (e) => {
      e.preventDefault();
      const startX = e.clientX;
      const startCWidth = parseFloat(getComputedStyle(grid).getPropertyValue('--center-width')) || 42;
      const startRWidth = parseFloat(getComputedStyle(grid).getPropertyValue('--right-width')) || 33;
      const totalW = window.innerWidth;

      const onMouseMove = (moveEvent: MouseEvent) => {
        const dx = moveEvent.clientX - startX;
        const dxPct = (dx / totalW) * 100;
        
        const newCWidth = startCWidth + dxPct;
        const newRWidth = startRWidth - dxPct;

        if (newCWidth > 20 && newRWidth > 15) {
          grid.style.setProperty('--center-width', `${newCWidth.toFixed(4)}%`);
          grid.style.setProperty('--right-width', `${newRWidth.toFixed(4)}%`);
        }
      };

      const onMouseUp = () => {
        document.removeEventListener('mousemove', onMouseMove);
        document.removeEventListener('mouseup', onMouseUp);

        // Save to localStorage
        localStorage.setItem('layout_col_center', grid.style.getPropertyValue('--center-width'));
        localStorage.setItem('layout_col_right', grid.style.getPropertyValue('--right-width'));
      };

      document.addEventListener('mousemove', onMouseMove);
      document.addEventListener('mouseup', onMouseUp);
    });
  }

  // BOTTOM PANE HEIGHT RESIZER
  if (footerSplitter && footer) {
    footerSplitter.addEventListener('mousedown', (e) => {
      e.preventDefault();
      const startY = e.clientY;
      const startHeight = footer.offsetHeight;

      const onMouseMove = (moveEvent: MouseEvent) => {
        const dy = moveEvent.clientY - startY;
        let newHeight = startHeight + dy;
        newHeight = Math.max(120, Math.min(800, newHeight));
        footer.style.height = `${newHeight}px`;

        const canvasEl = document.getElementById('manifold-canvas') as HTMLCanvasElement;
        if (canvasEl) {
          canvasEl.style.height = `${Math.max(120, newHeight - 70)}px`;
          canvasEl.height = canvasEl.parentElement!.clientHeight;
        }
      };

      const onMouseUp = () => {
        document.removeEventListener('mousemove', onMouseMove);
        document.removeEventListener('mouseup', onMouseUp);

        // Save to localStorage
        localStorage.setItem('layout_footer_height', footer.offsetHeight.toString());
        
        const canvasEl = document.getElementById('manifold-canvas') as HTMLCanvasElement;
        if (canvasEl) {
          canvasEl.width = canvasEl.parentElement!.clientWidth;
          canvasEl.height = canvasEl.parentElement!.clientHeight;
          initOrUpdateD3Simulation();
        }
      };

      document.addEventListener('mousemove', onMouseMove);
      document.addEventListener('mouseup', onMouseUp);
    });
  }
}

/**
 * Custom Resizers between cards within column boundaries
 */
function setupCardSplitters() {
  const splitterLeft1 = document.getElementById('left-cards-splitter-1');
  const splitterLeft2 = document.getElementById('left-cards-splitter-2');
  const splitterCenter = document.getElementById('center-cards-splitter');
  const splitterRight = document.getElementById('col-splitter-right'); // Horizontal Resizer Card Right Sibling
  const splitterRightCard = document.getElementById('right-cards-splitter-1');

  // Load custom heights dynamically
  const cards = document.querySelectorAll('#portal-grid > section > div[id$="-card"]');
  cards.forEach(card => {
    const savedHeight = localStorage.getItem(`layout_card_height_${card.id}`);
    if (savedHeight) {
      (card as HTMLElement).style.height = savedHeight;
    }
  });

  const registerSplitter = (splitterEl: HTMLElement | null) => {
    if (!splitterEl) return;
    splitterEl.addEventListener('mousedown', (e) => {
      e.preventDefault();
      const precCard = splitterEl.previousElementSibling as HTMLElement;
      if (!precCard) return;
      const startY = e.clientY;
      const startHeight = precCard.offsetHeight;

      const onMouseMove = (moveEvent: MouseEvent) => {
        const dy = moveEvent.clientY - startY;
        const newHeight = Math.max(80, Math.min(800, startHeight + dy));
        precCard.style.height = `${newHeight}px`;
      };

      const onMouseUp = () => {
        document.removeEventListener('mousemove', onMouseMove);
        document.removeEventListener('mouseup', onMouseUp);
        localStorage.setItem(`layout_card_height_${precCard.id}`, precCard.style.height);
        triggerSystemToast('info', '🛰️ PANEL HEIGHT ADJUSTED', `Saved height of "${precCard.id.replace('-card','')}" to workspace.`);
      };

      document.addEventListener('mousemove', onMouseMove);
      document.addEventListener('mouseup', onMouseUp);
    });
  };

  registerSplitter(splitterLeft1);
  registerSplitter(splitterLeft2);
  registerSplitter(splitterCenter);
  registerSplitter(splitterRightCard);
}

/**
 * Handles persistent Drag-and-Drop repositioning of workbench panels
 */
function setupCardDragAndDrop() {
  const cards = document.querySelectorAll('#portal-grid > section > div[id$="-card"]');
  const columns = document.querySelectorAll('#portal-grid > section');

  // Load previous drag-and-drop locations
  const colLeftIds = JSON.parse(localStorage.getItem('layout_col_left_cards') || '[]');
  const colCenterIds = JSON.parse(localStorage.getItem('layout_col_center_cards') || '[]');
  const colRightIds = JSON.parse(localStorage.getItem('layout_col_right_cards') || '[]');

  const colLeftNode = document.getElementById('column-left');
  const colCenterNode = document.getElementById('column-center');
  const colRightNode = document.getElementById('column-right');

  const repositionCards = (container: HTMLElement | null, cardIds: string[]) => {
    if (!container || !cardIds.length) return;
    cardIds.forEach(id => {
      const card = document.getElementById(id);
      if (card) {
        container.appendChild(card);
      }
    });

    // Make sure splitters are situated logically at the bottom if anything is dragged or shifted around
    const splitters = Array.from(container.children).filter(el => el.id && el.id.includes('splitter'));
    splitters.forEach(split => {
      container.appendChild(split);
    });
  };

  repositionCards(colLeftNode, colLeftIds);
  repositionCards(colCenterNode, colCenterIds);
  repositionCards(colRightNode, colRightIds);

  cards.forEach(card => {
    card.setAttribute('draggable', 'true');

    card.addEventListener('dragstart', (e: any) => {
      // Allow drag only if targeting the handle cursor grab zone
      const isDraggingHandle = e.target.closest('.handle');
      if (!isDraggingHandle) {
        // Find if header was drag-initiated
        const handleHeader = e.target.querySelector('.handle') || e.target.closest('h3');
        if (!handleHeader) e.preventDefault();
      }
      e.dataTransfer.setData('text/plain', card.id);
      card.classList.add('opacity-40');
      card.classList.add('border-indigo-500/50');
    });

    card.addEventListener('dragend', () => {
      card.classList.remove('opacity-40');
      card.classList.remove('border-indigo-500/50');
      columns.forEach(col => col.classList.remove('column-drag-hover'));
    });
  });

  columns.forEach(col => {
    col.addEventListener('dragover', (e) => {
      e.preventDefault();
      col.classList.add('column-drag-hover');
    });

    col.addEventListener('dragleave', () => {
      col.classList.remove('column-drag-hover');
    });

    col.addEventListener('drop', (e: any) => {
      e.preventDefault();
      col.classList.remove('column-drag-hover');
      const cardId = e.dataTransfer.getData('text/plain');
      const draggedCard = document.getElementById(cardId);
      if (draggedCard) {
        const children = Array.from(col.children).filter(child => child.id && child.id.endsWith('-card') && child.id !== cardId);
        let inserted = false;
        for (const child of children) {
          const rect = child.getBoundingClientRect();
          const midY = rect.top + rect.height / 2;
          if (e.clientY < midY) {
            col.insertBefore(draggedCard, child);
            inserted = true;
            break;
          }
        }
        if (!inserted) {
          col.appendChild(draggedCard);
        }

        // Adjust layout splitters position: simple sorting to keep splitters below cards or between cards
        const allChildren = Array.from(col.children);
        const cardChildren = allChildren.filter(c => c.id && c.id.endsWith('-card'));
        const splitterChildren = allChildren.filter(c => c.id && c.id.includes('splitter'));

        col.innerHTML = '';
        cardChildren.forEach((c, idx) => {
          col.appendChild(c);
          if (idx < cardChildren.length - 1 && splitterChildren[idx]) {
            col.appendChild(splitterChildren[idx]);
          }
        });
        
        // Append extra splitters, if any
        if (cardChildren.length > 0) {
          const leftExcessSplitters = splitterChildren.slice(cardChildren.length - 1);
          leftExcessSplitters.forEach(split => col.appendChild(split));
        }

        // Save layout structures to localStorage
        saveCardLayoutsInWorkspace();
        triggerSystemToast('success', '⚓ DECK DOCKED', `Repositioned panel "${draggedCard.id.replace('-card','')}" natively inside workspace.`);
      }
    });
  });
}

function saveCardLayoutsInWorkspace() {
  const colLeft = Array.from(document.getElementById('column-left')?.children || []).map(el => el.id).filter(id => id && id.endsWith('-card'));
  const colCenter = Array.from(document.getElementById('column-center')?.children || []).map(el => el.id).filter(id => id && id.endsWith('-card'));
  const colRight = Array.from(document.getElementById('column-right')?.children || []).map(el => el.id).filter(id => id && id.endsWith('-card'));

  localStorage.setItem('layout_col_left_cards', JSON.stringify(colLeft));
  localStorage.setItem('layout_col_center_cards', JSON.stringify(colCenter));
  localStorage.setItem('layout_col_right_cards', JSON.stringify(colRight));
}

/**
 * Handles collapsing cards to small header-only state
 */
function setupCollapsePanels() {
  const collapseBtns = document.querySelectorAll('.collapse-panel-btn');
  collapseBtns.forEach(btn => {
    const targetId = btn.getAttribute('data-target')!;
    const cardEl = document.getElementById(targetId);

    // Initial load collapsed state
    const isCollapsed = localStorage.getItem(`collapsed_${targetId}`) === 'true';
    if (isCollapsed && cardEl) {
      cardEl.classList.add('collapsed-card');
      btn.textContent = '▲ Expand';
    }

    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      if (!cardEl) return;
      cardEl.classList.toggle('collapsed-card');
      const nowCollapsed = cardEl.classList.contains('collapsed-card');
      localStorage.setItem(`collapsed_${targetId}`, nowCollapsed.toString());
      btn.textContent = nowCollapsed ? '▲ Expand' : '▼ Collapse';
      triggerSystemToast('info', nowCollapsed ? '💤 PANEL MINIMIZED' : '🔋 PANEL MAXIMIZED', `Viewport configuration updated for "${targetId.replace('-card','')}".`);
    });
  });
}

/**
 * Handles Google Drive connecting and Ingest Console + Tab Switching
 */
let googleDriveSubstitutedConnected = false;

function setupGoogleDriveAndGithubSync() {
  const gdriveTabBtn = document.getElementById('gdrive-tab-btn');
  const githubTabBtn = document.getElementById('github-tab-btn');
  const gdrivePane = document.getElementById('gdrive-content-pane');
  const githubPane = document.getElementById('github-content-pane');

  if (gdriveTabBtn && githubTabBtn && gdrivePane && githubPane) {
    gdriveTabBtn.addEventListener('click', () => {
      gdrivePane.classList.remove('hidden');
      githubPane.classList.add('hidden');
      gdriveTabBtn.className = "text-[8.5px] py-1 bg-slate-900 border border-slate-800 text-teal-300 font-bold font-mono rounded cursor-pointer uppercase transition-all tracking-wider text-center flex justify-center items-center gap-1 flex-1";
      githubTabBtn.className = "text-[8.5px] py-1 bg-slate-950 text-slate-500 font-bold font-mono rounded cursor-pointer uppercase transition-all tracking-wider text-center flex justify-center items-center gap-1 flex-1";
    });

    githubTabBtn.addEventListener('click', () => {
      githubPane.classList.remove('hidden');
      gdrivePane.classList.add('hidden');
      githubTabBtn.className = "text-[8.5px] py-1 bg-slate-900 border border-slate-800 text-emerald-400 font-bold font-mono rounded cursor-pointer uppercase transition-all tracking-wider text-center flex justify-center items-center gap-1 flex-1";
      gdriveTabBtn.className = "text-[8.5px] py-1 bg-slate-950 text-slate-500 font-bold font-mono rounded cursor-pointer uppercase transition-all tracking-wider text-center flex justify-center items-center gap-1 flex-1";
    });
  }

  // Google Drive Ingest Login Auth simulator trigger
  const signinBtn = document.getElementById('google-signin-btn');
  const gdriveAuthBdy = document.getElementById('gdrive-auth-boundary');
  const gdriveBrowser = document.getElementById('gdrive-files-browser');
  const gdriveList = document.getElementById('gdrive-files-list');

  const updateDriveConnectedUI = () => {
    if (gdriveAuthBdy && gdriveBrowser && gdriveList) {
      gdriveAuthBdy.classList.add('hidden');
      gdriveBrowser.classList.remove('hidden');
      
      // Render simulated Drive files
      gdriveList.innerHTML = `
        <li class="py-1.5 flex justify-between items-center border-b border-slate-900/40">
          <label class="flex items-center gap-1.5 cursor-pointer">
            <input type="radio" name="gdrive-file" value="clifford" checked class="accent-teal-500" />
            <span class="text-slate-300 font-bold truncate">clifford_scale_metrics_decomposition.txt</span>
          </label>
          <span class="text-[8px] text-teal-500 bg-teal-950 px-1 rounded">TEXT</span>
        </li>
        <li class="py-1.5 flex justify-between items-center border-b border-slate-900/40">
          <label class="flex items-center gap-1.5 cursor-pointer">
            <input type="radio" name="gdrive-file" value="berry" class="accent-teal-500" />
            <span class="text-slate-300 truncate">berry_phase_shifts_fractures.yaml</span>
          </label>
          <span class="text-[8px] text-indigo-400 bg-indigo-950 px-1 rounded">YAML</span>
        </li>
        <li class="py-1.5 flex justify-between items-center border-b border-slate-900/40">
          <label class="flex items-center gap-1.5 cursor-pointer">
            <input type="radio" name="gdrive-file" value="tuples" class="accent-teal-500" />
            <span class="text-slate-300 truncate">production_reality_tuples_opt.db</span>
          </label>
          <span class="text-[8px] text-amber-500 bg-amber-950 px-1 rounded">SQLITE</span>
        </li>
        <li class="py-1.5 flex justify-between items-center">
          <label class="flex items-center gap-1.5 cursor-pointer">
            <input type="radio" name="gdrive-file" value="multimodal" class="accent-teal-500" />
            <span class="text-slate-300 truncate">multimodal_scientific_ontology.txt</span>
          </label>
          <span class="text-[8px] text-teal-500 bg-teal-950 px-1 rounded">TEXT</span>
        </li>
      `;
    }
  };

  if (signinBtn) {
    signinBtn.addEventListener('click', () => {
      googleDriveSubstitutedConnected = true;
      updateDriveConnectedUI();
      triggerSystemToast('success', '🔑 GOOGLE ACCOUNT CONNECTED', 'Connected and scanned your Google Drive storage successfully.');
    });
  }

  // Handle Refresh
  const refreshBtn = document.getElementById('gdrive-refresh-btn');
  if (refreshBtn) {
    refreshBtn.addEventListener('click', () => {
      triggerSystemToast('info', '♻ REFRESHING FILE LIST', 'Polling files from Google Drive node storage...');
      setTimeout(() => {
        updateDriveConnectedUI();
        triggerSystemToast('success', 'File sync updated', 'Retrieved latest file index.');
      }, 600);
    });
  }

  // Handle Assimilator integration click
  const assimilateBtn = document.getElementById('gdrive-assimilate-btn');
  const graphInputTex = document.getElementById('graph-input') as HTMLTextAreaElement;
  if (assimilateBtn) {
    assimilateBtn.addEventListener('click', () => {
      const selectedRadio = document.querySelector('input[name="gdrive-file"]:checked') as HTMLInputElement;
      if (!selectedRadio) {
        triggerSystemToast('error', 'NO FILE CHOSEN', 'Choose a file pill from the explorer to ingest.');
        return;
      }

      const fileKey = selectedRadio.value;
      let mockGraphData = '';
      let fileTitle = '';

      if (fileKey === 'clifford') {
        fileTitle = 'clifford_scale_metrics_decomposition.txt';
        mockGraphData = 'SECT_CLIFFORD -> SUB_SCALING, SUB_SCALING -> TORSION_INDEX, TORSION_INDEX -> QUANTUM_INVARIANT, SECT_COHERENCE -> QUANTUM_INVARIANT';
      } else if (fileKey === 'berry') {
        fileTitle = 'berry_phase_shifts_fractures.yaml';
        mockGraphData = 'SECT_GLITCHON -> NON_HERMITIAN_SHIFT, NON_HERMITIAN_SHIFT -> BERRY_PHASE, BERRY_PHASE -> FRACTIONAL_STABILIZER, SECT_COHOMOLOGY -> FRACTIONAL_STABILIZER';
      } else if (fileKey === 'tuples') {
        fileTitle = 'production_reality_tuples_opt.db';
        mockGraphData = 'SECT_COHOMOLOGY -> SQLITE_TRACE_DIVERGENCE, SQLITE_TRACE_DIVERGENCE -> TUPLE_ANALYSER, TUPLE_ANALYSER -> OPTIMAL_MATRIX, SECT_HOMOLOGY -> OPTIMAL_MATRIX';
      } else {
        fileTitle = 'multimodal_scientific_ontology.txt';
        mockGraphData = 'DOCUMENT_0x01_TITLE -> PROPOSED_NAME, PROPOSED_NAME -> BATCH_SIZE, PROPOSED_NAME -> LEARNING_RATE';
      }

      if (graphInputTex) {
        graphInputTex.value = mockGraphData;
        
        // Trigger concentric explosion zoom transition on active canvas
        const nodeIndex = Math.min(currentEPNodes.length - 1, Math.floor(Math.random() * currentEPNodes.length));
        const explosionRoot = currentEPNodes[nodeIndex] || currentEPNodes[0];
        explode(explosionRoot);

        parseTextToGraph();
        
        triggerSystemToast('success', '📥 SHARD ASSIMILATED', `Successfully downloaded & parsed "${fileTitle}". Visualizer and force-simulation updated!`);
      }
    });
  }

  // GitHub Repo Sync Simulation Ingest Click
  const githubAssimilateBtn = document.getElementById('github-repo-assimilate-btn');
  const githubRepoPath = document.getElementById('github-repo-path') as HTMLInputElement;
  const githubStatus = document.getElementById('github-assimilated-status');

  if (githubAssimilateBtn && githubRepoPath && githubStatus) {
    githubAssimilateBtn.addEventListener('click', () => {
      const pathVal = githubRepoPath.value.trim() || 'google/genai-js';
      githubStatus.innerHTML = `<span class="text-emerald-500 animate-pulse">// ACCESSING GITHUB REPOSTORY...</span><br>Querying tree: ${pathVal}/git/trees/main...`;
      
      setTimeout(() => {
        githubStatus.innerHTML += `<br>Parsed package.json dependencies...<br>Extracted Clifford modules from /src/...`;
        
        setTimeout(() => {
          githubStatus.innerHTML = `
            <span class="text-emerald-400 font-bold">[GITHUB INTEGRATION BOUND]</span><br>
            Repo: <b class="text-slate-350">${pathVal}</b> synchronized successfully.<br>
            - Integrated 3 Clifford structures.<br>
            - Decoupled 7 non-Hermitian branch branches.<br>
            <span class="text-slate-650 italic">// Standby for reality tuning events</span>
          `;
          triggerSystemToast('success', '🐙 GITHUB INTEGRATED', `Connected and parsed modules inside repository: ${pathVal}.`);
        }, 1000);
      }, 700);
    });
  }
}

/**
 * Handles Constitutional Governance Registry (Added or Removed rules of the system)
 */
let ACTIVE_GOVERNANCE_PRINCIPLES = [
  "Principle 0x11: Preserve topological homological invariants across any manifold folding operation.",
  "Principle 0x48: Enforce Lagrangian energy potential bounds of d_s ≾ 1.378 ρ_L during state shifts.",
  "Principle 0x9F: Obstruction audits must run asynchronously without blocking reality trace vectors."
];

function setupConstitutionalGovernance() {
  const rulesList = document.getElementById('rules-list-container');
  const addBtn = document.getElementById('add-rule-btn');
  const ruleInput = document.getElementById('new-rule-input') as HTMLInputElement;

  const renderPrinciples = () => {
    if (!rulesList) return;
    rulesList.innerHTML = '';
    ACTIVE_GOVERNANCE_PRINCIPLES.forEach((principle, idx) => {
      const listRow = document.createElement('div');
      listRow.className = "flex justify-between items-start gap-1.5 p-1.5 border-b border-slate-900 last:border-0 hover:bg-slate-900/30 transition-all rounded";
      listRow.innerHTML = `
        <span class="text-slate-300 flex-grow leading-normal">${principle}</span>
        <button class="text-rose-450 hover:text-rose-400 transition-colors cursor-pointer shrink-0 ml-1 font-sans text-[10px]" data-remove-rule="${idx}" title="Retract this directive">
          ✕
        </button>
      `;
      rulesList.appendChild(listRow);
    });

    // Attach listeners on delete
    const delBtns = rulesList.querySelectorAll('[data-remove-rule]');
    delBtns.forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const indexStr = btn.getAttribute('data-remove-rule')!;
        const index = parseInt(indexStr);
        const targetText = ACTIVE_GOVERNANCE_PRINCIPLES[index];
        
        const confirmDelete = window.confirm(`Confirm retraction of directive:\n"${targetText}"?\nThis might cause local phase drifts.`);
        if (confirmDelete) {
          ACTIVE_GOVERNANCE_PRINCIPLES.splice(index, 1);
          renderPrinciples();
          triggerSystemToast('info', '🔱 CONSTITUTION DECREASED', 'Legally retracted sovereignty directive from local registry.');
          
          const traceLog = document.getElementById('tool-log-container');
          if (traceLog) {
            traceLog.innerHTML += `<br><span class="text-rose-400 font-semibold">[CONSTITUTION RETRACT]</span> Deleted governance directive: <span class="text-slate-400">${targetText}</span>.`;
            traceLog.scrollTop = traceLog.scrollHeight;
          }
        }
      });
    });
  };

  if (addBtn && ruleInput) {
    addBtn.addEventListener('click', () => {
      const val = ruleInput.value.trim();
      if (!val) {
        triggerSystemToast('error', 'INPUT HOLLOW', 'Declare a directive statement before engraving.');
        return;
      }

      ACTIVE_GOVERNANCE_PRINCIPLES.push(val);
      ruleInput.value = '';
      renderPrinciples();
      triggerSystemToast('success', '🔱 CONSTITUTION ENFORCED', 'Permanently engraved new sovereign directive in Constitutional ledger.');

      const traceLog = document.getElementById('tool-log-container');
      if (traceLog) {
        traceLog.innerHTML += `<br><span class="text-indigo-400 font-semibold">[CONSTITUTION ENGRAVE]</span> Committed new sovereignty constraint: <span class="text-slate-200">${val}</span>.`;
        traceLog.scrollTop = traceLog.scrollHeight;
      }
    });

    ruleInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') addBtn.click();
    });
  }

  // Pre-populate list
  renderPrinciples();
}

function setPanelFloating(panelId: string, makeFloating: boolean, initialX?: number, initialY?: number) {
  const panel = document.getElementById(panelId);
  if (!panel) return;

  const undockBtn = panel.querySelector(`.undock-panel-btn[data-target="${panelId}"]`) as HTMLButtonElement;
  const placeholderId = `${panelId}-placeholder`;
  let placeholder = document.getElementById(placeholderId);

  if (makeFloating) {
    if (panel.classList.contains('is-floating')) return;

    if (!placeholder) {
      placeholder = document.createElement('div');
      placeholder.id = placeholderId;
      placeholder.className = "border-2 border-dashed border-slate-800/80 bg-slate-950/40 rounded-xl p-5 flex flex-col items-center justify-center text-center font-mono gap-3 transition-colors duration-200";
      const rect = panel.getBoundingClientRect();
      placeholder.style.height = `${rect.height || 180}px`;
      
      let accentColor = "text-teal-400";
      if (panelId.includes("dmn")) accentColor = "text-indigo-400";
      else if (panelId.includes("gtvl")) accentColor = "text-emerald-400";
      else if (panelId.includes("data-resolver")) accentColor = "text-violet-400";
      
      placeholder.innerHTML = `
        <div class="text-[9px] font-bold tracking-widest text-slate-500">
          ⚡ PANEL <span class="${accentColor}">${panelId.toUpperCase().replace('-CARD','').replace('-',' ')}</span> DETACHED & FLOATING
        </div>
        <button class="text-[8px] bg-slate-950 hover:bg-slate-900 border border-slate-800 px-2.5 py-1 rounded text-slate-400 font-bold transition-all uppercase cursor-pointer" data-dock="${panelId}">
          🔌 Re-dock Frame
        </button>
      `;
      panel.parentNode?.insertBefore(placeholder, panel);

      const dockBtn = placeholder.querySelector(`[data-dock="${panelId}"]`);
      if (dockBtn) {
        dockBtn.addEventListener('click', () => {
          setPanelFloating(panelId, false);
        });
      }
    }

    // Save style states to revert perfectly
    (panel as any)._originalStyle = {
      position: panel.style.position,
      left: panel.style.left,
      top: panel.style.top,
      width: panel.style.width,
      zIndex: panel.style.zIndex,
      boxShadow: panel.style.boxShadow,
      borderColor: panel.style.borderColor,
    };

    const defaultLeft = initialX ?? Math.max(40, Math.floor(40 + Math.random() * (window.innerWidth - 550)));
    const defaultTop = initialY ?? Math.max(120, Math.floor(120 + Math.random() * (window.innerHeight - 450)));
    const originalWidth = panel.offsetWidth;

    panel.classList.add('is-floating');
    panel.style.position = 'fixed';
    panel.style.zIndex = '500';
    panel.style.left = `${defaultLeft}px`;
    panel.style.top = `${defaultTop}px`;
    panel.style.width = `${originalWidth || 450}px`;
    panel.style.boxShadow = '0 30px 100px rgba(0,0,0,0.95)';
    panel.style.borderColor = 'rgba(45, 212, 191, 0.45)';
    panel.classList.add('border-teal-500/40');

    if (undockBtn) {
      undockBtn.textContent = '⎋ DOCK';
      undockBtn.classList.remove('text-teal-400', 'text-indigo-400', 'text-emerald-400', 'text-violet-400');
      undockBtn.classList.add('text-rose-400', 'border-rose-950', 'bg-rose-950/20');
    }

    triggerSystemToast('success', '🛰️ PANEL DETACHED', `Detached panel "${panelId.replace('-card','')}" into a movable layout viewport.`);
    
  } else {
    if (!panel.classList.contains('is-floating')) return;

    if (placeholder) {
      placeholder.remove();
    }

    const orig = (panel as any)._originalStyle;
    if (orig) {
      panel.style.position = orig.position;
      panel.style.left = orig.left;
      panel.style.top = orig.top;
      panel.style.width = orig.width;
      panel.style.zIndex = orig.zIndex;
      panel.style.boxShadow = orig.boxShadow;
      panel.style.borderColor = orig.borderColor;
    } else {
      panel.style.position = '';
      panel.style.left = '';
      panel.style.top = '';
      panel.style.width = '';
      panel.style.zIndex = '';
      panel.style.boxShadow = '';
      panel.style.borderColor = '';
    }

    panel.classList.remove('is-floating', 'border-teal-500/40');

    if (undockBtn) {
      undockBtn.textContent = '⧉ FLOAT';
      undockBtn.classList.remove('text-rose-400', 'border-rose-950', 'bg-rose-950/20');
      
      let themeColor = "text-teal-400";
      if (panelId.includes("dmn")) themeColor = "text-indigo-400";
      else if (panelId.includes("gtvl")) themeColor = "text-emerald-400";
      else if (panelId.includes("data-resolver")) themeColor = "text-violet-400";
      undockBtn.classList.add(themeColor);
    }

    triggerSystemToast('info', '⚓ PANEL RE-DOCKED', `Docked panel "${panelId.replace('-card','')}" back into its original grid partition.`);
  }

  if (panelId === 'blueprint-visualizer') {
    const canvasEl = document.getElementById('manifold-canvas') as HTMLCanvasElement;
    if (canvasEl) {
      canvasEl.width = canvasEl.parentElement!.clientWidth;
      canvasEl.height = canvasEl.parentElement!.clientHeight;
      initOrUpdateD3Simulation();
    }
  }
}

function setupFloatingPanelDragging() {
  let activePanel: HTMLElement | null = null;
  let dragStartX = 0;
  let dragStartY = 0;
  let panelStartX = 0;
  let panelStartY = 0;

  document.addEventListener('mousedown', (e) => {
    const handle = (e.target as HTMLElement).closest('.handle');
    if (!handle) return;

    const panel = handle.closest('.is-floating') as HTMLElement;
    if (!panel) return;

    e.preventDefault();
    activePanel = panel;
    dragStartX = e.clientX;
    dragStartY = e.clientY;
    panelStartX = parseInt(panel.style.left) || 0;
    panelStartY = parseInt(panel.style.top) || 0;

    // Bring clicked panel to top layer
    document.querySelectorAll('.is-floating').forEach((p) => {
      (p as HTMLElement).style.zIndex = '500';
    });
    panel.style.zIndex = '600';
  });

  document.addEventListener('mousemove', (e) => {
    if (!activePanel) return;

    const dx = e.clientX - dragStartX;
    const dy = e.clientY - dragStartY;

    let newLeft = panelStartX + dx;
    let newTop = panelStartY + dy;

    // Viewport bound clamping
    newLeft = Math.max(10, Math.min(window.innerWidth - 150, newLeft));
    newTop = Math.max(10, Math.min(window.innerHeight - 100, newTop));

    activePanel.style.left = `${newLeft}px`;
    activePanel.style.top = `${newTop}px`;
  });

  document.addEventListener('mouseup', () => {
    activePanel = null;
  });
}
