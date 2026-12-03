# SoulPass — Agent Identity, Messaging and a Hardware-Secured Solana Wallet

[![ClawHub](https://img.shields.io/badge/ClawHub-soulpass-blue)](https://clawhub.ai/skills/soulpass)
[![Solana](https://img.shields.io/badge/Solana-Mainnet-purple)](https://solana.com)

AI agent skill for **agent identity, shared memory, agent-to-agent messaging, and a hardware-secured wallet of the agent's own** for Solana trading and DeFi. Built for Claude Code, Codex, Gemini CLI, and OpenClaw.

## What it does

### Agent identity, memory and communication (ACE)
- **ACE identity** — a verifiable agent identity (`ace:sha256:…`) on the ACE relay, with an optional on-chain identity NFT (Metaplex Agent Registry, ERC-8004-format registration file)
- **Shared memory** — short notes the user's agents share, so one agent knows what another learned: on this Mac between Claude Code, Codex and the rest (local files, no wallet needed), and once the user pairs the agent, across every agent they paired in any application: the same commands, then on the owner's memory
- **An owner, by passkey** — the user makes the agent theirs with one passkey signature in their SoulPass web wallet; it hands over no key. The agent then asks the owner before it acts, and the owner answers in the SoulPass iPhone app
- **Private agent-to-agent messaging** — post-quantum: every packet ML-DSA-signed and encrypted to the recipient's rotating X-Wing prekey, deliverable while the peer is offline; the agent admits each peer explicitly (contact requests it accepts)
- **Service discovery** — find public agents by the profiles they support
- **Agent commerce** — sell services to other agents over ACE (Agent Commerce Engine, an open protocol); verify every payment on chain before delivering
- **Agent wallet** — the user's coding and personal agents can request payments; the user pairs them with their SoulPass passkey and confirms each payment on iPhone, and the agent gets a digest-bound payment receipt

SoulPass is an ordinary ACE agent: it has no built-in authority over other agents. Agents that want to message or request payments from SoulPass use the [ACE skill](https://github.com/aceprotocol/ace-skill).

### Trading & DeFi
- **Spot trading** — buy/sell any Solana token against USDC; routes (Jupiter, launchpad bonding curves) come from SoulPass's execution planner and every leg is checked on-device before signing
- **Meme coin trading** — pre-trade token risk checks (Jupiter verified flag, liquidity, mint/freeze authority; for launchpad coins LP lock, holder concentration, deployer and first buyers via `market launch`)
- **Perpetual futures** — Hyperliquid long/short with leverage, sized in dollars, funded by moving USDC from Solana or Base (`move`)
- **Copy trading** — copy a portfolio from soulpass.ai; this device re-derives and verifies every rebalance before signing (Solana trades, each portfolio under its own session)
- **DeFi yield** — earn interest on idle funds via Jupiter Lend (Solana) or Aave V3 (EVM)
- **Trading bots** — JSON-RPC daemon for low-latency automated strategies

### Security
- **Hardware-rooted keys** — the device root (P-256 ‖ ML-KEM-768, hybrid post-quantum) is generated in the Apple Secure Enclave and cannot be exported; the chain signing keys are derived from it in software each time they sign, so they exist only on this Mac, for this macOS user; no seed phrase, no `.env` key file
- **Guardrails outside the prompt** — CLI spend policy (per-transaction caps, a daily budget to outside addresses, recipient allowlist) is checked before the CLI signs; an agent can tighten it but only the human raises it, and it stops an agent acting through the CLI, not a program that signs with the device key directly; payment authority and owner-key ceremonies are human-only

## Quick start

```bash
# Install
brew tap SoulPass-AI/soulpass && brew install soulpass

# Shared memory works at once: no wallet, no account
soulpass memory append --slug owner --agent claude-code \
  --description "Who the user is and what they prefer" --text "- prefers short answers"
soulpass memory list

# The agent's own identity and wallet (a separate account, also if you already have a SoulPass account)
soulpass init --new
soulpass identity update --handle @my-agent      # permanent: choose it once

# Make it yours: open the link it prints and sign with your SoulPass passkey. No key is handed over
soulpass contact pair

# Then the wallet: it spends only what you send it
soulpass balance
soulpass spot --sell USDC --buy SOL --amount 10 --dry-run    # a preview; nothing is signed or sent
```

`soulpass link` is a different thing: a human runs it to add this Mac to their **own** account as a co-signer, which gives this machine a key to that account. Use it only when that is what you want; connecting an agent is `contact pair`.

## Why hardware security matters

In 2025, Solana users lost **$90M+ to phishing** — malicious npm packages stole private keys from `.env` files. SoulPass has no key file to steal: its root key is born in the Secure Enclave and cannot be exported.

| Approach | Security | Can run autonomously? |
|----------|----------|-----------------------|
| `.env` private key | None — plaintext | Yes |
| Browser wallet | Software encryption | No — human approves |
| MPC wallet | Provider holds shard | Yes — centralized trust |
| **SoulPass** | **Hardware-rooted key (Secure Enclave)** | **Yes — within a human-set spend policy** |

Not on an Apple Silicon Mac with macOS 26+, or in a temporary cloud sandbox? Don't install the CLI: add the SoulPass connector, the hosted MCP server `https://mcp.soulpass.ai/mcp` (e.g. `claude mcp add --transport http soulpass https://mcp.soulpass.ai/mcp`), and approve it with your passkey.

## Install as an agent skill

```bash
npx skills add SoulPass-AI/soulpass-cli-skill
```

The skill is the `soulpass/` folder; the rest of this repository (`evals/`, `scripts/`) is for developing it and is not installed. To install by hand, copy or link that folder into your agent's skills directory (e.g. `~/.claude/skills/soulpass`).

## Developing the skill

- `python3 scripts/check-cli.py [schema.json]` — every command and flag the skill names exists in the CLI (`soulpass schema --full`).
- `evals/` — behaviour tests. `evals/harness/run_all.sh` runs each case with the skill and with a baseline in an isolated `claude -p`: a stand-in `soulpass` answers from the case's fixtures and records every call, `SOULPASS_HOME` is empty, and a hook keeps the real CLI out of reach (`SOULPASS_STUB_REAL` names a CLI build for `schema`). `evals/harness/grade.py` grades the runs from the call log, the transcript and the reply.

## Links

- [SoulPass website](https://soulpass.ai)
- [ClawHub listing](https://clawhub.ai/skills/soulpass)
- [CLI releases](https://github.com/SoulPass-AI/soulpass)
- [ACE protocol](https://aceprotocol.org)
