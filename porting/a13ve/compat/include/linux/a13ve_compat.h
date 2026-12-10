/* SPDX-License-Identifier: GPL-2.0 */
#ifndef _LINUX_A13VE_COMPAT_H
#define _LINUX_A13VE_COMPAT_H
#include <linux/version.h>
#define A13VE_KERNEL_VERSION_AT_LEAST(major, minor, patch) \
	(LINUX_VERSION_CODE >= KERNEL_VERSION((major), (minor), (patch)))
/*
 * Add wrappers only for proven API mismatches in a specific imported driver.
 * 5.15 review points: proc_ops, VFS lifetime, DMA/IOMMU ownership,
 * runtime-PM, clock/regulator/pinctrl semantics and DT bindings.
 * Never hide semantic changes with casts or broad private-API aliases.
 */
#endif
