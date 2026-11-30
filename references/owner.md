# Owner delegation

The owner is the person whose SoulPass passkey signed for this agent: their wallet. To ask them
anything, the agent talks to their SoulPass iPhone app, the owner's ACE identity, and acts for
it when it holds an ACE `Delegation` credential that identity issued (ace-spec 04): a signed
`{issuer, subject, issuedAt, expiresAt}` with the owner's KEL, attached to the agent's signed
descriptor. It states one relationship and grants no spending, execution or communication
authority. It lives at most 7 days; the owner renews it while paired and revokes it by not
renewing (unpairing also blocks the agent).

## Pairing

```bash
soulpass contact pair            # --wait <seconds> for the iPhone app, default 600; 0 = do not wait
soulpass contact owner
```

An agent gets an owner in one way: the person's passkey consent. Run it only when the user asks.

1. `contact pair` prints a one-time link (10 minutes) to the user's SoulPass web wallet and this
   agent's ACE ID on stderr. Give the user both exactly as printed; they open the link in a browser
   signed in to SoulPass with their main passkey, check the page names that ID, and sign. The one
   signature says this agent is theirs and names their own ACE identity (their iPhone app).
2. The CLI verifies the signature itself under the wallet that passkey is the root of (read from
   the chain) and records the owner: `status: claimed`. You now share their cloud memory
   (`references/memory.md`, `--cloud`) and are listed with their agents.
3. The CLI asks the identity the signature names to pair. Their iPhone app verifies the same
   signature, adopts this agent and hands it an `ace:delegation:1` credential, with nothing for the
   user to do there; the agent republishes its descriptor with the credential in
   `ext["ace:delegation:1"]`. Then `status: paired`.

`contact pair` prints `ownerWallet`, `owner` (the owner's ACE identity, where requests go),
`agent` and `status`:

| `status` | You can | Next |
| --- | --- | --- |
| `claimed` | use the cloud memory | the app has not answered within the wait, or the user has not installed it yet: no approval requests, payment proposals, reports or session tasks. Any later `soulpass msg inbox` completes it; do not run `contact pair` again |
| `paired` | also send approval requests, payment proposals and reports to `owner`, and receive session tasks | nothing |

`contact owner` prints `paired`, `ownerWallet`, `owner` and `delegation` (whether the phone's
credential is held), and with one: `expiresAt`, `live`.

An agent that has an owner refuses to pair again (`not_permitted`), so it cannot be talked into
moving to someone else. Only the user unpairs it, in SoulPass (the app's agents tab, or soulpass.ai
settings › your agents); pairing again needs a newly signed link.

## Approval messages

The SoulPass profile `urn:soulpass:approval:1` carries:

| Type | Direction | Body |
| --- | --- | --- |
| `urn:soulpass:approval:request:1` | agent → owner | `action`, `summary`, optional `expiresAt` (unix seconds), `details`, `ref` — no amount: money from the owner's wallet is only a payment proposal |
| `urn:soulpass:approval:decision:1` | owner → agent | `requestId`, `outcome` (`approve` / `deny`), optional `reason`, `result` |
| `urn:soulpass:approval:report:1` | agent → owner | `action`, `summary`, `outcome` (`ok` / `failed` / `skipped`), optional `requestId`, `ref`, `proof` |

The owner delivers and renews the agent's credential with ACE's own `ace:delegation:1` message
(`{credential}`: `issuer`, `subject`, `issuedAt`, `expiresAt`, `signature`; at most 7 days).

### Asking your owner: consent requests and the approval card

Any `action` you name is yours to define (`restaurant.book`, `email.send`, ...). On the iPhone a request whose action is not a payment word is a **consent
request**: the owner sees it, approves with one passkey presence or denies, and you receive a
`decision`. Approving moves nothing from the owner's wallet and runs nothing on the phone — it is
the owner saying yes; you do the work, then send a `report`. The payment words `pay` and
`urn:soulpass:pay:1` are reserved: a payment from the owner's wallet is only ever a
`urn:soulpass:payment:proposal:1` (see [agent wallet](agent-wallet.md)); a plain request using
one of those words can only be denied.

An x402 payment is likewise never a consent request: pay it from your own wallet
(`soulpass sign x402 --required ...`), or from the owner's wallet propose it with the SoulPass MCP
`propose_payment` tool, `x402` = the PaymentRequired as a string (the `PAYMENT-REQUIRED` value, or the JSON text) (USDC on Base only). The owner signs on the
iPhone; the receipt comes back `status: "authorized"` with `x402` = the PAYMENT-SIGNATURE value.

Describe what the owner is agreeing to in `details.display` (a SoulPass convention inside the
free `details` object; the rest of `details` stays yours):

```json
{"action": "restaurant.book", "summary": "book dinner friday", "expiresAt": 1800000000,
 "details": {"venueId": "nopa",
   "display": {"title": "Book dinner Friday",
     "facts": [{"label": "where", "value": "Nopa, 560 Divisadero"},
               {"label": "when", "value": "Fri 7:30pm, 6 people"},
               {"label": "deposit", "value": "$40 on the agent's card"}]}}}
```

- `title` optional, 1–80 characters; `facts` 1–8 rows, `label` 1–32, `value` 1–160; no other members.
- Plain text only: no control, format (bidi, zero-width), line/paragraph separator or private-use
  characters. A display that breaks any rule is dropped whole (the request still shows, with its
  `summary`); the phone never draws part of a card.
- The card is labeled as written by you: it is your description, not a fact SoulPass checked.
  Do not put anything in it you would not stand behind in a `report`.
- `expiresAt` is absolute unix seconds; at or after it the owner can no longer decide.

Both sides enforce the relationship on send and receive: agent messages are accepted only from
a live delegate of the receiving owner (`not_permitted` otherwise); owner messages only from the
agent's owner, and a decision only for one open request (`bad_reference` otherwise). Even an
approve decision does not authorize a payment; payments use the proposal and exact-grant
protocols in [agent wallet](agent-wallet.md).
