# Stage416 decision

Actual dual native client paired run 52934438031. Both functional and exact cold/inventory PASS; strict movement RED. Off: first spawn 62.073s, slow A/B 1.083/1.167 unique chunks/s, fast .542/.667, minimum nearby 3/1, TPS17.44, p95 1473.97ms. On: 148.209s, slow .542/.583, fast .292/.25, nearby 3/3 and 2/1, TPS17.17, p95 1527.54ms. 52 real deferred ACKs, zero failures/fallbacks, queue mostly sub-ms, but native and ACK latencies varied strongly. Do not promote; not a proven improvement, no need for crash interstice test unless redesigned. No Nexuz or production deployment.
