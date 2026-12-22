## ADDED Requirements

### Requirement: Compaction forwards normalized history without a token estimate

For standalone compact requests and terminal compaction triggers, the proxy MUST forward the normalized history in order. It MUST NOT trim input, replace images, or reject requests based on a local token estimate, including after image inlining. Existing transport limits, file ownership, authorization and upstream error handling MUST still apply.

#### Scenario: Large history reaches upstream

- **WHEN** an admitted compact request includes a large tool result followed by a large user message
- **THEN** the upstream request includes both items in order without omission markers

#### Scenario: Image inlining expands the input

- **WHEN** image inlining expands the serialized compact input beyond 400,000 characters
- **THEN** the proxy sends the expanded image to the upstream

#### Scenario: Retained input references an uploaded file

- **WHEN** a large historical message references a file pinned to one account
- **THEN** the compact request remains bound to that account

#### Scenario: Upstream context limit is exceeded

- **WHEN** the upstream rejects a compact request because its context window is full
- **THEN** the proxy surfaces the upstream error through the normal error path without retrying with truncated history

## MODIFIED Requirements

### Requirement: Responses Lite signaling is derived from the normalized body

The service MUST accept Responses and compact requests that include
`X-OpenAI-Internal-Codex-Responses-Lite`, but MUST remove that inbound header
case-insensitively before generic upstream-header forwarding. The service MUST
NOT strip unrelated OpenAI SDK telemetry headers solely because they start with
`x-openai-`.

When an input array contains an item with `type = "additional_tools"`,
instruction normalization MUST leave the entire input array and top-level
`instructions` field unchanged. In particular, neither the tool item nor an
adjacent developer instructions message may be extracted from the native Lite
input prefix. The presence of the `additional_tools` item in the normalized
input array MUST be the authoritative signal that the request uses Responses
Lite.

Compact requests MUST retain the `additional_tools` item and its adjacent
developer instructions in their original order regardless of history size.

For a Responses Lite body, upstream HTTP Responses and compact requests MUST
include the canonical `x-openai-internal-codex-responses-lite: true` header.
Upstream websocket handshakes MUST omit that header and each websocket
`response.create` body MUST instead include
`client_metadata.ws_request_header_x_openai_internal_codex_responses_lite = "true"`.
For a non-Lite HTTP body, the proxy MUST omit the synthesized HTTP header. A
websocket marker on an incremental frame without the full Lite input prefix MAY
remain only when the same request continuity state previously received
`response.created` for a Lite request derived from `additional_tools` using the
same effective upstream model, and the frame's `previous_response_id` references
the response ID recorded by the most recent such Lite acceptance. A frame
without a `previous_response_id`, or one referencing any other response, MUST
NOT receive trusted Lite treatment. The recorded acceptance ID MUST be the
response ID exposed downstream: when a transparent replay suppresses its
`response.created` and keeps rewriting events to the originally visible
response ID, Lite continuity records that visible ID rather than the hidden
upstream replay ID. The effective model comparison MUST occur
after alias normalization and API-key enforcement, and a merely prepared request
MUST NOT establish or clear trusted Lite continuity. Trusted state MUST update
in upstream request-acceptance order rather than terminal-event completion
order, and acceptance of a non-Lite request MUST NOT clear previously recorded
Lite continuity.
An accepted `generate = false` prewarm derived from an `additional_tools` prefix
MUST establish the same trusted continuity because a later request MAY reuse its
response ID without repeating that prefix.
A transparent fresh full-resend replay that clears `previous_response_id` (for
example after an upstream previous-response miss) severs that linkage, so the
replayed request MUST NOT carry the reserved marker unless its own input
contains the `additional_tools` prefix. Acceptance of such a replay MUST
reflect the replayed body: a marker-stripped replay MUST NOT be recorded as a
Lite acceptance (later frames referencing the replay's response ID are not
trusted), while a replay whose input retains the `additional_tools` prefix
MUST re-establish trusted Lite continuity.
Otherwise, the proxy MUST strip the reserved client-metadata marker. The
HTTP-to-websocket bridge MUST preserve its internally derived canonical marker
when it trims an already-stored input prefix or rebuilds the request during
forwarding or retry, even if the remaining input delta has no `additional_tools`
item.

#### Scenario: Instruction normalization preserves Lite tools and tool history

- **WHEN** a request input contains an `additional_tools` item, developer text,
  custom tool calls, and `custom_tool_call_output` items
