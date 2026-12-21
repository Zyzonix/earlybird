#!/usr/bin/env python3
#
# written by ZyzonixDev
# published by ZyzonixDevelopments
#
# Copyright (c) 2024 ZyzonixDevelopments
#
# date created  | 27-02-2024 09:42:43
# 
# file          | scripts/mail.py
# project       | earlybird
#
import traceback
from datetime import datetime

# import custom scripts
from scripts import hostinformationHandler, configHandler
from scripts.logHandler import logging

class mailHandler():

    # main mail builder
    def buildMail(wolClientsToWakeup, 
                  ipmiClientsToWakeup, 
                  awakeWoLList, 
                  awakeIPMIList, 
                  successfulIPMIwakeupList, 
                  failedWoLList, 
                  failedIPMIList,
                  allClientData):
        
        mailText = ""
        mailText += "earlybird - Wakeupserver | " + hostinformationHandler.getFullHostname() + "\n\n"
        mailText += "Wakeup protocol:\n"
        mailText += "Current time: " + str(datetime.now().strftime("%Y-%m-%d %H:%M:%S")) + "\n\n"
        mailText += "Configuration: \n" 
        mailText += "Base directory: " + configHandler.BASEDIR + "\n" 
        mailText += "Client configuration file: " + configHandler.CLIENTSPATH + "\n"
        mailText += "earlybird-Server: " + configHandler.config.SERVERIP + "\n" 
        mailText += "Systemservices Webserver: earlybird-webclient\n" 
        mailText += "Systemservices Wakeup: earlybird-wakeup\n" 
        mailText += "\n-----------------------\n"

        if awakeWoLList:
            mailText += "\nSuccessfully woke up the follwing hosts via WoL:\n"
            for client in awakeWoLList.keys():
                mailText += "[WoL] " + client + " (" + str(allClientData[client]["client_ip"]) + ") [" + allClientData[client]["mac"] + "] - " + awakeWoLList[client] + "\n"
            mailText += "\n"

        if failedWoLList:
            mailText += "\nFailed to wake up the follwing hosts via WoL:\n"
            for client in failedWoLList.keys():
                mailText += "[WoL] " + client + " (" + str(allClientData[client]["client_ip"]) + ") [" + allClientData[client]["mac"] + "] - " + failedWoLList[client] + "\n"
            mailText += "\n"
        
        if awakeIPMIList:
            mailText += "\nSuccessfully woke up the follwing hosts via IPMI:\n"
            for client in awakeIPMIList.keys():
                if allClientData[client]["client_ip"]: 
                    mailText += "[IPMI] " + client + " (" + str(allClientData[client]["client_ip"]) + "), IPMI-IP: " + allClientData[client]["ipmi_ip"] + " - " + awakeIPMIList[client] + "\n"
                else: 
                    mailText += "[IPMI] " + client + ", IPMI-IP: " + allClientData[client]["ipmi_ip"] + " - " + awakeIPMIList[client] + "\n"
            mailText += "\n"
        
        if successfulIPMIwakeupList:
            mailText += "\nSuccessfully woke up the following hosts via IPMI but cannot ping them (IP might not be provided):\n"
            for client in successfulIPMIwakeupList:
                if allClientData[client]["client_ip"]: 
                    mailText += "[IPMI] " + client + " (" + str(allClientData[client]["client_ip"]) + "), IPMI-IP: " + allClientData[client]["ipmi_ip"] + " - Cannot ping host OS\n"
                else: 
                    mailText += "[IPMI] " + client + " (no IP provided), IPMI-IP: " + allClientData[client]["ipmi_ip"] + " - IPMI boot command sent successfully\n"
            mailText += "\n"
        
        if failedIPMIList:
            mailText += "\nFailed to wake up the follwing hosts via IPMI:\n"
            for client in failedIPMIList.keys():
                if allClientData[client]["client_ip"]: 
                    mailText += "[IPMI] " + client + " (" + str(allClientData[client]["client_ip"]) + "), IPMI-IP: " + allClientData[client]["ipmi_ip"] + " - " + failedIPMIList[client] + "\n"
                else: 
                    mailText += "[IPMI] " + client + ", IPMI-IP: " + allClientData[client]["ipmi_ip"] + " - " + failedIPMIList[client] + "\n"
            mailText += "\n"

        if wolClientsToWakeup or ipmiClientsToWakeup: mailText += "\n-----------------------"
        if wolClientsToWakeup:
            mailText += "\nAll WoL-Clients to wakeup were:\n"
            for client in wolClientsToWakeup:
                mailText += "- " + client + "\n"

        if ipmiClientsToWakeup:
            mailText += "\nAll IPMI-Clients to wakeup were:\n"
            for client in ipmiClientsToWakeup:
                mailText += "- " + client + "\n"
        
        if not wolClientsToWakeup and not ipmiClientsToWakeup:
            mailText += "\nNo clients to wakeup found...\n\n"

        mailText += "-----------------------\n"
        mailText += "All configured hosts can also be waked up manually in the webinterface of: http://" + hostinformationHandler.getFullHostname() + "/"
        mailText += "\n"
        mailText += "earlybird Version: " + configHandler.config.VERSION + "\n"
        mailText += "Source code: https://github.com/Zyzonix/earlybird/"
        return mailText


    def sendMail(wolClientsToWakeup, 
                ipmiClientsToWakeup, 
                awakeWoLList, 
                awakeIPMIList, 
                successfulIPMIwakeupList, 
                failedWoLList, 
                failedIPMIList,
                allClientData):
        
        if configHandler.config.MAILAUTH and configHandler.config.EMAILRECEIVER and configHandler.config.EMAILSENDER and configHandler.config.MAILUSER and configHandler.config.MAILSERVER and configHandler.config.MAILPASSWORD and configHandler.config.MAILSERVERPORT:
            # only import if enabled
            import smtplib
            from email.mime.multipart import MIMEMultipart
            from email.mime.text import MIMEText
            from email.header import Header

            logging.write("Building mail...")

            if configHandler.config.MAILAUTH:
                smtp = smtplib.SMTP(configHandler.config.MAILSERVER)
                smtp.connect(configHandler.config.MAILSERVER, configHandler.config.MAILSERVERPORT)
                smtp.ehlo()
                smtp.starttls()
                smtp.ehlo()
                smtp.login(configHandler.config.MAILUSER, configHandler.config.MAILPASSWORD)
                
            else:
                smtp = smtplib.SMTP()
                smtp.connect(configHandler.config.MAILSERVER, configHandler.config.MAILSERVERPORT)
            
            subject = "earlybird - Wakeup Results"
            msgRoot = MIMEMultipart("alternative")
            msgRoot['Subject'] = Header(subject, "utf-8")
            msgRoot['From'] = configHandler.config.EMAILSENDER
            msgRoot['To'] = configHandler.config.EMAILRECEIVER
            mailContent = mailHandler.buildMail(wolClientsToWakeup, 
                                                ipmiClientsToWakeup,
                                                awakeWoLList, 
                                                awakeIPMIList,
                                                successfulIPMIwakeupList, 
                                                failedWoLList,
                                                failedIPMIList,
                                                allClientData)
            
            mailText = MIMEText(mailContent, "plain", "utf-8")
            msgRoot.attach(mailText)

            try:
                smtp.sendmail(configHandler.config.MAILUSER, configHandler.config.EMAILRECEIVER, msgRoot.as_string())
                logging.write("Sent mail successfully to " + configHandler.config.EMAILRECEIVER)
            except:
                logging.writeError("Failed to send mail to " + configHandler.config.EMAILRECEIVER + " | Check your settings!")
                logging.writeExecError(traceback.format_exc())
            
        else:
            logging.write("Mailing disabled or not configured properly.")

