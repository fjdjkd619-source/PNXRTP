# Stage778A compile-only correction: frozen core ASM

Initial actual Stage778A run 53285149133, job 165016692543: frozen archive class/method proof PASS; Java25 Patch.java compile failed with `package jdk.internal.org.objectweb.asm does not exist`. No candidate output, no native or runtime claim. Preserve this failure; the later build is a separate corrected attempt.

Read-only independent Stage703 archived outer SHA, inner kit/core pins verified. Exact existing unshaded `org/objectweb/asm/` entries in frozen core 89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02:
- ClassReader.class SHA256 efca034cbe7e2cd8e114815f3dcc2bcc7773b3277c68d53f4c226ca1f14321d2, classfile major49
- ClassWriter.class SHA256 2c32998ed4cee90ebe8c89262572f549380e285115f6a2e034550ea40624ac07, classfile major49
- Opcodes.class SHA256 2b6ca4102c0932a7514e1c63775a8f851bf55cd1afad96db738292598459eb8e, classfile major49
- ClassVisitor.class SHA256 e70c222065f1ff3134e25b1739e2559bf9b5e32b6f280580bd3e05e5e9169ba6, classfile major49
- MethodVisitor.class SHA256 d1cc1391b1983d24920876171811f167ecae9eb9fe4071c3ecf1ef89cffac573, classfile major49
Actual Opcodes exposes ASM8, ASM9, V25–V27; actual frozen Level classfile major69. No ASM Maven release metadata found in frozen archive; do not infer release number. Separate me/sunlan shaded ASM copies also exist but are not used.

Only correction: change Patch.java import to unshaded org.objectweb.asm, compile/run patcher with exact core classpath and Java25 `--release 25`; check all five exact entry SHA/classfile majors before compiling and runtime code-source equality for all five classes; verify ASM8 and V25 constants and include pins/origin in build proof. Existing target anchor counts, original dispatch, opcodes/branch/exception/monitor/operand verification, raw inverse, actual-class verification and synthetic contracts unchanged. No external dependency or network provider substitution, no native execution or acceptance. Corrected build not yet run.
