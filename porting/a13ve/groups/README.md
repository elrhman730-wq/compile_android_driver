# Driver group staging area

Reviewed 5.15 port sources are staged here by subsystem. Do not copy complete
4.19 directories wholesale. Every group must include source, Kconfig/Makefile
integration, device-tree binding changes, firmware requirements and a port
note explaining API changes.

CI reports groups as blocked until reviewed port sources exist. This prevents
a successful generic baseline build from being misreported as a successful
device-driver port.
