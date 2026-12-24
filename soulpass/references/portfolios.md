# Portfolio accounts and copy trading

## Portfolio accounts

The wallet's main account (account 0) is for receiving, paying and personal holdings, and is never a portfolio: it cannot be published, and nothing copies it. A portfolio is an account 1 or more (`soulpass account`), holding one strategy's money — one the user manages (`account create --name`, then `account publish` to let others copy it) or a copy of someone else's.

- Trading commands act on the main account unless you pass `--account <i>`: `spot` (Solana and Base), `perps`, `balance` and `history` take it.
- A portfolio has its own address on Solana and its own on Base and Hyperliquid. Fund the side you will trade: `account fund <i> --venue solana|hyperliquid|base --amount <USDC>`.
- Money moves between the main account and a portfolio only with `account fund` and `account sweep`. A Mac added with `link` cannot sign for a portfolio's Base and Hyperliquid side: do those on the iPhone.
- `account publish` makes the account's holdings and trades public, and `account close` is final — do either only when the human asked for exactly that.

## Copying a portfolio

Copying a **portfolio** from soulpass.ai is the primary way to copy trade: the server generates signals and sizes, and this device re-derives every rebalance from the portfolio snapshot and the user's policy before signing. `soulpass copy portfolios` lists the public ones and their ids.

- **Setting up is human-only:** `copy start <portfolio-id> --amount <USD> --venues solana` opens a portfolio account for the copy, moves that amount into it from the main account and approves its policy on this Mac; `copy activate <portfolio-id>` approves a policy saved on another device. The amount is one the user stated, never one you picked.
- **Running it:** `soulpass copy run` syncs every portfolio once and exits — call it on whatever cadence wakes you. `copy daemon run` stays subscribed and never returns: a person installs it once with `copy daemon install`. `copy pause|resume|stop <portfolio-id>` manage one portfolio.
- **What bounds a copy:** this Mac signs as the wallet's owner, so there is no session to expire or revoke. A copy can spend only its own account's money, inside the approved policy and the spend guard.
- **Stopping:** `copy stop` also closes the copy account's Hyperliquid positions and sweeps its USDC to the main account, but does not sell its Solana tokens — run the commands in its `next` to empty the account.
- **Read, don't retry:** `plan mismatch` is a security event — stop and report. A `needs-activation` warning means the approval no longer stands (`reason`: `not an owner`, `owners changed` or `mandate mismatch`): the portfolio is paused and never resumes by itself. `copy resume` then answers `needs_activation`; only the human's `copy activate` turns copying back on.
