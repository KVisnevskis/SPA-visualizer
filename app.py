import sys
from PyQt5.QtWidgets import QApplication, QFileDialog
from data_utils import load_h5_data
from cluster_visualizer import ClusterVisualizer

def choose_file(argv):
    if len(argv) > 1:
        return argv[1]

    file_path, _ = QFileDialog.getOpenFileName(None, "Select .h5 File", "", "HDF5 Files (*.h5);;All Files (*)")
    return file_path

def main():
    app = QApplication(sys.argv)
    file_path = choose_file(sys.argv)
    if not file_path:
        print("No file selected. Exiting.")
        return
    data = load_h5_data(file_path)
    if not data:
        print(f"No tabular runs found in {file_path}.")
        return
    viewer = ClusterVisualizer(data)
    viewer.resize(800, 600)
    viewer.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
