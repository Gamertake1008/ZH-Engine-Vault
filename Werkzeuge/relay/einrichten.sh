#!/bin/bash
# Laeuft auf dem Server (Ubuntu 24.04 bei Oracle), darf beliebig oft laufen.
# Erwartet relay.py, judgement-relay.service und relay.secret im selben Ordner.
set -euo pipefail
cd "$(dirname "$0")"
sudo install -d -m 755 /opt/judgement-relay
sudo install -m 644 relay.py /opt/judgement-relay/relay.py
sudo install -d -m 700 /etc/judgement-relay
sudo install -m 600 relay.secret /etc/judgement-relay/relay.secret
rm -f relay.secret
sudo install -m 644 judgement-relay.service /etc/systemd/system/judgement-relay.service

# Firewall: UDP 8090 vor der Ablehnen-Regel, sofort und dauerhaft
RULE='-p udp -m udp --dport 8090 -j ACCEPT'
if ! sudo iptables -C INPUT $RULE 2>/dev/null; then
  N=$(sudo iptables -L INPUT --line-numbers -n | awk '$2=="REJECT"{print $1; exit}')
  sudo iptables -I INPUT "$N" $RULE
fi
sudo grep -qF -- "-A INPUT $RULE" /etc/iptables/rules.v4 || \
  sudo sed -i "0,/^-A INPUT -j REJECT/s//-A INPUT $RULE\n&/" /etc/iptables/rules.v4
sudo iptables-restore --test /etc/iptables/rules.v4

# Nicht gebrauchter Dienst (NFS)
sudo systemctl disable --now rpcbind.socket rpcbind.service 2>/dev/null || true
# Sicherheitsupdates: Neustart nur wenn noetig, 04:00 UTC
printf 'Unattended-Upgrade::Automatic-Reboot "true";\nUnattended-Upgrade::Automatic-Reboot-Time "04:00";\n' |
  sudo tee /etc/apt/apt.conf.d/52judgement >/dev/null

# Groessere Puffer, damit Paketstoesse nicht verloren gehen
printf 'net.core.rmem_max=8388608\nnet.core.wmem_max=8388608\n' | sudo tee /etc/sysctl.d/60-judgement-relay.conf >/dev/null
sudo sysctl -q -p /etc/sysctl.d/60-judgement-relay.conf

sudo systemctl daemon-reload
sudo systemctl enable judgement-relay
sudo systemctl restart judgement-relay
sleep 1
systemctl is-active judgement-relay
