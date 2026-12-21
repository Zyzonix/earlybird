#
# written by ZyzonixDev
# published by ZyzonixDevelopments
#
# Copyright (c) 2023 ZyzonixDevelopments
#
# date created  | 16-02-2024 11:05:18
# 
# file          | install-earlybird.sh
# project       | earlybird
#

BASEDIR=/opt
SYSTEMSERVICEPATH=/etc/systemd/system/
LOGDIR=/var/log/earlybird
CONFIGDIR=/etc/earlybird

echo "Started earlybird-Installer | https://github.com/Zyzonix/earlybird"
echo ""

# check if executed as root
USR=$(/usr/bin/id -u)
if [ $USR -ne 0 ]
  then echo "Please rerun this script as root (su -i or sudo)- exiting..."
  exit
fi

echo ""
echo "Installing required packages with APT..."
/usr/bin/apt-get install wakeonlan ipmitool python3-pip git python3-fastapi -y
echo "Done."

echo ""
echo "Creating directories..."
/usr/bin/mkdir -p $LOGDIR
/usr/bin/mkdir -p $CONFIGDIR
cd $BASEDIR
echo "Done."

echo "Cloning from github..."
/usr/bin/git clone https://github.com/Zyzonix/earlybird.git
echo "Done."

echo ""
echo "Making main executeable executeable..."
/usr/bin/chmod +x $BASEDIR/earlybird/earlybird
echo "Done."

echo ""
echo "Linking main executeable..."
/usr/bin/ln -s $BASEDIR/earlybird/earlybird /usr/bin/earlybird
echo "Done."

echo ""
echo "Installing systemservices..."
/usr/bin/cp -vf $BASEDIR/earlybird/services/earlybird-webclient.service $SYSTEMSERVICEPATH
/usr/bin/cp -vf $BASEDIR/earlybird/services/earlybird-wakeup.service $SYSTEMSERVICEPATH

echo ""
echo "Copying config templates to /etc/earlybird if not exists"
cp -vn $BASEDIR/earlybird/clients.ini $CONFIGDIR
cp -vn $BASEDIR/earlybird/config.ini $CONFIGDIR
echo "Done."

read -p "Configure now? [Y/n] : " CONFIRM
if [ "$CONFIRM" != "n" ] 
then 
    echo ""
    printf "%s " "Enter IP Address to bind webclient on (can be changed later in /etc/earlybird/config.ini):"
    read -r IP
    sed -i "s|^SERVERIP[[:space:]]*=.*|SERVERIP = $IP|" "$CONFIGDIR/config.ini"
    echo "Done."

    echo ""
    printf "%s " "Enter public domain if different from local e.g. for use behind proxy (can be left empty and/or changed later in config.ini):"
    read -r PUBLICSERVERNAME
    sed -i "s|^PUBLICSERVERNAME[[:space:]]*=.*|PUBLICSERVERNAME = $PUBLICSERVERNAME|" "$CONFIGDIR/config.ini"
    echo "Done."
fi

echo ""
/usr/bin/systemctl daemon-reload

read -p "Should the webclient be enabled? [Y/n] : " CONFIRM
if [ "$CONFIRM" != "n" ] 
then 
    /usr/bin/systemctl enable earlybird-webclient.service
    read -p "Restart now? [Y/n] : " CONFIRM
    if [ "$CONFIRM" != "n" ] 
    then 
        /usr/bin/systemctl restart earlybird-webclient.service
    fi
fi

read -p "Should the wakeup service be enabled? [Y/n] : " CONFIRM
if [ "$CONFIRM" != "n" ] 
then 
    /usr/bin/systemctl enable earlybird-wakeup.service
fi

echo ""
echo "Installation complete."
echo "Check /etc/earlybird/config.ini and /etc/earlybird/client.ini for new changes, file hasn't been overwritten."
echo "For later upgrading, simply pull the repo and rerun install.sh."
echo "Configure your hosts in" $CONFIGDIR/clients.ini


