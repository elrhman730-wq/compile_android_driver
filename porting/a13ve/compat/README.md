# A13VE compatibility layer

Target: Android common 5.15.216; source: pinned A13VE/MT6768 4.19 tree.

This is a scaffold, not a claim that drivers are already compatible. Add
wrappers only after a concrete compile error or semantic API change is found.

1. Keep imported code isolated under `porting/a13ve/groups/<group>/`.
2. Prefer 5.15 in-tree framework APIs over private 4.19 framework internals.
3. Document old/new API, semantic differences, locking/lifetime and users.
4. Do not paper over DMA, IOMMU, runtime-PM, regulator, clock, IRQ or memory
   ownership changes with casts or signature-only shims.
5. Treat DTS/DTBO bindings as part of each driver port.

The header currently provides only version helpers; no functional shims are
asserted yet.
