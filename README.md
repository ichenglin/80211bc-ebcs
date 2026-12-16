# 802.11bc Uplink Implementation with Location Metadata

Traditional device geolocation approaches rely on scanning for nearby APs
and using the collected Wi-Fi information with geolocation APIs to estimate the device's location.
More recently, [802.11bc Enhanced Broadcast Services](https://ieeexplore.ieee.org/document/10456575)
provides an alternative by allowing the AP to associate location metadata
with a received uplink frame before forwarding the payload to its destination.

![Architecture](/assets/architecture-light.png#gh-light-mode-only)
![Architecture](/assets/architecture-dark.png#gh-dark-mode-only)

> *Adapted from "Associating Devices with Access Points Using Credentials,"
> [WO/2022/232740](https://patentscope.wipo.int/search/en/detail.jsf?docId=WO2022232740),
> published November 3, 2022, with modifications to reflect the architecture of the project.*

While these approaches provide ways to incorporate location information into wireless communications,
they may require devices to perform power-consuming Wi-Fi scans or rely on the availability of geographic coordinates for individual APs,
which may not always be practical.

To address these limitations, we explored an alternative approach using [802.11bc EBCS](https://ieeexplore.ieee.org/document/10456575).
Rather than embedding geographic coordinates, each AP embedded its BSSID and the RSSI measured upon receiving an uplink frame.
The destination then combined measurements from multiple APs with the device identifier to estimate the device's location using a geolocation service.

![Geolocation](/assets/geolocation-light.svg#gh-light-mode-only)
![Geolocation](/assets/geolocation-dark.svg#gh-dark-mode-only)

This approach offers several potential advantages:

- **Lower Power Consumption:** Eliminates the need for device-side Wi-Fi scanning.
- **Broad compatibility:** Requires no additional geolocation capabilities on APs.
- **Improved privacy:** Each AP reports only its own observations, while geolocation is performed at the destination.

## Table of Contents

- [Related Project](#related-project)
- [Linux Deployment](#linux-deployment)
  - [Monitor Mode](#monitor-mode)
  - [Setup Environment](#setup-environment)
  - [Run Application](#run-application)
- [OpenWrt Deployment](#openwrt-deployment)
  - [Install Packages](#install-packages)
    - [Option 1: CLI](#option-1-cli)
    - [Option 2: LuCI](#option-2-luci)
  - [Monitor Interface](#monitor-interface)
    - [Option 1: Local Startup (Recommended)](#option-1-local-startup-recommended)
    - [Option 2: Unified Configuration Interface](#option-2-unified-configuration-interface)
  - [Setup Environment](#setup-environment-1)
  - [Setup System Service](#setup-system-service)
- [Wireshark Monitoring](#wireshark-monitoring)
- [References](#references)

## Related Project

An ESP32 implementation based on ESP-IDF is available as a separate repository, focused on the uplink frame transmission component of IEEE 802.11bc.

Visit [ESP32 802.11bc Implementation](https://github.com/ichenglin/ebcs-esp32).

## Linux Deployment

### Monitor Mode

Monitor mode disables the association requirement entirely, and allows the wireless interface to listen and inject raw frames directly onto the radio frequency channel. Both device and AP interfaces should be configured to monitor mode and the same channel.

Check available wireless interfaces:
```bash
sudo bin/intf.sh
```

Adjust the interface mode and channel:
```bash
sudo bin/intf.sh -i <interface> [-m <monitor|managed>] [-c <channel>]
```

### Setup Environment

Setup python virtual environment and install dependencies:
```bash
bin/init.sh
source .venv/bin/activate
```

Copy and populate the `.env` file with your configuration:
```bash
cp .env.example .env
```

### Run Application

```bash
sudo .venv/bin/python -m <src.device|src.ap|src.destination>
```

## OpenWrt Deployment

### Install Packages

Install the following packages using either the OpenWrt CLI or the LuCI web interface:

| Package        | Tested Version |
|----------------|----------------|
| libpcap1       | 1.10.7-r1      |
| python3        | 3.13.18-r1     |
| python3-dotenv | 1.0.1-r1       |
| scapy          | 2.6.1-r1       |

The following packages are only required if you want to clone or manage the repository directly on your OpenWrt device using Git.

| Package  | Tested Version |
|----------|----------------|
| git 	   | 2.50.2-r1      |
| git-http | 2.50.2-r1      |

> [!TIP]
> Cloning this repository over HTTPS is the easiest method,
> as it does not require configuring SSH keys on the OpenWrt router.

#### Option 1: CLI

OpenWrt uses [different package managers](https://openwrt.org/docs/guide-user/additional-software/opkg-to-apk-cheatsheet) depending on the version:

- **OpenWrt 25.12+:** apk
- **Older Versions:** opkg

Use the package manager corresponding to your OpenWrt version:

```bash
# OpenWrt 25.12+
apk update
apk add git git-http libpcap1 python3 python3-dotenv scapy

# older versions
opkg update
opkg install git git-http libpcap1 python3 python3-dotenv scapy
```

#### Option 2: LuCI

Alternatively, you can install the required packages through the LuCI web interface:

- Log in to LuCI.
- Navigate to **System → Software**.
- Update the package lists.
- Search for and install each of the required packages listed above.

### Monitor Interface

The monitor interface can be configured in two ways.
The first uses local startup to execute a script that creates the monitor interface automatically at boot.
The second uses the Unified Configuration Interface (UCI) to create a wireless interface configuration
that survives reboots and only needs to be set up once.

**The local startup approach is preferred to avoid wireless scanning issues in LuCI.**

#### Option 1: Local Startup (Recommended)

To start the monitor interface automatically at boot,
add the following command to `/etc/rc.local`, before the final `exit 0`:

- **\<repository\>**: Path to the cloned project directory

```bash
<repository>/bin/start.sh >/dev/null 2>&1 &
```

After adding the command, either execute the script manually or reboot the router for the changes to take effect.

#### Option 2: Unified Configuration Interface

Create a persistent monitor-mode interface using the following command:

- **\<band\>**: Wireless band (e.g. 2g, 5g, or 6g)
- **\<interface\>**: Desired name for the monitor interface (e.g. mon0)

```bash
bin/mon.sh <band> <interface>
```

> [!CAUTION]
> When using Unified Configuration Interface (UCI), OpenWrt create the monitor interface early during startup.
> As a result, the interface receives a lower network interface index (`ifindex`) than the other interfaces.
> This ordering can interfere with LuCI's wireless scanning process,
> causing it to select the wrong wireless interface when initiating a scan.
>
> To avoid this issue, use the [local startup](#option-1-local-startup-recommended) approach instead.
> It allows the monitor interface to be created after the other wireless interfaces have initialized,
> giving it a higher `ifindex` and avoiding the scanning issue observed with the UCI approach.

### Setup Environment

Copy and populate the `.env` file with your configuration:
```bash
cp .env.example .env
```

### Setup System Service

Copy the service initialization script to `/etc/init.d/` directory to install it as a system service:

```bash
cp bin/srvc.sh /etc/init.d/ebcs
```

Next, edit `/etc/init.d/ebcs` and replace `<repository>` with the
**absolute path** to the root of the cloned repository, for example:

```diff
- REPOSITORY="<repository>"
+ REPOSITORY="/root/80211bc-ebcs"
```

Finally, enable the service to start automatically on boot and start it immediately:

```bash
/etc/init.d/ebcs enable
/etc/init.d/ebcs start
```

## Wireshark Monitoring

Filter packets by action value:

```text
wlan.fixed.publicact == <0x33|0x34|0x35>
```

## References

Over-the-air MAC specification:
- [802.11-2024](https://ieeexplore.ieee.org/document/10979691)
- [802.11bc-2023](https://ieeexplore.ieee.org/document/10456575)

Architectural concept of appending location metadata is inspired by this patent from Qualcomm:
- [WO/2022/232740](https://patentscope.wipo.int/search/en/detail.jsf?docId=WO2022232740)
