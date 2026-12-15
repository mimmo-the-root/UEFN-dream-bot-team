import { Plugin } from "@opencode/plugin"
import { spawn } from "node:child_process"
import { existsSync } from "node:fs"
import { homedir } from "node:os"
import { dirname, join, resolve } from "node:path"
import { fileURLToPath } from "node:url"

const HERE = dirname(fileURLToPath(import.meta.url))
const BRIDGE = join(HERE, "bridge.py")
const PY = process.env.UEFN_PYTHON || (process.platform === "win32" ? "python" : "python3")

type BridgeResult = {
  decision?: "allow" | "deny" | "ask" | null
  reason?: string
  context?: string[]
  messages?: string[]
  error?: string
}

function profileDir(): string {
  return process.env.UEFN_HOME || join(homedir(), ".config", "opencode")
}

function runBridge(event: string, payload: Record<string, unknown>, timeoutMs = 120000): Promise<BridgeResult> {
  return new Promise((resolvePromise) => {
    if (!existsSync(BRIDGE)) {
      resolvePromise({})
      return
    }
    const project = String(payload.projectDir || process.env.CLAUDE_PROJECT_DIR || process.cwd())
    const env = {
      ...process.env,
      CLAUDE_PROJECT_DIR: project,
      UEFN_PROJECT_DIR: project,
      UEFN_HOME: profileDir(),
      UEFN_WORKER: process.env.UEFN_WORKER || "opencode",
      UEFN_KIT_OPENCODE: "1",
      PYTHONIOENCODING: "utf-8",
    }
    const child = spawn(PY, [BRIDGE, event], {
      cwd: project,
      env,
      stdio: ["pipe", "pipe", "pipe"],
    })
    let out = ""
    let err = ""
    const timer = setTimeout(() => {
      try { child.kill() } catch {}
      resolvePromise({ error: "timeout" })
    }, timeoutMs)
    child.stdout.on("data", (d) => (out += d.toString()))
    child.stderr.on("data", (d) => (err += d.toString()))
    child.on("error", () => {
      clearTimeout(timer)
      resolvePromise({ error: err || "bridge failed" })
    })
    child.on("close", () => {
      clearTimeout(timer)
      const lines = out.trim().split(/\r?\n/).filter(Boolean)
      const last = lines.length ? lines[lines.length - 1] : ""
      try {
        resolvePromise(last ? (JSON.parse(last) as BridgeResult) : {})
      } catch {
        resolvePromise({ context: [out.trim()].filter(Boolean) })
      }
    })
    try {
      child.stdin.write(JSON.stringify(payload))
      child.stdin.end()
    } catch {
      clearTimeout(timer)
      resolvePromise({ error: "stdin failed" })
    }
  })
}

