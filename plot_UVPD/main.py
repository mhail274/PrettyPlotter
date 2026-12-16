import sys
import os
import matplotlib.pyplot as plt
import scienceplots

from datetime import datetime
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QApplication, QMainWindow, QFileDialog, QVBoxLayout, QPushButton, QLineEdit, QPlainTextEdit
from PySide6.QtCore import Qt, QObject, QThread, Signal, QFile, Slot
import sys
from pathlib import Path
from UVPD_plot import UVPD_plotting

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

os.environ["QT_LOGGING_RULES"] = "qt.gui.icc.warning=false"

cm_style = [
            "science",
            "vibrant",
            "no-latex",
            {
                "text.usetex": False,
                "font.family": "serif",
                "font.serif": ["cmr10"],
                "mathtext.fontset": "cm",
                "axes.formatter.use_mathtext": True,
                "font.size": 8.5,
                "axes.labelsize": 8.5,
                "xtick.labelsize": 8.5,
                "ytick.labelsize": 8.5,
                "legend.fontsize": 8,
            },
        ]

now = datetime.now()
now_formatted = now.strftime("[%Y-%m-%d %H:%M:%S]")

class PrettyPlotterApp:
    def __init__(self):
        loader = QUiLoader()
        ui_file_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "mainwindow.ui"))
        
        if not os.path.exists(ui_file_path):
            print(f"Failed to find layout file at: {ui_file_path}")
            sys.exit(-1)
            
        # 💡 Pass the string path directly, and REMOVE 'self' to fix the TypeError!
        self.ui = loader.load(ui_file_path)
        
        if not self.ui:
            print("Failed to parse and load layout UI components.")
            sys.exit(-1)

        # 2. Extract specific Widget instances by their updated XML objectNames
        self.btn_browse_pe = self.ui.findChild(QPushButton, "browse_PE")
        self.btn_browse_vgfc = self.ui.findChild(QPushButton, "browse_VGFC")
        self.btn_dir_name = self.ui.findChild(QPushButton, "browse_dir_name")
        self.compound_name = self.ui.findChild(QPushButton, "")
        self.btn_plot = self.ui.findChild(QPushButton, "plotButton")
        self.btn_save = self.ui.findChild(QPushButton, "saveButton")
        
        self.input_pe = self.ui.findChild(QLineEdit, "PE_input")
        self.input_root = self.ui.findChild(QLineEdit, "root_input")
        self.input_vgfc = self.ui.findChild(QLineEdit, "vgfc_input")
        self.input_colour = self.ui.findChild(QLineEdit, "colour_input")
        self.input_compname = self.ui.findChild(QLineEdit, "name_input")
        self.input_dir_name = self.ui.findChild(QLineEdit, "dir_input")
        
        self.plot_container = self.ui.findChild(object, "plotContainer") # Target layout frame
        self.output_log = self.ui.findChild(QPlainTextEdit, "output_log")

        # Initialize canvas infrastructure
        self.setup_embedded_canvas()

        # 3. Bind UI interaction triggers (Signals) to functions (Slots)
        self.btn_browse_pe.clicked.connect(self.handle_pe_browse)
        self.btn_browse_vgfc.clicked.connect(self.handle_vgfc_browse)
        self.btn_plot.clicked.connect(self.execute_plot_logic)
        self.btn_save.clicked.connect(self.execute_save_logic)

    def setup_embedded_canvas(self):
        """Prepares the container area to dynamically hold the plot visualization."""
        cm_style = [
            "science",
            "vibrant",
            "no-latex",
            {
                "text.usetex": False,
                "font.family": "serif",
                "font.serif": ["cmr10"],
                "mathtext.fontset": "cm",
                "axes.formatter.use_mathtext": True,
                "font.size": 8.5,
                "axes.labelsize": 8.5,
                "xtick.labelsize": 8.5,
                "ytick.labelsize": 8.5,
                "legend.fontsize": 8,
            },
        ]
        with plt.style.context(cm_style):
            self.fig = Figure(figsize=(5, 3.5), dpi=100)
            self.axes = self.fig.add_subplot(111)
            self.canvas = FigureCanvas(self.fig)
            self.fig.tight_layout()
            self.canvas.draw()

        layout = QVBoxLayout(self.plot_container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.canvas)

    # 4. Program Your Interactive Functions (Slots)

    @Slot()
    def handle_pe_browse(self):
        """Triggers native window file search for the PE CSV path."""
        path, _ = QFileDialog.getOpenFileName(self.ui, "Select PE Data", "", "CSV Files (*.csv)")
        if path:
            self.input_pe.setText(path)
            self.output_log.appendPlainText(now_formatted + ": " + f"Loaded PE File path: {path}")

    @Slot()
    def handle_vgfc_browse(self):
        """Triggers native window file search for the VG|FC CSV path."""
        path, _ = QFileDialog.getOpenFileName(self.ui, "Select VG|FC Output", "", "CSV Files (*.csv)")
        if path:
            self.input_vgfc.setText(path)
            self.output_log.appendPlainText(now_formatted + ": " + f"Loaded VG|FC File path: {path}")

    @Slot()
    def handle_dirname_browse(self):
         """Triggers native window file search for directory that figure will be saved to."""
         path, _ = QFileDialog.getExistingDirectory(self.ui, "Select directory", "Folder") # this doesn't work????
         if path:
                self.input_dir_name.setText(path)
                self.output_log.appendPlainText(now_formatted + ": " + f"Loaded directory name: {path}")

    @Slot()
    def execute_plot_logic(self):
        """Gathers string variables from UI entries and invokes your plotting logic."""
        # A. Pull configuration values out of line input blocks
        pe_file = self.input_pe.text()
        vgfc_file = self.input_vgfc.text()
        roots_string = self.input_root.text()
        hex_color = self.input_colour.text().strip() or "#ffbe0b" # Fallback color
        compound = self.input_compname.text()

        print(type(pe_file))
        print(type(vgfc_file))

        # roots_split = roots_string.split()
        roots = [int(x.strip()) for x in roots_string.replace(",", " ").split() if x.strip().isdigit()]

        plotting = UVPD_plotting(roots, vgfc_file, pe_file, compound)

        self.output_log.appendPlainText(now_formatted + ": " + "Running calculation models...")

        # B. Clear the existing figure before writing new layers
        self.axes.clear()


        cm_style = [
            "science",
            "vibrant",
            "no-latex",
            {
                "text.usetex": False,
                "font.family": "serif",
                "font.serif": ["cmr10"],
                "mathtext.fontset": "cm",
                "axes.formatter.use_mathtext": True,
                "font.size": 10,
                "axes.labelsize": 10,
                "xtick.labelsize": 10,
                "ytick.labelsize": 10,
                "legend.fontsize": 12,
            },
        ]

        with plt.style.context(cm_style):
            self.fig.clear()
            self.axes = self.fig.add_subplot(111)
            plotting.plot_ALL(vgfc_file, pe_file, roots, compound, self.axes)
            # Re-apply font overrides after plot_ALL's internal style context exits
            plt.rcParams.update(cm_style[-1])
            self.axes.xaxis.label.set_size(10)
            self.axes.yaxis.label.set_size(10)
            self.fig.tight_layout()
            self.canvas.draw()

        # C. Inform your graphical panel component to redraw itself on screen
        # self.canvas.draw()
        self.canvas.show()
        self.output_log.appendPlainText("Plot updated successfully!")

    @Slot()
    def execute_save_logic(self):
        """Handles saving down standard images directly from your window display."""
        path, _ = QFileDialog.getSaveFileName(self.ui, "Export Plot Layout", "", "PNG Image (*.png);;JPEG Image (*.jpg)")
        if path:
            self.fig.savefig(path, dpi=400)
            self.output_log.appendPlainText(now_formatted + ": " + f"Image exported successfully to: {path}")


class main(QtCore.QObject):
    
        def __init__(self):
               
                super().__init__()
                loader = QUiLoader()
                self.window = loader.load("mainwindow.ui")

if __name__ == "__main__":
        app = QtWidgets.QApplication(sys.argv)

        import platform
        if platform.system() == "Windows":
            import ctypes
            myappid = 'mycompany.Spectroplotter.uvpd.1.0' # Any unique identifier string
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

        gui = PrettyPlotterApp()

        icon_path = r'C:\Users\mylh2\Documents\plot_UVPD\GUI_logo.png'

        if os.path.exists(icon_path):
            app_icon = QtGui.QIcon(icon_path)
            gui.ui.setWindowIcon(app_icon) # Applies icon to the window top bar
            app.setWindowIcon(app_icon)    # Applies icon to the Windows taskbar anchor panel
        else:
            print(f"⚠️ Warning: Could not find icon file at {icon_path}")
        
        gui.ui.show()
        sys.exit(app.exec())