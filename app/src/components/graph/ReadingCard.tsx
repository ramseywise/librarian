import type { WikiFlowNode } from "../WikiNode";
import type { NodeCard } from "../nodeCard";
import { NodeDetailPanel } from "../NodeDetailPanel";

/** The selected page in the Reading slot, with what the canvas card would have shown. */
export function ReadingCard({ node, card }: { node: WikiFlowNode | undefined; card: NodeCard }) {
  if (!node) {
    return <p className="reading-empty">Click a page on the map to read it here. Double-click opens its own level.</p>;
  }
  return (
    <NodeDetailPanel
      key={node.id}
      nodeId={node.id}
      data={node.data}
      highlighted={card.cited.has(node.id)}
      lastQuery={card.lastQuery}
      onClose={card.onClose}
      onTagClick={card.onTagClick}
      activeTags={card.activeTags}
      onOpenLesson={card.onOpenLesson}
      related={card.related(node.id)}
      why={card.why?.(node.id)}
      onOpenPage={card.onOpenPage}
    />
  );
}
