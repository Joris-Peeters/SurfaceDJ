# Installation

Fresh install of the DJ setup on a surface tablet. archinstall sets up a
minimal Arch with the stock `linux` kernel; the bootstrap then applies this repo
with decman (`linux-surface`, UKI, all apps and config).

## 1. Prepare

- Arch ISO on a USB stick
- Surface Dock: Ethernet + USB keyboard (touch doesn't work on the ISO)
- **Disable Secure Boot:** hold Volume Up, press Power → *Security* →
  Secure Boot → *Disabled*
- **Boot the USB:** shut down, hold Volume Down, press Power

## 2. Network and mirrors

```sh
ping -c3 archlinux.org                    # Ethernet via the dock comes up by itself
reflector --protocol https --age 12 --latest 20 --sort rate --number 5 \
  --save /etc/pacman.d/mirrorlist         # optional: get some good mirrors
pacman -Sy archinstall archlinux-keyring  # optional: latest archinstall and keyring
```

## 3. archinstall

The settings are stored in [archinstall.json](../archinstall.json).
Fetch it and start archinstall with it:

```sh
curl -LO https://raw.githubusercontent.com/Joris-Peeters/SurfaceDJ/main/archinstall.json
archinstall --config archinstall.json
```

The menu opens prefilled. Set these two by hand (not in the config):

- **Disk configuration:** *best-effort default layout* → internal SSD → btrfs,
  default subvolumes, compression on, no snapshots (this is handled later)
- **Authentication:** user `joris` with a password, superuser: yes; no root password

Then *Install*, decline the chroot, `reboot` and pull the USB stick.

### What the config sets

Everything else is archinstall's default.

| Setting               | Value                                                              |
| --------------------- | ------------------------------------------------------------------ |
| Bootloader            | Efistub, UKI on (temporary; replaced by our UKI later)             |
| Kernels               | `linux` (temporary; replaced by `linux-surface`)                   |
| Additional firmware   | `linux-firmware-marvell` (Wi‑Fi/Bluetooth chip, Surface Pro 4–6)   |
| Hostname              | `SurfaceDJ`                                                        |
| Network configuration | Copy ISO network configuration (Ethernet on first boot)            |
| Additional packages   | `git base-devel` (to clone the repo and build decman from the AUR) |
| Timezone              | Europe/Brussels                                                    |

## 4. Bootstrap

Log in as `joris` on tty1, then:

```sh
git clone https://github.com/Joris-Peeters/SurfaceDJ ~/SurfaceDJ
cd ~/SurfaceDJ && ./bootstrap.sh
```

This installs decman and applies the repo: `linux-surface`, the UKI at
`/boot/EFI/BOOT/BOOTX64.EFI`, all apps and config; `linux` is removed.

- decman asks once whether to trust `source_surface.py`: answer yes to both questions
- After that it runs without questions (pacman `--noconfirm`, no PKGBUILD
  review, see `unattended.py`); it removes `linux` and its leftover dependencies
- **If decman fails, don't reboot** (`linux` may already be gone): fix the
  problem and run `sudo decman` again

## 5. Remove the stale boot entry

The Efistub entry archinstall created now points at a deleted kernel. Remove it
so the firmware falls back to `BOOTX64.EFI`:

```sh
efibootmgr                    # find the "Arch Linux" entry, e.g. Boot0001
sudo efibootmgr -b 0001 -B
ls /boot/EFI/Linux            # delete any leftover arch-linux*.efi
reboot
```

The Surface now boots straight into the DJ session.

## 6. One-time manual steps

Not stored in git:

- **Wi‑Fi:** it's off at boot, so turn it on first: `rfkill unblock wlan`, then
  `iwctl station wlan0 connect "<SSID>"` (credentials stay in `/var/lib/iwd`),
  then `rfkill block wlan`. Update and sync turn it on by themselves when
  there's no Ethernet
- **SMC-PAD:** `bluetoothctl` → `pair`, `trust`, `connect` (reconnects automatically afterwards)
- **Music:** first music + database sync (⚙ → *Sync music*)
- **Mixxx:** *Preferences → Sound Hardware*: ALSA, DDJ-SX for master and headphones
- **QLC+:** copy the workspaces to `~/qlc/`
