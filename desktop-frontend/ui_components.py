"""
UI Components for the Desktop Application
Contains reusable PyQt5 widgets and dialogs.
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFrame, QSizePolicy, QGraphicsDropShadowEffect,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QScrollArea, QGridLayout, QDialog, QFormLayout, QMessageBox
)
from PyQt5.QtCore import Qt, pyqtSignal, QSize
from PyQt5.QtGui import QFont, QColor, QPalette, QIcon


class StyledButton(QPushButton):
    """Custom styled button with modern appearance."""
    
    def __init__(self, text: str, variant: str = "primary", parent=None):
        super().__init__(text, parent)
        self.variant = variant
        self.setMinimumHeight(40)
        self.setCursor(Qt.PointingHandCursor)
        self.apply_style()
    
    def apply_style(self):
        """Apply style based on variant."""
        styles = {
            "primary": """
                QPushButton {
                    background-color: #2563eb;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 10px 20px;
                    font-weight: bold;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background-color: #1d4ed8;
                }
                QPushButton:pressed {
                    background-color: #1e40af;
                }
                QPushButton:disabled {
                    background-color: #93c5fd;
                }
            """,
            "secondary": """
                QPushButton {
                    background-color: #f1f5f9;
                    color: #475569;
                    border: 1px solid #e2e8f0;
                    border-radius: 8px;
                    padding: 10px 20px;
                    font-weight: bold;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background-color: #e2e8f0;
                }
                QPushButton:pressed {
                    background-color: #cbd5e1;
                }
            """,
            "danger": """
                QPushButton {
                    background-color: #dc2626;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 10px 20px;
                    font-weight: bold;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background-color: #b91c1c;
                }
                QPushButton:pressed {
                    background-color: #991b1b;
                }
            """,
            "success": """
                QPushButton {
                    background-color: #16a34a;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 10px 20px;
                    font-weight: bold;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background-color: #15803d;
                }
                QPushButton:pressed {
                    background-color: #166534;
                }
            """
        }
        self.setStyleSheet(styles.get(self.variant, styles["primary"]))


class StyledLineEdit(QLineEdit):
    """Custom styled line edit with modern appearance."""
    
    def __init__(self, placeholder: str = "", parent=None):
        super().__init__(parent)
        self.setPlaceholderText(placeholder)
        self.setMinimumHeight(44)
        self.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                padding: 10px 14px;
                font-size: 14px;
                color: #1e293b;
            }
            QLineEdit:focus {
                border-color: #2563eb;
            }
            QLineEdit:disabled {
                background-color: #f1f5f9;
                color: #94a3b8;
            }
        """)


class Card(QFrame):
    """Card widget with shadow effect."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setStyleSheet("""
            #card {
                background-color: white;
                border-radius: 12px;
                border: 1px solid #e2e8f0;
            }
        """)
        
        # Add shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 25))
        self.setGraphicsEffect(shadow)
    
    def set_layout(self, layout):
        """Set the card's layout with padding."""
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)


