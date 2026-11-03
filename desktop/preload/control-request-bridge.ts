// This diagnostic profile admits no renderer, public CONTROL API or service capability.
export function installControlRequestBridge(): never {
  throw new Error("closed-startup/1 forbids renderer bridge installation");
}
