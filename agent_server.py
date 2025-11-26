# agent_server.py
# Placeholder for agent server code (to be ported from the original Tkinter version if needed)

import subprocess
import os
from flask import Flask, jsonify, request
import psutil
import platform
import time
from ipwhois import IPWhois
import socket

SUBPROCESS_FLAGS = 0
if os.name == "nt":
    SUBPROCESS_FLAGS = subprocess.CREATE_NO_WINDOW

app = Flask(__name__)

def get_firewall_status():
    try:
        if platform.system() == "Windows":
            cmd = ["netsh", "advfirewall", "show", "allprofiles"]
            fw = subprocess.check_output(cmd, creationflags=SUBPROCESS_FLAGS, text=True, encoding="utf-8", errors="ignore")
        elif platform.system() == "Linux":
            # Try ufw, then iptables
            try:
                fw = subprocess.check_output(["ufw", "status"], text=True)
            except Exception:
                fw = subprocess.check_output(["iptables", "-L"], text=True)
        elif platform.system() == "Darwin":
            fw = subprocess.check_output(["/usr/libexec/ApplicationFirewall/socketfilterfw", "--listapps"], text=True)
        else:
            fw = "Firewall info not available."
        return fw
    except Exception as e:
        return f"Firewall info error: {e}"

@app.route("/stats")
def stats():
    try:
        cpu = psutil.cpu_percent(interval=0.5)
        mem = psutil.virtual_memory().percent
        disk = psutil.disk_usage("/").percent
        net = psutil.net_io_counters()
        # Use bytes_sent+bytes_recv delta per second for Mbps
        if not hasattr(stats, "_last_net"):
            stats._last_net = (net.bytes_sent, net.bytes_recv, time.time())
            net_mbps = 0.0
        else:
            last_sent, last_recv, last_time = stats._last_net
            now = time.time()
            dt = max(now - last_time, 1e-3)
            net_bytes = (net.bytes_sent - last_sent) + (net.bytes_recv - last_recv)
            net_mbps = (net_bytes * 8) / (dt * 1e6)
            stats._last_net = (net.bytes_sent, net.bytes_recv, now)
        fw = get_firewall_status()
        return jsonify({
            "cpu": cpu,
            "mem": mem,
            "disk": disk,
            "net": net_mbps,
            "firewall": fw
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/geoasn")
def geoasn():
    ip = request.args.get("ip")
    if not ip:
        return jsonify({"error": "Missing IP/domain"}), 400
    try:
        # Resolve domain to IP if needed
        try:
            ip_addr = socket.gethostbyname(ip)
        except Exception:
            ip_addr = ip
        # Use ipwhois for ASN/Geo info
        obj = IPWhois(ip_addr)
        res = obj.lookup_rdap(depth=1)
        asn = res.get("asn", "N/A")
        asn_desc = res.get("asn_description", "N/A")
        network_info = res.get("network") or {}
        country = network_info.get("country", "N/A")
        org = network_info.get("name", "N/A")
        return jsonify({
            "ip": ip_addr,
            "asn": asn,
            "asn_desc": asn_desc,
            "country": country,
            "org": org
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    import sys
    port = 9009  # Default to 9009 for double-click
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except Exception:
            pass
    # Footer text
    footer = "\n\u00A9 Network Utility Agent | Agent Build By: Arunim Pandey"
    # Show a message box on Windows when started
    try:
        if os.name == "nt":
            import ctypes
            msg = (
                f"Agent server is running and listening on port {port}.\n"
                f"Ready to send CPU, Memory, Disk, and Network data from remote to source.\n"
                f"You can now connect from the Network Utility app."
                f"{footer}"
            )
            ctypes.windll.user32.MessageBoxW(0, msg, "Agent Server Started", 0x40)
    except Exception:
        pass
    print(f"Agent server running on port {port}. Waiting for connections...{footer}")
    app.run(host="0.0.0.0", port=port, debug=False)
