# network_utility_app.py
# Main PyQt5 application class for Network Utility

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit, QTextEdit, QScrollArea, QFrame, QSplitter, QTabWidget, QDialog, QFileDialog, QMessageBox, QProgressBar, QInputDialog, QSizePolicy)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer, QEvent
from PyQt5.QtGui import QIcon, QFont
import subprocess, platform, requests, socket, os, sys, threading, tempfile, webbrowser, random, time, json
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas as pdf_canvas
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Image, Preformatted
from reportlab.lib.enums import TA_CENTER

# Helper for subprocess creationflags
SUBPROCESS_FLAGS = 0
if os.name == "nt":
    SUBPROCESS_FLAGS = subprocess.CREATE_NO_WINDOW

class NetworkUtilityApp(QMainWindow):
    agent_info_signal = pyqtSignal(str)
    _update_output_signal = pyqtSignal(str)

    def _update_output(self, text):
        self.output.setPlainText(text)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Network Utility by Arunim Pandey (PyQt5)")
        self.setMinimumSize(1000, 700)
        self._setup_ui()
        self.pings = []
        self.max_points = 60
        self._stop_all_flag = False
        self._ping_graph_running = False
        self._pcap_running = False
        self._live_agent_info_running = False
        self.last_agent_ip = "127.0.0.1"
        self.addon_features = None
        self._connect_signals()
        self.agent_info_signal.connect(self._update_output)
        self._update_output_signal.connect(self._update_output)

    def _setup_ui(self):
        # --- Google Material Theme Colors ---
        GOOGLE_BLUE = "#4285F4"
        GOOGLE_GREY = "#F8F9FA"

        # Extra-compact Header (fixed height)
        header = QLabel("Network Utility")
        header.setFont(QFont("Arial", 13, QFont.Bold))
        header.setStyleSheet(f"color: {GOOGLE_BLUE}; background: {GOOGLE_GREY}; padding: 1px 0 1px 0;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setFixedHeight(18)

        # Extra-compact Footer (fixed height)
        self.footer = QLabel("Network Utility | © Arunim Pandey | v1.5.3 (2025)")
        self.footer.setFont(QFont("Arial", 7, QFont.StyleItalic))
        self.footer.setStyleSheet(f"color: #fff; background: {GOOGLE_BLUE}; padding: 1px 0 1px 0;")
        self.footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.footer.setFixedHeight(18)

        # Main layout
        main_widget = QWidget()
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.addWidget(header)

        # Splitter for left (buttons) and right (output)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setStyleSheet(f"background: {GOOGLE_GREY};")

        # Left panel (buttons + agent IP) with scroll area
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(8, 8, 8, 8)
        left_layout.setSpacing(6)
        self._add_buttons(left_layout)
        left_layout.addStretch(1)
        self._add_agent_ip_entry(left_layout)
        # Add-on features (if any) should be added here as well
        # left_layout.addWidget(...)
        left_panel.setMinimumWidth(320)
        left_panel.setMaximumWidth(340)
        self.left_panel = left_panel
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setWidget(left_panel)
        splitter.addWidget(left_scroll)

        # Right panel (search, output, graph) with scroll area
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(8, 8, 8, 8)
        right_layout.setSpacing(6)
        self._add_search_bar(right_layout)
        # Output area with scroll
        output_scroll = QScrollArea()
        output_scroll.setWidgetResizable(True)
        output_widget = QWidget()
        output_layout = QVBoxLayout(output_widget)
        output_layout.setContentsMargins(0, 0, 0, 0)
        output_layout.setSpacing(0)
        self._add_output_area(output_layout)
        output_widget.setMinimumHeight(300)
        output_scroll.setWidget(output_widget)
        right_layout.addWidget(output_scroll, stretch=1)
        right_panel.setMinimumWidth(400)
        splitter.addWidget(right_panel)
        splitter.setStretchFactor(1, 1)
        self.right_panel_layout = right_layout  # <-- Store reference for agent info UI

        main_layout.addWidget(splitter)
        main_layout.addWidget(self.footer)
        self.setCentralWidget(main_widget)

    def _add_buttons(self, layout):
        # Button style
        btn_style = """
            QPushButton {
                font: bold 12px 'Arial';
                background: #4285F4;
                color: #fff;
                border-radius: 6px;
                padding: 8px 0;
                margin-bottom: 2px;
            }
            QPushButton:hover { background: #34A853; }
            QPushButton:pressed { background: #EA4335; }
        """
        # Button definitions: (text, callback)
        buttons = [
            ("Send Ping", self.send_ping),
            ("Show Route Table", self.show_route_table),
            ("Geo & ASN Lookup", self.show_geoasn),
            ("Show Next Hops", self.show_next_hops),
            ("Advanced Packet Capture", self.advanced_packet_capture),
            ("Port Scan Capture", self.port_scan_capture),
            ("Bandwidth Speed Test", self.bandwidth_speed_test),
            ("Start Ping Graph", self.toggle_ping_graph),
            ("Divide Subnet", self.divide_subnet),
            ("Test-NetConnection (Port Check)", self.run_test_netconnection),
            ("🛑 Stop All Functions", self.stop_all),
            ("🔄 Reset Output & Input", self.reset_canvas),
            ("Auto Network Health Report (PDF)", self.generate_network_health_report),
            ("Technical Help & Documentation", self.show_technical_documentation)
        ]
        for text, cb in buttons:
            btn = QPushButton(text)
            btn.setStyleSheet(btn_style)
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            btn.clicked.connect(lambda checked, cb=cb, b=btn: self._button_wrapper(cb, b))
            layout.addWidget(btn)
            if text == "Send Ping":
                self._ping_btn = btn

        # Add-on feature buttons
        batch_btn = QPushButton("Batch Multi-Host Diagnostics")
        batch_btn.setStyleSheet(btn_style)
        batch_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        batch_btn.clicked.connect(self.batch_test_dialog)
        layout.addWidget(batch_btn)
        snmp_btn = QPushButton("SNMP Device Discovery")
        snmp_btn.setStyleSheet(btn_style)
        snmp_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        snmp_btn.clicked.connect(self.snmp_discovery_dialog)
        layout.addWidget(snmp_btn)
        wifi_btn = QPushButton("WiFi Analyzer")
        wifi_btn.setStyleSheet(btn_style)
        wifi_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        wifi_btn.clicked.connect(self.wifi_analyzer_dialog)
        layout.addWidget(wifi_btn)
        map_btn = QPushButton("Network Map Visualization")
        map_btn.setStyleSheet(btn_style)
        map_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        map_btn.clicked.connect(self.network_map_dialog)
        layout.addWidget(map_btn)
        agent_btn = QPushButton("Remote Agent/Probe Support")
        agent_btn.setStyleSheet(btn_style)
        agent_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        agent_btn.clicked.connect(self.remote_agent_dialog)
        layout.addWidget(agent_btn)

    def _button_wrapper(self, cb, btn):
        # For Send Ping, pass button reference for toggle
        if cb == self.send_ping:
            self._ping_btn = btn
        cb()

    def _add_search_bar(self, layout):
        self.entry = QLineEdit()
        self.entry.setPlaceholderText("Enter IP/domain to diagnose")
        self.entry.setFont(QFont("Arial", 14))
        self.entry.setStyleSheet("background: #fff; color: #3C4043; border: 2px solid #4285F4; border-radius: 6px; padding: 6px;")
        layout.addWidget(self.entry)

    def _add_output_area(self, layout):
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas", 11))
        self.output.setStyleSheet("background: #fff; color: #3C4043; border: 1px solid #4285F4; border-radius: 6px;")
        layout.addWidget(self.output, stretch=1)

    def _add_agent_ip_entry(self, layout):
        ip_layout = QHBoxLayout()
        label = QLabel("Agent IP:")
        label.setFont(QFont("Arial", 10))
        self.agent_ip_entry = QLineEdit("127.0.0.1")
        self.agent_ip_entry.setMaximumWidth(120)
        btn = QPushButton("Connect")
        btn.setStyleSheet("background: #34A853; color: #fff; font-weight: bold;")
        btn.clicked.connect(self._connect_agent_ip)
        ip_layout.addWidget(label)
        ip_layout.addWidget(self.agent_ip_entry)
        ip_layout.addWidget(btn)
        ip_widget = QWidget()
        ip_widget.setLayout(ip_layout)
        layout.addWidget(ip_widget)

    def _clear_output(self):
        self.output.clear()

    # --- Feature Implementations ---
    def send_ping(self):
        # Toggle start/stop
        if getattr(self, '_ping_running', False):
            self._ping_running = False
            if hasattr(self, '_ping_btn'):
                self._ping_btn.setText("Send Ping")
            return
        self._clear_output()
        host = self.entry.text().strip()
        if not host:
            QMessageBox.warning(self, "Input Required", "Please enter a host or IP to ping.")
            return
        self._ping_running = True
        if hasattr(self, '_ping_btn'):
            self._ping_btn.setText("Stop Ping")
        def ping_task():
            import platform, subprocess, socket, time
            try:
                ip = socket.gethostbyname(host)
            except Exception as e:
                self._update_output_signal.emit(f"Ping failed: {e}\n")
                self._ping_running = False
                if hasattr(self, '_ping_btn'):
                    self._ping_btn.setText("Send Ping")
                return
            count = 1
            while self._ping_running:
                if platform.system().lower() == "windows":
                    cmd = ["ping", "-n", "1", "-w", "1000", ip]
                else:
                    cmd = ["ping", "-c", "1", "-W", "1", ip]
                try:
                    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, creationflags=SUBPROCESS_FLAGS)
                    out = proc.communicate()[0]
                    # Only show the reply line for each ping
                    reply = ""
                    for line in out.splitlines():
                        if ("Reply from" in line) or ("bytes from" in line) or ("time=" in line) or ("ttl=" in line):
                            reply = line
                            break
                    if not reply:
                        reply = out.splitlines()[-1] if out.splitlines() else out
                    self._update_output_signal.emit(self.output.toPlainText() + f"Ping {count}: {reply}\n")
                except Exception as e:
                    self._update_output_signal.emit(self.output.toPlainText() + f"Ping {count}: Error: {e}\n")
                count += 1
                time.sleep(1)
            if hasattr(self, '_ping_btn'):
                self._ping_btn.setText("Send Ping")
        import threading
        threading.Thread(target=ping_task, daemon=True).start()

    def show_route_table(self):
        self._clear_output()
        def route_task():
            try:
                if platform.system().lower() == "windows":
                    cmd = ["route", "print"]
                else:
                    cmd = ["netstat", "-rn"]
                result = subprocess.check_output(cmd, universal_newlines=True, stderr=subprocess.STDOUT, creationflags=SUBPROCESS_FLAGS)
                self._update_output_signal.emit(result)
            except Exception as e:
                self._update_output_signal.emit(f"Failed to get route table: {e}")
        threading.Thread(target=route_task, daemon=True).start()

    def show_geoasn(self):
        self._clear_output()
        host = self.entry.text().strip()
        if not host:
            QMessageBox.warning(self, "Input Required", "Please enter a host or IP for Geo/ASN lookup.")
            return
        def geo_task():
            try:
                ip = socket.gethostbyname(host)
                resp = requests.get(f"https://ipinfo.io/{ip}/json", timeout=5)
                data = resp.json()
                text = "\n".join(f"{k}: {v}" for k, v in data.items())
                self._update_output_signal.emit(text)
            except Exception as e:
                self._update_output_signal.emit(f"Geo/ASN lookup failed: {e}")
        threading.Thread(target=geo_task, daemon=True).start()

    def show_next_hops(self):
        self._clear_output()
        host = self.entry.text().strip()
        if not host:
            QMessageBox.warning(self, "Input Required", "Please enter a host or IP for next hop lookup.")
            return
        def hop_task():
            try:
                ip = socket.gethostbyname(host)
                if platform.system().lower() == "windows":
                    cmd = ["tracert", "-d", ip]
                else:
                    cmd = ["traceroute", "-n", ip]
                proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, bufsize=1, creationflags=SUBPROCESS_FLAGS)
                buffer = ""
                if proc.stdout:
                    for line in proc.stdout:
                        buffer += line
                        self._update_output_signal.emit(buffer)
                    proc.stdout.close()
                proc.wait()
            except Exception as e:
                self._update_output_signal.emit(f"Next hop lookup failed: {e}")
        threading.Thread(target=hop_task, daemon=True).start()

    def advanced_packet_capture(self):
        self._clear_output()
        def capture_task():
            try:
                from scapy.all import sniff
                from scapy.layers.inet import IP, TCP, UDP, ICMP
            except ImportError:
                self._update_output_signal.emit("Scapy is not installed. Install with: pip install scapy")
                return
            target = self.entry.text().strip()
            if not target:
                self._update_output_signal.emit("Please enter an IP or FQDN to capture packets for.")
                return
            try:
                target_ip = socket.gethostbyname(target)
            except Exception as e:
                self._update_output_signal.emit(f"Could not resolve {target}: {e}")
                return
            self._update_output_signal.emit(f"Capturing real packets (first 50, press Stop All Functions to abort)...\nTarget: {target} ({target_ip})\n\n")
            captured = []
            self._pcap_running = True
            def pkt_callback(pkt):
                if not self._pcap_running:
                    return True
                if IP in pkt:
                    src = pkt[IP].src
                    dst = pkt[IP].dst
                    proto = "OTHER"
                    sport = dport = "-"
                    if TCP in pkt:
                        proto = "TCP"
                        sport = pkt[TCP].sport
                        dport = pkt[TCP].dport
                    elif UDP in pkt:
                        proto = "UDP"
                        sport = pkt[UDP].sport
                        dport = pkt[UDP].dport
                    elif ICMP in pkt:
                        proto = "ICMP"
                    highlight = (src == target_ip or dst == target_ip)
                    msg = f"[{len(captured)+1:02d}] {proto} {src}:{sport} → {dst}:{dport}"
                    if highlight:
                        msg += "   <== MATCH"
                    msg += "\n"
                    captured.append(msg)
                    self._update_output_signal.emit("".join(captured))
                    if len(captured) >= 50:
                        return True
            try:
                sniff(prn=pkt_callback, store=0, timeout=30, stop_filter=lambda x: not self._pcap_running)
            except PermissionError:
                self._update_output_signal.emit("\nPermission denied. Run as administrator/root for real packet capture.\n")
                return
            except Exception as e:
                self._update_output_signal.emit(f"\nPacket capture failed: {e}\n")
                return
            self._update_output_signal.emit("\nPacket capture complete.\n")
        self._pcap_running = True
        threading.Thread(target=capture_task, daemon=True).start()

    class PortScanWorker(QThread):
        progress = pyqtSignal(str)
        finished = pyqtSignal(str)
        def __init__(self, host, stop_flag):
            super().__init__()
            self.host = host
            self.stop_flag = stop_flag
        def run(self):
            import socket
            import time
            open_ports = []
            closed_ports = []
            for port in range(1, 1025):  # Use 1-1024 for demo speed
                if self.stop_flag():
                    self.progress.emit("\n[Scan stopped by user.]\n")
                    break
                try:
                    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    s.settimeout(0.2)
                    result = s.connect_ex((self.host, port))
                    if result == 0:
                        open_ports.append(port)
                        self.progress.emit(f"Port {port}: OPEN\n")
                    else:
                        closed_ports.append(port)
                        self.progress.emit(f"Port {port}: CLOSED\n")
                    s.close()
                except Exception:
                    closed_ports.append(port)
                    self.progress.emit(f"Port {port}: CLOSED (error)\n")
                time.sleep(0.005)
            # Final output
            summary = f"\nScan complete.\nOpen ports: {open_ports if open_ports else 'None found.'}\nClosed ports: Showing first 20: {closed_ports[:20] if closed_ports else 'None found.'}\n"
            self.finished.emit(summary)

    def port_scan_capture(self):
        self._clear_output()
        host = self.entry.text().strip()
        if not host:
            QMessageBox.warning(self, "Input Required", "Please enter a host or IP to scan.")
            return
        self._stop_all_flag = False
        def stop_flag():
            return self._stop_all_flag
        self._port_scan_worker = self.PortScanWorker(host, stop_flag)
        def append_stream(text):
            self.output.moveCursor(self.output.textCursor().End)
            self.output.insertPlainText(text)
            self.output.moveCursor(self.output.textCursor().End)
        self._port_scan_worker.progress.connect(append_stream)
        self._port_scan_worker.finished.connect(append_stream)
        self._port_scan_worker.start()

    def bandwidth_speed_test(self):
        self._clear_output()
        def speedtest_task():
            try:
                import speedtest
                st = speedtest.Speedtest()
                lines = ["Finding best server...\n"]
                st.get_best_server()
                lines.append("Testing download speed...\n")
                down = st.download() / 1e6
                lines.append(f"Download: {down:.2f} Mbps\n")
                lines.append("Testing upload speed...\n")
                up = st.upload() / 1e6
                lines.append(f"Upload: {up:.2f} Mbps\n")
                ping = st.results.ping
                lines.append(f"Ping: {ping:.2f} ms\n")
                self._update_output_signal.emit("".join(lines))
            except Exception as e:
                self._update_output_signal.emit(f"Speed test failed: {e}\nTry running the test in your browser at https://www.speedtest.net/")
        threading.Thread(target=speedtest_task, daemon=True).start()

    def toggle_ping_graph(self):
        self._clear_output()
        host = self.entry.text().strip()
        if not host:
            QMessageBox.warning(self, "Input Required", "Please enter a host or IP to graph ping.")
            return
        import matplotlib
        matplotlib.use('Qt5Agg')
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
        import numpy as np
        from PyQt5.QtWidgets import QDialog, QVBoxLayout
        class PingGraphDialog(QDialog):
            def __init__(self, parent=None):
                super().__init__(parent)
                self.setWindowTitle(f"Ping Graph for {host}")
                self.setMinimumSize(700, 400)
                layout = QVBoxLayout(self)
                self.fig, self.ax = plt.subplots(figsize=(7, 3.5), dpi=100)
                self.canvas = FigureCanvas(self.fig)
                layout.addWidget(self.canvas)
                self.pings = []
                self.xs = []
                self.line, = self.ax.plot([], [], marker='o', color="#34A853", linewidth=2, markersize=6, markerfacecolor="#4285F4")
                self.ax.set_title(f"Ping Graph for {host}", fontsize=14, color="#4285F4")
                self.ax.set_xlabel("Ping #", fontsize=11)
                self.ax.set_ylabel("Latency (ms)", fontsize=11)
                self.ax.grid(True, linestyle='--', alpha=0.5)
                self.timer = QTimer(self)
                self.timer.timeout.connect(self.ping_once)
                self.seq = 1
                self.max_points = 60
                self.running = True
                self.timer.start(1000)
                self.finished.connect(self.stop)
            def ping_once(self):
                import platform, subprocess, socket, re
                try:
                    ip = socket.gethostbyname(host)
                    if platform.system().lower() == "windows":
                        cmd = ["ping", "-n", "1", "-w", "1000", ip]
                    else:
                        cmd = ["ping", "-c", "1", "-W", "1", ip]
                    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, creationflags=SUBPROCESS_FLAGS)
                    out, _ = proc.communicate(timeout=2)
                    ms = None
                    for line_out in out.splitlines():
                        match = re.search(r'time[=<]?[ ]*([0-9.]+)[ ]*ms', line_out)
                        if match:
                            ms = float(match.group(1))
                            break
                    if ms is not None:
                        self.pings.append(ms)
                    else:
                        self.pings.append(np.nan)
                    self.xs.append(self.seq)
                    if len(self.xs) > self.max_points:
                        self.xs.pop(0)
                        self.pings.pop(0)
                    self.line.set_data(self.xs, self.pings)
                    self.ax.set_xlim(min(self.xs), max(self.xs))
                    self.ax.set_ylim(0, max(self.pings) * 1.2 if self.pings else 1)
                    self.canvas.draw()
                    self.seq += 1
                except Exception as e:
                    self._update_output_signal.emit(f"Ping graph error: {e}")
                    self.stop()
            def stop(self):
                self.running = False
                self.timer.stop()
        if not self._ping_graph_running:
            self._ping_graph_running = True
            self.ping_graph_dialog = PingGraphDialog(self)
            self.ping_graph_dialog.exec_()
            self._ping_graph_running = False

    def divide_subnet(self):
        self._clear_output()
        subnet = self.entry.text().strip()
        if not subnet:
            QMessageBox.warning(self, "Input Required", "Please enter a subnet to divide (e.g., 192.168.1.0/24).")
            return
        def divide_task():
            try:
                import ipaddress
                net = ipaddress.ip_network(subnet, strict=False)
                subnets = list(net.subnets(new_prefix=30))
                text = "\n".join(str(s) for s in subnets)
                self._update_output_signal.emit(f"Divided {subnet} into /30 subnets:\n{text}")
            except Exception as e:
                self._update_output_signal.emit(f"Subnet division failed: {e}")
        threading.Thread(target=divide_task, daemon=True).start()

    def run_test_netconnection(self):
        self._clear_output()
        host = self.entry.text().strip()
        if not host:
            QMessageBox.warning(self, "Input Required", "Please enter a host or IP to test connection.")
            return
        port, ok = QInputDialog.getInt(self, "Port Check", "Enter port number:", 80, 1, 65535, 1)
        if not ok:
            return
        def test_task():
            try:
                if platform.system().lower() == "windows":
                    cmd = ["Test-NetConnection", "-ComputerName", host, "-Port", str(port)]
                    result = subprocess.check_output(["powershell", "-Command"] + cmd, universal_newlines=True, stderr=subprocess.STDOUT, creationflags=SUBPROCESS_FLAGS)
                else:
                    with socket.create_connection((host, port), timeout=5):
                        result = f"Connection to {host}:{port} succeeded."
                self._update_output_signal.emit(result)
            except Exception as e:
                self._update_output_signal.emit(f"Connection to {host}:{port} failed: {e}")
        threading.Thread(target=test_task, daemon=True).start()

    def stop_all(self):
        self._stop_all_flag = True
        self._ping_graph_running = False
        self._pcap_running = False
        self._live_agent_info_running = False
        self._ping_running = False
        self._update_output_signal.emit("\n[All running functions stopped.]\n")

    def reset_canvas(self):
        self.entry.clear()
        self.output.clear()

    def generate_network_health_report(self):
        self._clear_output()
        def report_task():
            try:
                from reportlab.lib.pagesizes import letter
                from reportlab.pdfgen import canvas as pdf_canvas
                from reportlab.lib import colors
                from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Image, Preformatted
                from reportlab.lib.enums import TA_CENTER
            except ImportError:
                self._update_output_signal.emit("ReportLab is not installed. Install with: pip install reportlab")
                return
            try:
                report_file = QFileDialog.getSaveFileName(self, "Save Network Health Report", "", "PDF Files (*.pdf)")[0]
                if not report_file:
                    return
                doc = SimpleDocTemplate(report_file, pagesize=letter)
                styles = getSampleStyleSheet()
                story = []
                title_style = ParagraphStyle(name="Title", parent=styles["Title"], fontSize=18, alignment=TA_CENTER, textColor=colors.HexColor("#4285F4"))
                story.append(Paragraph("Network Health Report", title_style))
                story.append(Spacer(1, 12))
                story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles["Normal"]))
                story.append(Spacer(1, 12))
                story.append(Paragraph("Network Utility by Arunim Pandey", styles["Normal"]))
                story.append(Spacer(1, 12))
                story.append(Paragraph("Report Summary:", styles["Heading2"]))
                story.append(Spacer(1, 12))
                story.append(Preformatted(self.output.toPlainText(), styles["Code"]))
                doc.build(story)
                self._update_output_signal.emit(f"Network health report saved to: {report_file}")
            except Exception as e:
                self._update_output_signal.emit(f"Failed to generate report: {e}")
        threading.Thread(target=report_task, daemon=True).start()

    def show_technical_documentation(self):
        webbrowser.open("https://github.com/arunim-pndy/network-utility")

    def _connect_agent_ip(self):
        self.last_agent_ip = self.agent_ip_entry.text().strip()
        self._update_output_signal.emit(f"Connected to agent at IP: {self.last_agent_ip}")

    def _connect_signals(self):
        self._update_output_signal.connect(self.output.append)

    def closeEvent(self, event):
        self._stop_all_flag = True
        self._pcap_running = False
        self._ping_graph_running = False
        self._live_agent_info_running = False
        event.accept()

    # --- Add-on Feature Implementations ---
    def batch_test_dialog(self):
        self._clear_output()
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit, QPushButton, QLineEdit
        import threading, queue
        class BatchDialog(QDialog):
            def __init__(self, parent=None):
                super().__init__(parent)
                self.setWindowTitle("Batch Multi-Host Diagnostics")
                self.setMinimumSize(480, 420)
                layout = QVBoxLayout(self)
                layout.addWidget(QLabel("Enter hosts/IPs (one per line):"))
                self.input = QTextEdit()
                layout.addWidget(self.input)
                self.output = QTextEdit()
                self.output.setReadOnly(True)
                layout.addWidget(self.output)
                btn = QPushButton("Run Diagnostics")
                layout.addWidget(btn)
                btn.clicked.connect(self.run_batch)
            def run_batch(self):
                hosts = [h.strip() for h in self.input.toPlainText().splitlines() if h.strip()]
                if not hosts:
                    self.output.setPlainText("Please enter at least one host or IP.")
                    return
                self.output.setPlainText(f"Running diagnostics for {len(hosts)} hosts...\n")
                q = queue.Queue()
                def worker(host):
                    import subprocess, platform, socket
                    try:
                        ip = socket.gethostbyname(host)
                        if platform.system().lower() == "windows":
                            cmd = ["ping", "-n", "2", ip]
                        else:
                            cmd = ["ping", "-c", "2", ip]
                        result = subprocess.check_output(cmd, universal_newlines=True, stderr=subprocess.STDOUT, creationflags=SUBPROCESS_FLAGS)
                        q.put(f"{host} ({ip}):\n{result}\n")
                    except Exception as e:
                        q.put(f"{host}: Error: {e}\n")
                def batch_task():
                    threads = []
                    for h in hosts:
                        t = threading.Thread(target=worker, args=(h,))
                        t.start()
                        threads.append(t)
                    for t in threads:
                        t.join()
                    results = []
                    while not q.empty():
                        results.append(q.get())
                    self.output.setPlainText("".join(results))
                threading.Thread(target=batch_task, daemon=True).start()
        BatchDialog(self).exec_()

    def snmp_discovery_dialog(self):
        self._clear_output()
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit, QPushButton, QLineEdit
        import threading
        class SNMPDialog(QDialog):
            def __init__(self, parent=None):
                super().__init__(parent)
                self.setWindowTitle("SNMP Device Discovery")
                self.setMinimumSize(500, 380)
                layout = QVBoxLayout(self)
                layout.addWidget(QLabel("Enter SNMP Community (default: public):"))
                self.comm = QLineEdit("public")
                layout.addWidget(self.comm)
                layout.addWidget(QLabel("Enter subnet (e.g. 192.168.1.0/24):"))
                self.subnet = QLineEdit("192.168.1.0/24")
                layout.addWidget(self.subnet)
                self.output = QTextEdit()
                self.output.setReadOnly(True)
                layout.addWidget(self.output)
                btn = QPushButton("Scan SNMP Devices")
                layout.addWidget(btn)
                btn.clicked.connect(self.run_snmp)
            def run_snmp(self):
                community = self.comm.text().strip() or "public"
                subnet = self.subnet.text().strip()
                self.output.setPlainText(f"Scanning {subnet} for SNMP devices (community: {community})...\n")
                def snmp_task():
                    try:
                        from ipaddress import ip_network
                        import socket
                        try:
                            from pysnmp.hlapi import (
                                SnmpEngine, CommunityData, UdpTransportTarget, ContextData, ObjectType, ObjectIdentity, getCmd
                            )
                        except ImportError:
                            self.output.setPlainText("pysnmp not installed. Install with: pip install pysnmp")
                            return
                        net = ip_network(subnet, strict=False)
                        found = []
                        for ip in net.hosts():
                            ip_str = str(ip)
                            errorIndication, errorStatus, errorIndex, varBinds = next(
                                getCmd(
                                    SnmpEngine(),
                                    CommunityData(community, mpModel=0),
                                    UdpTransportTarget((ip_str, 161), timeout=0.5, retries=0),
                                    ContextData(),
                                    ObjectType(ObjectIdentity('SNMPv2-MIB', 'sysDescr', 0))
                                )
                            )
                            if not errorIndication and not errorStatus:
                                sys_descr = varBinds[0][1].prettyPrint()
                                found.append(f"{ip_str}: {sys_descr}")
                        self.output.setPlainText("SNMP Devices Found:\n" + ("\n".join(found) if found else "None found."))
                    except Exception as e:
                        self.output.setPlainText(f"SNMP scan failed: {e}\n")
                threading.Thread(target=snmp_task, daemon=True).start()
        SNMPDialog(self).exec_()

    def wifi_analyzer_dialog(self):
        self._clear_output()
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit, QPushButton
        import threading
        class WifiDialog(QDialog):
            def __init__(self, parent=None):
                super().__init__(parent)
                self.setWindowTitle("WiFi Analyzer")
                self.setMinimumSize(540, 400)
                layout = QVBoxLayout(self)
                layout.addWidget(QLabel("WiFi Networks (Windows only):"))
                self.output = QTextEdit()
                self.output.setReadOnly(True)
                layout.addWidget(self.output)
                btn = QPushButton("Scan WiFi")
                layout.addWidget(btn)
                btn.clicked.connect(self.run_wifi)
            def run_wifi(self):
                self.output.setPlainText("Scanning WiFi networks...\n")
                def wifi_task():
                    import platform, subprocess, re
                    if platform.system().lower() != "windows":
                        self.output.setPlainText("WiFi scan only supported on Windows.\n")
                        return
                    try:
                        adapters = subprocess.check_output(["netsh", "wlan", "show", "interfaces"], universal_newlines=True, stderr=subprocess.STDOUT, creationflags=SUBPROCESS_FLAGS)
                        if "There is no wireless interface" in adapters or "State" not in adapters:
                            self.output.setPlainText("No WiFi adapter found or WiFi is disabled.\n")
                            return
                        cmd = ["netsh", "wlan", "show", "networks", "mode=Bssid"]
                        result = subprocess.check_output(cmd, universal_newlines=True, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace", creationflags=SUBPROCESS_FLAGS)
                        networks = []
                        current = {}
                        for line in result.splitlines():
                            if "SSID" in line and ":" in line:
                                if current:
                                    networks.append(current)
                                current = {"SSID": line.split(":",1)[1].strip()}
                            elif "Signal" in line:
                                current["Signal"] = line.split(":",1)[1].strip()
                            elif "Channel" in line:
                                current["Channel"] = line.split(":",1)[1].strip()
                        if current:
                            networks.append(current)
                        if not networks:
                            self.output.setPlainText("No WiFi networks found.\n")
                        else:
                            out = ["SSID\t\tSignal\tChannel"]
                            for n in networks:
                                out.append(f"{n.get('SSID','')[:18]:18}\t{n.get('Signal',''):8}\t{n.get('Channel','')}")
                            channels = [int(n.get("Channel","0")) for n in networks if n.get("Channel","").isdigit()]
                            if channels:
                                from collections import Counter
                                c = Counter(channels)
                                best = [ch for ch, cnt in c.items() if cnt == min(c.values())]
                                out.append(f"\nSuggested best channel(s): {', '.join(str(b) for b in best)}")
                            self.output.setPlainText("\n".join(out))
                    except Exception as e:
                        self.output.setPlainText(f"WiFi scan failed: {e}\n")
                threading.Thread(target=wifi_task, daemon=True).start()
        WifiDialog(self).exec_()

    def network_map_dialog(self):
        self._clear_output()
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QTextEdit
        import threading
        class MapDialog(QDialog):
            def __init__(self, parent=None):
                super().__init__(parent)
                self.setWindowTitle("Network Map Visualization")
                self.setMinimumSize(600, 480)
                layout = QVBoxLayout(self)
                layout.addWidget(QLabel("Enter host/IP for traceroute map:"))
                self.input = QLineEdit()
                layout.addWidget(self.input)
                self.output = QTextEdit()
                self.output.setReadOnly(True)
                layout.addWidget(self.output)
                btn = QPushButton("Visualize Traceroute")
                layout.addWidget(btn)
                btn.clicked.connect(self.run_map)
            def run_map(self):
                host = self.input.text().strip()
                if not host:
                    self.output.setPlainText("Please enter a host or IP.")
                    return
                def map_task():
                    import platform, subprocess, socket, requests, re
                    try:
                        ip = socket.gethostbyname(host)
                        if platform.system().lower() == "windows":
                            cmd = ["tracert", "-h", "10", ip]
                        else:
                            cmd = ["traceroute", "-m", "10", ip]
                        output = subprocess.check_output(cmd, universal_newlines=True, stderr=subprocess.STDOUT, creationflags=SUBPROCESS_FLAGS)
                        hops = []
                        for line in output.splitlines():
                            ip_match = re.search(r"(\d{1,3}(?:\.\d{1,3}){3})", line)
                            if ip_match:
                                hops.append(ip_match.group(1))
                        if not hops:
                            self.output.setPlainText("No hops found.\nTraceroute output:\n" + output)
                            return
                        coords = []
                        for hop_ip in hops:
                            try:
                                resp = requests.get(f"https://ipinfo.io/{hop_ip}/json", timeout=5)
                                data = resp.json()
                                loc = data.get("loc", None)
                                if loc:
                                    lat, lon = map(float, loc.split(","))
                                    coords.append((lat, lon, hop_ip))
                                else:
                                    coords.append((None, None, hop_ip))
                            except Exception:
                                coords.append((None, None, hop_ip))
                        out = []
                        for i, (lat, lon, hop_ip) in enumerate(coords):
                            out.append(f"Hop {i+1}: {hop_ip}  (lat/lon: {lat}, {lon})")
                        self.output.setPlainText("\n".join(out))
                    except Exception as e:
                        self.output.setPlainText(f"Map failed: {e}\n")
                threading.Thread(target=map_task, daemon=True).start()
        MapDialog(self).exec_()

    def remote_agent_dialog(self):
        self._clear_output()
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QProgressBar, QMessageBox
        import shutil, subprocess, os, sys, threading, time
        AGENT_EXE_NAME = "agent_server.exe"
        AGENT_INSTALL_DIR = os.path.join(os.environ.get("ProgramFiles", "C:\\Program Files"), "AgentServer")
        AGENT_EXE_PATH = os.path.join(AGENT_INSTALL_DIR, AGENT_EXE_NAME)
        class AgentDialog(QDialog):
            def __init__(self, parent=None):
                super().__init__(parent)
                self.setWindowTitle("Remote Agent/Probe Support")
                self.setMinimumSize(400, 180)
                layout = QVBoxLayout(self)
                self.label = QLabel("This will install the agent on your local machine to enable remote diagnostics.\n\nThe agent will run in the background and listen on port 9009.\n\nDo you want to continue?")
                layout.addWidget(self.label)
                self.progress = QProgressBar(self)
                self.progress.setValue(0)
                self.progress.setVisible(False)
                layout.addWidget(self.progress)
                self.install_btn = QPushButton("Install Agent")
                self.install_btn.clicked.connect(self.install_agent)
                layout.addWidget(self.install_btn)
                self.cancel_btn = QPushButton("Cancel")
                self.cancel_btn.clicked.connect(self.reject)
                layout.addWidget(self.cancel_btn)
            def install_agent(self):
                self.install_btn.setEnabled(False)
                self.progress.setVisible(True)
                self.progress.setValue(10)
                self.label.setText("Creating install directory...")
                os.makedirs(AGENT_INSTALL_DIR, exist_ok=True)
                time.sleep(0.5)
                self.progress.setValue(40)
                self.label.setText("Copying agent binary...")
                src_path = os.path.join(os.path.dirname(sys.argv[0]), AGENT_EXE_NAME)
                if not os.path.exists(src_path):
                    self.label.setText("ERROR: agent_server.exe not found in app folder!")
                    self.progress.setValue(0)
                    return
                try:
                    shutil.copy2(src_path, AGENT_EXE_PATH)
                except PermissionError as e:
                    self.label.setText(f"Agent binary is in use or locked.\nIf the agent is already running, skip copy.\n{e}")
                    self.progress.setValue(70)
                time.sleep(0.5)
                self.progress.setValue(70)
                self.label.setText("Starting agent service...")
                try:
                    subprocess.Popen([AGENT_EXE_PATH], creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP | SUBPROCESS_FLAGS)
                except Exception:
                    pass
                time.sleep(1)
                self.progress.setValue(100)
                self.label.setText("Agent installed and running on port 9009.\nYou can now use Remote Agent/Probe Support features.")
                time.sleep(1.2)
                self.accept()
        dlg = AgentDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            QMessageBox.information(self, "Agent Installed", "Agent installed and running on port 9009.\nYou can now use Remote Agent/Probe Support features.")
            self.display_agent_network_info()

    def display_agent_network_info(self, agent_host=None, agent_port=9009):
        self._clear_output()
        if agent_host is None:
            agent_host = getattr(self, "last_agent_ip", "127.0.0.1")
        import socket
        import json
        from PyQt5.QtWidgets import QHBoxLayout, QPushButton, QWidget
        def fetch_info():
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(5)
                s.connect((agent_host, agent_port))
                s.sendall(b"diagnose\n")
                data = b""
                while True:
                    chunk = s.recv(4096)
                    if not chunk:
                        break
                    data += chunk
                s.close()
                return json.loads(data.decode(errors="replace"))
            except Exception as e:
                return {"error": f"Could not retrieve info from agent:\n{e}"}
        def update_output():
            info = fetch_info()
            lines = []
            def section(title, content):
                lines.append(f"\n{title}\n{'-'*len(title)}\n{content}\n")
            if "error" in info:
                section("Error", info["error"])
            else:
                section("Hostname", info.get("hostname", "N/A"))
                section("Operating System", info.get("os", "N/A"))
                section("Python Version", info.get("python_version", "N/A"))
                section("Network Interfaces", info.get("interfaces", "N/A"))
                section("Routing Table", info.get("routing_table", "N/A"))
                section("Firewall Rules", info.get("firewall", "N/A"))
                section("WiFi Info", info.get("wifi", "N/A"))
                section("NIC Hardware Info", info.get("nic", "N/A"))
                usage = info.get("network_usage", {})
                if isinstance(usage, dict):
                    usage_str = f"Bytes sent/sec: {usage.get('bytes_sent_per_sec', 'N/A')}\nBytes recv/sec: {usage.get('bytes_recv_per_sec', 'N/A')}"
                else:
                    usage_str = str(usage)
                section("Network Usage (per sec)", usage_str)
                section("Firewall Status", info.get("firewall_status", "N/A"))
                section("Firewall Inbound Rules", info.get("firewall_inbound", "N/A"))
                section("Firewall Outbound Rules", info.get("firewall_outbound", "N/A"))
                section("Firewall Recommendations", info.get("firewall_recommendations", "N/A"))
            self.agent_info_signal.emit("\n".join(lines))
        # Place Refresh and Show as Graph buttons above the output area using stored layout
        if hasattr(self, '_agent_button_widget') and self._agent_button_widget:
            self._agent_button_widget.setParent(None)
        btn_layout = QHBoxLayout()
        refresh_btn = QPushButton("Refresh")
        graph_btn = QPushButton("Show as Graph")
        btn_layout.addWidget(refresh_btn)
        btn_layout.addWidget(graph_btn)
        btn_widget = QWidget()
        btn_widget.setLayout(btn_layout)
        self._agent_button_widget = btn_widget
        # Insert above output area in right panel using stored layout
        if hasattr(self, 'right_panel_layout') and self.right_panel_layout is not None:
            self.right_panel_layout.insertWidget(1, btn_widget)
        import threading
        refresh_btn.clicked.connect(lambda: threading.Thread(target=update_output, daemon=True).start())
        def show_agent_graphs():
            import matplotlib
            matplotlib.use('Qt5Agg')
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
            from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QPushButton
            import time
            class AgentGraphDialog(QDialog):
                def __init__(self, parent=None):
                    super().__init__(parent)
                    self.setWindowTitle("Agent System Live Metrics")
                    self.setMinimumSize(900, 600)
                    layout = QVBoxLayout(self)
                    self.fig, axs = plt.subplots(2, 2, figsize=(9, 5.5), dpi=100)
                    self.canvas = FigureCanvas(self.fig)
                    layout.addWidget(self.canvas)
                    # Add Refresh button
                    btn_layout = QHBoxLayout()
                    refresh_btn = QPushButton("Refresh")
                    btn_layout.addWidget(refresh_btn)
                    layout.addLayout(btn_layout)
                    self.agent_host = agent_host
                    self.history = {"cpu": [], "memory": [], "disk": [], "network": [], "ticks": []}
                    self.axs = axs
                    self.timer = None
                    self.running = True
                    self._refresh_graph()
                    self.timer = self.startTimer(1000)
                    refresh_btn.clicked.connect(self._refresh_graph)
                def timerEvent(self, event):
                    if self.running:
                        self._refresh_graph()
                def _refresh_graph(self):
                    info = fetch_info()
                    t = time.time()
                    def safe_get(d, k, default=0):
                        return d.get(k, default) if isinstance(d, dict) else 0
                    cpu = info.get("cpu_percent", 0)
                    mem = safe_get(info.get("memory", {}), "percent", 0)
                    disk_dict = info.get("disk_activity", {})
                    disk = safe_get(disk_dict, "read_bytes_per_sec", 0) + safe_get(disk_dict, "write_bytes_per_sec", 0)
                    net_dict = info.get("network_usage", {})
                    net = safe_get(net_dict, "bytes_sent_per_sec", 0) + safe_get(net_dict, "bytes_recv_per_sec", 0)
                    if not self.history["ticks"]:
                        self.history = {"cpu": [cpu], "memory": [mem], "disk": [disk], "network": [net], "ticks": [t]}
                    else:
                        self.history["cpu"].append(cpu)
                        self.history["memory"].append(mem)
                        self.history["disk"].append(disk)
                        self.history["network"].append(net)
                        self.history["ticks"].append(t)
                        for k in self.history:
                            if len(self.history[k]) > 60:
                                self.history[k].pop(0)
                    x = [tt - self.history["ticks"][0] for tt in self.history["ticks"]]
                    axs = self.axs
                    axs[0,0].clear(); axs[0,1].clear(); axs[1,0].clear(); axs[1,1].clear()
                    axs[0,0].plot(x, self.history["cpu"], color="#34A853"); axs[0,0].set_title("CPU %")
                    axs[0,1].plot(x, self.history["memory"], color="#4285F4"); axs[0,1].set_title("Memory %")
                    axs[1,0].plot(x, self.history["disk"], color="#FBBC05"); axs[1,0].set_title("Disk (B/s)")
                    axs[1,1].plot(x, self.history["network"], color="#EA4335"); axs[1,1].set_title("Network (B/s)")
                    for ax in axs.flat:
                        ax.set_xlim(left=max(0, x[-1]-60), right=x[-1]+1 if x else 60)
                        ax.grid(True, linestyle='--', alpha=0.5)
                    self.fig.tight_layout()
                    self.canvas.draw()
                def closeEvent(self, event):
                    self.running = False
                    if self.timer:
                        self.killTimer(self.timer)
                    event.accept()
            AgentGraphDialog(self).exec_()
        graph_btn.clicked.connect(show_agent_graphs)
        threading.Thread(target=update_output, daemon=True).start()
