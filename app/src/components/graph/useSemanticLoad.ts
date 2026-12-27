import { useCallback, useEffect, useState } from "react";

const SEMANTIC_DELAY_MS = 1500;

interface SemanticLoadInput {
  fetchSemanticEdges: () => Promise<unknown>;
  hasSemanticEdges: boolean;
  hasRenderedNodes: boolean;
  onAtlas: boolean;
  hasNodes: boolean;
  connected: boolean;
  /** The Similar connection is switched on. */
  shown: boolean;
}

/**
 * Semantic edges arrive in the background after first paint. The first paint doesn't wait for
 * them, and while none have landed a reconnect tries again.
 */
export function useSemanticLoad({ fetchSemanticEdges, hasSemanticEdges, hasRenderedNodes, onAtlas, hasNodes, connected, shown }: SemanticLoadInput) {
  const [loadingSemantic, setLoadingSemantic] = useState(false);
  const loadSemantic = useCallback(async () => {
    setLoadingSemantic(true);
    try {
      await fetchSemanticEdges();
    } catch {
      // Toggle stays on with no edges; the next toggle retries.
    } finally {
      setLoadingSemantic(false);
    }
  }, [fetchSemanticEdges]);

  useEffect(() => {
    // The atlas draws no React Flow nodes but its cards list similar pages, so it loads them too.
    if (!(hasRenderedNodes || (onAtlas && hasNodes)) || !connected || !shown || hasSemanticEdges) return;
    const timer = setTimeout(() => void loadSemantic(), SEMANTIC_DELAY_MS);
    return () => clearTimeout(timer);
  }, [hasRenderedNodes, onAtlas, hasNodes, connected, shown, hasSemanticEdges, loadSemantic]);

  return { loadingSemantic, loadSemantic };
}
