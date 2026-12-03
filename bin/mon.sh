#!/bin/sh

# check existing monitor interface
EXISTING=$(uci show wireless 2>/dev/null |
    sed -n "s/^wireless\.\(wifinet[0-9]*\)\.ifname='mon0'$/\1/p")

if [ -n "$EXISTING" ]; then
    echo "Error: Monitor interface already configured: $EXISTING"
    exit 0
fi

# find next available section
i=0
while uci -q get "wireless.wifinet$i" >/dev/null 2>&1; do
    i=$((i + 1))
done

# create new monitor interface
SECTION="wifinet$i"
uci set "wireless.$SECTION=wifi-iface"
uci set "wireless.$SECTION.device=radio0"
uci set "wireless.$SECTION.mode=monitor"
uci set "wireless.$SECTION.ifname=mon0"
uci set "wireless.$SECTION.disabled=0"
uci commit wireless
wifi reload

# save configuration
if ! uci commit wireless; then
    echo "Error: Failed to commit wireless configuration"
    exit 1
fi

# reload wireless
if ! wifi reload; then
    echo "Error: Failed to reload wireless configuration"
    exit 1
fi

echo "Successfully configured monitor interface 'mon0' (section: $SECTION)"
