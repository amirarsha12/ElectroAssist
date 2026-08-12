import logging
import sys
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from app.services.power_calculator import (
    calculate_power_from_current_resistance,
    calculate_power_from_voltage_current,
    calculate_power_from_voltage_resistance,
    format_power,
)
from app.services.led_resistor import (
    calculate_led_resistor,
    format_power as format_led_power,
    format_resistance as format_led_resistance,
)
from PySide6.QtWidgets import QPlainTextEdit

from app.services.resistor_color import (
    DIGIT_COLORS,
    MULTIPLIER_COLORS,
    TOLERANCE_COLORS,
    calculate_resistor,
    format_resistance,
)

from PySide6.QtWidgets import (
    QApplication,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QPushButton,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


from app.config.settings import settings
from app.core.exceptions import ValidationError
from app.core.logging_config import configure_logging
from app.services.calculator import (
    calculate_current,
    calculate_resistance,
    calculate_voltage,
)
from app.services.database import ComponentRepository
from PySide6.QtWidgets import QComboBox


logger = logging.getLogger(__name__)
class ResistorWidget(QWidget):
    """Draw a resistor with four color bands."""

    COLOR_MAP = {
        "Black": "#000000",
        "Brown": "#8B4513",
        "Red": "#FF0000",
        "Orange": "#FFA500",
        "Yellow": "#FFD700",
        "Green": "#008000",
        "Blue": "#0000FF",
        "Violet": "#8A2BE2",
        "Grey": "#808080",
        "White": "#FFFFFF",
        "Gold": "#D4AF37",
        "Silver": "#C0C0C0",
    }

    def __init__(self) -> None:
        super().__init__()

        self.bands = [
            "Brown",
            "Black",
            "Red",
            "Gold",
        ]

        self.setMinimumHeight(220)

    def set_bands(
        self,
        band1: str,
        band2: str,
        multiplier: str,
        tolerance: str,
    ) -> None:
        """Update resistor band colors."""

        self.bands = [
            band1,
            band2,
            multiplier,
            tolerance,
        ]

        self.update()

    def paintEvent(self, event) -> None:
        """Draw the resistor."""

        painter = QPainter(self)
        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        width = self.width()
        height = self.height()

        center_y = height // 2

        # Wires
        painter.setPen(
            QPen(
                QColor("#777777"),
                5,
            )
        )

        painter.drawLine(
            40,
            center_y,
            170,
            center_y,
        )

        painter.drawLine(
            width - 170,
            center_y,
            width - 40,
            center_y,
        )

        # Resistor body
        body_x = 170
        body_width = width - 340
        body_height = 90
        body_y = center_y - body_height // 2

        painter.setBrush(
            QColor("#D8B27C")
        )

        painter.setPen(
            QPen(
                QColor("#444444"),
                2,
            )
        )

        painter.drawRoundedRect(
            body_x,
            body_y,
            body_width,
            body_height,
            20,
            20,
        )

        # Color bands
        band_width = 18

        positions = [
            body_x + 50,
            body_x + 95,
            body_x + 140,
            body_x + body_width - 65,
        ]

        for color_name, x in zip(
            self.bands,
            positions,
        ):
            color = QColor(
                self.COLOR_MAP.get(
                    color_name,
                    "#000000",
                )
            )

            painter.setBrush(color)

            painter.drawRect(
                x,
                body_y,
                band_width,
                body_height,
            )


class MainWindow(QMainWindow):
    """Main ElectroAssist desktop window."""

    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle(settings.app_name)
        self.resize(850, 560)

        self.repository = ComponentRepository(
            settings.database_path
        )



        self.ai_service = None

        self.ai_service = None
        self.resistor_widget = ResistorWidget()

        self._build_ui()
        self._load_components()

    def _build_ui(self) -> None:
        """Build the main application interface."""

        tabs = QTabWidget()

        tabs.addTab(
            self._calculator_tab(),
            "Calculator",
        )
        tabs.addTab(
            self._power_calculator_tab(),
            "Power Calculator",
        )
        tabs.addTab(
            self._led_resistor_tab(),
            "LED Resistor",
        )   

        tabs.addTab(
            self._assistant_tab(),
            "Assistant",
        )
        tabs.addTab(
            self._resistor_color_tab(),
            "Resistor Color",
        )

        self.setCentralWidget(tabs)
        #__________________________
        #Power Calculator
        #__________________________
    def _power_calculator_tab(self) -> QWidget:
        """Create the electrical power calculator tab."""

        widget = QWidget()
        layout = QVBoxLayout(widget)

        group = QGroupBox(
            "Electrical Power Calculator"
    )

        form = QFormLayout(group)

        self.power_mode = QComboBox()

        self.power_mode.addItems(
            [
                "Voltage + Current",
                "Voltage + Resistance",
                "Current + Resistance",
            ]
    )

        self.power_value_1 = QLineEdit()
        self.power_value_2 = QLineEdit()

        self.power_value_1.setPlaceholderText(
            "Enter value"
    )

        self.power_value_2.setPlaceholderText(
            "Enter value"
    )

        self.power_label_1 = QLabel("Voltage (V):")
        self.power_label_2 = QLabel("Current (A):")

        form.addRow(
            "Calculation:",
            self.power_mode,
    )

        form.addRow(
            self.power_label_1,
            self.power_value_1,
    )

        form.addRow(
            self.power_label_2,
            self.power_value_2,
    )

        calculate_button = QPushButton(
            "Calculate Power"
    )

        calculate_button.clicked.connect(
            self._calculate_power
    )

        self.power_result = QLabel(
            "Enter two values and calculate."
    )

        self.power_result.setWordWrap(True)

        self.power_mode.currentIndexChanged.connect(
            self._update_power_inputs
    )

        layout.addWidget(group)
        layout.addWidget(calculate_button)
        layout.addWidget(self.power_result)
        layout.addStretch()

        return widget

    def _update_power_inputs(self) -> None:
        """Update input labels according to the selected formula."""

        mode = self.power_mode.currentIndex()

        if mode == 0:
            self.power_label_1.setText(
                "Voltage (V):"
        )

            self.power_label_2.setText(
                "Current (A):"
        )

        elif mode == 1:
            self.power_label_1.setText(
                "Voltage (V):"
        )

            self.power_label_2.setText(
                "Resistance (Ω):"
        )

        else:
            self.power_label_1.setText(
                "Current (A):"
        )

            self.power_label_2.setText(
                "Resistance (Ω):"
        )

        self.power_value_1.clear()
        self.power_value_2.clear()
        self.power_result.setText(
        "Enter two values and calculate."
    )
    def _calculate_power(self) -> None:
        """Calculate electrical power from the selected inputs."""

        try:
            value_1 = float(
                self.power_value_1.text().strip()
        )

            value_2 = float(
                self.power_value_2.text().strip()
        )

            mode = self.power_mode.currentIndex()

            if mode == 0:
                result = (
                    calculate_power_from_voltage_current(
                        voltage=value_1,
                        current=value_2,
                )
            )

                formula = "P = V × I"

            elif mode == 1:
                result = (
                    calculate_power_from_voltage_resistance(
                        voltage=value_1,
                        resistance=value_2,
                )
            )

                formula = "P = V² / R"

            else:
                result = (
                    calculate_power_from_current_resistance(
                        current=value_1,
                        resistance=value_2,
                )
            )

                formula = "P = I² × R"

            power = format_power(
                result.power
        )

            self.power_result.setText(
                f"Power: {power}\n"
                f"Formula: {formula}"
        )

        except ValueError:
            logger.warning(
                "Invalid numeric input in power calculator."
        )

            self.power_result.setText(
                "⚠ Invalid input.\n"
                "Please enter valid numbers."
        )

        except ValidationError as exc:
            logger.warning(
            "Power calculator validation error: %s",
                exc,
        )

            self.power_result.setText(
                f"⚠ {exc}"
        )

        except Exception:
            logger.exception(
                "Unexpected power calculator error."
        )

            self.power_result.setText(
                "Something went wrong. "
                "Check the application log."
        )
    def _led_resistor_tab(self) -> QWidget:
        """Create the LED resistor calculator tab."""

        widget = QWidget()
        layout = QVBoxLayout(widget)

        group = QGroupBox(
            "LED Resistor Calculator"
    )

        form = QFormLayout(group)

        self.led_supply_voltage = QLineEdit()
        self.led_forward_voltage = QLineEdit()
        self.led_current = QLineEdit()

        self.led_supply_voltage.setPlaceholderText(
            "Example: 5"
    )

        self.led_forward_voltage.setPlaceholderText(
            "Example: 2"
    )

        self.led_current.setPlaceholderText(
            "Example: 20"
    )

        form.addRow(
            "Supply Voltage (V):",
            self.led_supply_voltage,
    )

        form.addRow(
            "LED Forward Voltage (V):",
            self.led_forward_voltage,
    )

        form.addRow(
            "LED Current (mA):",
            self.led_current,
    )

        calculate_button = QPushButton(
            "Calculate Resistor"
    )

        calculate_button.clicked.connect(
            self._calculate_led_resistor
    )

        self.led_result = QLabel(
            "Enter the LED values."
    )

        self.led_result.setWordWrap(True)

        layout.addWidget(group)
        layout.addWidget(calculate_button)
        layout.addWidget(self.led_result)
        layout.addStretch()

        return widget
    def _calculate_led_resistor(self) -> None:
        """Calculate the resistor required for an LED."""

        try:
            supply_voltage = float(
                self.led_supply_voltage.text().strip()
        )

            led_voltage = float(
                self.led_forward_voltage.text().strip()
        )

            led_current = float(
                self.led_current.text().strip()
        )

            result = calculate_led_resistor(
                supply_voltage=supply_voltage,
                led_voltage=led_voltage,
                led_current_ma=led_current,
        )

            resistance = format_led_resistance(
                result.resistance
        )

            power = format_led_power(
                result.power
        )

            self.led_result.setText(
                f"Recommended Resistance: {resistance}\n"
                f"Voltage Drop: {result.voltage_drop:.4g} V\n"
                f"Resistor Power: {power}\n\n"
                f"Use a resistor rated above {power}."
        )

        except ValueError:
            logger.warning(
                "Invalid numeric input in LED resistor calculator."
        )

            self.led_result.setText(
                "⚠ Invalid input.\n"
                "Please enter valid numbers."
        )

        except ValidationError as exc:
            logger.warning(
                "LED resistor validation error: %s",
                exc,
        )

            self.led_result.setText(
            f"⚠ {exc}"
        )

        except Exception:
            logger.exception(
                "Unexpected LED resistor calculator error."
        )

            self.led_result.setText(
                "Something went wrong. "
                "Check the application log."
        )

    # -----------------------------
    # Calculator
    # -----------------------------

    def _calculator_tab(self) -> QWidget:
        """Create calculator tab."""

        widget = QWidget()
        layout = QVBoxLayout(widget)

        group = QGroupBox("Ohm's Law")
        form = QFormLayout(group)

        self.voltage_input = QLineEdit()
        self.current_input = QLineEdit()
        self.resistance_input = QLineEdit()

        form.addRow(
            "Voltage (V):",
            self.voltage_input,
        )

        form.addRow(
            "Current (A):",
            self.current_input,
        )

        form.addRow(
            "Resistance (Ω):",
            self.resistance_input,
        )

        buttons = QHBoxLayout()

        voltage_button = QPushButton(
            "Calculate Voltage"
        )

        current_button = QPushButton(
            "Calculate Current"
        )

        resistance_button = QPushButton(
            "Calculate Resistance"
        )

        voltage_button.clicked.connect(
            self._calculate_voltage
        )

        current_button.clicked.connect(
            self._calculate_current
        )

        resistance_button.clicked.connect(
            self._calculate_resistance
        )

        buttons.addWidget(voltage_button)
        buttons.addWidget(current_button)
        buttons.addWidget(resistance_button)

        self.calculator_result = QLabel(
            "Enter two values and calculate the third."
        )

        self.calculator_result.setWordWrap(True)

        layout.addWidget(group)
        layout.addLayout(buttons)
        layout.addWidget(self.calculator_result)
        layout.addStretch()

        return widget

    def _number(
        self,
        field: QLineEdit,
        name: str,
    ) -> float:
        """Convert input text to a valid number."""

        text = field.text().strip()

        try:
            return float(text)

        except ValueError as exc:
            raise ValidationError(
                f"{name} must be a valid number."
            ) from exc

    def _calculate_voltage(self) -> None:
        """Calculate voltage."""

        try:
            current = self._number(
                self.current_input,
                "Current",
            )

            resistance = self._number(
                self.resistance_input,
                "Resistance",
            )

            result = calculate_voltage(
                current,
                resistance,
            )

            self.calculator_result.setText(
                f"Voltage = {result:.4g} V"
            )

        except ValidationError as exc:

            logger.warning(
                "Invalid voltage calculation: %s",
                exc,
            )

            self.calculator_result.setText(
                f"Error: {exc}"
            )

    def _calculate_current(self) -> None:
        """Calculate current."""

        try:
            voltage = self._number(
                self.voltage_input,
                "Voltage",
            )

            resistance = self._number(
                self.resistance_input,
                "Resistance",
            )

            result = calculate_current(
                voltage,
                resistance,
            )

            self.calculator_result.setText(
                f"Current = {result:.4g} A"
            )

        except ValidationError as exc:

            logger.warning(
                "Invalid current calculation: %s",
                exc,
            )

            self.calculator_result.setText(
                f"Error: {exc}"
            )

    def _calculate_resistance(self) -> None:
        """Calculate resistance."""

        try:
            voltage = self._number(
                self.voltage_input,
                "Voltage",
            )

            current = self._number(
                self.current_input,
                "Current",
            )

            result = calculate_resistance(
                voltage,
                current,
            )

            self.calculator_result.setText(
                f"Resistance = {result:.4g} Ω"
            )

        except ValidationError as exc:

            logger.warning(
                "Invalid resistance calculation: %s",
                exc,
            )

            self.calculator_result.setText(
                f"Error: {exc}"
            )

    # -----------------------------
    # Components
    # -----------------------------

    def _components_tab(self) -> QWidget:
        """Create components tab."""

        widget = QWidget()
        layout = QVBoxLayout(widget)

        search_layout = QHBoxLayout()

        self.component_search = QLineEdit()

        self.component_search.setPlaceholderText(
            "Search resistor, LED, transistor..."
        )

        search_button = QPushButton("Search")

        search_button.clicked.connect(
            self._load_components
        )

        search_layout.addWidget(
            self.component_search
        )

        search_layout.addWidget(
            search_button
        )

        self.component_list = QListWidget()

        layout.addLayout(search_layout)
        layout.addWidget(self.component_list)

        return widget

    def _load_components(self) -> None:
        """Load components from database."""

        if not hasattr(
            self,
            "component_list",
        ):
            return

        query = self.component_search.text()

        self.component_list.clear()

        components = self.repository.search(
            query
        )

        for component in components:

            self.component_list.addItem(
                f"{component.name} | "
                f"{component.category} | "
                f"{component.value}"
            )

            # -----------------------------
            # Resistor Color Code
            # -----------------------------

    def _resistor_color_tab(self) -> QWidget:
        """Create the four-band resistor color calculator."""

        widget = QWidget()
        layout = QVBoxLayout(widget)

        group = QGroupBox(
        "4-Band Resistor Color Code"
    )

        form = QFormLayout(group)

        self.band1 = QComboBox()
        self.band2 = QComboBox()
        self.multiplier_band = QComboBox()
        self.tolerance_band = QComboBox()

        self.band1.addItems(
            DIGIT_COLORS.keys()
    )

        self.band2.addItems(
            DIGIT_COLORS.keys()
    )

        self.multiplier_band.addItems(
            MULTIPLIER_COLORS.keys()
    )

        self.tolerance_band.addItems(
            TOLERANCE_COLORS.keys()
    )

        # Example:
        # Brown - Black - Red - Gold
        self.band1.setCurrentText("Brown")
        self.band2.setCurrentText("Black")
        self.multiplier_band.setCurrentText("Red")
        self.tolerance_band.setCurrentText("Gold")

        form.addRow(
            "Band 1:",
            self.band1,
    )

        form.addRow(
            "Band 2:",
            self.band2,
    )

        form.addRow(
            "Multiplier:",
            self.multiplier_band,
    )

        form.addRow(
            "Tolerance:",
            self.tolerance_band,
    )

        calculate_button = QPushButton(
            "Calculate Resistance"
    )

        calculate_button.clicked.connect(
            self._calculate_resistor_color
    )

        self.resistor_result = QLabel(
            "Select the resistor colors."
    )
        self.resistor_visual = ResistorWidget()

        self.resistor_result.setWordWrap(True)
        layout.addWidget(
            self.resistor_visual
        )
        layout.addWidget(group)
        layout.addWidget(calculate_button)
        layout.addWidget(self.resistor_result)
        layout.addStretch()

        return widget


    def _calculate_resistor_color(self) -> None:
        """Calculate resistance from selected colors."""

        try:
            self.resistor_visual.set_bands(
                self.band1.currentText(),
                self.band2.currentText(),
                self.multiplier_band.currentText(),
                self.tolerance_band.currentText(),
            )
            result = calculate_resistor(
                self.band1.currentText(),
                self.band2.currentText(),
                self.multiplier_band.currentText(),
                self.tolerance_band.currentText(),
        )

            resistance = format_resistance(
                result.resistance
        )

            minimum = format_resistance(
                result.minimum
        )

            maximum = format_resistance(
                result.maximum
        )

            self.resistor_result.setText(
                f"Resistance: {resistance}\n"
                f"Tolerance: ±{result.tolerance:g}%\n"
                f"Range: {minimum} - {maximum}"
        )

        except ValidationError as exc:

            logger.warning(
                "Invalid resistor color calculation: %s",
                exc,
        )

            self.resistor_result.setText(
                f"Error: {exc}"
        )

        except Exception:

            logger.exception(
            "   Unexpected resistor calculator error."
        )

            self.resistor_result.setText(
                "Something went wrong. "
                "Check the application log."
        )

    # -----------------------------
    #ai_service
    # Assistant
    # -----------------------------

    def _assistant_tab(self) -> QWidget:
        """Create the ElectroAssist AI chat interface."""

        widget = QWidget()
        layout = QVBoxLayout(widget)

        title = QLabel("🤖 ElectroAssist Assistant")
        title.setObjectName("assistantTitle")

        self.chat_history = QPlainTextEdit()
        self.chat_history.setReadOnly(True)

        self.chat_history.setPlaceholderText(
            "Your conversation will appear here..."
    )

        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText(
            "Ask an electronics question..."
    )

        send_button = QPushButton("Send")

        send_button.clicked.connect(
            self._send_message
    )

        self.chat_input.returnPressed.connect(
            self._send_message
    )

        input_layout = QHBoxLayout()

        input_layout.addWidget(
            self.chat_input
    )

        input_layout.addWidget(
            send_button
    )

        layout.addWidget(title)
        layout.addWidget(self.chat_history)
        layout.addLayout(input_layout)

        self._add_assistant_message(
            "Hello! 👋\n"
            "I'm ElectroAssist. Ask me anything "
            "about electronics."
    )
        return widget
    def _send_message(self) -> None:
        """Handle a message sent to the offline assistant."""

        message = self.chat_input.text().strip()

        if not message:
            return

        self._add_user_message(message)

        self.chat_input.clear()

        if self.ai_service is None:
            self._add_assistant_message(
                "Assistant AI is not included in this version.\n\n"
                "The AI module will be added in a future release."
        )
            return

        try:
            self._add_assistant_message(
                "Thinking..."
        )

            response = self.ai_service.ask(
                message
        )

            self.chat_history.undo()

            self._add_assistant_message(
                response
        )

        except Exception:
            logger.exception(
                "AI request failed."
        )

            self.chat_history.undo()

            self._add_assistant_message(
                "⚠ I couldn't connect to the AI service.\n\n"
                "Please check your API key and internet "
                "connection."
        )
    def _add_user_message(self, message: str) -> None:
        """Display a user message in the chat."""

        self.chat_history.appendPlainText(
            f"You:\n{message}\n"
        )


    def _add_assistant_message(self, message: str) -> None:
        """Display an assistant message in the chat."""

        self.chat_history.appendPlainText(
            f"🤖 ElectroAssist:\n{message}\n"
        )
    def _ask_assistant(self) -> None:
        """Process an assistant question."""

        try:

            response = self.ai_service.explain(
                self.question_input.toPlainText()
            )

            self.answer.setPlainText(
                response
            )

        except Exception:

            logger.exception(
                "Unexpected assistant error"
            )

            self.answer.setPlainText(
                "Something went wrong. "
                "Check the application log."
            )


def run_app() -> None:
    """Create and run ElectroAssist."""

    configure_logging()

    logger.info(
        "Starting ElectroAssist"
    )

    app = QApplication(sys.argv)

    window = MainWindow()

    window.show()

    sys.exit(app.exec())
    #try: