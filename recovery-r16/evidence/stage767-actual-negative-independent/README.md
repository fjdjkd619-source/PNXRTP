# Stage767 actual negative — independent archive replay

Job 164960167483 (run 53267478039, original HEAD 76d11ce...) failed. The downloaded artifact 18453324014 is exactly 13,346,301 bytes, SHA256 b62cab1072e4e4efd4c58afd4dae6e0850dfbda9eb9404b4964a1cf366f757c2; 51 members and all ZIP CRCs valid. Independent local libabsl CRC32C positional ABI verified against 123456789, full stopped gzip/raw SHA and version/monotonic sequence/ACK comparison across all three existing arms. No physical LevelDB files included (raw projection map from fixture result only).

| arm | physical bytes | frames | ACK | raw maps | native state |
|---|---:|---:|---:|---:|---|
| off | 51,738,537 |117,325|149|149| CLIENT_MOTION_COMPLETE |
| off-cold |73,886,827|171,363|234|85| CLIENT_MOTION_COMPLETE |
| on |4,979,757|11,979|0|0| CLIENT_FAILED |

Total 130,605,121 bytes and 300,667 frames. OFF cold contains all 149 prior ACKs exactly; 85 raw map keys disjoint from fresh (new only). ON physical frames valid, but no ACK/world so original diagnostic single-world nonempty gate correctly red; no corrupt WAL inferred. ON-cold missing result after existing restore assertion (driver-exit file exists). Cross-arm parity not established.

Actual raw ON client A: network settings pass, login sent, no LOGIN_SUCCESS, disconnect.closed, zero received chunks. B login successful/indexed, no motion. Server records only B synthetic identity. ON exact READY marker once, ARM/window/refusal zero. OFF fresh and cold zero markers as expected. Thus no native phase attribution, no comparison of diagnostic overhead, no causal conclusion about transport failure or owner cadence. ON server clean exit0, clients A1/B-9. OFF grounded movement gates red (min near4/9, maximum gaps15.87s; average receipts 0.53125–1.625/s). No Nexuz/phone/release/performance selection. Next isolate fixture transport failure *before* profiler arm via bounded exact local session instrumentation; preserve actual failure rather than retrying to pass, and preserve strict original native movement/ACK gates. No auth weakening, no fake readiness, no blanket throttling change.