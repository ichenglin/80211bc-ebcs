#!/bin/sh /etc/rc.common

REPOSITORY="<repository>"

START=99
STOP=10
USE_PROCD=1

start_service() {
    procd_open_instance
    procd_set_param command /usr/bin/python3 -u -m src.ap
    procd_set_param env PYTHONPATH="$REPOSITORY"
    procd_set_param respawn
    procd_set_param stdout 1
    procd_set_param stderr 1
    procd_close_instance
}