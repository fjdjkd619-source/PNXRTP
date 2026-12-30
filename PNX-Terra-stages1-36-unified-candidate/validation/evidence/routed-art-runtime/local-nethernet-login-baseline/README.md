# Local exact 1.26.60 transport diagnosis, no player login acceptance

Actual exact clean core of ee2f0b29 CI52486508424 artifact18129468634:
fb31257c6754ce837e4f287517490376318cb6bf50102f403b35ce3eca568c6c.
Three fresh disposable isolated normal PNX worlds, explicit localhost,
offline synthetic identity, no user auth, no resource packs, no Terra and
no Nexuz. Normal server boots and exits 0 for each. The two original
Prismarine bedrock-protocol 3.62.0 probes (version 1.26.60, protocol2225,
jsp-raknet and native RakNet11 respectively) timed out before sending Login.
This is **not the original Terra spawn hang**: the exact current Core
Network.java uses NetherNet HTTP signalling/WebRTC, not a RakNet listener.
The JNI native RakNet dependency was loaded from the packaged prebuild
rather than modifying its wire protocol; both attempts remain recorded.

Third, independent native Cloudburst exact-shipped NetherNet HTTP client
probed the correct transport. Real localhost advertisement:
protocol2225 version1.26.60 onlineAuth=false selfSignedAuth=true.
The subsequent ICE gathering on this restricted sandbox returned
getifaddrs errno=1, and actual HTTP signalling responded 401; no successful
WebRTC handshake or NetworkSettings packet. Client1/server0. No actual
login packet, LevelChunk, usable spawn or client resource-pack transfer.
The ordinary server warmup also reports Minecraft-auth discovery unreachable;
this warning is not the observed cause of the earlier RakNet timeout.
Do not bypass auth or pretend the failed probe tested Terra; require a
proper supported environment/transport and authorized client. New Core LAN
and target hosting require suitable TCP signalling + UDP media configuration,
and actual client/protocol matching. No change to Nexuz or its security.

Reproduction: run-local-nethernet-handshake.py exact JDK25/Core/fresh local
directory; the native probe pins only the marked local fixture's generated
operator public key. It uses a separate self-signed probe identity, no fake
user token. The result is a bounded pre-login handshake diagnostic.
