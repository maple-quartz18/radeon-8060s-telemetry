// SPDX-License-Identifier: GPL-2.0-only
// Strix Halo snapshot protocol adapted from gfxco4 rt2 and amkillam/ryzen_smu.
// No user-controlled addresses, command IDs, sizes or tuning operations.
#include <linux/capability.h>
#include <linux/delay.h>
#include <linux/fs.h>
#include <linux/io.h>
#include <linux/ioport.h>
#include <linux/miscdevice.h>
#include <linux/module.h>
#include <linux/mutex.h>
#include <linux/slab.h>
#include <linux/sizes.h>
#include <asm/processor.h>
#if __has_include(<asm/amd/node.h>)
#include <asm/amd/node.h>
#else
#include <asm/amd_nb.h>
#endif

#define CMD  0x03b10a20
#define RESP 0x03b10a80
#define ARG  0x03b10a88

struct capture {
	__le32 version, size;
	u8 data[4168];
};

static DEFINE_MUTEX(mailbox);
static bool faulted;

static int wait_response(u32 *status)
{
	int i, err;

	for (i = 0; i < 1000; i++) {
		err = amd_smn_read(0, RESP, status);
		if (err)
			return -EIO;
		if (*status)
			return 0;
		usleep_range(50, 100);
	}
	return -ETIMEDOUT;
}

static int request(u32 op, u32 first, u32 second, u32 *a, u32 *b)
{
	u32 status, args[6] = { first, second };
	int i, err;

	err = wait_response(&status);
	if (err)
		return err;
	if (amd_smn_write(0, RESP, 0))
		return -EIO;
	for (i = 0; i < ARRAY_SIZE(args); i++)
		if (amd_smn_write(0, ARG + 4 * i, args[i]))
			return -EIO;
	if (amd_smn_write(0, CMD, op))
		return -EIO;
	err = wait_response(&status);
	if (err)
		return err;
	if (status != 1) {
		pr_warn_ratelimited("halo_pm: command %#x status %#x\n", op, status);
		return status == 0xfd ? -EAGAIN : -EIO;
	}
	if (a && (amd_smn_read(0, ARG, a) || amd_smn_read(0, ARG + 4, b)))
		return -EIO;
	return 0;
}

static int base_address(u64 *base)
{
	u32 lo, hi;
	int err = request(0x66, 1, 1, &lo, &hi);

	if (!err)
		*base = ((u64)hi << 32) | lo;
	return err;
}

static int snapshot(struct capture *out)
{
	u32 version, size;
	u64 base, again;
	void __iomem *map;
	int err;

	err = request(0x06, 0, 0, &version, &size);
	if (err)
		return err;
	if (!((version == 0x64020c && size == 4136) ||
	      (version == 0x64020e && size == 4168)))
		return -EOPNOTSUPP;
	err = base_address(&base);
	if (err)
		return err;
	if (base < SZ_1M || base > (1ULL << boot_cpu_data.x86_phys_bits) - size ||
	    !IS_ALIGNED(base, 4) ||
	    region_intersects(base, size, IORESOURCE_SYSTEM_RAM, IORES_DESC_NONE)
		    != REGION_DISJOINT)
		return -ERANGE;

	err = request(0x65, 3, 0, NULL, NULL);
	if (err == -EAGAIN) {
		msleep(10);
		err = request(0x65, 3, 0, NULL, NULL);
	}
	if (err == -EAGAIN) {
		msleep(100);
		err = request(0x65, 3, 0, NULL, NULL);
	}
	if (err)
		return err;
	err = base_address(&again);
	if (err || again != base)
		return err ?: -ESTALE;
	map = ioremap_cache(base, size);
	if (!map)
		return -ENOMEM;
	memcpy_fromio(out->data, map, size);
	iounmap(map);
	out->version = cpu_to_le32(version);
	out->size = cpu_to_le32(size);
	return 0;
}

static int halo_open(struct inode *inode, struct file *file)
{
	struct capture *out;
	int err;

	if ((file->f_mode & FMODE_WRITE) || !capable(CAP_SYS_RAWIO))
		return -EPERM;
	out = kzalloc(sizeof(*out), GFP_KERNEL);
	if (!out)
		return -ENOMEM;
	mutex_lock(&mailbox);
	err = faulted ? -EIO : snapshot(out);
	if (err)
		faulted = true;
	mutex_unlock(&mailbox);
	if (err) {
		kfree(out);
		return err;
	}
	file->private_data = out;
	return 0;
}

static ssize_t halo_read(struct file *file, char __user *buf, size_t n, loff_t *pos)
{
	struct capture *out = file->private_data;

	return simple_read_from_buffer(buf, n, pos, out, 8 + le32_to_cpu(out->size));
}

static int halo_release(struct inode *inode, struct file *file)
{
	kfree(file->private_data);
	return 0;
}

static const struct file_operations ops = {
	.owner = THIS_MODULE,
	.open = halo_open,
	.read = halo_read,
	.release = halo_release,
};

static struct miscdevice node = {
	.minor = MISC_DYNAMIC_MINOR,
	.name = "halo_pm",
	.fops = &ops,
	.mode = 0400,
};

static int __init halo_init(void)
{
	if (!IS_ENABLED(CONFIG_X86_64) || boot_cpu_data.x86_vendor != X86_VENDOR_AMD ||
	    boot_cpu_data.x86 != 0x1a || boot_cpu_data.x86_model != 0x70)
		return -ENODEV;
	return misc_register(&node);
}

static void __exit halo_exit(void)
{
	misc_deregister(&node);
}

module_init(halo_init);
module_exit(halo_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Strix Halo PM table snapshot (experimental)");
