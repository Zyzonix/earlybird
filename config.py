#
# written by ZyzonixDev
# published by ZyzonixDevelopments
#
# Copyright (c) 2026 ZyzonixDevelopments
#
# date created  | 19-02-2024 12:08:26
# 
# file          | config.py
# project       | earlybird
#

#-----------------------------
# Only config parameters here!
#-----------------------------

# software version
VERSION="1.3"

# base directory
# PATHS must end with '/'!
BASEDIR= "/opt/earlybird/"
CONFIGDIR = "/etc/earlybird/"
SERVERSPATH = CONFIGDIR + "clients.ini"

# ip to bind server on
SERVERIP="<IPv4>"

# public server name e.g. if running behind proxy with different public and local domain
# scheme must be: server.domain.com (optional setting)
PUBLICSERVERNAME=""

# required APT packages for this tool
REQUIREDAPTPACKAGES=["ipmitool", "wakeonlan"]

# wakeupinterval in seconds
WAKEUPINTERVAL = 60

# retry count
RETRYCOUNT = 5

# MAILCONFIG
MAILENABLED = True
AUTH = True
MAILSERVER = "<mailserver>"
MAILSERVERPORT = 587
MAILUSER = "<mail-user>"
MAILPASSWORD = "<mail-passwd>"
EMAILRECEIVER = "<email-receiver-address>"
EMAILSENDER = "earlybird Server <" + MAILUSER + ">"