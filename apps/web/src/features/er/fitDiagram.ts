import type { FitViewOptions } from "@xyflow/react";

export const CENTER_ON_NODE_DURATION = 400;

export function getNodeCenter(
  position: { x: number; y: number },
  width: number,
  height: number,
): { x: number; y: number } {
  return {
    x: position.x + width / 2,
    y: position.y + height / 2,
  };
}

function px(n: number): `${number}px` {
  return `${n}px`;
}

export function getFitViewOptions(nodeCount: number): FitViewOptions {
  const padding =
    nodeCount <= 5
      ? { x: px(56), y: px(40) }
      : nodeCount <= 12
        ? { x: px(72), y: px(48) }
        : { x: px(96), y: px(56) };

  return {
    padding,
    duration: 250,
    maxZoom: 1,
  };
}

/** Schedule fitView after layout/panel DOM updates settle. */
export function scheduleFitView(callback: () => void): void {
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      callback();
    });
  });
}
