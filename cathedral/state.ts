export interface ArtifactRef {
  id: string;
  uri: string;
  type: string;
  hash?: string;
  metadata?: Record<string, unknown>;
}

export interface NodeState {
  id: string;
  name: string;
  kind: string;
  status: 'idle' | 'running' | 'completed' | 'failed';
  inputArtifacts: ArtifactRef[];
  outputArtifacts: ArtifactRef[];
  metadata?: Record<string, unknown>;
}

export interface EdgeState {
  id: string;
  sourceNodeId: string;
  targetNodeId: string;
  label?: string;
  metadata?: Record<string, unknown>;
}

export interface HypergraphNode {
  id: string;
  name: string;
  type: string;
  metadata?: Record<string, unknown>;
}

export interface HypergraphEdge {
  id: string;
  sourceIds: string[];
  targetIds: string[];
  label?: string;
  metadata?: Record<string, unknown>;
}

export interface GraphState {
  nextNodeId: number;
  nextEdgeId: number;
  nextHypergraphNodeId: number;
  nextHypergraphEdgeId: number;
  nodes: NodeState[];
  edges: EdgeState[];
  hypergraphNodes: HypergraphNode[];
  hypergraphEdges: HypergraphEdge[];
}
