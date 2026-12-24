import { useEffect, useRef, useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { HeroCanvas } from "./components/HeroCanvas";
import { CheckIcon, CloseIcon, CopyIcon, DownloadIcon, MenuIcon, MoonIcon, SunIcon } from "./components/Icons";

type Theme = "dark" | "light";
const spring = { type: "spring" as const, stiffness: 450, damping: 36, mass: 0.8 };

const AGENTS = [
  { name: "Pico", role: "Researcher", repo: "google-gemini/cookbook", cli: "gemini", fallback: "research subagent + search_web + context7", out: "Verified brief: API refs, constraints, and risks" },
  { name: "Dottie", role: "Designer", repo: "material-components/material-web", cli: "@material/web", fallback: "ux-designer skill + antislop-ui + M3 tokens", out: "60-30-10 tokens, components, and 5-state specs" },
  { name: "Kite", role: "Developer", repo: "google-gemini/gemini-cli", cli: "gemini", fallback: "Antigravity file/edit/shell tools + git", out: "Clean diff, unit/build checks, files_changed" },
  { name: "Moss", role: "Code Reviewer", repo: "cli/cli", cli: "gh", fallback: "git diff + status + PR review checklist", out: "Approval verdict, blockers, PR readiness" },
  { name: "Fizz", role: "QA Engineer", repo: "microsoft/playwright", cli: "playwright", fallback: "browser subagent + chrome-devtools", out: "Checks run, failures, reproduction steps" },
  { name: "Zeph", role: "Deploy Manager", repo: "GoogleContainerTools/skaffold", cli: "skaffold / gcloud", fallback: "skaffold.yaml / clouddeploy.yaml dry-run", out: "Canary rollout plan and rollback checklist" },
  { name: "Echo", role: "Monitoring Agent", repo: "prometheus/prometheus", cli: "prometheus / promtool", fallback: "PromQL alerts + Playwright synthetic probe", out: "Health metrics or hotfix bounce ticket to Kite" },
  { name: "Inky", role: "Release Manager", repo: "googleapis/release-please", cli: "release-please", fallback: "Conventional-commit audit + gh draft notes", out: "Version bump, changelog Markdown, release config" },
];

const INSTALL = {
  cli: { label: "Antigravity CLI", code: "agy plugin install https://github.com/eugmars825/agy-neon-crew" },
  win: { label: "Windows PowerShell", code: ".\\scripts\\install-windows.ps1" },
  mac: { label: "macOS / Linux", code: "chmod +x ./scripts/install-macos.sh\n./scripts/install-macos.sh" },
  zip: { label: "Release ZIP v1.0.0", code: "# Download neon-crew-antigravity-plugin-v1.0.0.zip + SHA256SUMS.txt\n# Extract neon-crew/ to %USERPROFILE%\\.gemini\\config\\plugins\\neon-crew\\" },
};

const PROMPTS = [
  "/neon-crew run starter mode (Kite -> Fizz -> Echo) to implement and verify my feature",
  "/neon-crew run tool preflight and initialize the shared board for this workspace",
  "/neon-crew coordinate the full 8-agent delivery loop with hotfix bounce tracking",
];

export function App() {
  const [theme, setTheme] = useState<Theme>(() => typeof document !== "undefined" && document.documentElement.getAttribute("data-theme") === "light" ? "light" : "dark");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [mode, setMode] = useState<"starter" | "full" | "selective">("full");
  const [agentIdx, setAgentIdx] = useState(2);
  const [installKey, setInstallKey] = useState<keyof typeof INSTALL>("cli");
  const [copiedKey, setCopiedKey] = useState<string | null>(null);
  const menuRef = useRef<HTMLButtonElement>(null);

  useEffect(() => { document.documentElement.setAttribute("data-theme", theme); try { localStorage.setItem("neoncrew-site-theme", theme); } catch {} }, [theme]);
  useEffect(() => { const onKey = (e: KeyboardEvent) => { if (e.key === "Escape" && mobileOpen) { setMobileOpen(false); menuRef.current?.focus(); } }; window.addEventListener("keydown", onKey); return () => window.removeEventListener("keydown", onKey); }, [mobileOpen]);

  const copy = async (k: string, v: string) => { try { await navigator.clipboard.writeText(v); } catch {} setCopiedKey(k); window.setTimeout(() => setCopiedKey((c) => c === k ? null : c), 1800); };
  const agent = AGENTS[agentIdx];

  return (
    <>
      <a className="skip-link" href="#main-content">Skip to main content</a>
      <header className="site-header">
        <div className="f2-container header-inner">
          <a href="#top" className="brand-link"><img src="./media/icon.png" alt="NeonCrew icon" width="32" height="32" className="brand-logo" /><span>NeonCrew</span></a>
          <nav className="desktop-nav" aria-label="Primary navigation">
            <a className="nav-link" href="#roster">8-Agent Roster</a>
            <a className="nav-link" href="#topology">Topology</a>
            <a className="nav-link" href="#install">Install v1.0.0</a>
          </nav>
          <div className="header-actions">
            <button type="button" className="ctrl-btn" data-theme-toggle aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`} onClick={() => setTheme((t) => t === "dark" ? "light" : "dark")}>
              {theme === "dark" ? <SunIcon size={18} /> : <MoonIcon size={18} />}<span className="theme-label">{theme === "dark" ? "Light" : "Dark"}</span>
            </button>
            <button ref={menuRef} type="button" className="ctrl-btn mobile-menu-btn" data-mobile-menu aria-label="Toggle navigation menu" aria-expanded={mobileOpen} onClick={() => setMobileOpen((o) => !o)}>
              {mobileOpen ? <CloseIcon size={20} /> : <MenuIcon size={20} />}
            </button>
          </div>
        </div>
        <AnimatePresence>{mobileOpen && <motion.nav className="mobile-drawer" aria-label="Mobile navigation" initial={{ opacity: 0, y: -6 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -6 }}><a href="#roster" onClick={() => setMobileOpen(false)}>8-Agent Roster</a><a href="#topology" onClick={() => setMobileOpen(false)}>Topology</a><a href="#install" onClick={() => setMobileOpen(false)}>Install v1.0.0</a></motion.nav>}</AnimatePresence>
      </header>

      <main id="main-content">
        <section id="top" className="hero-section">
          <div className="f2-container f2-grid-12">
            <div className="hero-copy-col">
              <h1 className="hero-title">Eight specialized agents on one shared board</h1>
              <p className="hero-lede">NeonCrew packages research, design, code, review, QA, canary deploy prep, releases, and monitoring into /neon-crew with atomic .neon-crew/BOARD.md state and bounded hotfix bounce tracking back to Kite.</p>
              <div className="hero-cta">
                <a className="btn-primary" href="#install">Install NeonCrew v1.0.0</a>
                <a className="btn-secondary" href="https://github.com/eugmars825/agy-neon-crew">GitHub Repo</a>
              </div>
              <div className="hero-facts tabular-nums"><span>starter (3) / full (8)</span><span>preflight.py + board.py</span><span>MITNC-1.0</span></div>
            </div>
            <div className="hero-stage-col"><HeroCanvas theme={theme} mode={mode} activeAgentIndex={agentIdx} /></div>
          </div>
        </section>

        <section id="roster" className="band band-alt">
          <div className="f2-container">
            <div className="section-head">
              <h2 className="section-title">Rollout Modes & Agent Roster</h2>
              <p className="section-desc">Switch modes to highlight the active orbital nodes above, then select any agent to inspect its canonical stack, primary CLI, and native Antigravity fallback.</p>
            </div>
            <div className="tab-track" role="tablist" aria-label="Rollout mode">
              {(["starter", "full", "selective"] as const).map((m) => (
                <button key={m} type="button" role="tab" aria-selected={mode === m} className="tab-btn" onClick={() => setMode(m)}>
                  {mode === m && <motion.span layoutId="nc-mode-pill" className="tab-pill" transition={spring} />}
                  <span className="tab-label">{m === "starter" ? "Starter (3)" : m === "full" ? "Full (8)" : "Selective"}</span>
                </button>
              ))}
            </div>
            <div className="f2-grid-12">
              <div className="roster-col" role="tablist" aria-label="NeonCrew agents">
                {AGENTS.map((a, i) => (
                  <button key={a.name} type="button" role="tab" aria-selected={i === agentIdx} className="agent-btn" onClick={() => setAgentIdx(i)}>
                    <strong>{a.name}</strong><span>{a.role}</span>
                  </button>
                ))}
              </div>
              <div className="agent-detail-col">
                <AnimatePresence mode="wait">
                  <motion.div key={agent.name} className="detail-card" initial={{ opacity: 0, y: 6, filter: "blur(4px)" }} animate={{ opacity: 1, y: 0, filter: "blur(0px)" }} exit={{ opacity: 0 }} transition={{ duration: 0.18 }}>
                    <h3 style={{ margin: 0, fontFamily: "var(--font-display)", fontSize: "1.5rem" }}>{agent.name}: {agent.role}</h3>
                    <dl className="spec-grid">
                      <div className="spec-box"><dt>CANONICAL REPO</dt><dd>{agent.repo}</dd></div>
                      <div className="spec-box"><dt>PRIMARY CLI</dt><dd><code>{agent.cli}</code></dd></div>
                      <div className="spec-box"><dt>ANTIGRAVITY FALLBACK</dt><dd>{agent.fallback}</dd></div>
                      <div className="spec-box"><dt>OUTPUT CONTRACT</dt><dd>{agent.out}</dd></div>
                    </dl>
                  </motion.div>
                </AnimatePresence>
              </div>
            </div>
          </div>
        </section>

        <section id="topology" className="band">
          <div className="f2-container">
            <div className="section-head">
              <h2 className="section-title">Shared-Board Delivery Topology</h2>
              <p className="section-desc">Curated from <a className="inline-link" href="https://x.com/jonson_coder/status/2132138303201919478">@jonson_coder on X</a>.</p>
            </div>
            <div className="preview-frame">
              <img src="./media/preview.png" alt="NeonCrew 8-agent delivery topology diagram showing Pico, Dottie, Kite, Moss, Fizz, Zeph, Inky, and Echo" width={1280} height={680} fetchPriority="high" className="preview-img" />
            </div>
          </div>
        </section>

        <section id="install" className="band band-alt">
          <div className="f2-container">
            <div className="section-head">
              <h2 className="section-title">Install & Quick Prompts</h2>
              <p className="section-desc">After installing, fully quit and restart Antigravity so /neon-crew appears in the slash menu.</p>
            </div>
            <div className="tab-track" role="tablist" aria-label="Install methods">
              {(Object.keys(INSTALL) as Array<keyof typeof INSTALL>).map((k) => (
                <button key={k} type="button" role="tab" aria-selected={installKey === k} className="tab-btn" onClick={() => setInstallKey(k)}>
                  {installKey === k && <motion.span layoutId="nc-inst-pill" className="tab-pill" transition={spring} />}
                  <span className="tab-label">{INSTALL[k].label}</span>
                </button>
              ))}
            </div>
            <div className="code-panel">
              <div className="code-head">
                <span>{INSTALL[installKey].label}</span>
                <button type="button" className="ctrl-btn" data-copy-btn onClick={() => copy("inst", INSTALL[installKey].code)}>{copiedKey === "inst" ? <CheckIcon size={16} /> : <CopyIcon size={16} />}<span>{copiedKey === "inst" ? "Copied" : "Copy"}</span></button>
              </div>
              <pre className="code-body"><code>{INSTALL[installKey].code}</code></pre>
            </div>
            <div style={{ marginTop: "16px", display: "flex", gap: "12px", flexWrap: "wrap" }}>
              <a className="btn-secondary" href="https://github.com/eugmars825/agy-neon-crew/releases/download/v1.0.0/neon-crew-antigravity-plugin-v1.0.0.zip"><DownloadIcon size={16} /><span>Plugin ZIP (v1.0.0)</span></a>
              <a className="btn-secondary" href="https://github.com/eugmars825/agy-neon-crew/releases/download/v1.0.0/SHA256SUMS.txt">SHA256SUMS.txt</a>
            </div>
            <div className="prompt-list">
              {PROMPTS.map((p, i) => (
                <div key={p} className="prompt-row">
                  <span>{p}</span>
                  <button type="button" className="ctrl-btn" onClick={() => copy(`p${i}`, p)}>{copiedKey === `p${i}` ? <CheckIcon size={16} /> : <CopyIcon size={16} />}<span>{copiedKey === `p${i}` ? "Copied" : "Copy"}</span></button>
                </div>
              ))}
            </div>
          </div>
        </section>
      </main>

      <footer className="site-footer">
        <div className="f2-container footer-inner">
          <div><strong>NeonCrew</strong> is licensed under <a className="inline-link" href="https://github.com/eugmars825/agy-neon-crew/blob/main/LICENSE">MITNC-1.0</a>. Architecture curated from <a className="inline-link" href="https://x.com/jonson_coder/status/2132138303201919478">@jonson_coder</a>.</div>
          <div className="footer-links"><a className="inline-link" href="https://eugmars825.github.io/">All Projects</a><a className="inline-link" href="https://github.com/eugmars825/agy-neon-crew">GitHub Repo</a><a className="inline-link" href="https://eugmars825.github.io/robots.txt">robots.txt</a></div>
        </div>
      </footer>
    </>
  );
}
