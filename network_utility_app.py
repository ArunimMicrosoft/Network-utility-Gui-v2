# network_utility_app.py
# Main PyQt5 application class for Network Utility

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit, QTextEdit, QScrollArea, QFrame, QSplitter, QTabWidget, QDialog, QFileDialog, QMessageBox, QProgressBar, QInputDialog, QSizePolicy)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer, QEvent
from PyQt5.QtGui import QIcon, QFont
import subprocess, platform, requests, socket, os, sys, threading, tempfile, webbrowser, random, time, json
import datetime as dt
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
        from PyQt5.QtCore import Qt
        self.GOOGLE_BLUE = "#4285F4"
        self.GOOGLE_GREEN = "#34A853"
        self.GOOGLE_YELLOW = "#FBBC05"
        self.GOOGLE_RED = "#EA4335"
        self.GOOGLE_GREY = "#F8F9FA"
        self.GOOGLE_DARK = "#202124"
        btn_style = f"""
            QPushButton {{
                background-color: {self.GOOGLE_BLUE};
                color: #fff;
                border: none;
                border-radius: 10px;
                font-size: 15px;
                font-weight: 600;
                padding: 10px 0;
                margin-bottom: 8px;
                box-shadow: 0 2px 6px rgba(66,133,244,0.08);
            }}
            QPushButton:hover {{
                background-color: {self.GOOGLE_GREEN};
                color: #fff;
            }}
            QPushButton:pressed {{
                background-color: {self.GOOGLE_YELLOW};
                color: #222;
            }}
        """
        self.GOOGLE_BLUE = self.GOOGLE_BLUE
        self.GOOGLE_GREEN = self.GOOGLE_GREEN
        self.GOOGLE_YELLOW = self.GOOGLE_YELLOW
        self.GOOGLE_RED = self.GOOGLE_RED
        self.GOOGLE_GREY = self.GOOGLE_GREY
        self.GOOGLE_DARK = self.GOOGLE_DARK

        # Extra-compact Header (fixed height)
        header = QLabel("Network Utility")
        header.setFont(QFont("Google Sans", 15, QFont.Bold))
        header.setStyleSheet(f"color: {self.GOOGLE_BLUE}; background: {self.GOOGLE_GREY}; border-bottom: 2px solid {self.GOOGLE_BLUE}; padding: 6px 0 6px 0;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setFixedHeight(32)

        # Extra-compact Footer (fixed height)
        self.footer = QLabel("Network Utility | © Arunim Pandey | v1.5.3 (2025)")
        self.footer.setFont(QFont("Google Sans", 9, QFont.StyleItalic))
        self.footer.setStyleSheet(f"color: #fff; background: {self.GOOGLE_BLUE}; border-top: 2px solid {self.GOOGLE_BLUE}; padding: 6px 0 6px 0;")
        self.footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.footer.setFixedHeight(28)

        # Main layout
        main_widget = QWidget()
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.addWidget(header)

        # Splitter for left (buttons) and right (output)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setStyleSheet(f"background: {self.GOOGLE_GREY};")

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

        # Store references for ping graph embedding
        self._output_widget = output_widget
        self._output_layout = output_layout

        main_layout.addWidget(splitter)
        main_layout.addWidget(self.footer)
        self.setCentralWidget(main_widget)

    def _add_buttons(self, layout):
        # Button style
        self.GOOGLE_BLUE = "#4285F4"
        self.GOOGLE_GREEN = "#34A853"
        self.GOOGLE_YELLOW = "#FBBC05"
        self.GOOGLE_RED = "#EA4335"
        # Modern Google Material button style
        btn_style = f"""
            QPushButton {{
                background-color: {self.GOOGLE_BLUE};
                color: #fff;
                border: none;
                border-radius: 10px;
                font-size: 15px;
                font-weight: 600;
                padding: 10px 0;
                margin-bottom: 8px;
                box-shadow: 0 2px 6px rgba(66,133,244,0.08);
            }}
            QPushButton:hover {{
                background-color: {self.GOOGLE_GREEN};
                color: #fff;
            }}
            QPushButton:pressed {{
                background-color: {self.GOOGLE_YELLOW};
                color: #222;
            }}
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
            elif text == "🛑 Stop All Functions":
                btn.setStyleSheet(f"background: {self.GOOGLE_RED}; color: #fff; border-radius: 10px; font-weight: bold; font-size: 15px; padding: 10px 0; margin-bottom: 8px;")
            elif text == "🔄 Reset Output & Input":
                btn.setStyleSheet(f"background: {self.GOOGLE_GREY}; color: {self.GOOGLE_BLUE}; border-radius: 10px; font-weight: bold; font-size: 15px; padding: 10px 0; margin-bottom: 8px;")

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
        self.entry.setFont(QFont("Google Sans", 15))
        self.entry.setStyleSheet(f"background: #fff; color: {self.GOOGLE_DARK}; border: 2px solid {self.GOOGLE_BLUE}; border-radius: 8px; padding: 8px; margin-bottom: 4px;")
        layout.addWidget(self.entry)

    def _add_output_area(self, layout):
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas", 12))
        self.output.setStyleSheet(f"background: #fff; color: {self.GOOGLE_DARK}; border: 2px solid {self.GOOGLE_BLUE}; border-radius: 10px; padding: 10px; margin-top: 2px; box-shadow: 0 2px 12px rgba(66,133,244,0.07);")
        layout.addWidget(self.output, stretch=1)

    def _add_agent_ip_entry(self, layout):
        ip_layout = QHBoxLayout()
        label = QLabel("Agent IP:")
        label.setFont(QFont("Google Sans", 11))
        self.agent_ip_entry = QLineEdit("127.0.0.1")
        self.agent_ip_entry.setMaximumWidth(120)
        self.agent_ip_entry.setStyleSheet(f"background: #fff; color: {self.GOOGLE_DARK}; border: 2px solid {self.GOOGLE_GREEN}; border-radius: 8px; padding: 4px;")
        btn = QPushButton("Connect")
        btn.setStyleSheet(f"background: {self.GOOGLE_GREEN}; color: #fff; font-weight: bold; border-radius: 8px; padding: 8px 0; border: none;")
        btn.clicked.connect(self._connect_agent_ip)
        ip_layout.addWidget(label)
        ip_layout.addWidget(self.agent_ip_entry)
        ip_layout.addWidget(btn)
        ip_widget = QWidget()
        ip_widget.setLayout(ip_layout)
        layout.addWidget(ip_widget)

    def _clear_output(self):
        self.output.clear()

    def _connect_signals(self):
        # Stub for signal connections (implement as needed)
        pass

    # --- Feature Implementations ---
    def batch_test_dialog(self):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit, QPushButton
        dlg = QDialog(self)
        dlg.setWindowTitle("Batch Multi-Host Diagnostics")
        dlg.setMinimumWidth(420)
        layout = QVBoxLayout(dlg)
        # Header
        header = QLabel("Batch Multi-Host Diagnostics")
        header.setFont(QFont("Arial", 13, QFont.Bold))
        header.setStyleSheet(f"color: {self.GOOGLE_BLUE}; background: {self.GOOGLE_GREY}; padding: 6px 0 6px 0;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)
        # Input
        label = QLabel("Enter hosts/IPs (one per line):")
        label.setStyleSheet(f"color: {self.GOOGLE_BLUE}; font-weight: bold;")
        layout.addWidget(label)
        input_box = QTextEdit()
        input_box.setStyleSheet(f"background: #fff; color: #222; border: 2px solid {self.GOOGLE_BLUE}; border-radius: 8px; padding: 8px;")
        layout.addWidget(input_box)
        # Output
        output_box = QTextEdit()
        output_box.setReadOnly(True)
        output_box.setStyleSheet(f"background: #fff; color: #222; border: 2px solid {self.GOOGLE_GREEN}; border-radius: 8px; padding: 8px;")
        layout.addWidget(output_box)
        # Button
        run_btn = QPushButton("Run Diagnostics")
        run_btn.setStyleSheet(f"background: {self.GOOGLE_BLUE}; color: #fff; border-radius: 8px; font-weight: bold; font-size: 15px; padding: 10px 0;")
        layout.addWidget(run_btn)
        # Footer
        footer = QLabel("© Network Utility | Batch Diagnostics | Arunim Pandey")
        footer.setFont(QFont("Arial", 9, QFont.StyleItalic))
        footer.setStyleSheet(f"color: #fff; background: {self.GOOGLE_BLUE}; padding: 6px 0 6px 0;")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(footer)
        # ...existing code for logic...
        dlg.exec_()

    def snmp_discovery_dialog(self):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QTextEdit, QPushButton
        dlg = QDialog(self)
        dlg.setWindowTitle("SNMP Device Discovery")
        dlg.setMinimumWidth(420)
        layout = QVBoxLayout(dlg)
        # Header
        header = QLabel("SNMP Device Discovery")
        header.setFont(QFont("Arial", 13, QFont.Bold))
        header.setStyleSheet(f"color: {self.GOOGLE_BLUE}; background: {self.GOOGLE_GREY}; padding: 6px 0 6px 0;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)
        # Community
        comm_label = QLabel("Enter SNMP Community (default: public):")
        comm_label.setStyleSheet(f"color: {self.GOOGLE_BLUE}; font-weight: bold;")
        layout.addWidget(comm_label)
        comm_entry = QLineEdit("public")
        comm_entry.setStyleSheet(f"background: #fff; color: #222; border: 2px solid {self.GOOGLE_GREEN}; border-radius: 8px; padding: 6px;")
        layout.addWidget(comm_entry)
        # Subnet
        subnet_label = QLabel("Enter subnet (e.g. 192.168.1.0/24):")
        subnet_label.setStyleSheet(f"color: {self.GOOGLE_BLUE}; font-weight: bold;")
        layout.addWidget(subnet_label)
        subnet_entry = QLineEdit()
        subnet_entry.setStyleSheet(f"background: #fff; color: #222; border: 2px solid {self.GOOGLE_GREEN}; border-radius: 8px; padding: 6px;")
        layout.addWidget(subnet_entry)
        # Output
        output_box = QTextEdit()
        output_box.setReadOnly(True)
        output_box.setStyleSheet(f"background: #fff; color: #222; border: 2px solid {self.GOOGLE_BLUE}; border-radius: 8px; padding: 8px;")
        layout.addWidget(output_box)
        # Button
        scan_btn = QPushButton("Scan SNMP Devices")
        scan_btn.setStyleSheet(f"background: {self.GOOGLE_BLUE}; color: #fff; border-radius: 8px; font-weight: bold; font-size: 15px; padding: 10px 0;")
        layout.addWidget(scan_btn)
        # Footer
        footer = QLabel("© Network Utility | SNMP Discovery | Arunim Pandey")
        footer.setFont(QFont("Arial", 9, QFont.StyleItalic))
        footer.setStyleSheet(f"color: #fff; background: {self.GOOGLE_BLUE}; padding: 6px 0 6px 0;")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(footer)
        # ...existing code for logic...
        dlg.exec_()

    def wifi_analyzer_dialog(self):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit, QPushButton
        import subprocess
        dlg = QDialog(self)
        dlg.setWindowTitle("WiFi Analyzer")
        dlg.setMinimumWidth(420)
        layout = QVBoxLayout(dlg)
        # Header
        header = QLabel("WiFi Analyzer")
        header.setFont(QFont("Arial", 13, QFont.Bold))
        header.setStyleSheet(f"color: {self.GOOGLE_BLUE}; background: {self.GOOGLE_GREY}; padding: 6px 0 6px 0;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)
        # Label
        label = QLabel("WiFi Networks (Windows only):")
        label.setStyleSheet(f"color: {self.GOOGLE_BLUE}; font-weight: bold;")
        layout.addWidget(label)
        # Output
        output_box = QTextEdit()
        output_box.setReadOnly(True)
        output_box.setStyleSheet(f"background: #fff; color: #222; border: 2px solid {self.GOOGLE_GREEN}; border-radius: 8px; padding: 8px;")
        layout.addWidget(output_box)
        # Button
        scan_btn = QPushButton("Scan WiFi")
        scan_btn.setStyleSheet(f"background: {self.GOOGLE_BLUE}; color: #fff; border-radius: 8px; font-weight: bold; font-size: 15px; padding: 10px 0;")
        layout.addWidget(scan_btn)
        # Footer
        footer = QLabel("© Network Utility | WiFi Analyzer | Arunim Pandey")
        footer.setFont(QFont("Arial", 9, QFont.StyleItalic))
        footer.setStyleSheet(f"color: #fff; background: {self.GOOGLE_BLUE}; padding: 6px 0 6px 0;")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(footer)
        def scan_wifi_or_lan():
            output_box.clear()
            try:
                # Try WiFi scan (Windows)
                result = subprocess.check_output(["netsh", "wlan", "show", "networks", "mode=Bssid"], universal_newlines=True, stderr=subprocess.STDOUT, creationflags=SUBPROCESS_FLAGS)
                if "SSID" in result:
                    output_box.setPlainText("WiFi Networks Found:\n" + result)
                    return
                else:
                    output_box.append("No WiFi networks found. Analyzing LAN...")
            except Exception:
                output_box.append("WiFi scan not available. Analyzing LAN...")
            # Fallback: LAN analysis (industry standard)
            try:
                lan_info = []
                # Get local IP and interface info
                import socket
                hostname = socket.gethostname()
                local_ip = socket.gethostbyname(hostname)
                lan_info.append(f"Hostname: {hostname}\nLocal IP: {local_ip}")
                # Get all interfaces (Windows)
                if os.name == "nt":
                    ipconfig = subprocess.check_output(["ipconfig", "/all"], universal_newlines=True, stderr=subprocess.STDOUT, creationflags=SUBPROCESS_FLAGS)
                    lan_info.append("\n--- Interface Details (ipconfig /all) ---\n" + ipconfig)
                else:
                    ifconfig = subprocess.check_output(["ifconfig"], universal_newlines=True, stderr=subprocess.STDOUT)
                    lan_info.append("\n--- Interface Details (ifconfig) ---\n" + ifconfig)
                # Show ARP table
                try:
                    arp = subprocess.check_output(["arp", "-a"], universal_newlines=True, stderr=subprocess.STDOUT, creationflags=SUBPROCESS_FLAGS)
                    lan_info.append("\n--- ARP Table ---\n" + arp)
                except Exception:
                    pass
                output_box.setPlainText("\n".join(lan_info))
            except Exception as e:
                output_box.setPlainText(f"LAN analysis failed: {e}")
        scan_btn.clicked.connect(scan_wifi_or_lan)
        dlg.exec_()

    def show_technical_documentation(self):
        # Display witty, colorful SOP/documentation directly on the main app canvas
        sop_html = '''
        <div style="font-family:'Segoe UI',Arial,sans-serif; font-size:15px; color:#222;">
            <div style="font-size:22px; color:#4285F4; font-weight:bold; margin-bottom:8px;">Network Utility: The Swiss Army Knife for Your Network!</div>
            <div style="font-size:16px; color:#34A853; font-weight:bold; margin-top:10px;">Purpose</div>
            <div style="margin-bottom:8px;">Diagnose, monitor, and troubleshoot your network with style, speed, and a dash of Google-inspired flair. If you can break it, we can probably help you fix it!</div>
            <div style="font-size:16px; color:#FBBC05; font-weight:bold; margin-top:10px;">Who Should Use</div>
            <ul style="margin-top:0;">
                <li>IT pros, network wizards, and digital detectives</li>
                <li>Students, teachers, and the eternally curious</li>
                <li>Anyone who’s ever asked, “Why is my internet so slow?”</li>
            </ul>
            <div style="font-size:16px; color:#EA4335; font-weight:bold; margin-top:10px;">How to Use</div>
            <ol style="margin-top:0;">
                <li>Type an IP or domain in the search bar (or just click a button and hope for the best).</li>
                <li>Press any button on the left. Each one is a gateway to network enlightenment.</li>
                <li>Marvel as results, graphs, and maps appear—sometimes faster than your WiFi.</li>
                <li>For remote magic, deploy the agent and rule your network from afar.</li>
            </ol>
            <div style="font-size:16px; color:#4285F4; font-weight:bold; margin-top:10px;">App Features (In Glorious Detail)</div>
            <ul style="margin-top:0;">
                <li><b>Send Ping:</b> Pings a host and plots latency. Like sonar, but for nerds.</li>
                <li><b>Show Route Table:</b> Reveals your system’s secret routing map.</li>
                <li><b>Geo & ASN Lookup:</b> Tells you where an IP lives (and who owns it).</li>
                <li><b>Show Next Hops:</b> See the next stops on your packet’s journey.</li>
                <li><b>Advanced Packet Capture:</b> Sniffs packets like a digital bloodhound.</li>
                <li><b>Port Scan Capture:</b> Finds open doors (ports) on a host.</li>
                <li><b>Bandwidth Speed Test:</b> Measures your network’s need for speed.</li>
                <li><b>Start Ping Graph:</b> Live, scrolling ping graph—watch your latency dance!</li>
                <li><b>Divide Subnet:</b> Subnet calculator for the mathematically inclined.</li>
                <li><b>Test-NetConnection:</b> Checks if a port is open (no PowerShell required).</li>
                <li><b>Auto Network Health Report:</b> Generates a PDF report, complete with progress drama.</li>
                <li><b>Batch Diagnostics, SNMP, WiFi Analyzer, Network Map, Agent Support:</b> For the power user who wants it all.</li>
            </ul>
            <div style="font-size:16px; color:#34A853; font-weight:bold; margin-top:10px;">Technical Wizardry</div>
            <ul style="margin-top:0;">
                <li>All network magic runs in background threads—no freezing, no drama.</li>
                <li>Live output streams to the main canvas, so you’re always in the loop.</li>
                <li>Graphs and maps are plotted with matplotlib, updating in real time.</li>
                <li>Traceroute map: Each hop is labeled, geo-located, and shown in order. Missing data? We interpolate like pros.</li>
                <li>Remote agent lets you probe other machines (with their permission, of course).</li>
                <li>All subprocesses are silent—no popups, just results.</li>
                <li>Errors are caught and reported, not hidden under the rug.</li>
                <li>UI is styled with Google’s best colors and rounded corners for maximum zen.</li>
            </ul>
            <div style="font-size:16px; color:#FBBC05; font-weight:bold; margin-top:10px;">How Graphs Are Plotted</div>
            <ul style="margin-top:0;">
                <li><b>Ping Graph:</b> Real-time latency, scrolling like a stock ticker.</li>
                <li><b>Bandwidth Test:</b> Download/upload speeds as bars or lines.</li>
                <li><b>Agent Metrics:</b> CPU, memory, disk, and network in a live 2x2 grid.</li>
                <li><b>Traceroute Map:</b> Hops plotted on a world map, with numbers and details.</li>
            </ul>
            <div style="font-size:16px; color:#EA4335; font-weight:bold; margin-top:10px;">App Canvas & Output</div>
            <ul style="margin-top:0;">
                <li>All results, errors, and progress stream to the main output area in real time.</li>
                <li>Progress bars and witty status messages keep you informed (and entertained).</li>
                <li>Dialogs and popups match the app’s look—no ugly surprises.</li>
            </ul>
            <div style="font-size:13px; color:#888; margin-top:18px;">For more help, see the README or contact the author. Or just keep clicking buttons. That works too.</div>
        </div>
        '''
        self.output.setReadOnly(False)
        self.output.setHtml(sop_html)
        self.output.setReadOnly(True)

    # --- Feature Stubs (to avoid AttributeError) ---
    def send_ping(self):
        self._update_output("[Stub] Send Ping feature not yet implemented.")
    def show_route_table(self):
        self._update_output("[Stub] Show Route Table feature not yet implemented.")
    def show_geoasn(self):
        self._update_output("[Stub] Geo & ASN Lookup feature not yet implemented.")
    def show_next_hops(self):
        self._update_output("[Stub] Show Next Hops feature not yet implemented.")
    def advanced_packet_capture(self):
        self._update_output("[Stub] Advanced Packet Capture feature not yet implemented.")
    def port_scan_capture(self):
        self._update_output("[Stub] Port Scan Capture feature not yet implemented.")
    def bandwidth_speed_test(self):
        self._update_output("[Stub] Bandwidth Speed Test feature not yet implemented.")
    def toggle_ping_graph(self):
        self._update_output("[Stub] Start Ping Graph feature not yet implemented.")
    def divide_subnet(self):
        self._update_output("[Stub] Divide Subnet feature not yet implemented.")
    def run_test_netconnection(self):
        self._update_output("[Stub] Test-NetConnection (Port Check) feature not yet implemented.")
    def stop_all(self):
        self._update_output("[Stub] Stop All Functions feature not yet implemented.")
    def reset_canvas(self):
        self._update_output("[Stub] Reset Output & Input feature not yet implemented.")
    def generate_network_health_report(self):
        self._update_output("[Stub] Auto Network Health Report (PDF) feature not yet implemented.")
    def network_map_dialog(self):
        self._update_output("[Stub] Network Map Visualization feature not yet implemented.")
    def remote_agent_dialog(self):
        self._update_output("[Stub] Remote Agent/Probe Support feature not yet implemented.")
    def _connect_agent_ip(self):
        # Stub for agent IP connect button
        self._update_output("[Stub] Connect Agent IP feature not yet implemented.")
