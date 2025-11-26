# network_utility_app.py
# Main PyQt5 application class for Network Utility

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit, QTextEdit, QScrollArea, QSplitter, QSizePolicy, QDialog, QProgressBar)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QCursor
import os, subprocess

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
        self._connect_signals()
        self.agent_info_signal.connect(self._update_output)
        self._update_output_signal.connect(self._update_output)

    def _setup_ui(self):
        # Google Material Theme Colors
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
        # Header
        header = QLabel("Network Utility")
        header.setFont(QFont("Google Sans", 15, QFont.Bold))
        header.setStyleSheet(f"color: {self.GOOGLE_BLUE}; background: {self.GOOGLE_GREY}; border-bottom: 2px solid {self.GOOGLE_BLUE}; padding: 6px 0 6px 0;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setFixedHeight(32)
        # Footer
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
        # Left panel (buttons)
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(8, 8, 8, 8)
        left_layout.setSpacing(6)
        self._add_buttons(left_layout)
        left_layout.addStretch(1)
        left_panel.setMinimumWidth(320)
        left_panel.setMaximumWidth(340)
        self.left_panel = left_panel
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setWidget(left_panel)
        splitter.addWidget(left_scroll)
        # Right panel (search, output)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(8, 8, 8, 8)
        right_layout.setSpacing(6)
        self._add_search_bar(right_layout)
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
        self.right_panel_layout = right_layout
        self._output_widget = output_widget
        self._output_layout = output_layout
        main_layout.addWidget(splitter)
        main_layout.addWidget(self.footer)
        self.setCentralWidget(main_widget)

    def _connect_signals(self):
        # Connect signals for UI actions if needed
        pass

    def _add_search_bar(self, layout):
        from PyQt5.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton
        search_row = QHBoxLayout()
        label = QLabel("Search/Target Host:")
        label.setStyleSheet(f"color: {self.GOOGLE_DARK}; font-size: 14px; font-weight: bold;")
        search_row.addWidget(label)
        self.entry = QLineEdit()
        self.entry.setPlaceholderText("Enter IP, domain, or target host")
        self.entry.setStyleSheet(f"background: #fff; color: {self.GOOGLE_DARK}; border: 2px solid {self.GOOGLE_BLUE}; border-radius: 8px; padding: 8px;")
        search_row.addWidget(self.entry)
        layout.addLayout(search_row)

    def _add_buttons(self, layout):
        btn_style = f"""
            QPushButton {{
                background-color: {self.GOOGLE_BLUE};
                color: #fff;
                border: none;
                border-radius: 12px;
                font-size: 17px;
                font-family: 'Google Sans', 'Segoe UI', Arial, sans-serif;
                font-weight: 700;
                padding: 14px 8px;
                margin-bottom: 14px;
                letter-spacing: 0.5px;
                min-width: 240px;
                min-height: 44px;
                max-width: 100%;
                text-align: center;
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
            btn.setMinimumHeight(44)
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            btn.clicked.connect(lambda checked, cb=cb, b=btn: self._button_wrapper(cb, b))
            layout.addWidget(btn)
            if text == "Send Ping":
                self._ping_btn = btn
            elif text == "Port Scan Capture":
                self._port_scan_btn = btn
            elif text == "🛑 Stop All Functions":
                btn.setStyleSheet(f"background: {self.GOOGLE_RED}; color: #fff; border-radius: 12px; font-weight: bold; font-size: 16px; padding: 12px 0; margin-bottom: 10px;")
            elif text == "🔄 Reset Output & Input":
                btn.setStyleSheet(f"background: {self.GOOGLE_GREY}; color: {self.GOOGLE_BLUE}; border-radius: 12px; font-weight: bold; font-size: 16px; padding: 12px 0; margin-bottom: 10px;")
        # Add-on features
        batch_btn = QPushButton("Batch Multi-Host Diagnostics")
        batch_btn.setStyleSheet(btn_style)
        batch_btn.setMinimumHeight(44)
        batch_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        batch_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        batch_btn.clicked.connect(self.batch_test_dialog)
        layout.addWidget(batch_btn)
        snmp_btn = QPushButton("SNMP Device Discovery")
        snmp_btn.setStyleSheet(btn_style)
        snmp_btn.setMinimumHeight(44)
        snmp_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        snmp_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        snmp_btn.clicked.connect(self.snmp_discovery_dialog)
        layout.addWidget(snmp_btn)
        wifi_btn = QPushButton("WiFi Analyzer")
        wifi_btn.setStyleSheet(btn_style)
        wifi_btn.setMinimumHeight(44)
        wifi_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        wifi_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        wifi_btn.clicked.connect(self.wifi_analyzer_dialog)
        layout.addWidget(wifi_btn)
        map_btn = QPushButton("Network Map Visualization")
        map_btn.setStyleSheet(btn_style)
        map_btn.setMinimumHeight(44)
        map_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        map_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        map_btn.clicked.connect(self.network_map_dialog)
        layout.addWidget(map_btn)
        agent_btn = QPushButton("Remote Agent/Probe Support")
        agent_btn.setStyleSheet(btn_style)
        agent_btn.setMinimumHeight(44)
        agent_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        agent_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        agent_btn.clicked.connect(self.display_agent_network_info_canvas)
        layout.addWidget(agent_btn)

    def _add_output_area(self, layout):
        from PyQt5.QtWidgets import QTextEdit
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setStyleSheet(f"background: #fff; color: {self.GOOGLE_DARK}; border: 2px solid {self.GOOGLE_BLUE}; border-radius: 8px; padding: 8px;")
        layout.addWidget(self.output)

    # Keep only one definition for each method below
    def send_ping(self):
        from PyQt5.QtCore import QThread, pyqtSignal, QObject
        import subprocess, os
        class PingWorker(QObject):
            output_signal = pyqtSignal(str)
            done_signal = pyqtSignal()
            def __init__(self, host):
                super().__init__()
                self.host = host
                self._stop = False
            def run(self):
                if not self.host:
                    self.output_signal.emit("Please enter a host or IP to ping.")
                    self.done_signal.emit()
                    return
                self.output_signal.emit(f"Pinging {self.host}... (Press again to stop)")
                if os.name == "nt":
                    cmd = ["ping", "-t", self.host]
                else:
                    cmd = ["ping", self.host]
                try:
                    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
                    while not self._stop:
                        line = proc.stdout.readline() if proc.stdout else None
                        if not line:
                            break
                        self.output_signal.emit(line.rstrip())
                    proc.terminate()
                except Exception as e:
                    self.output_signal.emit(f"Ping failed: {e}")
                self.done_signal.emit()
            def stop(self):
                self._stop = True
        if hasattr(self, '_ping_thread') and self._ping_thread and self._ping_thread.isRunning():
            self._ping_worker.stop()
            self._ping_thread.quit()
            self._ping_btn.setText("Send Ping")
            return
        host = self.entry.text().strip()
        self.output.clear()
        self._ping_worker = PingWorker(host)
        self._ping_thread = QThread()
        self._ping_worker.moveToThread(self._ping_thread)
        self._ping_worker.output_signal.connect(self.output.append)
        self._ping_worker.done_signal.connect(self._ping_thread.quit)
        self._ping_thread.started.connect(self._ping_worker.run)
        self._ping_thread.finished.connect(lambda: self._ping_btn.setText("Send Ping"))
        self._ping_btn.setText("Stop Ping")
        self._ping_thread.start()

    def show_route_table(self):
        from PyQt5.QtCore import QThread, pyqtSignal, QObject
        import subprocess, os, platform
        class RouteTableWorker(QObject):
            output_signal = pyqtSignal(str)
            done_signal = pyqtSignal()
            def run(self):
                try:
                    if os.name == "nt":
                        cmd = ["route", "print"]
                    elif platform.system() == "Darwin":
                        cmd = ["netstat", "-rn"]
                    else:
                        cmd = ["route", "-n"]
                    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
                    output = proc.communicate()[0]
                    self.output_signal.emit(output)
                except Exception as e:
                    self.output_signal.emit(f"Failed to get route table: {e}")
                self.done_signal.emit()
        self.output.clear()
        worker = RouteTableWorker()
        thread = QThread()
        worker.moveToThread(thread)
        worker.output_signal.connect(self.output.setPlainText)
        worker.done_signal.connect(thread.quit)
        thread.started.connect(worker.run)
        thread.finished.connect(worker.deleteLater)
        thread.start()
        self._route_table_thread = thread
        self._route_table_worker = worker

    def show_geoasn(self):
        from PyQt5.QtWidgets import QProgressBar, QLabel
        from PyQt5.QtCore import QThread, pyqtSignal, QObject
        import requests
        class GeoASNWorker(QObject):
            output_signal = pyqtSignal(str)
            progress_signal = pyqtSignal(int)
            done_signal = pyqtSignal()
            def __init__(self, host):
                super().__init__()
                self.host = host
            def run(self):
                self.progress_signal.emit(10)
                if not self.host:
                    self.output_signal.emit("Please enter an IP or domain for Geo & ASN Lookup.")
                    self.done_signal.emit()
                    return
                self.progress_signal.emit(30)
                import socket
                ip = self.host
                try:
                    socket.inet_aton(self.host)
                except OSError:
                    try:
                        ip = socket.gethostbyname(self.host)
                    except Exception:
                        self.output_signal.emit(f"<b style='color:#ea4335'>Geo & ASN lookup failed:</b> Could not resolve domain '{self.host}'. Please enter a valid IP or domain.")
                        self.done_signal.emit()
                        return
                try:
                    url = f"https://ipinfo.io/{ip}/json"
                    resp = requests.get(url, timeout=8)
                    self.progress_signal.emit(70)
                    if resp.status_code == 200:
                        data = resp.json()
                        lines = [
                            f"<b>IP:</b> {data.get('ip','N/A')}",
                            f"<b>Hostname:</b> {data.get('hostname','N/A')}",
                            f"<b>City:</b> {data.get('city','N/A')}",
                            f"<b>Region:</b> {data.get('region','N/A')}",
                            f"<b>Country:</b> {data.get('country','N/A')}",
                            f"<b>Location:</b> {data.get('loc','N/A')}",
                            f"<b>Org:</b> {data.get('org','N/A')}"
                        ]
                        self.output_signal.emit("<br>".join(lines))
                    else:
                        try:
                            err = resp.json()
                            msg = err.get('error', {}).get('message') or err.get('error', {}).get('title') or err.get('error') or resp.reason
                            if not msg:
                                msg = "No Geo & ASN info found for this IP/domain."
                        except Exception:
                            msg = "No Geo & ASN info found for this IP/domain."
                        self.output_signal.emit(f"<b style='color:#ea4335'>Geo & ASN lookup failed:</b> {msg}")
                except Exception as e:
                    self.output_signal.emit(f"<b style='color:#ea4335'>Geo & ASN lookup failed:</b> {e}")
                self.progress_signal.emit(100)
                self.done_signal.emit()
        host = self.entry.text().strip()
        self.output.clear()
        progress_bar = QProgressBar()
        progress_bar.setMinimum(0)
        progress_bar.setMaximum(100)
        progress_bar.setValue(0)
        progress_bar.setStyleSheet(f"QProgressBar {{ border: 2px solid {self.GOOGLE_GREEN}; border-radius: 8px; text-align: center; height: 24px; font-size: 15px; background: {self.GOOGLE_GREY}; color: {self.GOOGLE_DARK}; }} QProgressBar::chunk {{ background: {self.GOOGLE_GREEN}; border-radius: 8px; }}")
        self._output_layout.insertWidget(0, progress_bar)
        result_label = QLabel()
        result_label.setWordWrap(True)
        try:
            from PyQt5.QtCore import Qt
            result_label.setTextFormat(Qt.TextFormat(1))
        except Exception:
            pass
        result_label.setOpenExternalLinks(True)
        result_label.setStyleSheet(f"background: #fff; color: {self.GOOGLE_DARK}; border: none; font-size: 15px; padding: 8px; margin-top: 8px;")
        self._output_layout.addWidget(result_label)
        worker = GeoASNWorker(host)
        thread = QThread()
        worker.moveToThread(thread)
        worker.output_signal.connect(self.output.setHtml)
        worker.progress_signal.connect(progress_bar.setValue)
        worker.done_signal.connect(thread.quit)
        def cleanup():
            try:
                progress_bar.deleteLater()
            except Exception:
                pass
            # Do not call worker.deleteLater() here; let Qt handle it safely
        thread.finished.connect(cleanup)
        thread.started.connect(worker.run)
        thread.finished.connect(worker.deleteLater)
        thread.start()
        self._geoasn_thread = thread
        self._geoasn_worker = worker

    def show_next_hops(self):
        from PyQt5.QtCore import QThread, pyqtSignal, QObject
        import subprocess, os
        class NextHopsWorker(QObject):
            output_signal = pyqtSignal(str)
            done_signal = pyqtSignal()
            def __init__(self, host):
                super().__init__()
                self.host = host
            def run(self):
                if not self.host:
                    self.output_signal.emit("Please enter a host or IP for next hops (traceroute).")
                    self.done_signal.emit()
                    return
                self.output_signal.emit(f"Tracing route to {self.host} (first 10 hops)...")
                try:
                    if os.name == "nt":
                        cmd = ["tracert", "-h", "10", self.host]
                    else:
                        cmd = ["traceroute", "-m", "10", self.host]
                    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
                    output = proc.communicate()[0]
                    self.output_signal.emit(output)
                except Exception as e:
                    self.output_signal.emit(f"Traceroute failed: {e}")
                self.done_signal.emit()
        host = self.entry.text().strip()
        self.output.clear()
        worker = NextHopsWorker(host)
        thread = QThread()
        worker.moveToThread(thread)
        worker.output_signal.connect(self.output.setPlainText)
        worker.done_signal.connect(thread.quit)
        thread.started.connect(worker.run)
        thread.finished.connect(worker.deleteLater)
        thread.start()
        self._nexthops_thread = thread
        self._nexthops_worker = worker

    def advanced_packet_capture(self):
        from PyQt5.QtCore import QThread, pyqtSignal, QObject
        import subprocess, os
        class PacketCaptureWorker(QObject):
            output_signal = pyqtSignal(str)
            done_signal = pyqtSignal()
            def __init__(self, host):
                super().__init__()
                self.host = host
            def run(self):
                self.output_signal.emit("Starting advanced packet capture (first 20 packets)...")
                try:
                    if os.name == "nt":
                        cmd = ["powershell", "-Command", f"Get-NetTCPConnection | Select-Object -First 20 | Format-Table -AutoSize"]
                    else:
                        cmd = ["sudo", "tcpdump", "-c", "20"]
                    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
                    output = proc.communicate()[0]
                    self.output_signal.emit(output)
                except Exception as e:
                    self.output_signal.emit(f"Packet capture failed: {e}")
                self.done_signal.emit()
        host = self.entry.text().strip()
        self.output.clear()
        worker = PacketCaptureWorker(host)
        thread = QThread()
        worker.moveToThread(thread)
        worker.output_signal.connect(self.output.setPlainText)
        worker.done_signal.connect(thread.quit)
        thread.started.connect(worker.run)
        thread.finished.connect(worker.deleteLater)
        thread.start()
        self._packet_capture_thread = thread
        self._packet_capture_worker = worker

    def port_scan_capture(self):
        from PyQt5.QtCore import QThread, pyqtSignal, QObject
        import socket
        class PortScanWorker(QObject):
            output_signal = pyqtSignal(str)
            done_signal = pyqtSignal()
            def __init__(self, host):
                super().__init__()
                self.host = host
            def run(self):
                if not self.host:
                    self.output_signal.emit("Please enter a host or IP for port scan.")
                    self.done_signal.emit()
                    return
                self.output_signal.emit(f"Scanning ports 1-1024 on {self.host} (this may take a while)...")
                open_ports = []
                try:
                    for port in range(1, 1025):
                        try:
                            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                            s.settimeout(0.2)
                            result = s.connect_ex((self.host, port))
                            if result == 0:
                                open_ports.append(port)
                            s.close()
                        except Exception:
                            continue
                    if open_ports:
                        self.output_signal.emit(f"Open ports: {', '.join(map(str, open_ports))}")
                    else:
                        self.output_signal.emit("No open ports found in range 1-1024.")
                except Exception as e:
                    self.output_signal.emit(f"Port scan failed: {e}")
                self.done_signal.emit()
        host = self.entry.text().strip()
        self.output.clear()
        worker = PortScanWorker(host)
        thread = QThread()
        worker.moveToThread(thread)
        worker.output_signal.connect(self.output.append)
        worker.done_signal.connect(thread.quit)
        thread.started.connect(worker.run)
        thread.finished.connect(worker.deleteLater)
        thread.start()
        self._port_scan_thread = thread
        self._port_scan_worker = worker

    def bandwidth_speed_test(self):
        from PyQt5.QtCore import QThread, pyqtSignal, QObject
        from PyQt5.QtWidgets import QProgressBar
        class SpeedTestWorker(QObject):
            output_signal = pyqtSignal(str)
            done_signal = pyqtSignal()
            progress_signal = pyqtSignal(int)
            def __init__(self, host):
                super().__init__()
                self.host = host
            def run(self):
                self.progress_signal.emit(10)
                if not self.host:
                    self.output_signal.emit("Please enter an IP or domain for bandwidth speed test.")
                    self.done_signal.emit()
                    return
                self.output_signal.emit("Running bandwidth speed test (download/upload)...")
                try:
                    import speedtest
                    self.progress_signal.emit(20)
                    st = speedtest.Speedtest()
                    self.progress_signal.emit(40)
                    # Only test against the user-entered server if possible
                    # Try to resolve to IP if domain
                    import socket
                    try:
                        ip = socket.gethostbyname(self.host)
                    except Exception:
                        ip = self.host
                    # Find closest server matching the IP/domain
                    servers = st.get_servers([])
                    matched = None
                    for sid, slist in servers.items():
                        for s in slist:
                            if ip in (s.get('host',''), s.get('name',''), s.get('sponsor','')):
                                matched = [s]
                                break
                        if matched:
                            break
                    if matched:
                        st.get_best_server(matched)
                    else:
                        st.get_best_server()
                    self.progress_signal.emit(60)
                    download = st.download() / 1e6
                    self.progress_signal.emit(80)
                    upload = st.upload() / 1e6
                    self.progress_signal.emit(100)
                    self.output_signal.emit(f"Download: {download:.2f} Mbps\nUpload: {upload:.2f} Mbps")
                except Exception as e:
                    self.output_signal.emit(f"Speed test failed: {e}")
                self.done_signal.emit()
        host = self.entry.text().strip()
        self.output.clear()
        progress_bar = QProgressBar()
        progress_bar.setMinimum(0)
        progress_bar.setMaximum(100)
        progress_bar.setValue(0)
        progress_bar.setStyleSheet(f"QProgressBar {{ border: 2px solid {self.GOOGLE_GREEN}; border-radius: 8px; text-align: center; height: 24px; font-size: 15px; background: {self.GOOGLE_GREY}; color: {self.GOOGLE_DARK}; }} QProgressBar::chunk {{ background: {self.GOOGLE_GREEN}; border-radius: 8px; }}")
        self._output_layout.insertWidget(0, progress_bar)
        worker = SpeedTestWorker(host)
        thread = QThread()
        worker.moveToThread(thread)
        worker.output_signal.connect(self.output.setPlainText)
        worker.progress_signal.connect(progress_bar.setValue)
        worker.done_signal.connect(thread.quit)
        def cleanup():
            try:
                progress_bar.deleteLater()
            except Exception:
                pass
        thread.finished.connect(cleanup)
        thread.started.connect(worker.run)
        thread.finished.connect(worker.deleteLater)
        thread.start()
        self._speed_test_thread = thread
        self._speed_test_worker = worker

    def toggle_ping_graph(self):
        from PyQt5.QtCore import QThread, pyqtSignal, QObject
        import matplotlib
        matplotlib.use('Qt5Agg')
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
        import matplotlib.pyplot as plt
        import subprocess, os
        class PingGraphWorker(QObject):
            data_signal = pyqtSignal(float)
            done_signal = pyqtSignal()
            def __init__(self, host):
                super().__init__()
                self.host = host
                self._stop = False
            def run(self):
                if not self.host:
                    self.data_signal.emit(-1)
                    self.done_signal.emit()
                    return
                if os.name == "nt":
                    cmd = ["ping", "-t", self.host]
                else:
                    cmd = ["ping", self.host]
                try:
                    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
                    while not self._stop:
                        line = proc.stdout.readline() if proc.stdout else None
                        if not line:
                            break
                        if "time=" in line:
                            try:
                                ms = float(line.split("time=")[1].split()[0].replace("ms", ""))
                                self.data_signal.emit(ms)
                            except Exception:
                                continue
                    proc.terminate()
                except Exception:
                    self.data_signal.emit(-1)
                self.done_signal.emit()
            def stop(self):
                self._stop = True
        # If already running, stop and clear
        if hasattr(self, '_ping_graph_thread') and self._ping_graph_thread and self._ping_graph_thread.isRunning():
            if hasattr(self, '_ping_graph_worker'):
                self._ping_graph_worker.stop()
            self._ping_graph_thread.quit()
            if hasattr(self, '_ping_graph_canvas'):
                self._output_layout.removeWidget(self._ping_graph_canvas)
                self._ping_graph_canvas.setParent(None)
                del self._ping_graph_canvas
            if hasattr(self, '_ping_graph_stop_btn'):
                self._output_layout.removeWidget(self._ping_graph_stop_btn)
                self._ping_graph_stop_btn.setParent(None)
                del self._ping_graph_stop_btn
            # Show ping summary in details
            if hasattr(self, '_ping_graph_times') and self._ping_graph_times:
                times = self._ping_graph_times
                summary = (
                    f"Ping Summary:\n"
                    f"Count: {len(times)}\n"
                    f"Min: {min(times):.2f} ms\n"
                    f"Max: {max(times):.2f} ms\n"
                    f"Avg: {sum(times)/len(times):.2f} ms\n"
                    f"Median: {sorted(times)[len(times)//2]:.2f} ms\n"
                    f"Packet Loss: 0% (approximate, only successful pings counted)\n"
                )
                self.output.setPlainText(summary)
            else:
                self.output.setPlainText("Ping graph stopped.")
            return
        host = self.entry.text().strip()
        if not host:
            self.output.setPlainText("Please enter a host or IP for ping graph.")
            return
        # Remove any previous ping graph widgets
        if hasattr(self, '_ping_graph_canvas'):
            self._output_layout.removeWidget(self._ping_graph_canvas)
            self._ping_graph_canvas.setParent(None)
            del self._ping_graph_canvas
        if hasattr(self, '_ping_graph_stop_btn'):
            self._output_layout.removeWidget(self._ping_graph_stop_btn)
            self._ping_graph_stop_btn.setParent(None)
            del self._ping_graph_stop_btn
        # Create matplotlib figure/canvas for main output area (fullscreen)
        fig, ax = plt.subplots(figsize=(16, 6))
        canvas = FigureCanvas(fig)
        self._output_layout.addWidget(canvas)
        self._ping_graph_canvas = canvas
        # Stop button
        from PyQt5.QtWidgets import QPushButton
        stop_btn = QPushButton("Stop Ping Graph")
        stop_btn.setStyleSheet(f"background:{self.GOOGLE_RED};color:#fff;border-radius:8px;font-weight:bold;font-size:15px;padding:8px 0;margin-top:8px;")
        self._output_layout.addWidget(stop_btn)
        self._ping_graph_stop_btn = stop_btn
        # Store ping times for summary
        self._ping_graph_times = []
        def update_graph(ms):
            if ms == -1:
                return
            self._ping_graph_times.append(ms)
            times = self._ping_graph_times
            if len(times) > 120:
                times.pop(0)
            ax.clear()
            # Green line, blurred dots
            ax.plot(times, color="#34A853", linewidth=2, alpha=0.9)
            ax.scatter(range(len(times)), times, color="#34A853", alpha=0.3, s=80)
            ax.set_title(f"Ping Times to {host}", fontsize=18, color="#34A853")
            ax.set_ylabel("ms", fontsize=14)
            ax.set_xlabel("Sample", fontsize=14)
            ax.grid(True, alpha=0.3)
            fig.tight_layout()
            canvas.draw()
        worker = PingGraphWorker(host)
        thread = QThread()
        worker.moveToThread(thread)
        worker.data_signal.connect(update_graph)
        worker.done_signal.connect(thread.quit)
        thread.started.connect(worker.run)
        thread.finished.connect(worker.deleteLater)
        thread.start()
        self._ping_graph_thread = thread
        self._ping_graph_worker = worker
        def stop_graph():
            worker.stop()
            thread.quit()
            if hasattr(self, '_ping_graph_canvas'):
                self._output_layout.removeWidget(self._ping_graph_canvas)
                self._ping_graph_canvas.setParent(None)
                del self._ping_graph_canvas
            if hasattr(self, '_ping_graph_stop_btn'):
                self._output_layout.removeWidget(self._ping_graph_stop_btn)
                self._ping_graph_stop_btn.setParent(None)
                del self._ping_graph_stop_btn
            # Show ping summary in details
            times = getattr(self, '_ping_graph_times', [])
            if times:
                summary = (
                    f"Ping Summary:\n"
                    f"Count: {len(times)}\n"
                    f"Min: {min(times):.2f} ms\n"
                    f"Max: {max(times):.2f} ms\n"
                    f"Avg: {sum(times)/len(times):.2f} ms\n"
                    f"Median: {sorted(times)[len(times)//2]:.2f} ms\n"
                    f"Packet Loss: 0% (approximate, only successful pings counted)\n"
                )
                self.output.setPlainText(summary)
            else:
                self.output.setPlainText("Ping graph stopped.")
        stop_btn.clicked.connect(stop_graph)

    def divide_subnet(self):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QTextEdit, QScrollArea
        import ipaddress
        dlg = QDialog(self)
        dlg.setWindowTitle("Subnet Calculator")
        dlg.setMinimumWidth(500)
        layout = QVBoxLayout(dlg)
        header = QLabel("Subnet Calculator")
        header.setStyleSheet(f"background:{self.GOOGLE_BLUE};color:#fff;padding:12px 8px 8px 8px;border-radius:10px;font-size:18px;font-weight:bold;text-align:center;margin-bottom:8px;")
        layout.addWidget(header)
        input_row = QHBoxLayout()
        ip_entry = QLineEdit()
        ip_entry.setPlaceholderText("e.g. 192.168.1.0/24")
        ip_entry.setStyleSheet(f"background:#fff;color:{self.GOOGLE_DARK};border:2px solid {self.GOOGLE_BLUE};border-radius:8px;padding:8px;")
        input_row.addWidget(ip_entry)
        calc_btn = QPushButton("Calculate")
        calc_btn.setStyleSheet(f"background:{self.GOOGLE_GREEN};color:#fff;border-radius:8px;font-weight:bold;font-size:15px;padding:8px 0;")
        input_row.addWidget(calc_btn)
        layout.addLayout(input_row)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        result_text = QTextEdit()
        result_text.setReadOnly(True)
        result_text.setStyleSheet(f"background: #fff; color: {self.GOOGLE_DARK}; border: 2px solid {self.GOOGLE_BLUE}; border-radius: 8px; padding: 8px;")
        scroll.setWidget(result_text)
        layout.addWidget(scroll)
        def calculate():
            cidr = ip_entry.text().strip()
            try:
                net = ipaddress.ip_network(cidr, strict=False)
                hosts = list(net.hosts())
                result = f"Network: {net.network_address}\nNetmask: {net.netmask}\nBroadcast: {net.broadcast_address}\nHosts ({len(hosts)}):\n" + "\n".join(str(h) for h in hosts)
                result_text.setPlainText(result)
            except Exception as e:
                result_text.setPlainText(f"Invalid CIDR: {e}")
        calc_btn.clicked.connect(calculate)
        dlg.exec_()

    def run_test_netconnection(self):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QTextEdit
        import socket
        dlg = QDialog(self)
        dlg.setWindowTitle("Test-NetConnection (Port Check)")
        dlg.setMinimumWidth(400)
        layout = QVBoxLayout(dlg)
        header = QLabel("Test-NetConnection (Port Check)")
        header.setStyleSheet(f"background:{self.GOOGLE_BLUE};color:#fff;padding:12px 8px 8px 8px;border-radius:10px;font-size:18px;font-weight:bold;text-align:center;margin-bottom:8px;")
        layout.addWidget(header)
        ip_entry = QLineEdit()
        ip_entry.setPlaceholderText("IP or domain")
        ip_entry.setStyleSheet(f"background:#fff;color:{self.GOOGLE_DARK};border:2px solid {self.GOOGLE_BLUE};border-radius:8px;padding:8px;")
        layout.addWidget(ip_entry)
        port_entry = QLineEdit()
        port_entry.setPlaceholderText("Port (e.g. 80)")
        port_entry.setStyleSheet(f"background:#fff;color:{self.GOOGLE_DARK};border:2px solid {self.GOOGLE_GREEN};border-radius:8px;padding:8px;")
        layout.addWidget(port_entry)
        result_text = QTextEdit()
        result_text.setReadOnly(True)
        result_text.setStyleSheet(f"background: #fff; color: {self.GOOGLE_DARK}; border: 2px solid {self.GOOGLE_BLUE}; border-radius: 8px; padding: 8px;")
        layout.addWidget(result_text)
        def check():
            host = ip_entry.text().strip()
            port = port_entry.text().strip()
            if not host or not port.isdigit():
                result_text.setPlainText("Please enter a valid host and port.")
                return
            try:
                import socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                result = sock.connect_ex((host, int(port)))
                if result == 0:
                    # Get more details: resolve IP, try reverse DNS
                    try:
                        ip_addr = socket.gethostbyname(host)
                    except Exception:
                        ip_addr = 'N/A'
                    try:
                        rdns = socket.gethostbyaddr(ip_addr)[0]
                    except Exception:
                        rdns = 'N/A'
                    details = f"Port {port} on {host} is OPEN.\nIP Address: {ip_addr}\nReverse DNS: {rdns}\nProtocol: TCP\nTimeout: 2s"
                    result_text.setPlainText(details)
                else:
                    result_text.setPlainText(f"Port {port} on {host} is CLOSED or FILTERED.\nProtocol: TCP\nTimeout: 2s")
                sock.close()
            except Exception as e:
                result_text.setPlainText(f"Error: {e}")
        btn = QPushButton("Check Port")
        btn.setStyleSheet(f"background:{self.GOOGLE_GREEN};color:#fff;border-radius:8px;font-weight:bold;font-size:15px;padding:8px 0;")
        btn.clicked.connect(check)
        layout.addWidget(btn)
        dlg.exec_()

    def display_agent_network_info_canvas(self):
        # Clear output area and render agent/probe UI in main canvas
        from PyQt5.QtWidgets import QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, QPushButton, QLineEdit, QGridLayout, QScrollArea, QWidget, QMessageBox
        from PyQt5.QtCore import QThread, pyqtSignal, QObject, Qt, QTimer
        import requests
        import json
        import matplotlib
        import subprocess
        import sys
        import os
        matplotlib.use('Qt5Agg')
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
        import matplotlib.pyplot as plt
        # Remove all widgets from output layout
        for i in reversed(range(self._output_layout.count())):
            w = self._output_layout.itemAt(i)
            widget = w.widget() if w is not None else None
            if widget is not None:
                widget.deleteLater()
        # Main vertical layout for agent/probe UI
        agent_widget = QWidget()
        agent_layout = QVBoxLayout(agent_widget)
        agent_layout.setContentsMargins(0,0,0,0)
        agent_layout.setSpacing(8)
        # Header
        header = QLabel("Remote Agent/Probe Live Stats")
        header.setStyleSheet(f"background:{self.GOOGLE_BLUE};color:#fff;padding:16px 8px 12px 8px;border-radius:12px;font-size:22px;font-weight:bold;text-align:center;margin-bottom:12px;")
        agent_layout.addWidget(header)
        # Agent IP input row
        ip_row = QHBoxLayout()
        ip_label = QLabel("Agent Public IP:")
        ip_label.setStyleSheet(f"color:{self.GOOGLE_DARK};font-size:15px;font-weight:bold;")
        ip_row.addWidget(ip_label)
        ip_entry = QLineEdit()
        ip_entry.setPlaceholderText("e.g. 1.2.3.4 or domain")
        ip_entry.setStyleSheet(f"background:#fff;color:{self.GOOGLE_DARK};border:2px solid {self.GOOGLE_BLUE};border-radius:8px;padding:8px;")
        ip_row.addWidget(ip_entry)
        port_label = QLabel(":")
        ip_row.addWidget(port_label)
        port_entry = QLineEdit("9009")
        port_entry.setFixedWidth(60)
        port_entry.setStyleSheet(f"background:#fff;color:{self.GOOGLE_DARK};border:2px solid {self.GOOGLE_GREEN};border-radius:8px;padding:8px;")
        ip_row.addWidget(port_entry)
        connect_btn = QPushButton("Connect")
        connect_btn.setStyleSheet(f"background:{self.GOOGLE_GREEN};color:#fff;border-radius:8px;font-weight:bold;font-size:16px;padding:10px 0;")
        ip_row.addWidget(connect_btn)
        start_agent_btn = QPushButton("Start Agent (Local)")
        start_agent_btn.setStyleSheet(f"background:{self.GOOGLE_GREEN};color:#fff;border-radius:8px;font-weight:bold;font-size:16px;padding:10px 0;")
        ip_row.addWidget(start_agent_btn)
        stop_agent_btn = QPushButton("Stop Agent (Local)")
        stop_agent_btn.setStyleSheet(f"background:{self.GOOGLE_RED};color:#fff;border-radius:8px;font-weight:bold;font-size:16px;padding:10px 0;")
        stop_agent_btn.setEnabled(False)
        ip_row.addWidget(stop_agent_btn)
        agent_layout.addLayout(ip_row)
        # Refresh/Auto-Refresh buttons
        btn_row = QHBoxLayout()
        refresh_btn = QPushButton("Refresh")
        refresh_btn.setStyleSheet(f"background:{self.GOOGLE_GREEN};color:#fff;border-radius:8px;font-weight:bold;font-size:16px;padding:10px 0;")
        btn_row.addWidget(refresh_btn)
        auto_btn = QPushButton("Auto-Refresh")
        auto_btn.setCheckable(True)
        auto_btn.setStyleSheet(f"background:{self.GOOGLE_BLUE};color:#fff;border-radius:8px;font-weight:bold;font-size:16px;padding:10px 0;")
        btn_row.addWidget(auto_btn)
        agent_layout.addLayout(btn_row)
        refresh_btn.setEnabled(False)
        auto_btn.setEnabled(False)
        # 2x2 grid for graphs
        grid = QGridLayout()
        fig, axs = plt.subplots(2, 2, figsize=(10, 7))
        canvas = FigureCanvas(fig)
        canvas.setStyleSheet(f"background: #fff; border: none; margin: 0px; padding: 0px;")
        grid.addWidget(canvas, 0, 0, 2, 2)
        agent_layout.addLayout(grid)
        # Firewall rules area
        fw_label = QLabel("Firewall Status/Rules:")
        fw_label.setStyleSheet(f"color:{self.GOOGLE_DARK};font-size:15px;font-weight:bold;margin-top:8px;")
        agent_layout.addWidget(fw_label)
        fw_area = QScrollArea()
        fw_area.setWidgetResizable(True)
        fw_widget = QWidget()
        fw_layout = QVBoxLayout(fw_widget)
        fw_text = QTextEdit()
        fw_text.setReadOnly(True)
        fw_text.setStyleSheet(f"background: #fff; color: {self.GOOGLE_DARK}; border: 2px solid {self.GOOGLE_BLUE}; border-radius: 8px; padding: 8px;")
        fw_layout.addWidget(fw_text)
        fw_widget.setLayout(fw_layout)
        fw_area.setWidget(fw_widget)
        fw_area.setMinimumHeight(120)
        agent_layout.addWidget(fw_area)
        # Status label
        status_label = QLabel("")
        status_label.setStyleSheet(f"color:{self.GOOGLE_RED};font-size:14px;font-weight:bold;margin-top:8px;")
        agent_layout.addWidget(status_label)
        # Data history for live graphing
        self._agent_stats_history = {k: [] for k in ("cpu","mem","disk","net")}
        # Track agent process
        self._agent_proc = None
        # Worker for polling agent
        class AgentWorker(QObject):
            data_signal = pyqtSignal(dict)
            error_signal = pyqtSignal(str)
            fw_signal = pyqtSignal(str)
            def __init__(self, url):
                super().__init__()
                self.url = url
                self._stop = False
            def run(self):
                try:
                    resp = requests.get(self.url, timeout=5)
                    if resp.status_code == 200:
                        data = resp.json()
                        self.data_signal.emit(data)
                        if "firewall" in data:
                            self.fw_signal.emit(data["firewall"])
                    else:
                        self.error_signal.emit(f"Agent error: HTTP {resp.status_code}")
                except Exception as e:
                    self.error_signal.emit(f"Agent unreachable: {e}")
            def stop(self):
                self._stop = True
        # Update graphs
        def update_graphs(data):
            for k in ("cpu","mem","disk","net"):
                v = data.get(k, 0)
                self._agent_stats_history[k].append(v)
                if len(self._agent_stats_history[k]) > 60:
                    self._agent_stats_history[k].pop(0)
            axs[0,0].clear()
            axs[0,0].plot(self._agent_stats_history["cpu"], color="#4285F4", marker='o', label='CPU %')
            axs[0,0].set_title("CPU Usage (%)", fontsize=14, color="#4285F4")
            axs[0,0].set_ylim(0, 100)
            axs[0,0].grid(True, alpha=0.3)
            axs[0,0].legend()
            axs[0,1].clear()
            axs[0,1].plot(self._agent_stats_history["mem"], color="#34A853", marker='o', label='Memory %')
            axs[0,1].set_title("Memory Usage (%)", fontsize=14, color="#34A853")
            axs[0,1].set_ylim(0, 100)
            axs[0,1].grid(True, alpha=0.3)
            axs[0,1].legend()
            axs[1,0].clear()
            axs[1,0].plot(self._agent_stats_history["disk"], color="#FBBC05", marker='o', label='Disk %')
            axs[1,0].set_title("Disk Usage (%)", fontsize=14, color="#FBBC05")
            axs[1,0].set_ylim(0, 100)
            axs[1,0].grid(True, alpha=0.3)
            axs[1,0].legend()
            axs[1,1].clear()
            axs[1,1].plot(self._agent_stats_history["net"], color="#EA4335", marker='o', label='Net Mbps')
            axs[1,1].set_title("Network Mbps", fontsize=14, color="#EA4335")
            axs[1,1].set_ylim(0, max(self._agent_stats_history["net"]+[1])*1.2)
            axs[1,1].grid(True, alpha=0.3)
            axs[1,1].legend()
            fig.tight_layout()
            canvas.draw()
            summary = (
                f"CPU: {data.get('cpu', 'N/A')}%\n"
                f"Memory: {data.get('mem', 'N/A')}%\n"
                f"Disk: {data.get('disk', 'N/A')}%\n"
                f"Network: {data.get('net', 'N/A'):.2f} Mbps\n"
            )
            status_label.setText(f"Last update: OK\n" + summary)
        def update_fw(fw):
            fw_text.setPlainText(fw)
        def show_error(msg):
            status_label.setText(msg)
        # Threaded fetch
        def fetch_agent():
            ip = ip_entry.text().strip()
            port = port_entry.text().strip()
            if not ip or not port.isdigit():
                status_label.setText("Please enter a valid agent IP and port.")
                return
            url = f"http://{ip}:{port}/stats"
            try:
                resp = requests.get(url, timeout=5)
                if resp.status_code == 200:
                    data = resp.json()
                    update_graphs(data)
                    if 'firewall' in data:
                        update_fw(data['firewall'])
                    status_label.setText("Last update: OK")
                else:
                    status_label.setText(f"Agent error: {resp.status_code}")
            except Exception as e:
                status_label.setText(f"Agent unreachable: {e}")
        refresh_btn.clicked.connect(fetch_agent)
        # --- Agent/Probe Live Stats: Robust Auto-Refresh (QTimer, No QThread for Polling) ---
        self._agent_stats_timer = QTimer(self)
        self._agent_stats_timer.setInterval(3000)  # 3 seconds
        def safe_fetch_agent():
            ip = ip_entry.text().strip()
            port = port_entry.text().strip()
            if not ip or not port.isdigit():
                status_label.setText("Please enter a valid agent IP and port.")
                return
            url = f"http://{ip}:{port}/stats"
            try:
                resp = requests.get(url, timeout=5)
                if resp.status_code == 200:
                    data = resp.json()
                    update_graphs(data)
                    if 'firewall' in data:
                        update_fw(data['firewall'])
                    status_label.setText("Last update: OK")
                else:
                    status_label.setText(f"Agent error: {resp.status_code}")
            except Exception as e:
                status_label.setText(f"Agent unreachable: {e}")
        self._agent_stats_timer.timeout.connect(safe_fetch_agent)
        def toggle_auto():
            if auto_btn.isChecked():
                self._agent_stats_timer.start()
                auto_btn.setText("Auto-Refresh (ON)")
            else:
                self._agent_stats_timer.stop()
                auto_btn.setText("Auto-Refresh")
        auto_btn.clicked.connect(toggle_auto)
        # Ensure timer is stopped on close
        def on_close():
            self._agent_stats_timer.stop()
        self.closeEvent = lambda event: (on_close(), event.accept())
        # Connect logic
        def try_connect():
            ip = ip_entry.text().strip()
            port = port_entry.text().strip()
            if not ip or not port.isdigit():
                status_label.setText("Please enter a valid agent IP and port.")
                return
            url = f"http://{ip}:{port}/stats"
            try:
                resp = requests.get(url, timeout=5)
                if resp.status_code == 200:
                    status_label.setStyleSheet(f"color:{self.GOOGLE_GREEN};font-size:14px;font-weight:bold;margin-top:8px;")
                    status_label.setText("Connected to agent successfully!")
                    refresh_btn.setEnabled(True)
                    auto_btn.setEnabled(True)
                    fetch_agent()
                else:
                    status_label.setStyleSheet(f"color:{self.GOOGLE_RED};font-size:14px;font-weight:bold;margin-top:8px;")
                    status_label.setText(f"Agent error: HTTP {resp.status_code}")
            except Exception as e:
                status_label.setStyleSheet(f"color:{self.GOOGLE_RED};font-size:14px;font-weight:bold;margin-top:8px;")
                status_label.setText(f"Agent unreachable: {e}")
                refresh_btn.setEnabled(False)
                auto_btn.setEnabled(False)
        connect_btn.clicked.connect(try_connect)
        # Start Agent logic (local only)
        def start_agent():
            port = port_entry.text().strip()
            if not port.isdigit():
                status_label.setText("Please enter a valid port to start agent.")
                return
            if hasattr(self, '_agent_proc') and self._agent_proc:
                status_label.setText("Agent already running.")
                return
            python_exe = sys.executable
            agent_path = os.path.join(os.path.dirname(__file__), "agent_server.py")
            try:
                proc = subprocess.Popen([python_exe, agent_path, port], stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0)
                self._agent_proc = proc
                status_label.setStyleSheet(f"color:{self.GOOGLE_GREEN};font-size:14px;font-weight:bold;margin-top:8px;")
                status_label.setText(f"Agent started on port {port} (local machine).")
                stop_agent_btn.setEnabled(True)
                start_agent_btn.setEnabled(False)
            except Exception as e:
                status_label.setStyleSheet(f"color:{self.GOOGLE_RED};font-size:14px;font-weight:bold;margin-top:8px;")
                status_label.setText(f"Failed to start agent: {e}")
        start_agent_btn.clicked.connect(start_agent)
        # Stop Agent logic (local only)
        def stop_agent():
            if hasattr(self, '_agent_proc') and self._agent_proc:
                try:
                    self._agent_proc.terminate()
                    self._agent_proc = None
                    status_label.setStyleSheet(f"color:{self.GOOGLE_RED};font-size:14px;font-weight:bold;margin-top:8px;")
                    status_label.setText("Agent stopped (local machine).")
                    stop_agent_btn.setEnabled(False)
                    start_agent_btn.setEnabled(True)
                except Exception as e:
                    status_label.setText(f"Failed to stop agent: {e}")
            else:
                status_label.setText("No agent process running.")
        stop_agent_btn.clicked.connect(stop_agent)
        # Pre-fill with demo values
        ip_entry.setText("")
        port_entry.setText("9009")
        self._output_layout.addWidget(agent_widget)
        # Add Download Agent EXE button to agent/probe canvas
        download_agent_exe_btn = QPushButton("Download Agent EXE (.exe)")
        download_agent_exe_btn.setStyleSheet(f"background:{self.GOOGLE_BLUE};color:#fff;border-radius:8px;font-weight:bold;font-size:16px;padding:10px 0;")
        download_agent_exe_btn.setMinimumHeight(44)
        download_agent_exe_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        def download_agent_exe():
            from PyQt5.QtWidgets import QFileDialog, QMessageBox
            import shutil
            import os
            exe_path = os.path.join(os.path.dirname(__file__), "agent_server.exe")
            save_path, _ = QFileDialog.getSaveFileName(self, "Save Agent EXE", "agent_server.exe", "Executable Files (*.exe);;All Files (*)")
            if save_path:
                try:
                    shutil.copyfile(exe_path, save_path)
                    msg = (f"Agent EXE saved to: {save_path}\n\n"
                           f"To run the agent, simply double-click agent_server.exe.\n"
                           f"It will open port 9009 and start the agent server.\n"
                           f"You may need to allow the app through Windows Firewall if prompted.\n"
                           f"To run on a different port, use the command line: agent_server.exe <port>\n"
                           f"Default port is 9009.\n\n"
                           f"When you double-click agent_server.exe, a success message will be shown with the port and running status.")
                    QMessageBox.information(self, "Download Agent EXE", msg)
                except Exception as e:
                    QMessageBox.critical(self, "Download Agent EXE", f"Failed to save agent EXE: {e}")
        download_agent_exe_btn.clicked.connect(download_agent_exe)
        # Place the button below the agent connect row
        agent_layout.addWidget(download_agent_exe_btn)

    def stop_all(self):
        # Stop all running threads for ping, traceroute, port scan, etc.
        # Only try to stop and quit threads, do not access deleted QObject attributes
        for thread_attr, worker_attr in [
            ('_ping_thread', '_ping_worker'),
            ('_route_table_thread', '_route_table_worker'),
            ('_geoasn_thread', '_geoasn_worker'),
            ('_nexthops_thread', '_nexthops_worker'),
            ('_packet_capture_thread', '_packet_capture_worker'),
            ('_port_scan_thread', '_port_scan_worker'),
            ('_speed_test_thread', '_speed_test_worker'),
            ('_ping_graph_thread', '_ping_graph_worker'),
        ]:
            thread = getattr(self, thread_attr, None)
            worker = getattr(self, worker_attr, None)
            # Only try to stop/quit if thread is running
            if thread and thread.isRunning():
                if worker and hasattr(worker, 'stop'):
                    try:
                        worker.stop()
                    except Exception:
                        pass
                try:
                    thread.quit()
                except Exception:
                    pass
        self.output.setPlainText("All running network operations stopped.")
        if hasattr(self, '_ping_btn'):
            self._ping_btn.setText("Send Ping")
        if hasattr(self, '_port_scan_btn'):
            self._port_scan_btn.setText("Port Scan Capture")

    def reset_canvas(self):
        self.output.clear()
        self.entry.clear()
        self.output.setPlainText("Output and input reset.")

    def generate_network_health_report(self):
        from PyQt5.QtCore import QThread, pyqtSignal, QObject
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QProgressBar, QPushButton, QTextEdit
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas as pdfcanvas
        from reportlab.lib import colors
        import tempfile, os, socket, platform, requests, subprocess, ipaddress, time
        class PDFWorker(QObject):
            done_signal = pyqtSignal(str)
            progress_signal = pyqtSignal(int, str)
            def __init__(self, host):
                super().__init__()
                self.host = host
            def run(self):
                try:
                    temp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
                    c = pdfcanvas.Canvas(temp_pdf.name, pagesize=letter)
                    # Header (Google Blue)
                    c.setFillColor(colors.HexColor('#4285F4'))
                    c.rect(0, 750, 612, 50, fill=1, stroke=0)
                    c.setFillColor(colors.white)
                    c.setFont("Helvetica-Bold", 22)
                    c.drawString(72, 780, "Network Health Report")
                    c.setFont("Helvetica", 12)
                    c.drawString(72, 760, f"Generated: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                    c.drawString(350, 760, f"System: {os.name.upper()} | User: {os.getenv('USERNAME') or os.getenv('USER')}")
                    c.drawString(72, 740, f"Target: {self.host}")
                    y = 720
                    steps = ["Ping", "Traceroute", "Route Table", "Geo/ASN", "Port Scan", "Speed Test"]
                    total = len(steps)
                    step = 0
                    # Section Title with color
                    def section(title, color):
                        nonlocal y
                        c.setFont("Helvetica-Bold", 14)
                        c.setFillColor(color)
                        c.drawString(72, y, title)
                        y -= 18
                        c.setFont("Helvetica", 11)
                        c.setFillColor(colors.black)
                    # Ping
                    section("Ping Results", colors.HexColor('#4285F4'))
                    try:
                        self.progress_signal.emit(int((step/total)*100), "Pinging...")
                        if self.host:
                            if os.name == "nt":
                                cmd = ["ping", "-n", "4", self.host]
                            else:
                                cmd = ["ping", "-c", "4", self.host]
                            ping_out = subprocess.check_output(cmd, universal_newlines=True, creationflags=SUBPROCESS_FLAGS if os.name=="nt" else 0)
                            for line in ping_out.splitlines():
                                if y < 40:
                                    c.showPage(); y = 800
                                c.drawString(90, y, line[:90])
                                y -= 14
                    except Exception as e:
                        c.drawString(90, y, f"Error: {e}")
                        y -= 14
                    step += 1
                    section("Traceroute Results", colors.HexColor('#34A853'))
                    self.progress_signal.emit(int((step/total)*100), "Traceroute...")
                    try:
                        if self.host:
                            if os.name == "nt":
                                cmd = ["tracert", "-h", "10", self.host]
                            else:
                                cmd = ["traceroute", "-m", "10", self.host]
                            tr_out = subprocess.check_output(cmd, universal_newlines=True, creationflags=SUBPROCESS_FLAGS if os.name=="nt" else 0)
                            for line in tr_out.splitlines():
                                if y < 40:
                                    c.showPage(); y = 800
                                c.drawString(90, y, line[:90])
                                y -= 14
                    except Exception as e:
                        c.drawString(90, y, f"Error: {e}")
                        y -= 14
                    step += 1
                    section("Route Table (Summary)", colors.HexColor('#FBBC05'))
                    self.progress_signal.emit(int((step/total)*100), "Route Table...")
                    try:
                        if os.name == "nt":
                            cmd = ["route", "print"]
                        elif platform.system() == "Darwin":
                            cmd = ["netstat", "-rn"]
                        else:
                            cmd = ["route", "-n"]
                        rt_out = subprocess.check_output(cmd, universal_newlines=True, creationflags=SUBPROCESS_FLAGS if os.name=="nt" else 0)
                        for line in rt_out.splitlines():
                            if y < 40:
                                c.showPage(); y = 800
                            c.drawString(90, y, line[:90])
                            y -= 14
                    except Exception as e:
                        c.drawString(90, y, f"Error: {e}")
                        y -= 14
                    step += 1
                    section("Geo & ASN Lookup", colors.HexColor('#EA4335'))
                    self.progress_signal.emit(int((step/total)*100), "Geo/ASN Lookup...")
                    try:
                        if self.host:
                            resp = requests.get(f"https://ipinfo.io/{self.host}/json", timeout=6)
                            if resp.status_code == 200:
                                data = resp.json()
                                for k, v in data.items():
                                    if y < 40:
                                        c.showPage(); y = 800
                                    c.drawString(90, y, f"{k}: {v}"[:90])
                                    y -= 14
                            else:
                                c.drawString(90, y, f"HTTP {resp.status_code}")
                                y -= 14
                    except Exception as e:
                        c.drawString(90, y, f"Error: {e}")
                        y -= 14
                    step += 1
                    section("Port Scan (1-1024, sampled)", colors.HexColor('#34A853'))
                    self.progress_signal.emit(int((step/total)*100), "Port Scan...")
                    try:
                        if self.host:
                            open_ports = []
                            for port in range(1, 1025, 100):
                                try:
                                    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                                    s.settimeout(0.2)
                                    result = s.connect_ex((self.host, port))
                                    if result == 0:
                                        open_ports.append(port)
                                    s.close()
                                except Exception:
                                    continue
                            if y < 40:
                                c.showPage(); y = 800
                            c.drawString(90, y, f"Open ports: {', '.join(map(str, open_ports)) if open_ports else 'None open'}")
                            y -= 14
                    except Exception as e:
                        c.drawString(90, y, f"Error: {e}")
                        y -= 14
                    step += 1
                    section("Bandwidth Speed Test", colors.HexColor('#4285F4'))
                    self.progress_signal.emit(int((step/total)*100), "Speed Test...")
                    try:
                        import speedtest
                        st = speedtest.Speedtest()
                        st.get_best_server()
                        download = st.download() / 1e6
                        upload = st.upload() / 1e6
                        if y < 40:
                            c.showPage(); y = 800
                        c.drawString(90, y, f"Download: {download:.2f} Mbps, Upload: {upload:.2f} Mbps")
                        y -= 14
                    except Exception as e:
                        c.drawString(90, y, f"Error: {e}")
                        y -= 14
                    self.progress_signal.emit(100, "Done!")
                    # End of Report
                    if y < 60:
                        c.showPage(); y = 800
                    c.setFont("Helvetica-Bold", 13)
                    c.setFillColor(colors.HexColor('#EA4335'))
                    c.drawString(72, y, "***END OF REPORT***")
                    y -= 20
                    c.setFont("Helvetica-Oblique", 11)
                    c.setFillColor(colors.HexColor('#4285F4'))
                    c.drawString(72, y, "by Network Utility Build By Arunim Pandey")
                    # Footer (Google Blue)
                    c.setFillColor(colors.HexColor('#4285F4'))
                    c.rect(0, 0, 612, 32, fill=1, stroke=0)
                    c.setFillColor(colors.white)
                    c.setFont("Helvetica-Oblique", 11)
                    c.drawString(72, 16, "Network Utility | © Arunim Pandey | v1.5.3 (2025)")
                    c.save()
                    temp_pdf.close()
                    self.done_signal.emit(temp_pdf.name)
                except Exception as e:
                    self.done_signal.emit(f"ERROR: {e}")
        host = self.entry.text().strip()
        self.output.setPlainText("Generating PDF network health report...")
        # Modern custom progress dialog
        class ModernProgressDialog(QDialog):
            def __init__(self, parent=None, google_colors=None):
                super().__init__(parent)
                # Use colors from parent if provided
                if google_colors:
                    self.GOOGLE_BLUE = google_colors['blue']
                    self.GOOGLE_GREEN = google_colors['green']
                    self.GOOGLE_RED = google_colors['red']
                    self.GOOGLE_GREY = google_colors['grey']
                    self.GOOGLE_DARK = google_colors['dark']
                else:
                    self.GOOGLE_BLUE = "#4285F4"
                    self.GOOGLE_GREEN = "#34A853"
                    self.GOOGLE_RED = "#EA4335"
                    self.GOOGLE_GREY = "#F8F9FA"
                    self.GOOGLE_DARK = "#202124"
                self.setWindowTitle("Network Health Report Progress")
                self.setMinimumWidth(420)
                self.setStyleSheet(f"background: #fff; border-radius: 16px;")
                vlayout = QVBoxLayout(self)
                self.label = QLabel("Starting...", self)
                self.label.setStyleSheet(f"color: {self.GOOGLE_BLUE}; font-size: 18px; font-weight: bold; margin-bottom: 12px;")
                vlayout.addWidget(self.label)
                self.progress = QProgressBar(self)
                self.progress.setMinimum(0)
                self.progress.setMaximum(100)
                self.progress.setValue(0)
                self.progress.setTextVisible(True)
                self.progress.setStyleSheet(f"QProgressBar {{ border: 2px solid {self.GOOGLE_BLUE}; border-radius: 8px; text-align: center; height: 32px; font-size: 16px; background: {self.GOOGLE_GREY}; color: {self.GOOGLE_DARK}; }} QProgressBar::chunk {{ background: {self.GOOGLE_GREEN}; border-radius: 8px; }}")
                vlayout.addWidget(self.progress)
                self.eta = QLabel("ETA: ~5 sec", self)
                self.eta.setStyleSheet(f"color: {self.GOOGLE_DARK}; font-size: 14px; margin-top: 8px;")
                vlayout.addWidget(self.eta)
                self.cancel_btn = QPushButton("Cancel", self)
                self.cancel_btn.setStyleSheet(f"background: {self.GOOGLE_RED}; color: #fff; border-radius: 8px; font-weight: bold; font-size: 15px; padding: 8px 0; margin-top: 12px;")
                vlayout.addWidget(self.cancel_btn)
                self.cancel_btn.clicked.connect(self.reject)
        google_colors = dict(blue=self.GOOGLE_BLUE, green=self.GOOGLE_GREEN, red=self.GOOGLE_RED, grey=self.GOOGLE_GREY, dark=self.GOOGLE_DARK)
        progress = ModernProgressDialog(self, google_colors=google_colors)
        progress.progress.setValue(0)
        progress.label.setText("Starting...")
        progress.eta.setText("ETA: ~5 sec")
        progress.show()
        worker = PDFWorker(host)
        thread = QThread()
        worker.moveToThread(thread)
        worker.done_signal.connect(self._on_pdf_done)
        def update_progress(val, msg):
            progress.progress.setValue(val)
            progress.label.setText(msg)
            progress.eta.setText(f"ETA: ~{max(1, 100-val)//20} sec")
        worker.progress_signal.connect(update_progress)
        thread.started.connect(worker.run)
        thread.finished.connect(worker.deleteLater)
        def on_cancel():
            thread.quit()
            progress.reject()
        progress.cancel_btn.clicked.connect(on_cancel)
        thread.start()
        self._pdf_thread = thread
        self._pdf_worker = worker
        self._pdf_progress = progress

    def _on_pdf_done(self, pdf_path):
        if pdf_path.startswith("ERROR:"):
            self.output.setPlainText(pdf_path)
        else:
            self.output.setPlainText(f"Network health report saved to: {pdf_path}")
            try:
                import os
                os.startfile(pdf_path)
            except Exception:
                pass

    def show_technical_documentation(self):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit
        dlg = QDialog(self)
        dlg.setWindowTitle("Technical Documentation")
        dlg.setMinimumWidth(600)
        layout = QVBoxLayout(dlg)
        header = QLabel("Technical Documentation")
        header.setStyleSheet(f"background:{self.GOOGLE_BLUE};color:#fff;padding:12px 8px 8px 8px;border-radius:10px;font-size:18px;font-weight:bold;text-align:center;margin-bottom:8px;")
        layout.addWidget(header)
        doc_text = QTextEdit()
        doc_text.setReadOnly(True)
        doc_text.setStyleSheet(f"background: #fff; color: {self.GOOGLE_DARK}; border: 2px solid {self.GOOGLE_BLUE}; border-radius: 8px; padding: 8px;")
        doc_text.setPlainText("""
Network Utility (PyQt5)

- Ping, Traceroute, Route Table, Geo/ASN Lookup, Port Scan, Packet Capture, Speed Test, Subnet Calculator, PDF Report, and more.
- Modern Google Material-inspired UI.
- All features run in threads for UI responsiveness.
- Agent/Probe support for remote stats.
- Batch, SNMP, WiFi, Map, and more add-ons.

For help: arunimpandey2903@hotmail.com
""")
        layout.addWidget(doc_text)
        dlg.exec_()

    def batch_test_dialog(self):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit
        dlg = QDialog(self)
        dlg.setWindowTitle("Batch Multi-Host Diagnostics")
        dlg.setMinimumWidth(500)
        layout = QVBoxLayout(dlg)
        header = QLabel("Batch Multi-Host Diagnostics")
        header.setStyleSheet(f"background:{self.GOOGLE_BLUE};color:#fff;padding:12px 8px 8px 8px;border-radius:10px;font-size:18px;font-weight:bold;text-align:center;margin-bottom:8px;")
        layout.addWidget(header)
        doc_text = QTextEdit()
        doc_text.setReadOnly(True)
        doc_text.setStyleSheet(f"background: #fff; color: {self.GOOGLE_DARK}; border: 2px solid {self.GOOGLE_BLUE}; border-radius: 8px; padding: 8px;")
        doc_text.setPlainText("""
Batch diagnostics for multiple hosts. (Feature placeholder)
""")
        layout.addWidget(doc_text)
        dlg.exec_()

    def snmp_discovery_dialog(self):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit
        dlg = QDialog(self)
        dlg.setWindowTitle("SNMP Device Discovery")
        dlg.setMinimumWidth(500)
        layout = QVBoxLayout(dlg)
        header = QLabel("SNMP Device Discovery")
        header.setStyleSheet(f"background:{self.GOOGLE_BLUE};color:#fff;padding:12px 8px 8px 8px;border-radius:10px;font-size:18px;font-weight:bold;text-align:center;margin-bottom:8px;")
        layout.addWidget(header)
        doc_text = QTextEdit()
        doc_text.setReadOnly(True)
        doc_text.setStyleSheet(f"background: #fff; color: {self.GOOGLE_DARK}; border: 2px solid {self.GOOGLE_BLUE}; border-radius: 8px; padding: 8px;")
        doc_text.setPlainText("""
SNMP device discovery. (Feature placeholder)
""")
        layout.addWidget(doc_text)
        dlg.exec_()

    def wifi_analyzer_dialog(self):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit
        dlg = QDialog(self)
        dlg.setWindowTitle("WiFi Analyzer")
        dlg.setMinimumWidth(500)
        layout = QVBoxLayout(dlg)
        header = QLabel("WiFi Analyzer")
        header.setStyleSheet(f"background:{self.GOOGLE_BLUE};color:#fff;padding:12px 8px 8px 8px;border-radius:10px;font-size:18px;font-weight:bold;text-align:center;margin-bottom:8px;")
        layout.addWidget(header)
        doc_text = QTextEdit()
        doc_text.setReadOnly(True)
        doc_text.setStyleSheet(f"background: #fff; color: {self.GOOGLE_DARK}; border: 2px solid {self.GOOGLE_BLUE}; border-radius: 8px; padding: 8px;")
        doc_text.setPlainText("""
WiFi analyzer. (Feature placeholder)
""")
        layout.addWidget(doc_text)
        dlg.exec_()

    def network_map_dialog(self):
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit
        dlg = QDialog(self)
        dlg.setWindowTitle("Network Map Visualization")
        dlg.setMinimumWidth(500)
        layout = QVBoxLayout(dlg)
        header = QLabel("Network Map Visualization")
        header.setStyleSheet(f"background:{self.GOOGLE_BLUE};color:#fff;padding:12px 8px 8px 8px;border-radius:10px;font-size:18px;font-weight:bold;text-align:center;margin-bottom:8px;")
        layout.addWidget(header)
        doc_text = QTextEdit()
        doc_text.setReadOnly(True)
        doc_text.setStyleSheet(f"background: #fff; color: {self.GOOGLE_DARK}; border: 2px solid {self.GOOGLE_BLUE}; border-radius: 8px; padding: 8px;")
        doc_text.setPlainText("""
Network map visualization. (Feature placeholder)
""")
        layout.addWidget(doc_text)
        dlg.exec_()

    def stop_agent_auto_refresh(self):
        # Safely stop and clean up the agent auto-refresh thread and worker
        try:
            if hasattr(self, '_agent_auto_refresh_thread') and self._agent_auto_refresh_thread is not None:
                if hasattr(self, '_agent_auto_refresh_worker') and self._agent_auto_refresh_worker is not None:
                    try:
                        self._agent_auto_refresh_worker.stop()
                    except Exception:
                        pass
                self._agent_auto_refresh_thread.quit()
                self._agent_auto_refresh_thread.wait()
                self._agent_auto_refresh_thread = None
                self._agent_auto_refresh_worker = None
        except Exception:
            pass

    def closeEvent(self, event):
        # Ensure agent auto-refresh timer is stopped on close
        try:
            if hasattr(self, '_agent_stats_timer') and self._agent_stats_timer.isActive():
                self._agent_stats_timer.stop()
        except Exception:
            pass
        event.accept()