- **THEN** top-level `instructions` remains unchanged
- **AND** the developer text, `additional_tools`, custom calls, and outputs all
  remain in their original input order

#### Scenario: HTTP and compact synthesize Lite only from the body

- **WHEN** a normalized HTTP Responses or compact payload contains an
  `additional_tools` input item
- **THEN** the upstream request includes
  `x-openai-internal-codex-responses-lite: true`
- **AND** the original inbound Lite header value is not forwarded verbatim

#### Scenario: Large compact requests retain the Lite prefix

- **WHEN** a compact request includes a large Responses Lite tool bundle
- **THEN** the upstream input retains the bundle and adjacent developer instructions
- **AND** the upstream compact request includes the canonical Lite header

#### Scenario: Websocket uses a per-request Lite marker

- **WHEN** a websocket `response.create` payload contains an `additional_tools`
  input item
- **THEN** the upstream websocket handshake omits the Lite header
- **AND** the forwarded `response.create` payload contains the canonical
  per-request Lite client-metadata marker

#### Scenario: HTTP bridge trimming preserves Lite metadata

- **GIVEN** an HTTP Responses Lite request whose stored input prefix contains
  the `additional_tools` item
- **WHEN** the HTTP-to-websocket bridge trims that prefix and forwards only the
  new input delta
- **THEN** the forwarded `response.create` payload still contains the canonical
  per-request Lite client-metadata marker

#### Scenario: Incremental websocket marker requires trusted Lite continuity

- **GIVEN** a websocket request received `response.created` after establishing
  Lite mode from an `additional_tools` prefix for its effective upstream model
- **WHEN** a later same-model incremental frame contains the canonical marker,
  omits the already-known prefix, and its `previous_response_id` references the
  accepted Lite response
- **THEN** the forwarded frame retains the canonical marker
- **BUT WHEN** a request for another model supplies that marker without a Lite
  prefix or trusted same-model continuity
- **THEN** the proxy strips the marker
- **BUT WHEN** a same-model frame supplies that marker without a
  `previous_response_id`, or with one referencing a response other than the
  accepted Lite response
- **THEN** the proxy strips the marker
- **AND** the recorded Lite continuity remains available to later frames that
  do reference the accepted Lite response

#### Scenario: Suppressed-created replay keeps Lite continuity on the visible id

- **GIVEN** a Lite websocket request whose `response.created` was already sent
  downstream when the upstream connection is lost
- **WHEN** the proxy transparently replays the request, suppresses the new
  `response.created`, and rewrites downstream events to the original visible
  response id
- **THEN** a later same-model marker-only frame whose `previous_response_id`
  references the visible response id keeps the trusted marker
- **BUT WHEN** a frame references the hidden upstream replay id instead
- **THEN** the proxy strips the marker

#### Scenario: Fresh replay of a trusted incremental frame drops the marker

- **GIVEN** a trusted marker-only incremental websocket frame whose
  self-contained multi-item input yields a transparent fresh full-resend replay
- **WHEN** upstream reports the referenced previous response as not found and
  the proxy replays the request without `previous_response_id`
- **THEN** the replayed request omits the reserved client-metadata marker
- **AND** the accepted replay is not recorded as a Lite acceptance, so a later
  same-model frame carrying the marker with `previous_response_id` referencing
  the replay's response is not trusted and has its marker stripped
- **BUT WHEN** the replayed input itself contains the `additional_tools` prefix
- **THEN** the replayed request retains the canonical marker
- **AND** the accepted replay re-establishes trusted Lite continuity for later
  frames referencing its response ID

#### Scenario: Accepted Lite prewarm authorizes incremental reuse

- **GIVEN** a same-model Lite prewarm containing `additional_tools` receives
  `response.created`
- **WHEN** Codex reuses that response ID in a later frame with the canonical
  marker but without the already-sent Lite prefix
- **THEN** the forwarded frame retains the canonical marker whether its input
  delta is empty or contains new user input

#### Scenario: Stale inbound headers do not enable a non-Lite request

- **WHEN** an HTTP request has no `additional_tools` input item but includes an
  inbound Lite header
- **THEN** the upstream HTTP request omits the Lite signal
- **AND** existing Codex continuity and unrelated OpenAI telemetry headers are
  preserved

### Requirement: Non-message system and developer input items are preserved

