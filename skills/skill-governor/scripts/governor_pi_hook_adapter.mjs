const MIN_SAVINGS = 0.15;

function estimateTokens(text = "") {
  if (!text) return 0;
  return Math.max(1, Math.floor(text.length / 4));
}

function textFromContent(content = []) {
  return content
    .filter((block) => block && block.type === 'text' && typeof block.text === 'string')
    .map((block) => block.text)
    .join('\n');
}

function replaceTextContent(originalContent = [], text) {
  const nonText = originalContent.filter((block) => !block || block.type !== 'text');
  return [{ type: 'text', text }, ...nonText];
}

function normalizeText(value = '') {
  return String(value).replace(/\s+/g, ' ').trim();
}

function compressFind(text) {
  const lines = text.split(/\r?\n/).filter(Boolean);
  if (lines.length <= 40) {
    return {
      mode: 'find',
      text: lines.join('\n'),
      strategy: 'full_if_short',
    };
  }
  const summary = new Map();
  for (const line of lines) {
    const key = line.split(/[\\/]/)[0] || '.';
    summary.set(key, (summary.get(key) || 0) + 1);
  }
  const summaryLines = Array.from(summary.entries()).map(([k, v]) => `${k}: ${v}`);
  const preview = lines.slice(0, 40);
  return {
    mode: 'find',
    text: `Summary:\n${summaryLines.join('\n')}\n\nPreview:\n${preview.join('\n')}`,
    strategy: 'summary_preview',
  };
}

function compressRead(text) {
  const lines = text.split(/\r?\n/);
  if (lines.length <= 80) return { mode: 'read', text, strategy: 'full' };
  const first = lines.slice(0, 5);
  const last = lines.slice(-5);
  const omitted = lines.length - 10;
  return {
    mode: 'read',
    text: `${first.join('\n')}\n\n... [${omitted} lines omitted] ...\n\n${last.join('\n')}`,
    strategy: 'head_tail',
  };
}

function compressWebFetch(text) {
  const noScripts = text.replace(/<script[^>]*>[\s\S]*?<\/script>/gi, '').replace(/<style[^>]*>[\s\S]*?<\/style>/gi, '');
  const stripped = normalizeText(noScripts.replace(/<[^>]+>/g, ' '));
  return { mode: 'web_fetch', text: stripped, strategy: 'strip_html' };
}

function compressSessionsHistory(text) {
  const lines = text.split(/\r?\n/).filter(Boolean);
  const roleTotals = new Map();
  const patternTotals = new Map();
  const examples = new Map();
  const order = [];
  const normalize = (value) => normalizeText(value).replace(/\b\d+\b/g, '#').replace(/\b[0-9a-f]{8,}\b/gi, '<id>');

  for (const line of lines) {
    const m = line.match(/^(user|assistant|system|tool)[:\s]/i);
    let role = 'unknown';
    let excerpt = line.slice(0, 80);
    if (m) {
      role = m[1].toLowerCase();
      const content = line.slice(m[0].length).trim();
      const toolCall = line.match(/tool_call[s]?:\s*(\w+)/i);
      excerpt = toolCall ? `tool_call ${toolCall[1]}` : content.slice(0, 80);
    }
    roleTotals.set(role, (roleTotals.get(role) || 0) + 1);
    const key = `${role}:${normalize(excerpt)}`;
    patternTotals.set(key, (patternTotals.get(key) || 0) + 1);
    if (!examples.has(key)) {
      examples.set(key, excerpt);
      order.push(key);
    }
  }

  const out = [];
  out.push('Role summary: ' + Array.from(roleTotals.entries()).map(([r, c]) => `${r} x${c}`).join(', '));
  for (const key of order.slice(0, 12)) {
    const [role] = key.split(':');
    const count = patternTotals.get(key) || 0;
    const ex = examples.get(key) || '';
    out.push(`${role}${count > 1 ? ` x${count}` : ''}: ${ex}`.slice(0, 140));
  }
  if (order.length > 12) out.push(`... ${order.length - 12} more grouped patterns omitted ...`);
  return { mode: 'sessions_history', text: out.join('\n'), strategy: 'role_pattern_grouped' };
}

function compressMemoryGet(text) {
  const lines = text.split(/\r?\n/).filter(Boolean);
  const counts = new Map();
  const out = [];
  let current = null;
  for (const line of lines) {
    const m = line.match(/^([/~.\w/-]+\.\w+[:\d]*):/);
    if (m) {
      current = m[1];
      if (!counts.has(current)) counts.set(current, 0);
    }
    if (current && (counts.get(current) || 0) < 3) {
      out.push(line.slice(0, 200));
      counts.set(current, (counts.get(current) || 0) + 1);
    }
  }
  return { mode: 'memory_get', text: out.join('\n'), strategy: 'key_segments_max3' };
}

