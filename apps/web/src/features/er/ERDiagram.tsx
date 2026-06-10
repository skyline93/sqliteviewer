import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Background,
  Controls,
  MiniMap,
  ReactFlow,
  ReactFlowProvider,
  applyNodeChanges,
  useNodesInitialized,
  useReactFlow,
  type Edge,
  type Node,
  type NodeChange,
} from "@xyflow/react";
import { RefreshCw } from "lucide-react";
import { useTranslation } from "react-i18next";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip";
import {
  CENTER_ON_NODE_DURATION,
  getFitViewOptions,
  getNodeCenter,
  scheduleFitView,
} from "@/features/er/fitDiagram";
import { buildColumnHandleSets, toHandleColumns } from "@/features/er/columnHandles";
import { RelationshipEdge } from "@/features/er/RelationshipEdge";
import { TableNode, type TableNodeData } from "@/features/er/TableNode";
import { estimateNodeHeight, layoutWithElk, NODE_WIDTH } from "@/features/er/useElkLayout";
import { cn } from "@/lib/utils";
import { useDbStore } from "@/stores/dbStore";

const nodeTypes = { tableNode: TableNode };
const edgeTypes = { relationshipEdge: RelationshipEdge };

function ERDiagramInner() {
  const { t } = useTranslation();
  const erDiagram = useDbStore((s) => s.erDiagram);
  const loading = useDbStore((s) => s.loading);
  const selectTable = useDbStore((s) => s.selectTable);
  const selectedTable = useDbStore((s) => s.selectedTable);
  const navigate = useNavigate();
  const { fitView, setCenter, getZoom } = useReactFlow();
  const nodesInitialized = useNodesInitialized();
  const prevSelectedTableRef = useRef<string | null>(null);

  const [nodes, setNodes] = useState<Node[]>([]);
  const [edges, setEdges] = useState<Edge[]>([]);
  const [layouting, setLayouting] = useState(false);
  const [layoutVersion, setLayoutVersion] = useState(0);

  const rawNodes = useMemo((): Node[] => {
    if (!erDiagram) return [];
    const edges = erDiagram.edges;
    return erDiagram.nodes.map((n) => ({
      id: n.id,
      type: "tableNode" as const,
      data: {
        ...n.data,
        handleColumns: toHandleColumns(buildColumnHandleSets(n.id, edges)),
      } as Record<string, unknown>,
      position: { x: 0, y: 0 },
    }));
  }, [erDiagram]);

  const rawEdges = useMemo((): Edge[] => {
    if (!erDiagram) return [];
    return erDiagram.edges.map((e) => ({
      id: e.id,
      source: e.source,
      target: e.target,
      sourceHandle: e.sourceHandle ?? undefined,
      targetHandle: e.targetHandle ?? undefined,
      type: "relationshipEdge" as const,
      data: { ...e.data } as Record<string, unknown>,
      animated: false,
      markerEnd: "url(#er-arrow)",
    }));
  }, [erDiagram]);

  const fitDiagram = useCallback(() => {
    if (nodes.length === 0) return;
    const options = getFitViewOptions(nodes.length);
    scheduleFitView(() => {
      void fitView(options);
    });
  }, [fitView, nodes.length]);

  const runLayout = useCallback(async () => {
    if (rawNodes.length === 0) {
      setNodes([]);
      setEdges([]);
      return;
    }
    setLayouting(true);
    try {
      const laidOut = await layoutWithElk(rawNodes, rawEdges);
      setNodes(laidOut);
      setEdges(rawEdges);
      setLayoutVersion((v) => v + 1);
    } finally {
      setLayouting(false);
    }
  }, [rawNodes, rawEdges]);

  useEffect(() => {
    void runLayout();
  }, [runLayout]);

  useEffect(() => {
    if (nodesInitialized && nodes.length > 0) {
      fitDiagram();
    }
  }, [nodesInitialized, nodes.length, layoutVersion, fitDiagram]);

  const centerOnTable = useCallback(
    (tableId: string) => {
      const node = nodes.find((n) => n.id === tableId);
      if (!node) return;

      const width = node.measured?.width ?? node.width ?? NODE_WIDTH;
      const height =
        node.measured?.height ??
        node.height ??
        estimateNodeHeight((node.data as TableNodeData).columns ?? []);

      const { x, y } = getNodeCenter(node.position, width, height);
      scheduleFitView(() => {
        void setCenter(x, y, { zoom: getZoom(), duration: CENTER_ON_NODE_DURATION });
      });
    },
    [nodes, setCenter, getZoom],
  );

  useEffect(() => {
    if (!nodesInitialized || !selectedTable) {
      prevSelectedTableRef.current = selectedTable;
      return;
    }
    if (prevSelectedTableRef.current === selectedTable) return;
    prevSelectedTableRef.current = selectedTable;
    centerOnTable(selectedTable);
  }, [selectedTable, nodesInitialized, centerOnTable]);

  const onNodeClick = useCallback(
    (_: React.MouseEvent, node: Node) => {
      void selectTable(node.id);
    },
    [selectTable],
  );

  const onNodeDoubleClick = useCallback(
    (_: React.MouseEvent, node: Node) => {
      navigate(`/inspector/${encodeURIComponent(node.id)}`);
    },
    [navigate],
  );

  const onNodesChange = useCallback((changes: NodeChange[]) => {
    setNodes((nds) => applyNodeChanges(changes, nds));
  }, []);

  if (loading && !erDiagram) {
    return (
      <div className="flex h-full p-6">
        <Skeleton className="h-full w-full" />
      </div>
    );
  }

  if (!erDiagram) {
    return (
      <div className="flex h-full items-center justify-center text-muted-foreground">
        {t("er.noData")}
      </div>
    );
  }

  return (
    <div className="relative h-full min-h-0">
      <Tooltip>
        <TooltipTrigger asChild>
          <Button
            variant="ghost"
            size="icon"
            className="absolute right-3 top-3 z-10 h-8 w-8 rounded-full border border-border/50 bg-card/75 text-muted-foreground shadow-sm backdrop-blur-sm hover:border-border hover:bg-card hover:text-foreground"
            onClick={() => void runLayout()}
            disabled={layouting}
            aria-label={t("er.reLayout")}
          >
            <RefreshCw className={cn("h-4 w-4", layouting && "animate-spin")} />
          </Button>
        </TooltipTrigger>
        <TooltipContent side="left">{t("er.reLayout")}</TooltipContent>
      </Tooltip>
      <svg style={{ position: "absolute", width: 0, height: 0 }}>
        <defs>
          <marker
            id="er-arrow"
            markerWidth="12"
            markerHeight="12"
            refX="10"
            refY="6"
            orient="auto"
            markerUnits="strokeWidth"
          >
            <path d="M 0 0 L 12 6 L 0 12 z" className="fill-primary/70" />
          </marker>
        </defs>
      </svg>
      <ReactFlow
        className="h-full w-full"
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        edgeTypes={edgeTypes}
        onNodeClick={onNodeClick}
        onNodeDoubleClick={onNodeDoubleClick}
        onNodesChange={onNodesChange}
        nodesDraggable
        nodesConnectable={false}
        elementsSelectable
        minZoom={0.05}
        maxZoom={1.5}
        proOptions={{ hideAttribution: true }}
      >
        <Background gap={16} size={1} />
        <Controls showInteractive={false} onFitView={fitDiagram} />
        <MiniMap
          nodeStrokeWidth={2}
          pannable
          zoomable
          className="!bg-card/90 !border-border"
        />
      </ReactFlow>
    </div>
  );
}

export function ERDiagram() {
  return (
    <ReactFlowProvider>
      <ERDiagramInner />
    </ReactFlowProvider>
  );
}