When normalizing Responses or compact request `input`, the service MUST only
hoist items that are instruction messages — `system`/`developer`-role items
whose `type` is omitted or `"message"` — into the top-level `instructions`
field. Any `system`/`developer`-role input item carrying any other `type`
value, including item types the service does not model, MUST be forwarded
upstream unchanged and in its original input position. This preservation MUST
hold both when the request is validated and when the request is serialized for
upstream delivery, and it exempts the item from input sanitization: keys such
as `reasoning_content`, `reasoning_details`, `tool_calls`, and `function_call`
MUST NOT be stripped from a preserved item. When a non-message
`system`/`developer` item is preserved and the request carries no top-level
`instructions` and no hoistable instruction messages, the service MUST default
`instructions` to the empty string so the request still validates and
forwards. Requests whose input contains an `additional_tools` item remain
governed by the Responses Lite rule that leaves the entire input array and
top-level `instructions` unchanged.

#### Scenario: unknown non-message developer input item survives normalization

- **WHEN** a Responses or compact request `input` contains a typed, non-message
  item such as `{"type": "future_directive", "role": "developer", ...}`
  alongside developer instruction messages and user messages
- **THEN** the developer instruction messages are hoisted into `instructions`
- **AND** the `future_directive` item remains in `input` unchanged, in its
  original position
- **AND** the upstream-serialized payload retains the item unchanged

#### Scenario: preserved directive keeps reasoning and tool-call keys

- **WHEN** a Responses or compact request `input` contains a typed,
  non-message `system`/`developer` item carrying keys the interleaved
  reasoning sanitizer strips from message items (such as
  `reasoning_content`, `reasoning_details`, `tool_calls`, or `function_call`)
- **THEN** the item is retained byte-identical after validation
- **AND** the upstream-serialized payload retains the item byte-identical

#### Scenario: directive-only request without instructions still validates

- **WHEN** a Responses or compact request omits top-level `instructions` and
  its `input` contains only a typed, non-message `system`/`developer` item
  (such as `{"type": "future_directive", "role": "developer", ...}`) alongside
  user messages
- **THEN** the request validates with `instructions` defaulted to `""`
- **AND** the directive item remains in `input` unchanged, including in the
  upstream-serialized payload

#### Scenario: Large compact history preserves developer directives

- **WHEN** a large compact request contains a typed non-message developer directive between messages
- **THEN** the upstream input retains the directive unchanged in its original position

#### Scenario: typeless system messages keep hoisting behavior

- **WHEN** an OpenAI-compatible client sends `input` containing
  `{"role": "system", "content": "sys"}` without a `type` field
- **THEN** that item is hoisted into `instructions` as before

### Requirement: Responses Lite follow-up transformations fail closed

After a request is classified as Responses Lite shaped, the service MUST preserve required Lite state through compact preparation, reject policy rewrites to catalog-confirmed non-Lite models, and suppress replayed code-mode side effects without collapsing distinct call identities.

#### Scenario: Enforced non-Lite model rejects Lite input

- **WHEN** API-key policy rewrites Lite-shaped input to a model whose catalog metadata disables Responses Lite
- **THEN** the service rejects the request before any upstream HTTP or websocket attempt

#### Scenario: Replayed code-mode side effects are emitted once

- **WHEN** reconnect replay repeats the same code-mode `exec` or `collaboration` call identity
- **THEN** the downstream client receives that side-effecting call only once

#### Scenario: Distinct code-mode calls remain distinct

- **WHEN** request history has different call IDs with identical code-mode source text and matching outputs
- **THEN** every call and matching output remains in the forwarded history

### Requirement: Compact requests recover from quota-caused previous-response owner loss

When a compact request is pinned to a previous-response owner account, that pin is the only
continuity pin (no client-supplied turn-state owner and no input-file owner), and account
selection cannot return the pinned owner, the proxy MUST attempt account-neutral fresh-replay
recovery before surfacing the failure, provided every activation gate below holds. Outside the
gates the proxy MUST keep today's fail-closed failure for that request, MUST NOT send any part
of the payload to another account, and MUST record the fail-closed outcome on the continuity
fail-closed observability counter for the compact surface.

Recovery MUST activate only for quota-caused owner loss. At selection time, before the owner
was ever used for the request, the owner's persisted account status MUST be rate-limited or
quota-exhausted; an owner unselectable for any other reason (re-authentication required,
deactivated, paused, local capacity caps on an active account, or a failed status lookup)
stays owner-bound. An owner the selector skipped for routing policy — API-key assignment
scope, single-account routing, or a prior in-request exclusion — MUST stay owner-bound
regardless of its persisted quota status, because policy, not quota, caused that selection
loss. Mid-request, only a pre-visible quota or rate-limit failure of the pinned owner that
permits failover makes recovery eligible; post-selection authentication, refresh, transport,
timeout, and transient exclusions of the pinned owner keep their existing owner-bound
handling.

