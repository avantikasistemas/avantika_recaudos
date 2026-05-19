import sys
import os
import pyodbc
from dotenv import load_dotenv
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit,
    QPushButton, QVBoxLayout, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIntValidator

load_dotenv()


def get_connection():
    driver = os.getenv("DRIVER", "ODBC Driver 18 for SQL Server")
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASS")
    host = os.getenv("DB_HOST")
    port = os.getenv("DB_PORT", "1433")
    database = os.getenv("DB_NAME")
    encrypt = os.getenv("ENCRYPT", "no")
    trust_cert = os.getenv("TRUST_CERTIFICATE", "yes")

    conn_str = (
        f"DRIVER={{{driver}}};"
        f"SERVER={host},{port};"
        f"DATABASE={database};"
        f"UID={user};"
        f"PWD={password};"
        f"Encrypt={encrypt};"
        f"TrustServerCertificate={trust_cert};"
    )
    return pyodbc.connect(conn_str)


class RecaudoApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Actualizar Recaudo")
        self.setFixedSize(340, 160)
        self._init_ui()
        self._center_window()

    def _init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(12)

        label = QLabel("Valor Recaudo")
        label.setAlignment(Qt.AlignLeft)

        self.input_valor = QLineEdit()
        self.input_valor.setPlaceholderText("Ingrese un valor numérico")
        self.input_valor.setValidator(QIntValidator(0, 2_147_483_647, self))

        self.btn_actualizar = QPushButton("Actualizar")
        self.btn_actualizar.setFixedHeight(34)
        self.btn_actualizar.clicked.connect(self.actualizar_consecutivo)

        layout.addWidget(label)
        layout.addWidget(self.input_valor)
        layout.addWidget(self.btn_actualizar)

        self.setLayout(layout)

    def _center_window(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    def actualizar_consecutivo(self):
        valor_texto = self.input_valor.text().strip()

        if not valor_texto:
            QMessageBox.warning(self, "Campo requerido", "El campo 'Valor Recaudo' no puede estar vacío.")
            self.input_valor.setFocus()
            return

        if not valor_texto.isdigit():
            QMessageBox.warning(self, "Valor inválido", "El valor debe ser un número entero positivo.")
            self.input_valor.setFocus()
            return

        valor = int(valor_texto)

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE dbo.recaudos_cartera SET valor = ? WHERE tipo = 'RGC'",
                valor
            )
            conn.commit()
            cursor.close()
            conn.close()

            QMessageBox.information(
                self,
                "Actualización exitosa",
                f"El valor de recaudo se ha actualizado exitosamente a {valor}."
            )
            self.input_valor.clear()

        except pyodbc.Error as e:
            QMessageBox.critical(
                self,
                "Error de base de datos",
                f"No se pudo actualizar el valor:\n{e}"
            )


def main():
    app = QApplication(sys.argv)
    window = RecaudoApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
