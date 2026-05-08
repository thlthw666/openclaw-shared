import { createPilotHooks, createPilotManifest } from './governor_pi_pilot_adapter.mjs';

export function shouldAttachToAgentRunner(runtimeCtx = {}) {
  const manifest = createPilotManifest(runtimeCtx);
  return manifest.enabled === true;
}

export function createRuntimePilotBindings(runtimeCtx = {}) {
  const manifest = createPilotManifest(runtimeCtx);
  const hooks = createPilotHooks(runtimeCtx);
  return {
    runtimeCtx,
    manifest,
    hooks,
    attachToAgentRunner: manifest.enabled === true,
    note: 'Runtime pilot bindings: outer runtime can attach these hooks into pi-agent-core loop config when pilot gate passes.'
  };
}

export function createLoopConfigPatch(runtimeCtx = {}) {
  const { manifest, hooks, attachToAgentRunner } = createRuntimePilotBindings(runtimeCtx);
  return {
    manifest,
    attachToAgentRunner,
    patchFields: attachToAgentRunner ? {
      transformContext: hooks.transformContext,
      beforeToolCall: hooks.beforeToolCall,
      afterToolCall: hooks.afterToolCall,
    } : {},
  };
}
