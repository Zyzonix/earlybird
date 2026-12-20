#
# written by ZyzonixDev
# published by ZyzonixDevelopments
#
# Copyright (c) 2023 ZyzonixDevelopments
#
# date created  | 16-02-2024 11:05:18
# 
# file          | install.sh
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
/usr/bin/mkdir -p $BASEDIR/earlybird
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
echo "Creating config directory in /etc"
/usr/bin/mkdir -p $CONFIGDIR
echo "Done."

echo ""
echo "Installing systemservices..."
/usr/bin/cp -vf $BASEDIR/earlybird/services/earlybird-webclient.service $SYSTEMSERVICEPATH
/usr/bin/cp -vf $BASEDIR/earlybird/services/earlybird-wakeup.service $SYSTEMSERVICEPATH

echo ""
echo "Enabling services..."
/usr/bin/systemctl daemon-reload
/usr/bin/systemctl enable earlybird-webclient.service
/usr/bin/systemctl enable earlybird-wakeup.service
echo "Done."

echo ""
echo "Copying config template to /etc/earlybird if not exists"
cp -vn $BASEDIR/earlybird/clients.ini $CONFIGDIR
cp -vn $BASEDIR/earlybird/config.py $CONFIGDIR
echo "Check config.py for new changes, file hasn't been overwritten."
echo "Done."

echo ""
printf "%s " "Enter IP Address to bind webclient on (can be changed later in /etc/earlybird/config.py):"
read IP
sed -i 's+SERVERIP.*+SERVERIP="$IP+g"' $CONFIGDIR/earlybird/config.py
echo "Done."

echo ""
printf "%s " "Enter public domain if different from local e.g. for use behind proxy (can be left empty and/or changed later in config.py):"
read PUBLICSERVERNAME
sed -i "s+PUBLICSERVERNAME.*+PUBLICSERVERNAME=$PUBLICSERVERNAME+g" $CONFIGDIR/earlybird/config.py
echo "Done."

echo ""
echo "Removing installation script..."
rm -v install.sh
echo "Done."

echo ""
echo "Installation complete."
echo "For later upgrading, simply pull the repo and rerun install.sh."
echo "Configure your hosts in" $CONFIGDIR/earlybird/clients.ini