class KPICard(Card):
    """KPI Card for displaying statistics."""
    
    def __init__(self, title: str, value: str, icon: str = "📊", color: str = "#2563eb", parent=None):
        super().__init__(parent)
        self.setMinimumSize(180, 120)
        self.setMaximumHeight(140)
        
        layout = QVBoxLayout()
        layout.setSpacing(8)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            color: #64748b;
            font-size: 12px;
            font-weight: 500;
        """)
        
        # Value
        value_label = QLabel(value)
        value_label.setStyleSheet(f"""
            color: #1e293b;
            font-size: 28px;
            font-weight: bold;
        """)
        
        # Icon container
        icon_container = QLabel(icon)
        icon_container.setStyleSheet(f"""
            font-size: 24px;
            padding: 8px;
            background-color: {color}20;
            border-radius: 8px;
        """)
        icon_container.setFixedSize(44, 44)
        icon_container.setAlignment(Qt.AlignCenter)
        
        # Header with icon
        header = QHBoxLayout()
        header.addWidget(title_label)
        header.addStretch()
        header.addWidget(icon_container)
        
        layout.addLayout(header)
        layout.addWidget(value_label)
        layout.addStretch()
        
        self.set_layout(layout)
        
        # Store labels for updates
        self.value_label = value_label
        self.title_label = title_label
    
    def update_value(self, value: str):
        """Update the displayed value."""
        self.value_label.setText(value)


class DataTableWidget(QTableWidget):
    """Styled data table for displaying equipment data."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_style()
    
    def setup_style(self):
        """Apply modern styling to the table."""
        self.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                gridline-color: #f1f5f9;
                font-size: 13px;
            }
            QTableWidget::item {
                padding: 12px;
                border-bottom: 1px solid #f1f5f9;
            }
            QTableWidget::item:selected {
                background-color: #dbeafe;
                color: #1e40af;
            }
            QTableWidget::item:hover {
                background-color: #f8fafc;
            }
            QHeaderView::section {
                background-color: #f8fafc;
                color: #475569;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #e2e8f0;
                font-weight: bold;
                font-size: 12px;
                text-transform: uppercase;
            }
            QScrollBar:vertical {
                width: 8px;
                background: #f1f5f9;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #cbd5e1;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background: #94a3b8;
            }
        """)
        
        self.setAlternatingRowColors(True)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.verticalHeader().setVisible(False)
        self.setShowGrid(False)
    
    def load_data(self, data: list, columns: list = None):
        """Load data into the table."""
        if not data:
            self.setRowCount(0)
            return
        
        # Determine columns
        if columns is None:
            columns = list(data[0].keys()) if data else []
        
        self.setColumnCount(len(columns))
        self.setHorizontalHeaderLabels(columns)
        self.setRowCount(len(data))
        
        for row_idx, row_data in enumerate(data):
            for col_idx, col_name in enumerate(columns):
                value = row_data.get(col_name, "")
                if isinstance(value, float):
                    value = f"{value:.2f}"
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                self.setItem(row_idx, col_idx, item)


class LoginDialog(QDialog):
    """Login dialog with modern styling."""
    
    login_successful = pyqtSignal(str)  # Emits username on success
    demo_login = pyqtSignal()  # Signal for demo mode
    
    def __init__(self, api_client, parent=None):
        super().__init__(parent)
        self.api_client = api_client
        self.setWindowTitle("Login - ChemVisualizer")
        self.setFixedSize(400, 550)
        self.setModal(True)
        self.setup_ui()
    
    def setup_ui(self):
        """Set up the login dialog UI."""
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #2563eb, stop: 1 #7c3aed
                );
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        
        # Logo/Title
        title = QLabel("🧪 ChemVisualizer")
        title.setStyleSheet("""
            color: white;
            font-size: 28px;
            font-weight: bold;
        """)
        title.setAlignment(Qt.AlignCenter)
        
        subtitle = QLabel("Chemical Equipment Parameter Visualizer")
        subtitle.setStyleSheet("""
            color: rgba(255, 255, 255, 0.8);
            font-size: 12px;
        """)
        subtitle.setAlignment(Qt.AlignCenter)
        
        # Form card
        form_card = Card()
        form_layout = QVBoxLayout()
        form_layout.setSpacing(16)
        
        # Welcome text
        welcome = QLabel("Welcome Back")
        welcome.setStyleSheet("""
            color: #1e293b;
            font-size: 24px;
            font-weight: bold;
        """)
        welcome.setAlignment(Qt.AlignCenter)
        
        # Input fields
        self.username_input = StyledLineEdit("Enter your username")
        self.password_input = StyledLineEdit("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        
        # Login button
        self.login_btn = StyledButton("Sign In", "primary")
        self.login_btn.clicked.connect(self.handle_login)
        
        # Demo button
        self.demo_btn = StyledButton("🚀 Try Demo (No Login Required)", "secondary")
        self.demo_btn.setStyleSheet("""
            QPushButton {
                background-color: #f5f3ff;
                color: #7c3aed;
                border: 2px solid #7c3aed;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #ede9fe;
            }
            QPushButton:pressed {
                background-color: #ddd6fe;
            }
        """)
        self.demo_btn.clicked.connect(self.handle_demo)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #dc2626; font-size: 12px;")
        self.status_label.setAlignment(Qt.AlignCenter)
        
        # Register link
        register_label = QLabel("Don't have an account? Contact admin")
        register_label.setStyleSheet("color: #64748b; font-size: 12px;")
        register_label.setAlignment(Qt.AlignCenter)
        
        # Separator
        separator_layout = QHBoxLayout()
        line1 = QFrame()
        line1.setFrameShape(QFrame.HLine)
        line1.setStyleSheet("background-color: #e2e8f0;")
        or_label = QLabel("or")
        or_label.setStyleSheet("color: #94a3b8; font-size: 12px; padding: 0 10px;")
        line2 = QFrame()
        line2.setFrameShape(QFrame.HLine)
        line2.setStyleSheet("background-color: #e2e8f0;")
        separator_layout.addWidget(line1, 1)
        separator_layout.addWidget(or_label)
        separator_layout.addWidget(line2, 1)
        
        form_layout.addWidget(welcome)
        form_layout.addSpacing(20)
        form_layout.addWidget(QLabel("Username"))
        form_layout.addWidget(self.username_input)
        form_layout.addWidget(QLabel("Password"))
        form_layout.addWidget(self.password_input)
        form_layout.addWidget(self.status_label)
        form_layout.addSpacing(10)
        form_layout.addWidget(self.login_btn)
        form_layout.addLayout(separator_layout)
        form_layout.addWidget(self.demo_btn)
        form_layout.addWidget(register_label)
        
        form_card.set_layout(form_layout)
        
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(20)
        layout.addWidget(form_card)
        layout.addStretch()
        
        self.setLayout(layout)
    
    def handle_login(self):
        """Handle login button click."""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            self.status_label.setText("Please fill in all fields")
            return
        
        self.login_btn.setEnabled(False)
        self.login_btn.setText("Signing in...")
        
        success, message = self.api_client.login(username, password)
        
        if success:
            self.login_successful.emit(username)
            self.accept()
        else:
            self.status_label.setText(message)
        
        self.login_btn.setEnabled(True)
        self.login_btn.setText("Sign In")
    
    def handle_demo(self):
        """Handle demo button click."""
        self.demo_login.emit()
        self.accept()


class HistoryItem(Card):
    """Widget representing a history item."""
    
    clicked = pyqtSignal(int)  # Emits dataset ID
    delete_clicked = pyqtSignal(int)
    download_clicked = pyqtSignal(int)
    
    def __init__(self, dataset_id: int, filename: str, uploaded_at: str, 
                 summary: dict = None, parent=None):
        super().__init__(parent)
        self.dataset_id = dataset_id
        self.setCursor(Qt.PointingHandCursor)
        
        layout = QHBoxLayout()
        layout.setSpacing(16)
        
        # File icon
        icon = QLabel("📄")
        icon.setStyleSheet("font-size: 24px;")
        icon.setFixedWidth(40)
        
        # Info section
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)
        
        name_label = QLabel(filename)
        name_label.setStyleSheet("""
            color: #1e293b;
            font-size: 14px;
            font-weight: bold;
        """)
        
        date_label = QLabel(f"📅 {uploaded_at}")
        date_label.setStyleSheet("""
            color: #64748b;
            font-size: 12px;
        """)
        
        if summary:
            stats = f"📊 {summary.get('total_equipment', 0)} equipment"
            stats_label = QLabel(stats)
            stats_label.setStyleSheet("color: #64748b; font-size: 11px;")
            info_layout.addWidget(stats_label)
        
        info_layout.addWidget(name_label)
        info_layout.addWidget(date_label)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        
        download_btn = StyledButton("📥", "secondary")
        download_btn.setFixedSize(36, 36)
        download_btn.setToolTip("Download Report")
        download_btn.clicked.connect(lambda: self.download_clicked.emit(self.dataset_id))
        
        delete_btn = StyledButton("🗑️", "danger")
        delete_btn.setFixedSize(36, 36)
        delete_btn.setToolTip("Delete")
        delete_btn.clicked.connect(lambda: self.delete_clicked.emit(self.dataset_id))
        
        btn_layout.addWidget(download_btn)
        btn_layout.addWidget(delete_btn)
        
        layout.addWidget(icon)
        layout.addLayout(info_layout, 1)
        layout.addLayout(btn_layout)
        
        self.set_layout(layout)
    
    def mousePressEvent(self, event):
        """Handle click to load dataset."""
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.dataset_id)
        super().mousePressEvent(event)
