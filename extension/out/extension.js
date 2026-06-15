"use strict";
var __createBinding = (this && this.__createBinding) || (Object.create ? (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    var desc = Object.getOwnPropertyDescriptor(m, k);
    if (!desc || ("get" in desc ? !m.__esModule : desc.writable || desc.configurable)) {
      desc = { enumerable: true, get: function() { return m[k]; } };
    }
    Object.defineProperty(o, k2, desc);
}) : (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    o[k2] = m[k];
}));
var __setModuleDefault = (this && this.__setModuleDefault) || (Object.create ? (function(o, v) {
    Object.defineProperty(o, "default", { enumerable: true, value: v });
}) : function(o, v) {
    o["default"] = v;
});
var __importStar = (this && this.__importStar) || (function () {
    var ownKeys = function(o) {
        ownKeys = Object.getOwnPropertyNames || function (o) {
            var ar = [];
            for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) ar[ar.length] = k;
            return ar;
        };
        return ownKeys(o);
    };
    return function (mod) {
        if (mod && mod.__esModule) return mod;
        var result = {};
        if (mod != null) for (var k = ownKeys(mod), i = 0; i < k.length; i++) if (k[i] !== "default") __createBinding(result, mod, k[i]);
        __setModuleDefault(result, mod);
        return result;
    };
})();
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.activate = activate;
exports.deactivate = deactivate;
const vscode = __importStar(require("vscode"));
const child_process_1 = require("child_process");
const path_1 = __importDefault(require("path"));
const lastResultKey = 'realityCompiler.lastResult';
let lastResult;
function activate(context) {
    context.globalState.setKeysForSync([lastResultKey]);
    const stored = context.globalState.get(lastResultKey);
    if (stored) {
        lastResult = stored;
    }
    context.subscriptions.push(vscode.commands.registerCommand('realityCompiler.compileSelection', async () => {
        const editor = vscode.window.activeTextEditor;
        const selection = editor?.document.getText(editor.selection);
        if (!selection || selection.trim().length === 0) {
            await vscode.window.showWarningMessage('Select text to compile with RealityCompiler.');
            return;
        }
        const request = {
            text: selection.trim(),
            profile: 'compiler',
            metadata: {
                source: 'vscode-extension',
                workspaceFolder: vscode.workspace.workspaceFolders?.[0]?.uri.fsPath,
                document: editor?.document.uri.toString()
            }
        };
        await vscode.window.withProgress({
            location: vscode.ProgressLocation.Notification,
            title: 'RealityCompiler compiling selection',
            cancellable: false
        }, async () => {
            const result = await compileWithPython(request);
            lastResult = result;
            await context.globalState.update(lastResultKey, result);
            await showResult(result);
        });
    }), vscode.commands.registerCommand('realityCompiler.showLastResult', async () => {
        if (!lastResult) {
            await vscode.window.showInformationMessage('No RealityCompiler result has been produced yet.');
            return;
        }
        await showResult(lastResult);
    }), vscode.commands.registerCommand('realityCompiler.resetState', async () => {
        const answer = await vscode.window.showWarningMessage('Reset RealityCompiler local state? This removes stored runs and metrics.', { modal: true }, 'Reset');
        if (answer !== 'Reset') {
            return;
        }
        const output = await runPythonScript('reset', {});
        const message = typeof output.summary === 'string' && output.summary.length > 0
            ? output.summary
            : 'RealityCompiler state reset.';
        await vscode.window.showInformationMessage(message);
    }));
}
function deactivate() {
    // No active resources to dispose.
}
async function compileWithPython(request) {
    try {
        const raw = await runPythonScript('compile', request);
        return normalizeResult(raw);
    }
    catch (error) {
        const message = error instanceof Error ? error.message : String(error);
        return {
            status: 'error',
            summary: 'RealityCompiler command failed.',
            contradiction: 1,
            confidence: 0,
            recommended_next_action: 'Inspect the Python backend error and retry after fixing the backend or extension configuration.',
            dashboard_card: '## RealityCompiler Error\n\n' + escapeMarkdown(message),
            trace: [],
            metrics: [],
            error: message
        };
    }
}
async function runPythonScript(action, payload) {
    const settings = getSettings();
    const workspaceRoot = vscode.workspace.workspaceFolders?.[0]?.uri.fsPath;
    if (!workspaceRoot) {
        throw new Error('Open a workspace folder before using RealityCompiler.');
    }
    const script = path_1.default.join(workspaceRoot, 'extension', 'bridge.py');
    const args = [script, action, JSON.stringify(payload)];
    if (settings.statePath) {
        args.push('--state-path', settings.statePath);
    }
    const pythonPath = settings.pythonPath || await detectPython();
    return new Promise((resolve, reject) => {
        const child = (0, child_process_1.spawn)(pythonPath, args, {
            cwd: workspaceRoot,
            env: {
                ...process.env,
                PYTHONUTF8: '1'
            }
        });
        let stdout = '';
        let stderr = '';
        child.stdout.setEncoding('utf8');
        child.stderr.setEncoding('utf8');
        child.stdout.on('data', chunk => stdout += chunk);
        child.stderr.on('data', chunk => stderr += chunk);
        child.on('error', reject);
        child.on('close', code => {
            const trimmed = stdout.trim();
            if (code !== 0 || !trimmed) {
                reject(new Error(stderr.trim() || trimmed || `Python bridge exited with code ${code}.`));
                return;
            }
            try {
                const parsed = JSON.parse(trimmed);
                if (parsed.status === 'error') {
                    reject(new Error(String(parsed.error ?? parsed.summary ?? 'Unknown Python bridge error.')));
                    return;
                }
                resolve(parsed);
            }
            catch (error) {
                reject(new Error(`Invalid JSON from Python bridge: ${error instanceof Error ? error.message : String(error)}\n\n${trimmed}`));
            }
        });
    });
}
async function detectPython() {
    const candidates = [
        process.env.VIRTUAL_ENV ? path_1.default.join(process.env.VIRTUAL_ENV, 'Scripts', 'python.exe') : undefined,
        'python',
        'python3'
    ].filter(Boolean);
    for (const candidate of candidates) {
        try {
            const version = await runCommand(candidate, ['-c', 'import sys; print(sys.executable)']);
            if (version.trim()) {
                return candidate;
            }
        }
        catch {
            // Try the next candidate.
        }
    }
    throw new Error('Unable to find a Python interpreter. Set realityCompiler.pythonPath.');
}
function runCommand(command, args) {
    return new Promise((resolve, reject) => {
        const child = (0, child_process_1.spawn)(command, args, {
            env: process.env
        });
        let stdout = '';
        let stderr = '';
        child.stdout.setEncoding('utf8');
        child.stderr.setEncoding('utf8');
        child.stdout.on('data', chunk => stdout += chunk);
        child.stderr.on('data', chunk => stderr += chunk);
        child.on('error', reject);
        child.on('close', code => {
            if (code === 0) {
                resolve(stdout);
            }
            else {
                reject(new Error(stderr || `Command exited with code ${code}.`));
            }
        });
    });
}
function getSettings() {
    const config = vscode.workspace.getConfiguration('realityCompiler');
    return {
        pythonPath: config.get('pythonPath') || '',
        statePath: config.get('statePath') || ''
    };
}
function normalizeResult(raw) {
    const result = raw;
    return {
        status: result.status === 'error' ? 'error' : 'success',
        summary: stringOr(result.summary, 'RealityCompiler completed.'),
        contradiction: numberOr(result.contradiction, 0),
        confidence: numberOr(result.confidence, 0),
        recommended_next_action: stringOr(result.recommended_next_action, 'Review the trace and metrics.'),
        dashboard_card: stringOr(result.dashboard_card, '## RealityCompiler Result\n\n' + stringOr(result.summary, '')),
        trace: Array.isArray(result.trace) ? result.trace.map(normalizeTraceEvent) : [],
        metrics: Array.isArray(result.metrics) ? result.metrics.map(normalizeMetric) : [],
        raw: result.raw,
        error: result.error ? String(result.error) : undefined
    };
}
function normalizeTraceEvent(rawEvent) {
    const event = rawEvent;
    return {
        stage: stringOr(event.stage, 'unknown'),
        name: stringOr(event.name, 'event'),
        message: stringOr(event.message, ''),
        timestamp: stringOr(event.timestamp, ''),
        metrics: isRecord(event.metrics) ? event.metrics : undefined
    };
}
function normalizeMetric(rawMetric) {
    const metric = rawMetric;
    return {
        name: stringOr(metric.name, 'metric'),
        value: numberOr(metric.value, 0),
        unit: metric.unit ? String(metric.unit) : undefined,
        status: metric.status === 'critical' || metric.status === 'warning' || metric.status === 'nominal' || metric.status === 'unknown' ? metric.status : 'unknown',
        explanation: metric.explanation ? String(metric.explanation) : undefined
    };
}
async function showResult(result) {
    const document = await vscode.workspace.openTextDocument({
        language: 'markdown',
        content: buildMarkdown(result)
    });
    await vscode.window.showTextDocument(document, {
        viewColumn: vscode.ViewColumn.Beside,
        preview: true
    });
}
function buildMarkdown(result) {
    const metrics = result.metrics.length > 0
        ? result.metrics.map(metric => `- **${escapeMarkdown(metric.name)}**: ${metric.value}${metric.unit ?? ''} (${metric.status ?? 'unknown'})${metric.explanation ? ' — ' + escapeMarkdown(metric.explanation) : ''}`).join('\n')
        : '_No metrics returned._';
    const trace = result.trace.length > 0
        ? result.trace.map(event => `- **${escapeMarkdown(event.stage)} / ${escapeMarkdown(event.name)}** — ${escapeMarkdown(event.message)}`).join('\n')
        : '_No trace events returned._';
    return [
        '## RealityCompiler Result',
        '',
        `**Status:** ${result.status}`,
        `**Contradiction:** ${result.contradiction}`,
        `**Confidence:** ${result.confidence}`,
        '',
        '### Summary',
        '',
        result.summary,
        '',
        '### Recommended next action',
        '',
        result.recommended_next_action,
        '',
        '### Dashboard card',
        '',
        result.dashboard_card,
        '',
        '### Metrics',
        '',
        metrics,
        '',
        '### Trace',
        '',
        trace,
        '',
        result.error ? ['### Error', '', '```', result.error, '```'].join('\n') : ''
    ].filter(Boolean).join('\n');
}
function stringOr(value, fallback) {
    return typeof value === 'string' && value.length > 0 ? value : fallback;
}
function numberOr(value, fallback) {
    return typeof value === 'number' && Number.isFinite(value) ? value : fallback;
}
function isRecord(value) {
    return typeof value === 'object' && value !== null && !Array.isArray(value);
}
function escapeMarkdown(value) {
    return value.replace(/([\\`*_{}\[\]()#+\-.!|>])/g, '\\$1');
}
//# sourceMappingURL=extension.js.map