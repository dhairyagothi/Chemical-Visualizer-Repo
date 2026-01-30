"""
Chemical Equipment Parameter Visualizer - Desktop Application
Main entry point for the PyQt5 desktop frontend.
"""
import sys
import os
from datetime import datetime

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFileDialog, QTabWidget, QScrollArea,
    QFrame, QSplitter, QMessageBox, QStatusBar, QMenuBar, QMenu,
    QAction, QToolBar, QGridLayout, QSizePolicy, QSpacerItem
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt5.QtGui import QFont, QIcon, QPalette, QColor

from api_client import api_client
from ui_components import (
    StyledButton, Card, KPICard, DataTableWidget,
    LoginDialog, HistoryItem
)
from charts import PieChart, BarChart


class UploadWorker(QThread):
    """Worker thread for file upload."""
    finished = pyqtSignal(bool, object)
    
    def __init__(self, file_path):
        super().__init__()
        self.file_path = file_path
    
    def run(self):
        success, data = api_client.upload_csv(self.file_path)
        self.finished.emit(success, data)


class HistoryWorker(QThread):
    """Worker thread for loading history."""
    finished = pyqtSignal(bool, object)
    
    def run(self):
        success, data = api_client.get_history()
        self.finished.emit(success, data)


class DatasetWorker(QThread):
    """Worker thread for loading a dataset."""
    finished = pyqtSignal(bool, object)
    
    def __init__(self, dataset_id):
        super().__init__()
        self.dataset_id = dataset_id
    
    def run(self):
        success, data = api_client.get_dataset(self.dataset_id)
        self.finished.emit(success, data)


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.current_data = None
        self.current_summary = None
        self.current_dataset_id = None
        self.history_items = []
        self.is_demo_mode = False
        
        self.setWindowTitle("Chemical Equipment Visualizer")
        self.setMinimumSize(1200, 800)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8fafc;
            }
            QMenuBar {
                background-color: white;
                border-bottom: 1px solid #e2e8f0;
                padding: 4px;
            }
            QMenuBar::item {
                padding: 8px 12px;
                border-radius: 4px;
            }
            QMenuBar::item:selected {
                background-color: #f1f5f9;
            }
            QStatusBar {
                background-color: white;
                border-top: 1px solid #e2e8f0;
                color: #64748b;
            }
        """)
        
        self.setup_menu()
        self.setup_ui()
        self.setup_status_bar()
        
        # Check backend connection
        self.check_backend()
    
    def setup_menu(self):
        """Set up the menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        upload_action = QAction("Upload CSV", self)
        upload_action.setShortcut("Ctrl+O")
        upload_action.triggered.connect(self.open_file_dialog)
        file_menu.addAction(upload_action)
        
        file_menu.addSeparator()
        
        logout_action = QAction("Logout", self)
        logout_action.triggered.connect(self.logout)
        file_menu.addAction(logout_action)
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def setup_ui(self):
        """Set up the main UI."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Main content area
        content = self.create_content_area()
        main_layout.addWidget(content, 1)
        
        central_widget.setLayout(main_layout)
    
    def create_sidebar(self):
        """Create the sidebar with history."""
        sidebar = QFrame()
        sidebar.setFixedWidth(280)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: white;
                border-right: 1px solid #e2e8f0;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        # Logo
        logo_layout = QHBoxLayout()
        logo = QLabel("🧪 ChemVisualizer")
        logo.setStyleSheet("""
            color: #1e293b;
            font-size: 20px;
            font-weight: bold;
        """)
        logo_layout.addWidget(logo)
        layout.addLayout(logo_layout)
        
        # User info
        self.user_label = QLabel("Not logged in")
        self.user_label.setStyleSheet("color: #64748b; font-size: 12px;")
        layout.addWidget(self.user_label)
        
        # Upload button
        self.upload_btn = StyledButton("📤 Upload CSV", "primary")
        self.upload_btn.clicked.connect(self.open_file_dialog)
        layout.addWidget(self.upload_btn)
        
        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet("background-color: #e2e8f0;")
        separator.setFixedHeight(1)
        layout.addWidget(separator)
        
        # History section
        history_label = QLabel("📋 Recent Uploads")
        history_label.setStyleSheet("""
            color: #475569;
            font-size: 14px;
            font-weight: bold;
        """)
        layout.addWidget(history_label)
        
        # History scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)
        
        self.history_container = QWidget()
        self.history_layout = QVBoxLayout()
        self.history_layout.setContentsMargins(0, 0, 0, 0)
        self.history_layout.setSpacing(8)
        self.history_layout.addStretch()
        self.history_container.setLayout(self.history_layout)
        
        scroll.setWidget(self.history_container)
        layout.addWidget(scroll, 1)
        
        # Refresh button
        refresh_btn = StyledButton("🔄 Refresh", "secondary")
        refresh_btn.clicked.connect(self.load_history)
        layout.addWidget(refresh_btn)
        
        sidebar.setLayout(layout)
        return sidebar
    
    def create_content_area(self):
        """Create the main content area with tabs."""
        content = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(24)
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("Dashboard")
        title.setStyleSheet("""
            color: #1e293b;
            font-size: 24px;
            font-weight: bold;
        """)
        
        self.download_btn = StyledButton("📥 Download Report", "success")
        self.download_btn.clicked.connect(self.download_report)
        self.download_btn.setEnabled(False)
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(self.download_btn)
        
        layout.addLayout(header_layout)
        
        # KPI Cards
        self.kpi_layout = QHBoxLayout()
        self.kpi_layout.setSpacing(16)
        
        self.kpi_total = KPICard("Total Equipment", "0", "📦", "#3b82f6")
        self.kpi_flowrate = KPICard("Avg Flowrate", "0", "💧", "#10b981")
        self.kpi_pressure = KPICard("Avg Pressure", "0", "⚡", "#f97316")
        self.kpi_temp = KPICard("Avg Temperature", "0", "🌡️", "#8b5cf6")
        
        self.kpi_layout.addWidget(self.kpi_total)
        self.kpi_layout.addWidget(self.kpi_flowrate)
        self.kpi_layout.addWidget(self.kpi_pressure)
        self.kpi_layout.addWidget(self.kpi_temp)
        
        layout.addLayout(self.kpi_layout)
        
        # Tabs
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #f1f5f9;
                color: #475569;
                padding: 10px 20px;
                margin-right: 4px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                font-weight: 500;
            }
            QTabBar::tab:selected {
                background-color: white;
                color: #2563eb;
                border: 1px solid #e2e8f0;
                border-bottom: none;
            }
            QTabBar::tab:hover:!selected {
                background-color: #e2e8f0;
            }
        """)
        
        # Charts tab
        charts_widget = QWidget()
        charts_layout = QHBoxLayout()
        charts_layout.setContentsMargins(20, 20, 20, 20)
        charts_layout.setSpacing(20)
        
        self.pie_chart = PieChart(width=5, height=4)
        self.bar_chart = BarChart(width=6, height=4)
        
        charts_layout.addWidget(self.pie_chart)
        charts_layout.addWidget(self.bar_chart)
        
        charts_widget.setLayout(charts_layout)
        tabs.addTab(charts_widget, "📊 Charts")
        
        # Data table tab
        table_widget = QWidget()
        table_layout = QVBoxLayout()
        table_layout.setContentsMargins(20, 20, 20, 20)
        
        self.data_table = DataTableWidget()
        table_layout.addWidget(self.data_table)
        
        table_widget.setLayout(table_layout)
        tabs.addTab(table_widget, "📋 Data Table")
        
        # Parameters chart tab
        params_widget = QWidget()
        params_layout = QVBoxLayout()
        params_layout.setContentsMargins(20, 20, 20, 20)
        
        self.params_chart = BarChart(width=10, height=5)
        params_layout.addWidget(self.params_chart)
        
        params_widget.setLayout(params_layout)
        tabs.addTab(params_widget, "📈 Parameters")
        
        layout.addWidget(tabs, 1)
        
        content.setLayout(layout)
        return content
    
    def setup_status_bar(self):
        """Set up the status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
    
    def check_backend(self):
        """Check if backend is running and show login if needed."""
        success, message = api_client.health_check()
        
        if not success:
            QMessageBox.warning(
                self, "Connection Error",
                f"{message}\n\nPlease start the Django backend server first."
            )
            return
        
        # Show login dialog
        self.show_login()
    
    def show_login(self):
        """Show login dialog."""
        dialog = LoginDialog(api_client, self)
        dialog.login_successful.connect(self.on_login_success)
        dialog.demo_login.connect(self.on_demo_login)
        
        if dialog.exec_() != LoginDialog.Accepted:
            # User closed login without logging in
            self.close()
    
    def on_demo_login(self):
        """Handle demo login."""
        self.is_demo_mode = True
        self.user_label.setText("👤 Demo User (Demo Mode)")
        self.status_bar.showMessage("Running in Demo Mode - Data will not be saved")
        self.load_demo_data()
    
    def load_demo_data(self):
        """Load sample demo data for demonstration."""
        # Sample demo data
        demo_data = {
            'id': None,
            'data': [
                {'Equipment Name': 'Pump-001', 'Type': 'Pump', 'Flowrate': 150.5, 'Pressure': 12.3, 'Temperature': 45.2},
                {'Equipment Name': 'Pump-002', 'Type': 'Pump', 'Flowrate': 175.2, 'Pressure': 14.1, 'Temperature': 48.5},
                {'Equipment Name': 'Pump-003', 'Type': 'Pump', 'Flowrate': 160.8, 'Pressure': 13.5, 'Temperature': 46.8},
                {'Equipment Name': 'Heat-Exchanger-001', 'Type': 'Exchanger', 'Flowrate': 200.0, 'Pressure': 8.5, 'Temperature': 85.3},
                {'Equipment Name': 'Heat-Exchanger-002', 'Type': 'Exchanger', 'Flowrate': 185.5, 'Pressure': 9.2, 'Temperature': 82.1},
                {'Equipment Name': 'Storage-Tank-001', 'Type': 'Tank', 'Flowrate': 50.0, 'Pressure': 2.1, 'Temperature': 25.0},
                {'Equipment Name': 'Storage-Tank-002', 'Type': 'Tank', 'Flowrate': 55.5, 'Pressure': 2.3, 'Temperature': 26.5},
                {'Equipment Name': 'Reactor-001', 'Type': 'Reactor', 'Flowrate': 120.0, 'Pressure': 25.5, 'Temperature': 150.2},
                {'Equipment Name': 'Reactor-002', 'Type': 'Reactor', 'Flowrate': 125.5, 'Pressure': 26.8, 'Temperature': 155.8},
                {'Equipment Name': 'Compressor-001', 'Type': 'Compressor', 'Flowrate': 300.5, 'Pressure': 45.2, 'Temperature': 65.3},
            ],
            'summary': {
                'total_equipment': 10,
                'avg_flowrate': 152.35,
                'avg_pressure': 15.95,
                'avg_temperature': 63.07,
                'type_distribution': {'Pump': 3, 'Exchanger': 2, 'Tank': 2, 'Reactor': 2, 'Compressor': 1},
                'equipment_stats_by_type': {
                    'Pump': {'count': 3, 'avg_flowrate': 162.17, 'avg_pressure': 13.3, 'avg_temperature': 46.83},
                    'Exchanger': {'count': 2, 'avg_flowrate': 192.75, 'avg_pressure': 8.85, 'avg_temperature': 83.7},
                    'Tank': {'count': 2, 'avg_flowrate': 52.75, 'avg_pressure': 2.2, 'avg_temperature': 25.75},
                    'Reactor': {'count': 2, 'avg_flowrate': 122.75, 'avg_pressure': 26.15, 'avg_temperature': 153.0},
                    'Compressor': {'count': 1, 'avg_flowrate': 300.5, 'avg_pressure': 45.2, 'avg_temperature': 65.3},
                }
            }
        }
        self.display_data(demo_data)
    
    def on_login_success(self, username):
        """Handle successful login."""
        self.is_demo_mode = False
        self.user_label.setText(f"👤 {username}")
        self.status_bar.showMessage(f"Logged in as {username}")
        self.load_history()
    
    def logout(self):
        """Logout and show login dialog."""
        api_client.logout()
        self.clear_data()
        self.user_label.setText("Not logged in")
        self.show_login()
    
    def clear_data(self):
        """Clear all displayed data."""
        self.current_data = None
        self.current_summary = None
        self.current_dataset_id = None
        
        self.kpi_total.update_value("0")
        self.kpi_flowrate.update_value("0")
        self.kpi_pressure.update_value("0")
        self.kpi_temp.update_value("0")
        
        self.data_table.setRowCount(0)
        self.download_btn.setEnabled(False)
        
        # Clear charts
        self.pie_chart.axes.clear()
        self.pie_chart.draw()
        self.bar_chart.axes.clear()
        self.bar_chart.draw()
        self.params_chart.axes.clear()
        self.params_chart.draw()
        
        # Clear history
        for item in self.history_items:
            item.deleteLater()
        self.history_items = []
    
    def open_file_dialog(self):
        """Open file dialog to select CSV file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select CSV File", "",
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_path:
            self.upload_file(file_path)
    
    def upload_file(self, file_path):
        """Upload the selected file."""
        self.status_bar.showMessage("Uploading file...")
        self.upload_btn.setEnabled(False)
        self.upload_btn.setText("Uploading...")
        
        self.upload_worker = UploadWorker(file_path)
        self.upload_worker.finished.connect(self.on_upload_finished)
        self.upload_worker.start()
    
    def on_upload_finished(self, success, data):
        """Handle upload completion."""
        self.upload_btn.setEnabled(True)
        self.upload_btn.setText("📤 Upload CSV")
        
        if success:
            self.status_bar.showMessage("File uploaded successfully!")
            self.display_data(data)
            self.load_history()
            QMessageBox.information(self, "Success", "File uploaded and analyzed successfully!")
        else:
            self.status_bar.showMessage("Upload failed")
            QMessageBox.warning(self, "Error", f"Upload failed: {data}")
    
    def display_data(self, data):
        """Display the uploaded data."""
        self.current_data = data.get('data', [])
        self.current_summary = data.get('summary', {})
        self.current_dataset_id = data.get('id')
        
        summary = self.current_summary
        
        # Update KPIs
        self.kpi_total.update_value(str(summary.get('total_equipment', 0)))
        self.kpi_flowrate.update_value(f"{summary.get('avg_flowrate', 0):.1f}")
        self.kpi_pressure.update_value(f"{summary.get('avg_pressure', 0):.1f}")
        self.kpi_temp.update_value(f"{summary.get('avg_temperature', 0):.1f}")
        
        # Update charts
        type_dist = summary.get('type_distribution', {})
        self.pie_chart.plot(type_dist, "Equipment Type Distribution")
        self.bar_chart.plot_count(type_dist, "Equipment Count by Type")
        
        # Update parameters chart
        equipment_stats = summary.get('equipment_stats_by_type', {})
        self.params_chart.plot_parameters(equipment_stats, "Average Parameters by Type")
        
        # Update table
        self.data_table.load_data(self.current_data)
        
        # Enable download button
        self.download_btn.setEnabled(True)
    
    def load_history(self):
        """Load upload history from server."""
        self.history_worker = HistoryWorker()
        self.history_worker.finished.connect(self.on_history_loaded)
        self.history_worker.start()
    
    def on_history_loaded(self, success, data):
        """Handle history load completion."""
        # Clear existing items
        for item in self.history_items:
            item.deleteLater()
        self.history_items = []
        
        if success and isinstance(data, list):
            for dataset in data:
                uploaded_at = dataset.get('uploaded_at', '')
                try:
                    dt = datetime.fromisoformat(uploaded_at.replace('Z', '+00:00'))
                    uploaded_at = dt.strftime('%Y-%m-%d %H:%M')
                except:
                    pass
                
                item = HistoryItem(
                    dataset_id=dataset['id'],
                    filename=dataset['file_name'],
                    uploaded_at=uploaded_at,
                    summary=dataset.get('summary')
                )
                item.clicked.connect(self.load_dataset)
                item.download_clicked.connect(self.download_report_by_id)
                item.delete_clicked.connect(self.delete_dataset)
                
                # Insert before the stretch
                self.history_layout.insertWidget(self.history_layout.count() - 1, item)
                self.history_items.append(item)
    
    def load_dataset(self, dataset_id):
        """Load a specific dataset."""
        self.status_bar.showMessage("Loading dataset...")
        
        self.dataset_worker = DatasetWorker(dataset_id)
        self.dataset_worker.finished.connect(self.on_dataset_loaded)
        self.dataset_worker.start()
    
    def on_dataset_loaded(self, success, data):
        """Handle dataset load completion."""
        if success:
            self.status_bar.showMessage("Dataset loaded")
            self.display_data(data)
        else:
            self.status_bar.showMessage("Failed to load dataset")
            QMessageBox.warning(self, "Error", f"Failed to load dataset: {data}")
    
    def download_report(self):
        """Download report for current dataset."""
        if self.current_dataset_id:
            self.download_report_by_id(self.current_dataset_id)
    
    def download_report_by_id(self, dataset_id):
        """Download report for a specific dataset."""
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save Report", f"equipment_report_{dataset_id}.pdf",
            "PDF Files (*.pdf)"
        )
        
        if save_path:
            self.status_bar.showMessage("Downloading report...")
            success, message = api_client.download_report(dataset_id, save_path)
            
            if success:
                self.status_bar.showMessage("Report downloaded successfully")
                QMessageBox.information(self, "Success", message)
            else:
                self.status_bar.showMessage("Download failed")
                QMessageBox.warning(self, "Error", message)
    
    def delete_dataset(self, dataset_id):
        """Delete a dataset."""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this dataset?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            success, message = api_client.delete_dataset(dataset_id)
            
            if success:
                self.status_bar.showMessage("Dataset deleted")
                self.load_history()
                
                if self.current_dataset_id == dataset_id:
                    self.clear_data()
            else:
                QMessageBox.warning(self, "Error", message)
    
    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self, "About ChemVisualizer",
            """<h2>Chemical Equipment Parameter Visualizer</h2>
            <p>Version 1.0.0</p>
            <p>A hybrid web + desktop application for visualizing and analyzing 
            chemical equipment data.</p>
            <p><b>Features:</b></p>
            <ul>
                <li>CSV file upload and analysis</li>
                <li>Interactive data visualization</li>
                <li>PDF report generation</li>
                <li>History management</li>
            </ul>
            <p>© 2026 Chemical Equipment Visualizer</p>
            """
        )


def main():
    """Main entry point."""
    app = QApplication(sys.argv)
    
    # Set application-wide font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Set application style
    app.setStyle("Fusion")
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