Recovery MUST NOT activate when the request carries a session identity (a turn-state or
session header) that can bind live or durable HTTP-bridge continuity, or when the resolved
affinity is session ownership (a Codex-session affinity key, a raw legacy session row, or a
conversation handle requiring an unambiguous owner): this recovery deliberately carries no
continuity-rebind machinery, so anything that would need rebinding stays owner-bound.
Prompt-cache and sticky-thread locality keys are advisory cache locality that ordinary sticky
selection already falls back from and do not block recovery.

Local verification MUST run against the exact serialized upstream-bound compact payload
without `previous_response_id`, after every transformation the compact serializer applies.
Transport-stage mutations that follow that serialization are outside the client payload being
proven and MUST be limited to proxy-injected, account-agnostic controls that are applied
identically to the owner send and the replay send (the Responses-Lite
`reasoning.context` control and inline image fetching); they carry no client or account
state, so the shared account-neutral rules — which the HTTP bridge replay paths likewise
apply to pre-transport serializations — retain their meaning. It
MUST require that serialized `input` to be a list of more than one item that is item-for-item
identical to the validated request `input`, so that no request whose wire history is dropped
or shortened during normalization is ever
replayed on another account, which could not resolve the omitted owner-resident context. It
MUST validate that same serialized payload against the shared account-neutral fresh-replay
rules: self-contained tool call/output pairing, no server-assigned item ids, no encrypted or
compaction state, no nonblank conversation or prompt handles, no account-scoped
file/container/vector handles, no hosted/MCP call state, and only recognized account-neutral
fields and shapes. Because a self-contained payload may still be a delta that relies on the
owner to hold the earlier conversation, the serialized `input` MUST additionally parse as a
transcript whose final segment retains completed assistant output followed only by fresh
client input, using the shared retained-prior-output rule anchored at the last assistant
message. Histories those gates cannot prove — including delta-shaped inputs without retained
assistant output and transcripts without fresh follow-up input — stay owner-bound.

This transcript-shape rule is the evidence ceiling of this scope: completeness relative to the
anchored conversation is not provable from the payload alone, and the durable prefix metadata
that could prove it is deliberately not consulted here (per the maintainer rescope of the
original change, which excluded durable-bridge plumbing from this recovery). A delta resend
that itself carries a completed assistant exchange ahead of the fresh input is therefore
indistinguishable from a full resend and MAY be recovered as the client's authoritative local
history — the same trust the shared account-neutral fresh-replay rules already grant a normal
turn that abandons an unavailable owner. Clients that resend partial histories under a
previous-response anchor accept summarization over that partial history when the owner is
quota-lost; the alternative surface is the current hard failure until the owner's quota
window resets.

For an eligible recovery, the proxy MUST remove `previous_response_id` from the upstream
compact payload, strip downstream session/turn affinity aliases from the upstream-bound
headers, exclude the unavailable owner account from the remaining attempts, and reselect among
the remaining eligible accounts with fallback enabled.

#### Scenario: Quota-excluded owner at selection time fails over with a verified full resend

- **GIVEN** account A owns the previous response referenced by a compact request and account B is eligible
- **AND** account A's persisted status is rate-limited or quota-exhausted
- **AND** the compact payload carries an account-neutral full-resend `input` that retains prior assistant output ahead of the new client input
- **AND** the request carries no session identity and no session-ownership affinity
- **WHEN** pinned account selection cannot return account A
- **THEN** the proxy sends the compact upstream exactly once on account B without `previous_response_id`
- **AND** the compact response is returned successfully

#### Scenario: Owner exhausts quota during the compact request

- **GIVEN** the pinned previous-response owner is selected for a compact request
- **AND** the upstream compact fails with a pre-visible quota or rate-limit error that permits failover
- **WHEN** reselection cannot return the now-excluded owner
- **THEN** the proxy applies the same account-neutral fresh-replay recovery on another eligible account
- **AND** the owner's quota failure is not surfaced to the client when the recovery succeeds

#### Scenario: Post-selection authentication failure on the pinned owner stays owner-bound

