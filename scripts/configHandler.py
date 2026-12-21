#
# written by ZyzonixDev
# published by ZyzonixDevelopments
#
# Copyright (c) 2024 ZyzonixDevelopments
#
# date created  | 16-02-2024 11:33:15
# 
# file          | scripts/configHandler.py
# project       | earlybird
#
from configparser import ConfigParser
import traceback

# import custom scripts
from scripts.logHandler import logging

CLIENTSPATH = "/etc/earlybird/clients.ini"
CONFIGPATH = "/etc/earlybird/config.ini"
BASEDIR = "/opt/earlybird/"

class config():
    # variables to import
    VERSION = ""
    SERVERIP = ""
    PUBLICSERVERNAME = ""
    REQUIREDAPTPACKAGES = []
    WAKEUPINTERVAL = ""
    RETRYCOUNT = ""

    MAILENABLED = False
    MAILAUTH = ""
    MAILSERVER = ""
    MAILSERVERPORT = ""
    MAILUSER = ""
    MAILPASSWORD = ""
    EMAILRECEIVER = ""
    EMAILSENDER = ""

# read a True/False setting, empty or missing counts as False
# (bool("False") would be True, because any non-empty string is True)
def readBool(handler, section, key):
    value = handler[section].get(key, "")
    return str(value).strip().lower() in ("true", "yes", "on", "1")


def clientImportData(serversImpHandler, client):
    clientData = {}
    # try to find type of wakeup: ipmi/wol
    try:
        clientType = serversImpHandler[client]["type"]

        # if client should be waked up by wake on lan
        if clientType == "wol":
            
            try:
                clientMAC = serversImpHandler[client]["mac"]
                clientAutowakeup = serversImpHandler.getboolean(client, "autowakeup")
                clientIP = serversImpHandler[client]["client_ip"]

                try:
                    clientDescription = serversImpHandler[client]["description"]
                except:
                    logging.write("No description provided for " + client + "")
                    clientDescription = ""

                # add all settings to dictionary
                # check if clientAutowakeup is not empty
                if clientMAC and (clientAutowakeup != ""):
                    clientData["type"] = clientType.lower()
                    clientData["description"] = clientDescription
                    clientData["mac"] = clientMAC.lower()
                    clientData["autowakeup"] = clientAutowakeup
                    clientData["client_ip"] = clientIP
            
            except:
                logging.writeError("Configuration of host " + client + " incomplete!")
                logging.writeExecError(traceback.print_exc())

        # if client will be crontrolled with ipmi
        elif clientType == "ipmi":
            
            try: 
                clientIPMIIP = serversImpHandler[client]["ipmi_ip"]
                clientIPMIUsername = serversImpHandler[client]["ipmi_username"]
                clientIPMIPassword = serversImpHandler[client]["ipmi_password"]
                clientAutowakeup = serversImpHandler.getboolean(client, "autowakeup")
                try: 
                    clientIP = serversImpHandler[client]["client_ip"]
                except:
                    logging.write("No server ip configured for " + client)
                    clientIP = ""

                try: 
                    clientIPMICipher = serversImpHandler[client]["cipher"]
                except:
                    logging.write("No cipher configured for " + client)
                    clientIPMICipher = "3"

                # add all settings to dictionary
                # check if clientAutowakeup is not empty
                if clientIPMIIP and clientIPMIPassword and clientIPMIUsername and (clientAutowakeup != ""):
                    clientData["type"] = clientType.lower()
                    clientData["ipmi_username"] = clientIPMIUsername
                    clientData["ipmi_password"] = clientIPMIPassword
                    clientData["ipmi_ip"] = clientIPMIIP
                    clientData["autowakeup"] = clientAutowakeup
                    clientData["client_ip"] = clientIP
                    clientData["cipher"] = clientIPMICipher
            
            except:
                logging.writeError("Configuration of host " + client + " incomplete!")
                
        else:
            logging.writeError("Could not determine type of entry: " + client + " type=" + clientType)

        return clientData 
    
    except:
        logging.writeError("Failed to get type of entry: " + client)
        logging.writeError("Skipping...")
        return False


# lookup clients from config, if clientName provided only this client's data will be returned
def getClientsFomConfig(lookupClient):

    clients = {}
    # create config importer
    serversImpHandler = ConfigParser(comment_prefixes='/', allow_no_value=True, interpolation=None)

    if not lookupClient == False:
        try:
            serversImpHandler.read(CLIENTSPATH)
            logging.write("Found clients.ini file. (" + CLIENTSPATH + ") Clients in file: " + str(serversImpHandler.sections()))
            logging.write("Looking up: " + lookupClient)

            if lookupClient in serversImpHandler.sections():
                clientData = clientImportData(serversImpHandler, lookupClient)
                
                if clientData:
                    # set dic to returned dic, because only one client should be looked up
                    clients = clientData
            else:
                logging.writeError("Client not found")
                return False

        except:
            logging.writeError("Cannot load servers config file!")
            logging.writeExecError(traceback.format_exc())
            return False
        
        return clients

    else:
        try:
            serversImpHandler.read(CLIENTSPATH)
            logging.write("Found clients.ini file. (" + CLIENTSPATH + ") Clients in file: " + str(serversImpHandler.sections()))
            for client in serversImpHandler.sections():
                clientData = clientImportData(serversImpHandler, client)
                if clientData:
                    clients[client] = clientData 

        except:
            logging.writeError("Cannot load servers config file!")
            logging.writeExecError(traceback.format_exc())
            return False
        
        logging.write("Got hosts: " + ", ".join(clients))
        if not clients: logging.writeError("No hosts configured - config file empty")
        return clients


# get config from config file
def getConfigFomFile():

    clients = {}
    # create config importer
    serversImpHandler = ConfigParser(comment_prefixes='/', allow_no_value=True, interpolation=None)

    try:
        serversImpHandler.read(CONFIGPATH)
        logging.write("Found config.ini file. (" + CONFIGPATH + ")")
        config.VERSION = serversImpHandler["EARLYBIRD"]["VERSION"]
        config.SERVERIP = serversImpHandler["EARLYBIRD"]["SERVERIP"]
        config.PUBLICSERVERNAME = serversImpHandler["EARLYBIRD"]["PUBLICSERVERNAME"]
        config.REQUIREDAPTPACKAGES = [package.strip() for package in serversImpHandler["EARLYBIRD"]["REQUIREDAPTPACKAGES"].split(",") if package.strip()]        
        config.WAKEUPINTERVAL = int(serversImpHandler["EARLYBIRD"]["WAKEUPINTERVAL"])
        config.RETRYCOUNT = int(serversImpHandler["EARLYBIRD"]["RETRYCOUNT"])
        config.MAILENABLED = readBool(serversImpHandler, "MAIL", "MAILENABLED")
        config.MAILAUTH = readBool(serversImpHandler, "MAIL", "MAILAUTH")
        config.MAILSERVER = serversImpHandler["MAIL"]["MAILSERVER"]
        config.MAILSERVERPORT = serversImpHandler["MAIL"]["MAILSERVERPORT"]
        config.MAILUSER = serversImpHandler["MAIL"]["MAILUSER"]
        config.MAILPASSWORD = serversImpHandler["MAIL"]["MAILPASSWORD"]
        config.EMAILRECEIVER = serversImpHandler["MAIL"]["EMAILRECEIVER"]
        config.EMAILSENDER = "earlybird Server <" + config.MAILUSER + ">"

    except:
        logging.writeError("Cannot load config file!")
        logging.writeExecError(traceback.format_exc())
        return False

    return True
