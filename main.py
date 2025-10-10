# main.py
# Entry point for the PyQt5 Network Utility app

import sys
from PyQt5.QtWidgets import QApplication
from network_utility_app import NetworkUtilityApp

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = NetworkUtilityApp()
    window.show()
    sys.exit(app.exec_())