- **GIVEN** the pinned previous-response owner is selected for a compact request with an account-neutral full-resend `input`
- **AND** the upstream compact fails with `401` again after the forced token refresh, which excludes the owner from the remaining attempts
- **WHEN** reselection cannot return the now-excluded owner
- **THEN** the proxy surfaces the owner's authentication failure
- **AND** account-neutral fresh-replay recovery does not activate and no part of the payload is sent to another account

#### Scenario: Policy-skipped owner stays owner-bound despite quota status

- **GIVEN** a previous-response-pinned compact request whose owner account is excluded by API-key assignment scope or single-account routing
- **AND** that owner's persisted status is coincidentally rate-limited or quota-exhausted
- **WHEN** pinned account selection skips the owner
- **THEN** the request fails with the existing selection error
- **AND** account-neutral fresh-replay recovery does not activate

#### Scenario: Responses-Lite full resend behind a canonical tool bundle is recoverable

- **GIVEN** a quota-excluded previous-response-pinned compact request whose `input` opens with a canonical `additional_tools` bundle and its immediately following developer instruction
- **AND** the remaining transcript retains prior assistant output ahead of fresh client input and passes the account-neutral fresh-replay rules
- **WHEN** pinned account selection cannot return the owner
- **THEN** the shared canonical-Lite prefix handling recognizes the developer instruction
- **AND** the recovery replays the anchor-free payload on another eligible account

#### Scenario: Non-quota owner loss at selection time stays owner-bound

- **GIVEN** a previous-response-pinned compact request whose owner account is paused, deactivated, or requires re-authentication
- **WHEN** pinned account selection cannot return the owner
- **THEN** the request fails with the existing selection error
- **AND** account-neutral fresh-replay recovery does not activate
- **AND** the continuity fail-closed counter records the compact-surface outcome

#### Scenario: Non-neutral compact payload stays fail-closed

- **GIVEN** a pinned compact request whose `input` retains encrypted compaction state, server-assigned item ids, or account-scoped file handles
- **WHEN** the quota-excluded pinned owner cannot be selected
- **THEN** the request fails with the existing selection or upstream error
- **AND** no part of the payload is sent to another account
- **AND** the continuity fail-closed counter records the compact-surface outcome

#### Scenario: Delta-shaped history without retained output stays fail-closed

- **GIVEN** a pinned compact request whose multi-item `input` carries no retained assistant output ahead of fresh client input
- **WHEN** the quota-excluded pinned owner cannot be selected
- **THEN** the request fails with the existing selection or upstream error
- **AND** the proxy keeps the anchor and sends no part of the payload to another account

#### Scenario: History the wire serializer shortens stays fail-closed

- **GIVEN** a pinned compact request whose `input` loses history when serialized for upstream, for example after removal of an invalid local fallback
- **WHEN** the quota-excluded pinned owner cannot be selected
- **THEN** the request fails with the existing selection or upstream error
- **AND** the proxy does not replay the shortened history on another account

#### Scenario: Session-identified compact stays owner-bound

- **GIVEN** a pinned compact request that carries a session or turn-state identity able to bind live or durable HTTP-bridge continuity
- **WHEN** the quota-excluded pinned owner cannot be selected
- **THEN** the request fails with the existing selection error
- **AND** account-neutral fresh-replay recovery does not activate

#### Scenario: Turn-state-pinned and file-pinned compacts remain owner-bound

- **GIVEN** a compact request pinned by a client-supplied turn-state owner or an input-file owner
- **WHEN** that owner account cannot be selected
- **THEN** the request fails closed with the existing continuity or selection error
- **AND** account-neutral fresh-replay recovery does not activate

#### Scenario: Additional owner pins record the fail-closed outcome

- **GIVEN** a compact request whose `previous_response_id` owner is also resolved by a turn-state or input-file pin naming the same account
- **WHEN** the pinned owner cannot be selected
- **THEN** the request fails closed with the existing selection error
- **AND** account-neutral fresh-replay recovery does not activate
- **AND** the continuity fail-closed counter records the compact-surface outcome

#### Scenario: Unresolvable previous-response owner remains fail-closed

- **GIVEN** a compact request whose `previous_response_id` owner cannot be resolved from any record
- **AND** more than one account is eligible
- **WHEN** the request is evaluated before account selection
- **THEN** the request fails with `previous_response_owner_unavailable`
- **AND** the proxy does not treat the missing owner as a selector result or replay on another account

## REMOVED Requirements

### Requirement: Compact trimming preserves prioritised historical side effects

**Reason**: The proxy forwards complete normalized history, so it no longer selects a subset of tool pairs.
**Migration**: Upstream context errors follow the normal compact error path.
