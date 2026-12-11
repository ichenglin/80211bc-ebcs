#!/bin/sh

usage() {
    echo "Usage: $0 <band> <interface>"
    echo ""
    echo "Arguments:"
    echo "  <band>       Wireless band: 2g, 5g, or 6g"
    echo "  <interface>  Monitor interface name, e.g. mon0"
    echo ""
    echo "Available wireless radios:"
    uci show wireless 2>/dev/null |
        sed -n "s/^wireless\.\(radio[0-9]*\)\.band='\([^']*\)'$/  - \1 (\2)/p"
    exit 1
}

# require root
if [ "$(id -u)" -ne 0 ]; then
    echo "Error: This script must be run as root."
    exit 1
fi

# validate arguments
if [ "$#" -ne 2 ]; then
    usage
fi

BAND="$1"
IFNAME="$2"

# validate band
case "$BAND" in
    2g|5g|6g) ;;
    *)
        echo "Error: Invalid band '$BAND'. Valid bands: 2g, 5g, 6g."
        usage
        ;;
esac

# check existing UCI configuration
EXISTING=$(uci show wireless 2>/dev/null |
    sed -n "s/^wireless\.\(wifinet[0-9]*\)\.ifname='$IFNAME'$/\1/p")

if [ -n "$EXISTING" ]; then
    echo "Error: Interface '$IFNAME' is already configured on section $EXISTING."
    exit 1
fi

# find radio associated with requested band
RADIO=$(uci show wireless 2>/dev/null |
    sed -n "s/^wireless\.\(radio[0-9]*\)\.band='$BAND'$/\1/p" |
    head -n 1)

if [ -z "$RADIO" ]; then
    echo "Error: No wireless radio configured for band '$BAND'."
    usage
fi

# find first available wifinetX section
i=0
while uci -q get "wireless.wifinet$i" >/dev/null 2>&1; do
    i=$((i + 1))
done

SECTION="wifinet$i"

echo "Creating monitor interface..."
echo "  Band:      $BAND"
echo "  Radio:     $RADIO"
echo "  Interface: $IFNAME"
echo "  Section:   $SECTION"

# create monitor interface configuration
uci set "wireless.$SECTION=wifi-iface"
uci set "wireless.$SECTION.device=$RADIO"
uci set "wireless.$SECTION.mode=monitor"
uci set "wireless.$SECTION.ifname=$IFNAME"
uci set "wireless.$SECTION.disabled=0"

# commit configuration
if ! uci commit wireless; then
    echo "Error: Failed to commit wireless configuration."
    exit 1
fi

# reload wireless
if ! wifi reload; then
    echo "Error: Failed to reload wireless configuration."
    exit 1
fi

echo "Successfully configured monitor interface '$IFNAME' on $RADIO ($BAND), section $SECTION."