function compressFeishuFetchDoc(text) {
  const lines = text.split(/\r?\n/);
  const out = [];
  let currentHeading = null;
  let body = [];
  const flush = () => {
    if (!currentHeading) return;
    out.push(`${currentHeading}\n${normalizeText(body.join(' ')).slice(0, 100)}`);
  };
  for (const line of lines) {
    if (/^#{1,3}\s+/.test(line)) {
      flush();
      currentHeading = line;
      body = [];
    } else if (currentHeading) {
      body.push(line);
    }
  }
  flush();
  return { mode: 'feishu_fetch_doc', text: out.join('\n'), strategy: 'headings_only' };
}

function compressGitDiff(text) {
  const lines = text.split(/\r?\n/).filter((line) => /^(diff --git|index |@@|\+|\-)/.test(line));
  return { mode: 'git_diff', text: lines.slice(0, 120).join('\n'), strategy: 'diff_core' };
}

function compressGitStatus(text) {
  const lines = text.split(/\r?\n/).filter(Boolean);
  const kept = lines.filter((line) => /^(On branch|Your branch|Changes to be committed:|Changes not staged for commit:|Untracked files:|nothing to commit)/i.test(line) || /^[ MARCUD\?]{1,2}\s+/.test(line));
  const output = kept.length > 0 ? kept : lines.slice(0, 40);
  return { mode: 'git_status', text: output.slice(0, 40).join('\n'), strategy: 'status_core' };
}

function compressTestOutput(text) {
  const lines = text.split(/\r?\n/);
  const kept = lines.filter((line) => {
    const low = line.toLowerCase();
    return ['failed', 'error', 'traceback', 'assert', 'passed', 'collected', 'warning'].some((token) => low.includes(token));
  });
  return { mode: 'test_output', text: kept.slice(0, 120).join('\n'), strategy: 'signal_only' };
}

function compressAnalysisOutput(text) {
  const lines = text.split(/\r?\n/).filter(Boolean);
  if (lines.length <= 60) {
    return { mode: 'read', text: lines.join('\n'), strategy: 'analysis_full_if_short' };
  }
  const head = lines.slice(0, 20);
  const tail = lines.slice(-10);
  return {
    mode: 'read',
    text: `${head.join('\n')}\n\n... [${Math.max(0, lines.length - 30)} lines omitted] ...\n\n${tail.join('\n')}`,
    strategy: 'analysis_head_tail',
  };
}

function compressGeneric(text) {
  const lines = text.split(/\r?\n/).filter(Boolean).slice(0, 80);
  return { mode: 'generic', text: lines.join('\n'), strategy: 'truncate_80' };
}

