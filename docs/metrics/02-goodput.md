# Goodput

Unique application messages and payload bytes the receiving application got, verified, over the window; anything weaker is a wire rate.

A rate is called **goodput** only when all of these hold: the receiving application actually got the message (`receive()` returned it), its payload was verified (size, checksum and fill of the peer's test header), each message was delivered once, and the run drained to completion after generation stopped, cleanly (no mismatch, duplicate, missing or given-up message). The rate is counted at the receiver. A rate that does not meet this is labelled **wire rate**: for a sender alone it counts what the peer confirmed, which the sender did not verify. `primary_label` of the summary carries the label, and the invariant is that it says `goodput` exactly when the conditions hold.

### `goodput_messages_per_s`

Unique verified messages delivered to the receiving application per second: $N_\text{verified} / T$ when the conditions above hold, counted at the receiver.

- **Unit:** messages per second
- **Measured:** peer (receiver)
- **Names:** `msgs_per_s`, `primary_label`, `rate_source`, `rx_verified`, `verification_clean`, `drain_completed`, `exit_status`
- **Status:** available
- **Cost:** verification reads every payload once (size, checksum, fill) in the peer's receive thread; with `--no-verify` the rate is a wire rate
- **Check:** `goodput_label_conditions`, `delivered_le_sent`, `exactly_once`

### `goodput_payload_bytes_per_s`

Payload bytes of those messages per second: $B_\text{verified} / T$. Never above the payload bytes the application sent.

- **Unit:** gigabytes per second
- **Measured:** peer (receiver)
- **Names:** `payload_gbytes_per_s`, `rx_verified_bytes`, `tx_payload_bytes`, `primary_label`
- **Status:** available
- **Cost:** as `goodput_messages_per_s`
- **Check:** `goodput_label_conditions`, `delivered_le_sent`

### `requests_per_s`

Completed requests per second of a request/response run: requests whose verified response reached the requester, per second of the window, $N_\text{responses} / T$. It is `msgs_per_s` of the requester (which counts the responses it received and verified). A response that arrives after its request was given up is counted too (`late_responses` counts them), but a given-up request makes the run not clean, so the rate is then a wire rate.

- **Unit:** requests per second
- **Measured:** peer (requester)
- **Names:** `msgs_per_s`, `responses_received`, `requests_sent`, `requests_timed_out`, `late_responses`
- **Status:** available
- **Cost:** as `goodput_messages_per_s`
- **Check:** `goodput_label_conditions`, `message_conservation`
- **Headline:** yes

### `messages_confirmed`

Messages whose confirmation reached the sender (event `delivered`): the peer's library has the message in application memory and the sender may release its buffer. It says nothing about whether the peer's application has taken or processed the message. Counted by the sender, per message once (repeats are `confirmations_ignored`). Never above the datagrams sent, and every message sent is confirmed, given up, or ended by a restart of the peer once the drain completed ([reliability](05-reliability.md)). The name is not `messages_delivered`, which is the receiving side's count of what `receive()` returned.

- **Unit:** messages
- **Measured:** library (instance and peer); peer (`tx_confirmed`, load messages only)
- **Names:** `messages_confirmed`, `tx_confirmed`, `confirmations_ignored`
- **Status:** available
- **Cost:** none beyond the counters the library keeps
- **Check:** `delivered_le_sent`, `message_conservation`
