# Stage90: real Java25 annotated plugin registration fallback

Actual Stage89 native listener registration initially threw
InaccessibleObjectException at optional ASM MethodEventExecutor reflective
ClassLoader#defineClass (java.base/java.lang not open), before any chunk
recovery. PluginManager already supports ordinary MethodEventExecutor
fallback if compile() returns null. Current fast compiler failed to catch
that specific module exception. New precise catch uses existing reflective
listener invocation, without flags, extra permissions, disabling events,
or suppressing general plugin callback errors.

Exact diagnostic Core9b50895e2195dfdf20bb9dd4d3580d4b8bb8bc3f63179459b30a0d0e7b233b16
is one ZIP member MethodEventExecutor.class vs Stage89 final
19058d7a...; all other members bit-identical/CRC valid; compiled from exact
pinned standalone source and compared to actual patch result.
Three final actual native JVMs, Java25 no java.lang module opens:
red old annotated native plugin registration refused, child0 10.74s;
new actual annotation registration and real PluginManager callback exactly
once, child0 8.25s; actual cold Stage89 settled world copy with real annotated
ChunkLoadEvent registration, four exact ordinary callbacks once, 786432
native cells, effects6d900d35... unchanged, child0 8.50s.
Source settled fixture unchanged. No JVM access relaxation.
Prior Stage89 final warm independent six native JVMs also PASS late actor48
and historical effects1879ace5..., 8/8 gravel/786432 native cells.

Next: production initial physics integration, independent immutable
complete prephysics native terrain identity from closed WAL projections,
normal native scheduled/actor ownership and safe uncertain RUNNING recovery.
The isolated dry flat proof is not a production or host acceptance.
