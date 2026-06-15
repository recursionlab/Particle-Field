// This file defines the core graph structure and state management for the Cathedral.
// It orchestrates the flow of artifacts and knowledge through various processing nodes.

import {
  GraphState,
  ArtifactRef,
  NodeState,
  EdgeState,
  HypergraphNode,
  HypergraphEdge,
} from './state';

export type NodeStatus = NodeState['status'];

export interface AddNodeOptions {
  name: string;
  kind: string;
  inputArtifacts?: ArtifactRef[];
  outputArtifacts?: ArtifactRef[];
  metadata?: Record<string, unknown>;
}

export interface AddEdgeOptions {
  sourceNodeId: string;
  targetNodeId: string;
  label?: string;
  metadata?: Record<string, unknown>;
}

export interface AddHypergraphNodeOptions {
  name: string;
  type: string;
  metadata?: Record<string, unknown>;
}

export interface AddHypergraphEdgeOptions {
  sourceIds: string[];
  targetIds: string[];
  label?: string;
  metadata?: Record<string, unknown>;
}

export class CathedralGraph {
  private nodes: Map<string, NodeState> = new Map();
  private edges: Map<string, EdgeState> = new Map();
  private hypergraphNodes: Map<string, HypergraphNode> = new Map();
  private hypergraphEdges: Map<string, HypergraphEdge> = new Map();
  private nextNodeId = 0;
  private nextEdgeId = 0;
  private nextHypergraphNodeId = 0;
  private nextHypergraphEdgeId = 0;

  constructor(initialState?: GraphState) {
    if (initialState) {
      this.restoreState(initialState);
    }
  }

  private generateNodeId(): string {
    return `node-${this.nextNodeId++}`;
  }

  private generateEdgeId(): string {
    return `edge-${this.nextEdgeId++}`;
  }

  private generateHypergraphNodeId(): string {
    return `hypernode-${this.nextHypergraphNodeId++}`;
  }

  private generateHypergraphEdgeId(): string {
    return `hyperedge-${this.nextHypergraphEdgeId++}`;
  }

  addNode(options: AddNodeOptions): NodeState {
    const id = options.metadata?.id as string | undefined ?? this.generateNodeId();
    const node: NodeState = {
      id,
      name: options.name,
      kind: options.kind,
      status: 'idle',
      inputArtifacts: options.inputArtifacts ?? [],
      outputArtifacts: options.outputArtifacts ?? [],
      metadata: options.metadata,
    };

    this.nodes.set(id, node);
    return node;
  }

  addEdge(options: AddEdgeOptions): EdgeState {
    if (!this.nodes.has(options.sourceNodeId)) {
      throw new Error(`Source node not found: ${options.sourceNodeId}`);
    }
    if (!this.nodes.has(options.targetNodeId)) {
      throw new Error(`Target node not found: ${options.targetNodeId}`);
    }

    const id = options.metadata?.id as string | undefined ?? this.generateEdgeId();
    const edge: EdgeState = {
      id,
      sourceNodeId: options.sourceNodeId,
      targetNodeId: options.targetNodeId,
      label: options.label,
      metadata: options.metadata,
    };

    this.edges.set(id, edge);
    return edge;
  }

  addHypergraphNode(options: AddHypergraphNodeOptions): HypergraphNode {
    const id = options.metadata?.id as string | undefined ?? this.generateHypergraphNodeId();
    const node: HypergraphNode = {
      id,
      name: options.name,
      type: options.type,
      metadata: options.metadata,
    };

    this.hypergraphNodes.set(id, node);
    return node;
  }

  addHypergraphEdge(options: AddHypergraphEdgeOptions): HypergraphEdge {
    const id = options.metadata?.id as string | undefined ?? this.generateHypergraphEdgeId();
    const edge: HypergraphEdge = {
      id,
      sourceIds: options.sourceIds,
      targetIds: options.targetIds,
      label: options.label,
      metadata: options.metadata,
    };

    this.hypergraphEdges.set(id, edge);
    return edge;
  }

  getNode(nodeId: string): NodeState | undefined {
    return this.nodes.get(nodeId);
  }

  getEdge(edgeId: string): EdgeState | undefined {
    return this.edges.get(edgeId);
  }

  getHypergraphNode(nodeId: string): HypergraphNode | undefined {
    return this.hypergraphNodes.get(nodeId);
  }

  getHypergraphEdge(edgeId: string): HypergraphEdge | undefined {
    return this.hypergraphEdges.get(edgeId);
  }

  updateNodeStatus(nodeId: string, status: NodeStatus): NodeState {
    const node = this.nodes.get(nodeId);
    if (!node) {
      throw new Error(`Node not found: ${nodeId}`);
    }

    node.status = status;
    return node;
  }

  addArtifactToNode(
    nodeId: string,
    artifact: ArtifactRef,
    direction: 'input' | 'output'
  ): NodeState {
    const node = this.nodes.get(nodeId);
    if (!node) {
      throw new Error(`Node not found: ${nodeId}`);
    }

    if (direction === 'input') {
      node.inputArtifacts.push(artifact);
    } else {
      node.outputArtifacts.push(artifact);
    }

    return node;
  }

  getCurrentState(): GraphState {
    return {
      nextNodeId: this.nextNodeId,
      nextEdgeId: this.nextEdgeId,
      nextHypergraphNodeId: this.nextHypergraphNodeId,
      nextHypergraphEdgeId: this.nextHypergraphEdgeId,
      nodes: Array.from(this.nodes.values()),
      edges: Array.from(this.edges.values()),
      hypergraphNodes: Array.from(this.hypergraphNodes.values()),
      hypergraphEdges: Array.from(this.hypergraphEdges.values()),
    };
  }

  restoreState(state: GraphState): void {
    this.nextNodeId = state.nextNodeId;
    this.nextEdgeId = state.nextEdgeId;
    this.nextHypergraphNodeId = state.nextHypergraphNodeId;
    this.nextHypergraphEdgeId = state.nextHypergraphEdgeId;

    this.nodes = new Map(state.nodes.map((node) => [node.id, node]));
    this.edges = new Map(state.edges.map((edge) => [edge.id, edge]));
    this.hypergraphNodes = new Map(state.hypergraphNodes.map((node) => [node.id, node]));
    this.hypergraphEdges = new Map(state.hypergraphEdges.map((edge) => [edge.id, edge]));
  }

  clear(): void {
    this.nodes.clear();
    this.edges.clear();
    this.hypergraphNodes.clear();
    this.hypergraphEdges.clear();
    this.nextNodeId = 0;
    this.nextEdgeId = 0;
    this.nextHypergraphNodeId = 0;
    this.nextHypergraphEdgeId = 0;
  }
}