function inferExecMode(command = '') {
  const cmd = normalizeText(command);
  const low = cmd.toLowerCase();
  const matches = (re) => re.test(low);

  if (!low) return 'generic';
  if (low === 'find') return 'find';
  if (['read', 'cat', 'head', 'tail'].includes(low)) return 'read';
  if (['web_fetch', 'curl', 'wget'].includes(low)) return 'web_fetch';
  if (['sessions_history'].includes(low)) return 'sessions_history';
  if (['memory_get', 'memory_search'].includes(low)) return 'memory_get';
  if (['feishu_fetch_doc'].includes(low)) return 'feishu_fetch_doc';

  if (matches(/(^|[\s"'`;&|()])python3\s+skills\/(skill-governor|gateway-management)\/scripts\//)) return 'read';
  if (matches(/(^|[\s"'`;&|()])python3\s+\/root\/\.openclaw\/shared-python\//)) return 'read';
  if (matches(/(^|[\s"'`;&|()])python3\s+-c\b/) && matches(/trajectory_logger|shared-python|workspace-tech-explorer-agent\/scripts/)) return 'read';
  if (matches(/(^|[\s"'`;&|()])set\s+-euo\s+pipefail\b/) && matches(/python3\b/) && matches(/shared-python|workspace-tech-explorer-agent\/scripts/)) return 'read';
  if (matches(/(^|[\s"'`;&|()])(openclaw\s+(status|gateway\s+status))\b/)) return 'read';
  if (matches(/(^|[\s"'`;&|()])(grep|sed|tail)\b/)) return 'read';
  if (matches(/(^|[\s"'`;&|()])sleep\s+\d+/) && matches(/tail\b|grep\b|sed\b/)) return 'read';
  if (matches(/(^|[\s"'`;&|()])find\s+/)) return 'find';
  if (matches(/(^|[\s"'`;&|()])git\s+diff(\s|$)/)) return 'git_diff';
  if (matches(/(^|[\s"'`;&|()])git\s+status(\s|$)/)) return 'git_status';
  if (matches(/(^|[\s"'`;&|()])(pytest|npm\s+(run\s+)?test|pnpm\s+(run\s+)?test|yarn\s+test|bun\s+test|cargo\s+test|go\s+test|vitest|jest)(\s|$)/)) return 'test_output';
  if (matches(/(^|[\s"'`;&|()])node\s+[^\n]*test[^\n]*\.(mjs|cjs|js|ts)(\s|$)/)) return 'test_output';
  if (matches(/(^|[\s"'`;&|()])(read|cat|head|tail)(\s|$)/)) return 'read';
  if (matches(/(^|[\s"'`;&|()])(web_fetch|curl|wget)(\s|$)/)) return 'web_fetch';
  if (matches(/(^|[\s"'`;&|()])sessions_history(\s|$)/)) return 'sessions_history';
  if (matches(/(^|[\s"'`;&|()])(memory_get|memory_search)(\s|$)/)) return 'memory_get';
  if (matches(/(^|[\s"'`;&|()])feishu_fetch_doc(\s|$)/)) return 'feishu_fetch_doc';
  return 'generic';
}

function compressForMode(mode, text) {
  switch (mode) {
    case 'find': return compressFind(text);
    case 'git_diff': return compressGitDiff(text);
    case 'git_status': return compressGitStatus(text);
    case 'test_output': return compressTestOutput(text);
    case 'read':
      if (/^\s*[\[{]/.test(text) || /Governor|RTK|acceptance|coverage|score|applied|bypassed|skipped/i.test(text)) return compressAnalysisOutput(text);
      return compressRead(text);
    case 'web_fetch': return compressWebFetch(text);
    case 'sessions_history': return compressSessionsHistory(text);
    case 'memory_get': return compressMemoryGet(text);
    case 'feishu_fetch_doc': return compressFeishuFetchDoc(text);
    default: return compressGeneric(text);
  }
}

function buildRtkDecision({ toolName, args = {}, result }) {
  const rawText = textFromContent(result?.content || []);
  const command = args.command || args.cmd || args.query || toolName || '';
  const mode = toolName === 'exec' || toolName === 'bash' ? inferExecMode(command) : inferExecMode(toolName);
  const compressed = compressForMode(mode, rawText);
  const rawTokens = estimateTokens(rawText);
  const compressedTokens = estimateTokens(compressed.text);
  const savings = rawTokens === 0 ? 0 : Number(((rawTokens - compressedTokens) / rawTokens).toFixed(4));
  const useCompressed = savings >= MIN_SAVINGS;
  return {
    mode,
    command,
    raw_tokens_est: rawTokens,
    compressed_tokens_est: compressedTokens,
    savings_rate_est: savings,
    use_compressed: useCompressed,
    compressed_text: compressed.text,
    strategy: compressed.strategy,
  };
}

export function applyDecisionToToolResultMessage(message, decision) {
  const details = message.details || {};
  if (!decision.useCompressed) {
    return {
      ...message,
      details: {
        ...details,
        rtk: { ...(details.rtk || {}), inspected: true, applied: false, ...decision },
      },
    };
  }
  return {
    ...message,
    content: replaceTextContent(message.content || [], decision.compressed_text),
    details: {
      ...details,
      rtk: { ...(details.rtk || {}), inspected: true, applied: true, ...decision },
    },
  };
}

export function applyDecisionToToolResultPayload(result, decision) {
  const nextDetails = {
    ...(result?.details || {}),
    rtk: {
      ...decision,
      applied: decision.useCompressed,
      inspected: true,
    },
  };
  if (!decision.useCompressed) {
    return { details: nextDetails };
  }
  return {
    content: replaceTextContent(result?.content || [], decision.compressed_text),
    details: nextDetails,
  };
}

export { inferExecMode, buildRtkDecision };

export async function transformContext(messages, signal) {
  if (signal?.aborted) return messages;
  try {
    return messages.map((message) => {
      if (!message || message.role !== 'toolResult') return message;
      const details = message.details || {};
      if (details?.rtk?.applied) return message;
      const toolName = message.toolName || details.toolName || '';
      const args = details.args || details.commandArgs || {};
      const decision = buildRtkDecision({ toolName, args, result: message });
      return applyDecisionToToolResultMessage(message, {
        ...decision,
        useCompressed: decision.use_compressed,
      });
    });
  } catch {
    return messages;
  }
}

export async function beforeToolCall(_context, signal) {
  if (signal?.aborted) return undefined;
  return undefined;
}

export async function afterToolCall(context, signal) {
  if (signal?.aborted) return undefined;
  try {
    const decision = buildRtkDecision({ toolName: context.toolCall?.name || '', args: context.args || {}, result: context.result });
    return applyDecisionToToolResultPayload(context.result, {
      ...decision,
      useCompressed: decision.use_compressed,
    });
  } catch {
    return undefined;
  }
}
