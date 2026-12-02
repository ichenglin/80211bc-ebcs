# 802.11bc Uplink Implementation with Location Metadata

![Architecture](/assets/architecture_dark.png#gh-dark-mode-only)
![Architecture](/assets/architecture_light.png#gh-light-mode-only)

*Adapted from "Associating Devices with Access Points Using Credentials," [WO/2022/232740](https://patentscope.wipo.int/search/en/detail.jsf?docId=WO2022232740), published November 3, 2022, with modifications to reflect the architecture of the project.*

## Table of Contents

- [Related Project](#related-project)
- [Linux Deployment](#linux-deployment)
  - [Setup Environment](#setup-environment)
  - [Monitor Mode](#monitor-mode)
  - [Run Device/Station/Destination](#run-devicestationdestination)
- [OpenWrt Deployment](#openwrt-deployment)
  - [Install Packages](#install-packages)
    - [Option 1: CLI](#option-1-cli)
    - [Option 2: LuCI](#option-2-luci)
  - [Setup Environment](#setup-environment-1)
  - [Monitor Interface](#monitor-interface)
  - [Run Device/Station/Destination](#run-devicestationdestination-1)
- [Wireshark Monitoring](#wireshark-monitoring)
- [References](#references)

## Related Project

An ESP32 implementation based on ESP-IDF is available as a separate repository, focused on the uplink frame transmission component of IEEE 802.11bc.

Visit [ESP32 802.11bc Implementation](https://github.com/ichenglin/ebcs-esp32).

## Linux Deployment

### Setup Environment

Setup python virtual environment and install dependencies:
```bash
sudo bin/init.sh
source .venv/bin/activate
```

Copy and populate the `.env` file with your configuration:
```bash
cp .env.example .env
```

### Monitor Mode

Monitor mode disables the association requirement entirely, and allows the wireless interface to listen and inject raw frames directly onto the radio frequency channel. Both device and station interfaces should be configured to monitor mode and the same channel.

Check available wireless interfaces:
```bash
iw dev
```

Adjust the interface mode and channel:
```bash
sudo bin/intf.sh -i <interface> [-m <monitor|managed>] [-c <channel>]
```

### Run Device/Station/Destination

```bash
sudo .venv/bin/python -m <src.device|src.station|src.destination>
```

## OpenWrt Deployment

### Install Packages

Install the following packages using either the OpenWrt CLI or the LuCI web interface:

| Package        | Tested Version |
|----------------|----------------|
| python3        | 3.13.18-r1     |
| python3-dotenv | 1.0.1-r1       |
| scapy          | 2.6.1-r1       |

The following packages are only required if you want to clone or manage the repository directly on your OpenWrt device using Git.

| Package        | Tested Version |
|----------------|----------------|
| git 	         | 2.50.2-r1      |
| git-http       | 2.50.2-r1      |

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
apk add python3 python3-dotenv scapy git git-http

# older versions
opkg update
opkg install python3 python3-dotenv scapy git git-http
```

#### Option 2: LuCI

Alternatively, you can install the required packages through the LuCI web interface:

- Log in to LuCI.
- Navigate to **System → Software**.
- Update the package lists.
- Search for and install each of the required packages listed above.

### Setup Environment

Copy and populate the `.env` file with your configuration:
```bash
cp .env.example .env
```

### Monitor Interface

First, identify the wireless PHY associated with your wireless interface:

```bash
iw dev
```

Then, create a monitor-mode interface using the following commands.
Replace the placeholders with the appropriate values for your device:

- **\<PHY\>**: Wireless PHY name (e.g. phy0)
- **\<INTERFACE\>**: Desired name for the monitor interface (e.g. mon0)

```bash
iw phy <PHY> interface add <INTERFACE> type monitor
ip link set <INTERFACE> up
```

### Run Device/Station/Destination

```bash
python3 -m <src.device|src.station|src.destination>
```

> [!NOTE]
> OpenWrt's default administrative shell typically runs as root,
> so if you are logged in as the root user,
> you do not need to prefix commands with sudo.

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
