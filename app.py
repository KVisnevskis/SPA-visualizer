import sys
from PyQt5.QtWidgets import QApplication, QFileDialog
from data_utils import load_h5_data
from cluster_visualizer import ClusterVisualizer

def main():
    app = QApplication(sys.argv)
    file_path, _ = QFileDialog.getOpenFileName(None, "Select .h5 File", "", "HDF5 Files (*.h5);;All Files (*)")
    if not file_path:
        print("No file selected. Exiting.")
        return
    data = load_h5_data(file_path)
    viewer = ClusterVisualizer(data)
    viewer.resize(800, 600)
    viewer.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
