# Maintenance

Everyday upkeep of the DJ station: updating, adding a Wi‑Fi network and pairing
Bluetooth devices. For a fresh install, see [installation.md](installation.md).

Commands are typed in a terminal: ⚙ → *Terminal*. Tap ⌨ in the bar for the
on-screen keyboard, or plug in a USB keyboard.

## Update

⚙ → *Update*. Plug in Ethernet (via the dock) if you can; otherwise Wi‑Fi is
used. Don't update right before a set.

1. **Network:** if Ethernet is plugged in, it's used. Otherwise Wi‑Fi is
   turned on (it's off at boot) and turned off again when the window closes.
   This needs a known Wi‑Fi network in range, see [Wi‑Fi](#wi-fi)
2. **Changes:** the window lists new commits to this repo, or *No config
   changes*
3. **Confirm:** press Enter to update, or close the window to cancel
4. **Apply:** the repo is pulled and `decman` applies it and upgrades all
   packages (pacman and AUR). There are no further questions and no password
5. Wait for *Done*, then press Enter. Reboot (⚙ → *Reboot*) after kernel
   or config updates

If it fails, the error stays on screen. Common causes:

- *No network*: plug in Ethernet, or add the Wi‑Fi network first
- *Could not reach GitHub*: the network has no internet access
- `git pull` fails: the repo on the Surface has local changes. The Surface
  only pulls; make changes on another machine and push them
- `decman` fails: read the error, fix it in the repo, then update again.
  Don't reboot halfway through a failed kernel update

**From a terminal** (same thing, e.g. over a USB keyboard on tty2):

```sh
cd ~/SurfaceDJ
git pull --ff-only
sudo decman
```

Without Ethernet, turn Wi‑Fi on first (`rfkill unblock wlan`) and off
afterwards (`rfkill block wlan`).

## Wi‑Fi

Wi‑Fi is only used for updates and music sync when there's no Ethernet. It's
off at boot, and the update and sync scripts turn it on and off by themselves.
You only need the commands below to add a new network.

### Add a network

```sh
rfkill unblock wlan                  # turn Wi‑Fi on
iwctl station wlan0 scan
iwctl station wlan0 get-networks     # list networks in range
iwctl station wlan0 connect "<SSID>" # asks for the passphrase
iwctl station wlan0 show             # State: connected
rfkill block wlan                    # turn Wi‑Fi off again
```

The network is remembered (in `/var/lib/iwd`), and from then on it's joined
automatically whenever Wi‑Fi is on.

If `wlan0` doesn't exist, find the device name with `iwctl device list`.
For a hidden network, use `connect-hidden` instead of `connect`.

### Manage networks

```sh
iwctl known-networks list
iwctl known-networks "<SSID>" forget
```

### Check the state

```sh
rfkill            # wlan: "blocked" = off (normal outside updates and syncs)
ip route          # "default via … dev en…" = Ethernet, "dev wl…" = Wi‑Fi
```

## Bluetooth

Bluetooth is always on. Paired and trusted devices reconnect by themselves as
soon as they're switched on, so pairing is only needed once per device (e.g.
the SMC-PAD).

### Pair a device

Put the device in pairing mode, then:

```sh
bluetoothctl
```

Inside `bluetoothctl` (`<MAC>` is the address shown next to the device name;
type the first characters and press Tab to complete it):

```
scan on               # wait until the device shows up, e.g. "[NEW] Device AA:BB:… SMC-PAD"
pair <MAC>
trust <MAC>           # reconnect automatically from now on
connect <MAC>
scan off
info <MAC>            # Paired: yes, Trusted: yes, Connected: yes
exit
```

Once connected, the device shows up in the bar next to the Bluetooth icon,
with its battery level if it reports one (`info <MAC>` → *Battery Percentage*).

### Check a MIDI controller

A Bluetooth MIDI device such as the SMC-PAD shows up as a MIDI port once it's
connected, and QLC+ waits for it at start:

```sh
cat /proc/asound/seq/clients   # the device's name should be listed
```

If it's missing: check `info <MAC>` in `bluetoothctl` and `connect <MAC>` again.
If it still won't show up, remove it and pair it again.

### Remove a device

```sh
bluetoothctl devices          # list paired devices
bluetoothctl remove <MAC>
```
