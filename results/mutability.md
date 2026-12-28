# Feature mutability

Made by `python src/attacks.py`. Judgements, not measurements.

Direct: 13. Derived: 31. Fixed: 36.

| Feature | Status | Can the attacker change it? | Cost to the attack |
|---|---|---|---|
| Total Fwd Packet | direct | Yes, by sending extra packets; only upward. | More traffic, easier to notice by volume. |
| Fwd Act Data Pkts | direct | Yes, by sending extra packets; only upward. | More traffic, easier to notice by volume. |
| Total Length of Fwd Packet | direct | Yes, by padding; only upward. | Bandwidth. Padding must not break what the server parses. |
| Fwd Packet Length Max | direct | Yes, by padding; only upward. | Bandwidth. Padding must not break what the server parses. |
| Fwd Packet Length Min | direct | Yes, by padding; only upward. | Bandwidth. Padding must not break what the server parses. |
| Fwd Packet Length Mean | direct | Yes, by padding; only upward. | Bandwidth. Padding must not break what the server parses. |
| Fwd Packet Length Std | direct | Yes, by padding; only upward. | Bandwidth. Padding must not break what the server parses. |
| Fwd IAT Total | direct | Yes, by waiting before sending; only upward. | Slows the attack; floods and brute force lose rate. |
| Fwd IAT Mean | direct | Yes, by waiting before sending; only upward. | Slows the attack; floods and brute force lose rate. |
| Fwd IAT Std | direct | Yes, by waiting before sending; only upward. | Slows the attack; floods and brute force lose rate. |
| Fwd IAT Max | direct | Yes, by waiting before sending; only upward. | Slows the attack; floods and brute force lose rate. |
| Fwd IAT Min | direct | Yes, by waiting before sending; only upward. | Slows the attack; floods and brute force lose rate. |
| FWD Init Win Bytes | direct | Yes, through socket options. | Little. Zaro (2026) keeps window sizes fixed, so results differ here. |
| Flow Duration | derived | Follows from delays. | A flow is cut at 120 s, so delays are bounded. |
| Total TCP Flow Time | derived | Follows from delays. | A flow is cut at 120 s, so delays are bounded. |
| Flow IAT Mean | derived | Follows from delays. | A flow is cut at 120 s, so delays are bounded. |
| Flow IAT Std | derived | Follows from delays. | A flow is cut at 120 s, so delays are bounded. |
| Flow IAT Max | derived | Follows from delays. | A flow is cut at 120 s, so delays are bounded. |
| Flow IAT Min | derived | Follows from delays. | A flow is cut at 120 s, so delays are bounded. |
| Active Mean | derived | Follows from delays. | A flow is cut at 120 s, so delays are bounded. |
| Active Std | derived | Follows from delays. | A flow is cut at 120 s, so delays are bounded. |
| Active Max | derived | Follows from delays. | A flow is cut at 120 s, so delays are bounded. |
| Active Min | derived | Follows from delays. | A flow is cut at 120 s, so delays are bounded. |
| Idle Mean | derived | Follows from delays. | A flow is cut at 120 s, so delays are bounded. |
| Idle Std | derived | Follows from delays. | A flow is cut at 120 s, so delays are bounded. |
| Idle Max | derived | Follows from delays. | A flow is cut at 120 s, so delays are bounded. |
| Idle Min | derived | Follows from delays. | A flow is cut at 120 s, so delays are bounded. |
| Flow Bytes/s | derived | Follows from bytes, packets and duration. | Same as padding and delays. |
| Flow Packets/s | derived | Follows from bytes, packets and duration. | Same as padding and delays. |
| Fwd Packets/s | derived | Follows from bytes, packets and duration. | Same as padding and delays. |
| Bwd Packets/s | derived | Follows from bytes, packets and duration. | Same as padding and delays. |
| Packet Length Min | derived | Follows from forward lengths and counts. | Same as padding and extra packets. |
| Packet Length Max | derived | Follows from forward lengths and counts. | Same as padding and extra packets. |
| Packet Length Mean | derived | Follows from forward lengths and counts. | Same as padding and extra packets. |
| Packet Length Std | derived | Follows from forward lengths and counts. | Same as padding and extra packets. |
| Packet Length Variance | derived | Follows from forward lengths and counts. | Same as padding and extra packets. |
| Average Packet Size | derived | Follows from forward lengths and counts. | Same as padding and extra packets. |
| Fwd Segment Size Avg | derived | Follows from forward lengths and counts. | Same as padding and extra packets. |
| Down/Up Ratio | derived | Follows from forward lengths and counts. | Same as padding and extra packets. |
| Fwd Bytes/Bulk Avg | derived | Follows from forward traffic. | Exact formula not checked. |
| Fwd Packet/Bulk Avg | derived | Follows from forward traffic. | Exact formula not checked. |
| Fwd Bulk Rate Avg | derived | Follows from forward traffic. | Exact formula not checked. |
| Subflow Fwd Packets | derived | Follows from forward traffic. | Exact formula not checked. |
| Subflow Fwd Bytes | derived | Follows from forward traffic. | Exact formula not checked. |
| Total Bwd packets | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Total Length of Bwd Packet | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd Packet Length Max | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd Packet Length Min | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd Packet Length Mean | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd Packet Length Std | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd IAT Total | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd IAT Mean | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd IAT Std | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd IAT Max | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd IAT Min | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd Segment Size Avg | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd Bytes/Bulk Avg | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd Packet/Bulk Avg | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd Bulk Rate Avg | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Subflow Bwd Packets | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Subflow Bwd Bytes | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd Init Win Bytes | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd PSH Flags | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd URG Flags | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Bwd RST Flags | fixed | No, the other side sends these. Assumes its replies do not react to the edits. |  |
| Protocol | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
| ICMP Code | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
| ICMP Type | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
| Fwd Seg Size Min | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
| Fwd PSH Flags | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
| Fwd URG Flags | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
| Fwd RST Flags | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
| FIN Flag Count | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
| SYN Flag Count | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
| RST Flag Count | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
| PSH Flag Count | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
| ACK Flag Count | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
| URG Flag Count | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
| CWR Flag Count | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
| ECE Flag Count | fixed | No in practice: set by the protocol and the operating system. | Changing them needs a custom stack. |
