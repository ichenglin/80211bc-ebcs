#!/bin/sh

# monitor interface name
MON_IF="mon0"

# wait for radio0's ap interface to come up (up to 30s)
i=0
AP_IF=""
while [ "$i" -lt 30 ]; do
    AP_IF=$(ubus call network.wireless status 2>/dev/null | jsonfilter -e '@.radio0.interfaces[@.config.mode="ap"].ifname' | head -n 1)
    if [ -n "$AP_IF" ] && [ "$(cat /sys/class/net/"$AP_IF"/operstate 2>/dev/null)" = "up" ]; then
        break
    fi
    sleep 1
    i=$((i + 1))
done

# exit if no ap interface is up
[ -n "$AP_IF" ] || exit 0
[ "$(cat /sys/class/net/"$AP_IF"/operstate 2>/dev/null)" = "up" ] || exit 0

# create the monitor interface if it does not already exist
if ! ip link show "$MON_IF" >/dev/null 2>&1; then
    iw phy phy0 interface add "$MON_IF" type monitor
fi

ip link set "$MON_IF" up
