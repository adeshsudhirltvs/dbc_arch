from PySide6.QtWidgets import (
    QWidget, QPushButton, QVBoxLayout, QHBoxLayout,
    QFileDialog, QTextEdit, QTreeWidget, QTreeWidgetItem,
    QLineEdit, QSplitter
)
from PySide6.QtGui import QColor
from PySide6.QtCore import Qt

from services.dbc_parser import load_dbc
from services.dbc_validator import detect_overlap
from utils.logger import log


class DashboardGUI(QWidget):
    def __init__(self, state):
        super().__init__()

        self.state = state

        self.setWindowTitle("DBC Validator Dashboard")
        self.setGeometry(100, 100, 1200, 700)

        self.init_ui()

    # ----------------------------
    # UI
    # ----------------------------
    def init_ui(self):
        main_layout = QVBoxLayout()
        top = QHBoxLayout()

        self.upload_btn = QPushButton("Upload DBC")
        self.upload_btn.clicked.connect(self.handle_upload)

        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Search...")
        self.search_bar.textChanged.connect(self.filter_tree)

        top.addWidget(self.upload_btn)
        top.addWidget(self.search_bar)

        self.tree = QTreeWidget()
        self.tree.setColumnCount(6)
        self.tree.setHeaderLabels([
            "Message / Signal", "CAN ID",
            "Start Bit", "Length", "Min", "Max"
        ])

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)

        splitter = QSplitter(Qt.Vertical)
        splitter.addWidget(self.tree)
        splitter.addWidget(self.log_box)

        main_layout.addLayout(top)
        main_layout.addWidget(splitter)

        self.setLayout(main_layout)

    # ----------------------------
    # HANDLE UPLOAD
    # ----------------------------
    def handle_upload(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select DBC", "", "*.dbc")

        if not file_path:
            return

        self.tree.clear()
        self.log_box.clear()

        db, message = load_dbc(file_path)

        if db is None:
            log(self.log_box, message)
            return

        self.state.db = db
        log(self.log_box, message)

        overlap_map, logs = detect_overlap(db)
        self.state.overlap_map = overlap_map

        for l in logs:
            log(self.log_box, l)

        self.populate_tree()

    # ----------------------------
    # POPULATE TREE
    # ----------------------------
    def populate_tree(self):
        self.tree.clear()

        for msg in self.state.db.messages:
            msg_item = QTreeWidgetItem(self.tree)
            msg_item.setText(0, msg.name)
            msg_item.setText(1, hex(msg.frame_id))

            for sig in msg.signals:
                sig_item = QTreeWidgetItem(msg_item)

                sig_item.setText(0, sig.name)
                sig_item.setText(2, str(sig.start))
                sig_item.setText(3, str(sig.length))
                sig_item.setText(4, str(sig.minimum))
                sig_item.setText(5, str(sig.maximum))

                if sig.name in self.state.overlap_map:
                    sig_item.setBackground(0, QColor("red"))

    # ----------------------------
    # SEARCH
    # ----------------------------
    def filter_tree(self):
        text = self.search_bar.text().lower()

        for i in range(self.tree.topLevelItemCount()):
            msg_item = self.tree.topLevelItem(i)
            msg_name = msg_item.text(0).lower()

            msg_visible = text in msg_name if text else True
            child_visible = False

            for j in range(msg_item.childCount()):
                sig_item = msg_item.child(j)
                sig_name = sig_item.text(0).lower()

                if text in sig_name or msg_visible:
                    sig_item.setHidden(False)
                    child_visible = True
                else:
                    sig_item.setHidden(True)

            msg_item.setHidden(not (msg_visible or child_visible))