export default Plugin.define({
  id: "uefn-dream-team",
  async setup(ctx) {
    const projectDir = resolve(ctx.location.directory)
    const profile = profileDir()
    const lab = join(projectDir, "Claude")
    const base = {
      projectDir,
      profileDir: profile,
      labDir: lab,
      platform: process.platform,
    }

    // ---- shell environment (keeps existing Python helpers working unchanged) ----
    await ctx.shell.hook("create.before", (event) => {
      event.env.CLAUDE_PROJECT_DIR = projectDir
      event.env.UEFN_PROJECT_DIR = projectDir
      event.env.UEFN_HOME = profile
      event.env.UEFN_LAB = lab
      event.env.PYTHONIOENCODING = "utf-8"
      if (!event.env.UEFN_WORKER) event.env.UEFN_WORKER = "opencode"
    })

    // ---- SessionStart: inject kit context and sync files on first model request ----
    const started = new Set<string>()
    await ctx.session.hook("context", async (event) => {
      const sid = String(event.sessionID || "default")
      const first = !started.has(sid)
      if (first) started.add(sid)
      const res = await runBridge(
        first ? "session.start" : "turn.context",
        { ...base, sessionID: sid, first, promptText: "" },
        30000,
      )
      for (const text of res.context || []) {
        if (text) event.system.push({ type: "text", text })
      }
    })

    // ---- UserPromptSubmit / prompt context ----
    await ctx.session.hook("prompt", async (event) => {
      const promptText = event.prompt?.text || ""
      const res = await runBridge("prompt.submit", { ...base, promptText }, 30000)
      for (const text of res.context || []) {
        if (text) event.prompt.text = `${event.prompt.text}\n\n<context>\n${text}\n</context>`
      }
    })

    // ---- Permission policy (allow/ask/deny) ----
    await ctx.permission.hook("evaluate", async (event) => {
      const res = await runBridge(
        "permission.evaluate",
        {
          ...base,
          action: event.action,
          resources: event.resources || [],
          effect: event.effect,
          agent: event.agent || "",
          sessionID: event.sessionID || "",
          metadata: event.metadata || {},
        },
        15000,
      )
      if (res.decision === "allow") event.effect = "allow"
      else if (res.decision === "deny") {
        event.effect = "deny"
        event.message = res.reason || event.message || "blocked by UEFN Dream Team"
      } else if (res.decision === "ask") event.effect = "ask"
      if (res.reason && (res.decision === "deny" || res.decision === "allow")) event.message = res.reason
    })

    // ---- Tool before / after ----
    await ctx.tool.hook("execute.before", async (event) => {
      const res = await runBridge(
        "tool.before",
        {
          ...base,
          tool: event.tool,
          input: event.input || {},
        },
        20000,
      )
      if (res.decision === "deny") throw new Error(res.reason || "blocked by UEFN Dream Team")
      if (res.messages?.length) {
        // nothing to do: kept for parity with hook output
      }
    })

    await ctx.tool.hook("execute.after", async (event) => {
      const status = event.status === "completed" ? "completed" : "error"
      const errText =
        status === "error" && "error" in event && event.error
          ? String((event.error as { message?: string }).message || event.error)
          : ""
      await runBridge(
        "tool.after",
        {
          ...base,
          tool: event.tool,
          input: event.input || {},
          status,
          error: errText,
          result: status === "completed" ? safeResult(event) : undefined,
        },
        30000,
      )
    })

    // ---- Session/subagent lifecycle events + retry/rate limit ----
    await ctx.session.hook("retry", async (event) => {
      await runBridge(
        "session.retry",
        {
          ...base,
          sessionID: event.sessionID || "",
          agent: event.agent || "",
          error: event.error || {},
          attempt: event.attempt || 0,
          decision: event.decision,
        },
        10000,
      )
    })

    const controller = new AbortController()
    void (async () => {
      try {
        for await (const event of ctx.event.subscribe({ signal: controller.signal })) {
          const type = String((event as { type?: string }).type || "")
          if (!type) continue
          const props = (event as { properties?: Record<string, unknown> }).properties || (event as unknown as Record<string, unknown>)
          if (type.startsWith("session.")) {
            const info = (props.info || props.session || props) as Record<string, unknown>
            const sessionID = String(info.id || props.sessionID || props.session_id || "")
            const parentID = String(info.parentID || props.parentID || "")
            const mapped =
              type.includes("idle") || type.includes("stopped") || type.includes("completed")
                ? parentID
                  ? "subagent.stop"
                  : "session.stop"
                : type.includes("error") || type.includes("failed")
                  ? "session.error"
                  : type.includes("created")
                    ? parentID
                      ? "subagent.start"
                      : "session.created"
                    : ""
            if (mapped) {
              await runBridge(mapped, {
                ...base,
                sessionID,
                parentID,
                eventType: type,
                error: props.error || info.error || "",
              }, 30000)
            }
          } else if (type.startsWith("permission.")) {
            await runBridge("permission.event", { ...base, eventType: type, payload: props }, 10000)
          }
        }
      } catch {
        // event stream closed or plugin unloaded
      }
    })()

    return () => {
      controller.abort()
      void runBridge("session.end", { ...base }, 5000)
    }
  },
})

function safeResult(event: unknown): unknown {
  try {
    const e = event as { result?: unknown }
    const r = e.result
    if (r && typeof r === "object") {
      const rec = r as Record<string, unknown>
      return {
        output: typeof rec.output === "string" ? rec.output.slice(0, 4000) : undefined,
        metadata: rec.metadata,
      }
    }
    return r
  } catch {
    return undefined
  }
}
