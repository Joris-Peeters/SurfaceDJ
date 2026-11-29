# Sourced by sysupdate.sh and sync.sh: `go_online` gets a network connection for
# the rest of the script. Uses Ethernet if it's plugged in; otherwise turns Wi-Fi
# on (it's off at boot) and off again when the script exits.

# Wait up to $2 seconds for a default route via an interface whose name starts with $1
_wait_route() {
    local i
    for ((i = 0; i < $2; i++)); do
        ip route show default | grep -q " dev $1" && return 0
        sleep 1
    done
    return 1
}

go_online() {
    local carrier
    for carrier in /sys/class/net/en*/carrier; do
        if [[ $(cat "$carrier" 2>/dev/null) == 1 ]]; then
            echo "Ethernet plugged in, waiting for network..."
            _wait_route en 15 && return 0
            echo "No network on Ethernet, trying Wi-Fi."
            break
        fi
    done

    echo "Turning Wi-Fi on..."
    rfkill unblock wlan || return 1
    trap 'rfkill block wlan' EXIT
    trap 'exit 1' HUP INT TERM  # closing the window also turns Wi-Fi off
    _wait_route wl 30 && return 0
    echo "No Wi-Fi connection. Is a known network in range? (iwctl known-networks list)"
    return 1
}
