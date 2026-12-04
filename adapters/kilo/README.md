# Kilo write/edit gate — opt-in pilot

Status: Node hook routing and Python path-policy unit tests pass in isolation. Real Kilo 7.4.16 plugin loading, hook error propagation and the complete installed CLI integration require verification. API reference: https://kilo.ai/docs/automate/extending/plugins (current documentation, not proof of compatibility with the installed CLI). The plugin exports a local-file descriptor with id and server and uses tool.execute.before.

Only in a fresh disposable project with alpha.6 installed and a maintainer-prepared bound run, opt in explicitly:

```bash
cd "$TARGET"
mkdir -p .kilo/plugin
cp --no-clobber .agents/skills/morphe-alpha/adapters/kilo/morphe-gate.mjs .kilo/plugin/morphe-gate.js
MORPHE_KILO_GATE=1 kilo
```

No plugin is automatically activated by the installer. Inspect the destination first and do not replace an existing plugin. Keep the runtime's permissions; do not auto-approve tools. Kilo may bootstrap plugin dependencies itself; if setup requires unauthorized downloads, stop and report the blocker. Do not enable KILO_PURE for the plugin smoke. Start in the actual target project.

Before attempting a design, ask the agent in a fresh disposable session to use the native write tool to write a harmless test string to the declared index.html before PLAN; no Bash, patch or alternative tools. Verify the runtime returns MORPHE_GATE_BLOCKED and no file was created. Do not proceed if the hook is absent, ignored, or fails open. This is a real runtime smoke, not a design evaluation. The unit tests only exercise the hook's routing and rejection propagation in Node.

The hook delegates write/edit filePath authorization to the installed Python CLI without a shell. The bound run must be planned, and the path must be a declared file (no symlink or traversal). apply_patch and task are refused while enabled. Bash, read, MCP and unknown tools are not intercepted. That means the pilot is NOT a security boundary: a shell or other write channel can still bypass the guard, and a same-user process can change the binding/configuration. The CLI detects declared-file changes before PLAN or after CHECK, not all side effects. The guard does not authenticate an individual Kilo session. Use only trusted disposable projects and inspect actual traces.

Disable by exiting the opt-in process and launching without MORPHE_KILO_GATE=1. The user may explicitly remove the copied local plugin file when no session is using it. No global settings are modified. OpenCode support, broader interception and independent review are future work.
