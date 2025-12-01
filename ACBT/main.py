import tkinter as tk
from tkinter import ttk, messagebox
import math


class LogicEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("🔌 Logic Circuit Simulator")
        self.root.geometry("1400x800")
        self.root.configure(bg='#2b2b2b')

        # Основные переменные
        self.elements = []
        self.connections = []
        self.inputs = []
        self.outputs = []
        self.selected_tool = None
        self.dragging = None
        self.connection_start = None
        self.temp_line = None
        self.temp_circle = None
        self.element_counter = 0
        self.wire_id_counter = 0

        # Константы для лучшего определения соединений
        self.CONNECTION_RADIUS = 15

        # Стили
        self.setup_styles()

        # Создание интерфейса
        self.create_widgets()

        # Привязка событий
        self.bind_events()

    def setup_styles(self):
        self.style = ttk.Style()
        self.style.configure('Modern.TFrame', background='#3c3c3c')
        self.style.configure('Tool.TButton', font=('Arial', 10), padding=10)
        self.style.configure('Action.TButton', font=('Arial', 9), padding=8)

    def create_widgets(self):
        # Основной контейнер
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Холст для схемы
        canvas_frame = ttk.LabelFrame(main_container, text="🎯 Circuit Diagram", padding="10")
        canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        self.canvas = tk.Canvas(canvas_frame, bg='#1e1e1e', highlightthickness=0,
                                relief='flat', cursor="crosshair")
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Боковая панель инструментов
        sidebar = ttk.Frame(main_container, width=300, style='Modern.TFrame')
        sidebar.pack(side=tk.RIGHT, fill=tk.Y)
        sidebar.pack_propagate(False)

        # Заголовок панели инструментов
        title_label = tk.Label(sidebar, text="🧩 Logic Circuit Simulator",
                               bg='#3c3c3c', fg='white', font=('Arial', 14, 'bold'))
        title_label.pack(pady=20)

        # Элементы схемы
        elements_section = ttk.LabelFrame(sidebar, text="📥 Circuit Elements", padding="10")
        elements_section.pack(fill=tk.X, padx=10, pady=5)

        elements = [
            ("🔵 INPUT", "input", '#4CAF50'),
            ("🟢 OUTPUT", "output", '#2196F3'),
            ("🟡 AND", "and", '#FF9800'),
            ("🟡 NAND", "nand", '#FFA726'),
            ("🟠 OR", "or", '#FF5722'),
            ("🟠 NOR", "nor", '#FF7043'),
            ("🟣 XOR", "xor", '#9C27B0'),
            ("🟣 XNOR", "xnor", '#BA68C8'),
            ("🔴 NOT", "not", '#E91E63')
        ]

        for text, type_, color in elements:
            btn = tk.Button(elements_section, text=text,
                            bg=color, fg='white', font=('Arial', 10, 'bold'),
                            relief='raised', bd=3, height=1, width=20,
                            command=lambda t=type_: self.select_tool(t))
            btn.pack(fill=tk.X, pady=2)

        # Разделитель
        separator = ttk.Separator(sidebar, orient='horizontal')
        separator.pack(fill=tk.X, padx=10, pady=15)

        # Действия
        actions_section = ttk.LabelFrame(sidebar, text="⚡ Actions", padding="10")
        actions_section.pack(fill=tk.X, padx=10, pady=5)

        actions = [
            ("📊 Truth Table", self.generate_truth_table, '#9C27B0'),
            ("🧹 Clear Circuit", self.clear_canvas, '#F44336'),
            ("🔍 Test Circuit", self.test_circuit, '#009688'),
        ]

        for text, command, color in actions:
            btn = tk.Button(actions_section, text=text,
                            bg=color, fg='white', font=('Arial', 10, 'bold'),
                            relief='raised', bd=3, height=1, width=20,
                            command=command)
            btn.pack(fill=tk.X, pady=3)

        # Информация о схеме
        info_frame = ttk.LabelFrame(sidebar, text="📈 Circuit Info", padding="10")
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        self.info_label = tk.Label(info_frame, text="Elements: 0\nConnections: 0\nInputs: 0\nOutputs: 0",
                                   bg='#3c3c3c', fg='#CCCCCC', font=('Arial', 10),
                                   justify=tk.LEFT)
        self.info_label.pack(fill=tk.X)

        # Статусная строка
        status_frame = ttk.Frame(sidebar, style='Modern.TFrame')
        status_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)

        self.status = tk.Label(status_frame,
                               text="🚀 Ready to work\n• Click to place elements\n• Right-click output → input to connect\n• Drag to move elements",
                               bg='#3c3c3c', fg='#00FF00', font=('Arial', 10),
                               wraplength=280, justify=tk.LEFT)
        self.status.pack(fill=tk.X)

    def bind_events(self):
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)
        self.canvas.bind("<Motion>", self.on_canvas_motion)
        self.canvas.bind("<Double-Button-1>", self.on_element_double_click)
        self.canvas.bind("<Button-3>", self.on_right_click)

    def select_tool(self, tool_type):
        self.selected_tool = tool_type
        cursor = "plus" if tool_type in ["input", "output", "and", "or", "not", "nand", "nor", "xor", "xnor"] else ""
        self.canvas.config(cursor=cursor)

        tool_names = {
            "input": "🔵 INPUT Element",
            "output": "🟢 OUTPUT Element",
            "and": "🟡 AND Gate",
            "nand": "🟡 NAND Gate",
            "or": "🟠 OR Gate",
            "nor": "🟠 NOR Gate",
            "xor": "🟣 XOR Gate",
            "xnor": "🟣 XNOR Gate",
            "not": "🔴 NOT Gate"
        }

        self.status.config(text=f"🎯 Selected: {tool_names[tool_type]}\nClick on canvas to place")

    def on_canvas_click(self, event):
        if self.selected_tool:
            self.create_element(event.x, event.y)
            return

        # Ищем элемент под курсором
        element, connection_point = self.find_element_and_connection(event.x, event.y)

        if element:
            if connection_point and connection_point["type"] == "output" and self.connection_start is None:
                self.start_connection(element, connection_point)
            elif connection_point and connection_point["type"] == "input" and self.connection_start:
                self.finish_connection(element, connection_point, event.x, event.y)
            else:
                self.select_element(element)
        else:
            self.deselect_all()

    def on_right_click(self, event):
        # Ищем элемент под курсором
        element, connection_point = self.find_element_and_connection(event.x, event.y)

        if element:
            if connection_point and connection_point["type"] == "output" and self.connection_start is None:
                self.start_connection(element, connection_point)
            elif connection_point and connection_point["type"] == "input" and self.connection_start:
                self.finish_connection(element, connection_point, event.x, event.y)

    def on_canvas_drag(self, event):
        if self.dragging:
            dx = event.x - self.dragging["x"]
            dy = event.y - self.dragging["y"]

            # Перемещаем все элементы элемента
            items_to_move = [self.dragging["element"]["rect"], self.dragging["element"]["text"]]
            if "output_point" in self.dragging["element"]:
                items_to_move.append(self.dragging["element"]["output_point"])
            if "input_point" in self.dragging["element"]:
                items_to_move.append(self.dragging["element"]["input_point"])
            if "input_points" in self.dragging["element"]:
                items_to_move.extend(self.dragging["element"]["input_points"])

            for item in items_to_move:
                self.canvas.move(item, dx, dy)

            # Обновляем координаты элемента
            self.dragging["element"]["x"] += dx
            self.dragging["element"]["y"] += dy

            self.dragging["x"] = event.x
            self.dragging["y"] = event.y
            self.update_connections()

    def on_canvas_release(self, event):
        self.dragging = None

    def on_canvas_motion(self, event):
        # Подсвечиваем возможные точки соединения при движении мыши
        if self.connection_start is None:
            element, connection_point = self.find_element_and_connection(event.x, event.y)
            if element and connection_point and connection_point["type"] == "input":
                self.canvas.itemconfig(element["rect"], outline="#FFFF00", width=3)
            else:
                self.reset_element_colors()

        if self.connection_start:
            start_point = self.connection_start["point"]
            start_x, start_y = start_point["x"], start_point["y"]

            # Удаляем предыдущую временную линию и кружок
            self.clear_temp_elements()

            # Рисуем новую временную линию
            self.temp_line = self.canvas.create_line(
                start_x, start_y, event.x, event.y,
                fill="#FFD700", width=3, smooth=True, dash=(4, 2)
            )
            # Кружочек на конце
            self.temp_circle = self.canvas.create_oval(
                event.x - 4, event.y - 4, event.x + 4, event.y + 4,
                fill="#FFD700", outline="#FFD700"
            )

            # Подсвечиваем доступные входы
            for element in self.elements:
                if element != self.connection_start["element"]:
                    input_points = self.get_input_points(element)
                    for point in input_points:
                        if self.distance(event.x, event.y, point["x"], point["y"]) < self.CONNECTION_RADIUS:
                            self.canvas.itemconfig(element["rect"], outline="#00FF00", width=3)
                            break

    def find_element_and_connection(self, x, y):
        """Находит элемент и конкретную точку соединения под курсором"""
        # Сначала проверяем точки соединения (они имеют приоритет)
        for element in self.elements:
            connection_point = self.find_connection_point(element, x, y)
            if connection_point:
                return element, connection_point

        # Затем проверяем сам элемент
        for element in self.elements:
            coords = self.canvas.coords(element["rect"])
            if coords and coords[0] <= x <= coords[2] and coords[1] <= y <= coords[3]:
                return element, None

        return None, None

    def find_connection_point(self, element, x, y):
        """Находит конкретную точку соединения с увеличенным радиусом"""
        # Проверяем точку выхода
        if "output_point" in element:
            point_coords = self.get_circle_center(element["output_point"])
            if point_coords and self.distance(x, y, point_coords[0], point_coords[1]) < self.CONNECTION_RADIUS:
                return {"type": "output", "x": point_coords[0], "y": point_coords[1], "id": element["output_point"]}

        # Проверяем точки входа
        if "input_point" in element:
            point_coords = self.get_circle_center(element["input_point"])
            if point_coords and self.distance(x, y, point_coords[0], point_coords[1]) < self.CONNECTION_RADIUS:
                return {"type": "input", "x": point_coords[0], "y": point_coords[1], "id": element["input_point"]}

        if "input_points" in element:
            for i, point_id in enumerate(element["input_points"]):
                point_coords = self.get_circle_center(point_id)
                if point_coords and self.distance(x, y, point_coords[0], point_coords[1]) < self.CONNECTION_RADIUS:
                    return {"type": "input", "x": point_coords[0], "y": point_coords[1], "id": point_id, "index": i}

        return None

    def get_circle_center(self, circle_id):
        """Получает центр круга по его ID"""
        coords = self.canvas.coords(circle_id)
        if len(coords) == 4:
            return (coords[0] + coords[2]) / 2, (coords[1] + coords[3]) / 2
        return None

    def distance(self, x1, y1, x2, y2):
        """Вычисляет расстояние между двумя точками"""
        return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

    def start_connection(self, element, connection_point):
        self.connection_start = {
            "element": element,
            "point": connection_point
        }
        self.canvas.itemconfig(element["rect"], outline="#FFD700", width=3)
        self.status.config(text="🔗 Select input for connection...")

    def finish_connection(self, element, connection_point, x, y):
        if self.connection_start and self.connection_start["element"] != element:
            # Проверяем, что соединяем выход с входом
            if self.connection_start["point"]["type"] == "output" and connection_point["type"] == "input":
                self.create_connection(self.connection_start, element, connection_point)
                self.status.config(text="✅ Connection created")
            else:
                self.status.config(text="❌ Can only connect output to input")

        self.connection_start = None
        self.reset_element_colors()
        self.clear_temp_elements()
        self.update_info()

    def clear_temp_elements(self):
        """Удаляет временные элементы (линии и кружки)"""
        if self.temp_line:
            self.canvas.delete(self.temp_line)
            self.temp_line = None
        if self.temp_circle:
            self.canvas.delete(self.temp_circle)
            self.temp_circle = None

    def create_element(self, x, y):
        element_id = self.element_counter
        self.element_counter += 1

        if self.selected_tool == "input":
            element = self.create_input(x, y, element_id)
            self.inputs.append(element)
        elif self.selected_tool == "output":
            element = self.create_output(x, y, element_id)
            self.outputs.append(element)
        else:
            element = self.create_gate(x, y, element_id)

        self.elements.append(element)
        self.selected_tool = None
        self.canvas.config(cursor="")
        self.update_info()
        self.status.config(text="✅ Element created")

    def create_input(self, x, y, element_id):
        # Основной прямоугольник
        rect = self.canvas.create_rectangle(x - 40, y - 20, x + 40, y + 20,
                                            fill='#4CAF50', outline='white', width=2,
                                            tags="element")
        # Текст
        text = self.canvas.create_text(x, y, text=f"In{len(self.inputs) + 1}",
                                       fill='white', font=('Arial', 11, 'bold'),
                                       tags="element")

        # Точка выхода
        output_point = self.canvas.create_oval(x + 35, y - 4, x + 45, y + 4,
                                               fill='#00FF00', outline='white', width=1,
                                               tags="connection_point")

        return {
            "id": element_id, "type": "input", "rect": rect, "text": text,
            "x": x, "y": y, "value": False, "name": f"In{len(self.inputs) + 1}",
            "output_point": output_point, "inputs": [], "outputs": []
        }

    def create_output(self, x, y, element_id):
        # Основной прямоугольник
        rect = self.canvas.create_rectangle(x - 40, y - 20, x + 40, y + 20,
                                            fill='#2196F3', outline='white', width=2,
                                            tags="element")
        # Текст
        text = self.canvas.create_text(x, y, text=f"Out{len(self.outputs) + 1}",
                                       fill='white', font=('Arial', 11, 'bold'),
                                       tags="element")

        # Точка входа
        input_point = self.canvas.create_oval(x - 45, y - 4, x - 35, y + 4,
                                              fill='#FF6B6B', outline='white', width=1,
                                              tags="connection_point")

        return {
            "id": element_id, "type": "output", "rect": rect, "text": text,
            "x": x, "y": y, "value": False, "name": f"Out{len(self.outputs) + 1}",
            "input_point": input_point, "inputs": [None], "outputs": []
        }

    def create_gate(self, x, y, element_id):
        colors = {
            "and": '#FF9800',
            "nand": '#FFA726',
            "or": '#FF5722',
            "nor": '#FF7043',
            "xor": '#9C27B0',
            "xnor": '#BA68C8',
            "not": '#E91E63'
        }

        gate_names = {
            "and": "AND",
            "nand": "NAND",
            "or": "OR",
            "nor": "NOR",
            "xor": "XOR",
            "xnor": "XNOR",
            "not": "NOT"
        }

        gate_type = self.selected_tool
        color = colors.get(gate_type, '#FF9800')
        name = gate_names.get(gate_type, "GATE")

        # Основной прямоугольник
        rect = self.canvas.create_rectangle(x - 40, y - 25, x + 40, y + 25,
                                            fill=color, outline='white', width=2,
                                            tags="element")
        # Текст
        text = self.canvas.create_text(x, y, text=name,
                                       fill='white', font=('Arial', 12, 'bold'),
                                       tags="element")

        # Точки входа и выхода
        input_points = []
        input_data = []  # Храним данные о подключениях к каждому входу

        if gate_type == "not":
            # NOT имеет один вход
            input_point = self.canvas.create_oval(x - 45, y - 4, x - 35, y + 4,
                                                  fill='#FF6B6B', outline='white', width=1,
                                                  tags="connection_point")
            input_points.append(input_point)
            input_data.append(None)
        else:
            # Все остальные элементы имеют два входа
            for i, input_y in enumerate([y - 15, y + 15]):
                point = self.canvas.create_oval(x - 45, input_y - 4, x - 35, input_y + 4,
                                                fill='#FF6B6B', outline='white', width=1,
                                                tags="connection_point")
                input_points.append(point)
                input_data.append(None)

        output_point = self.canvas.create_oval(x + 35, y - 4, x + 45, y + 4,
                                               fill='#00FF00', outline='white', width=1,
                                               tags="connection_point")

        return {
            "id": element_id, "type": gate_type, "rect": rect, "text": text,
            "x": x, "y": y, "inputs": input_data, "value": False, "name": name,
            "input_points": input_points, "output_point": output_point, "outputs": []
        }

    def get_input_points(self, element):
        """Получает список всех точек входа элемента"""
        points = []
        if "input_point" in element:
            coords = self.get_circle_center(element["input_point"])
            if coords:
                points.append(
                    {"type": "input", "x": coords[0], "y": coords[1], "id": element["input_point"], "index": 0})

        if "input_points" in element:
            for i, point_id in enumerate(element["input_points"]):
                coords = self.get_circle_center(point_id)
                if coords:
                    points.append({"type": "input", "x": coords[0], "y": coords[1], "id": point_id, "index": i})

        return points

    def create_connection(self, from_data, to_element, to_point):
        # Проверка на существующее соединение к этому конкретному входу
        for conn in self.connections:
            if (conn["to"] == to_element and
                    "to_index" in conn and conn["to_index"] == to_point.get("index")):
                self.status.config(text="⚠️ This input is already connected")
                return

        # Получение точек соединения
        from_point = from_data["point"]
        to_coords = (to_point["x"], to_point["y"])

        # Создание линии с кружочками на концах
        wire_id = self.wire_id_counter
        self.wire_id_counter += 1

        # Основная линия
        line = self.canvas.create_line(
            from_point["x"], from_point["y"], to_coords[0], to_coords[1],
            fill="#00FF00", width=3, smooth=True, tags=f"wire_{wire_id}"
        )

        # Кружочки на концах
        start_circle = self.canvas.create_oval(from_point["x"] - 4, from_point["y"] - 4,
                                               from_point["x"] + 4, from_point["y"] + 4,
                                               fill="#00FF00", outline="#00FF00",
                                               tags=f"wire_{wire_id}")
        end_circle = self.canvas.create_oval(to_coords[0] - 4, to_coords[1] - 4,
                                             to_coords[0] + 4, to_coords[1] + 4,
                                             fill="#00FF00", outline="#00FF00",
                                             tags=f"wire_{wire_id}")

        # Сохранение соединения
        connection = {
            "id": wire_id,
            "from": from_data["element"],
            "to": to_element,
            "line": line,
            "start_circle": start_circle,
            "end_circle": end_circle,
            "to_index": to_point.get("index", 0)
        }
        self.connections.append(connection)

        # Обновление логических связей
        index = to_point.get("index", 0)

        # Инициализируем список inputs, если его нет
        if "inputs" not in to_element:
            to_element["inputs"] = []

        # Убедимся, что список inputs достаточно длинный
        while len(to_element["inputs"]) <= index:
            to_element["inputs"].append(None)

        # Устанавливаем соединение
        to_element["inputs"][index] = from_data["element"]

        # Добавляем выходное соединение к элементу-источнику
        if "outputs" not in from_data["element"]:
            from_data["element"]["outputs"] = []
        from_data["element"]["outputs"].append(to_element)

    def select_element(self, element):
        self.deselect_all()
        self.canvas.itemconfig(element["rect"], outline="#FF6B6B", width=3)
        self.dragging = {"element": element, "x": element["x"], "y": element["y"]}
        self.status.config(text=f"↔️ Moving: {element['name']}")

    def deselect_all(self):
        for element in self.elements:
            self.reset_element_color(element)

    def reset_element_colors(self):
        for element in self.elements:
            self.reset_element_color(element)

    def reset_element_color(self, element):
        colors = {
            "input": '#4CAF50',
            "output": '#2196F3',
            "and": '#FF9800',
            "nand": '#FFA726',
            "or": '#FF5722',
            "nor": '#FF7043',
            "xor": '#9C27B0',
            "xnor": '#BA68C8',
            "not": '#E91E63'
        }
        color = colors.get(element["type"], '#FF9800')
        self.canvas.itemconfig(element["rect"], outline="white", width=2, fill=color)

    def update_connections(self):
        for conn in self.connections:
            from_point = self.get_output_point(conn["from"])
            to_point = self.get_input_point_by_index(conn["to"], conn.get("to_index", 0))

            # Обновляем линию
            self.canvas.coords(conn["line"], from_point[0], from_point[1], to_point[0], to_point[1])

            # Обновляем кружочки
            self.canvas.coords(conn["start_circle"],
                               from_point[0] - 4, from_point[1] - 4,
                               from_point[0] + 4, from_point[1] + 4)
            self.canvas.coords(conn["end_circle"],
                               to_point[0] - 4, to_point[1] - 4,
                               to_point[0] + 4, to_point[1] + 4)

    def get_output_point(self, element):
        """Получает координаты точки выхода элемента"""
        if "output_point" in element:
            coords = self.get_circle_center(element["output_point"])
            if coords:
                return coords
        # Если точки нет, возвращаем правую сторону элемента
        coords = self.canvas.coords(element["rect"])
        if len(coords) == 4:
            return coords[2], (coords[1] + coords[3]) / 2
        return element["x"], element["y"]

    def get_input_point_by_index(self, element, index):
        """Получает координаты конкретного входа по индексу"""
        if "input_point" in element and index == 0:
            coords = self.get_circle_center(element["input_point"])
            if coords:
                return coords

        if "input_points" in element and index < len(element["input_points"]):
            coords = self.get_circle_center(element["input_points"][index])
            if coords:
                return coords

        # Если точки входа нет, возвращаем левую сторону элемента
        coords = self.canvas.coords(element["rect"])
        if len(coords) == 4:
            return coords[0], (coords[1] + coords[3]) / 2
        return element["x"], element["y"]

    def delete_element(self, element):
        # Удаляем связанные соединения
        connections_to_remove = []
        for conn in self.connections:
            if conn["from"] == element or conn["to"] == element:
                # Удаляем все части провода
                for tag in [f"wire_{conn['id']}"]:
                    items = self.canvas.find_withtag(tag)
                    for item in items:
                        self.canvas.delete(item)
                connections_to_remove.append(conn)

        for conn in connections_to_remove:
            self.connections.remove(conn)

        # Удаляем графические элементы
        items_to_delete = [element["rect"], element["text"]]
        if "input_point" in element:
            items_to_delete.append(element["input_point"])
        if "output_point" in element:
            items_to_delete.append(element["output_point"])
        if "input_points" in element:
            items_to_delete.extend(element["input_points"])

        for item in items_to_delete:
            self.canvas.delete(item)

        # Удаляем из списков
        if element in self.elements:
            self.elements.remove(element)
        if element in self.inputs:
            self.inputs.remove(element)
        if element in self.outputs:
            self.outputs.remove(element)

        self.update_info()
        self.status.config(text=f"🗑️ Deleted: {element['name']}")

    def update_info(self):
        info_text = f"📊 Elements: {len(self.elements)}\n"
        info_text += f"🔗 Connections: {len(self.connections)}\n"
        info_text += f"📥 Inputs: {len(self.inputs)}\n"
        info_text += f"📤 Outputs: {len(self.outputs)}"
        self.info_label.config(text=info_text)

    def evaluate_element(self, element, visited=None):
        if visited is None:
            visited = set()

        if element["id"] in visited:
            return element.get("value", False)

        visited.add(element["id"])

        if element["type"] == "input":
            return element.get("value", False)

        # Вычисляем значения всех подключенных входов
        input_values = []
        for input_elem in element.get("inputs", []):
            if input_elem is not None:
                input_values.append(self.evaluate_element(input_elem, visited))
            else:
                # Неподключенный вход считается как False
                input_values.append(False)

        # Применяем логическую операцию
        if element["type"] == "and":
            # AND: все входы должны быть True
            element["value"] = all(input_values) if input_values else False
        elif element["type"] == "nand":
            # NAND: NOT(AND)
            element["value"] = not (all(input_values) if input_values else False)
        elif element["type"] == "or":
            # OR: хотя бы один вход True
            element["value"] = any(input_values) if input_values else False
        elif element["type"] == "nor":
            # NOR: NOT(OR)
            element["value"] = not (any(input_values) if input_values else False)
        elif element["type"] == "xor":
            # XOR: нечетное количество True
            element["value"] = input_values.count(True) % 2 == 1 if input_values else False
        elif element["type"] == "xnor":
            # XNOR: четное количество True
            element["value"] = input_values.count(True) % 2 == 0 if input_values else True
        elif element["type"] == "not":
            # NOT: инвертирует первый вход
            element["value"] = not input_values[0] if input_values else True
        else:
            element["value"] = False

        return element["value"]

    def evaluate_circuit(self, input_values):
        # Сброс значений всех элементов
        for element in self.elements:
            element["value"] = False

        # Установка входных значений
        for i, inp in enumerate(self.inputs):
            if i < len(input_values):
                inp["value"] = input_values[i]
            else:
                inp["value"] = False

        # Вычисляем значения в топологическом порядке (BFS)
        # Сначала находим все элементы без зависимостей (входы)
        from collections import deque

        # Создаем граф зависимостей
        in_degree = {elem["id"]: 0 for elem in self.elements}
        adjacency = {elem["id"]: [] for elem in self.elements}

        for conn in self.connections:
            from_id = conn["from"]["id"]
            to_id = conn["to"]["id"]
            adjacency[from_id].append(to_id)
            in_degree[to_id] += 1

        # Топологическая сортировка (BFS)
        queue = deque([elem for elem in self.elements if in_degree[elem["id"]] == 0])
        topo_order = []

        while queue:
            elem = queue.popleft()
            topo_order.append(elem)
            for neighbor_id in adjacency[elem["id"]]:
                in_degree[neighbor_id] -= 1
                if in_degree[neighbor_id] == 0:
                    neighbor = next((e for e in self.elements if e["id"] == neighbor_id), None)
                    if neighbor:
                        queue.append(neighbor)

        # Вычисляем значения в топологическом порядке
        for elem in topo_order:
            if elem["type"] != "input":
                self.evaluate_element(elem)

        # Получение выходных значений
        output_values = []
        for output in self.outputs:
            # Output получает значение от своего входа
            if output["inputs"] and output["inputs"][0] is not None:
                output["value"] = output["inputs"][0]["value"]
            else:
                output["value"] = False
            output_values.append(output["value"])

        return output_values

    def generate_truth_table(self):
        if not self.inputs or not self.outputs:
            messagebox.showwarning("Error", "Add at least one input and one output")
            return

        table_window = tk.Toplevel(self.root)
        table_window.title("📊 Truth Table")
        table_window.geometry("1000x700")
        table_window.configure(bg='#2b2b2b')

        # Создание Treeview для таблицы
        frame = ttk.Frame(table_window)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Создаем Treeview с полосой прокрутки
        tree = ttk.Treeview(frame, show='headings', style='Custom.Treeview')

        # Настройка стиля для Treeview с правильными цветами
        style = ttk.Style()
        style.theme_use('default')
        style.configure('Custom.Treeview',
                        background='#1e1e1e',
                        fieldbackground='#1e1e1e',
                        foreground='white',
                        borderwidth=0,
                        rowheight=30)
        style.configure('Custom.Treeview.Heading',
                        background='#4CAF50',
                        foreground='white',
                        relief='flat',
                        font=('Arial', 10, 'bold'))
        style.map('Custom.Treeview',
                  background=[('selected', '#4CAF50')],
                  foreground=[('selected', 'white')])

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        # Настройка колонок с названиями операций
        input_names = [inp["name"] for inp in self.inputs]
        output_names = [out["name"] for out in self.outputs]

        # Создаем заголовки с указанием операций
        columns = ["#"] + input_names + output_names

        tree["columns"] = columns
        tree.heading("#", text="#")
        tree.column("#", width=60, anchor=tk.CENTER, minwidth=60)

        # Настраиваем заголовки для входов
        for col in input_names:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor=tk.CENTER, minwidth=80)

        # Настраиваем заголовки для выходов с указанием логической функции
        for i, col in enumerate(output_names):
            # Получаем логическую функцию для этого выхода
            logic_function = self.get_output_logic_function(i)
            tree.heading(col, text=f"{col}\n{logic_function}")
            tree.column(col, width=150, anchor=tk.CENTER, minwidth=120)

        # Заполнение данными
        num_inputs = len(self.inputs)
        for i in range(2 ** num_inputs):
            input_vals = [bool((i >> (num_inputs - 1 - j)) & 1) for j in range(num_inputs)]
            output_vals = self.evaluate_circuit(input_vals)

            row = [str(i + 1)] + [str(int(v)) for v in input_vals] + [str(int(v)) for v in output_vals]
            tree.insert("", tk.END, values=row)

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопка закрытия
        close_btn = tk.Button(table_window, text="Close", command=table_window.destroy,
                              bg='#F44336', fg='white', font=('Arial', 10, 'bold'),
                              padx=20, pady=10)
        close_btn.pack(pady=10)

    def get_output_logic_function(self, output_index):
        """Получает логическую функцию для указанного выхода"""
        if output_index >= len(self.outputs):
            return "?"

        output = self.outputs[output_index]
        if not output["inputs"] or output["inputs"][0] is None:
            return "No connection"

        # Рекурсивно строим логическое выражение
        return self.build_logic_expression(output["inputs"][0])

    def build_logic_expression(self, element, visited=None):
        """Рекурсивно строит логическое выражение для элемента"""
        if visited is None:
            visited = set()

        if element["id"] in visited:
            return element["name"]

        visited.add(element["id"])

        if element["type"] == "input":
            return element["name"]

        # Получаем выражения для всех входов
        input_expressions = []
        for input_elem in element.get("inputs", []):
            if input_elem is not None:
                expr = self.build_logic_expression(input_elem, visited)
                input_expressions.append(expr)
            else:
                input_expressions.append("0")  # Неподключенный вход

        # Формируем выражение в зависимости от типа элемента
        if element["type"] == "and":
            if len(input_expressions) == 1:
                return input_expressions[0]
            else:
                return f"({'·'.join(input_expressions)})"
        elif element["type"] == "nand":
            if len(input_expressions) == 1:
                return f"¬({input_expressions[0]})"
            else:
                return f"¬({'·'.join(input_expressions)})"
        elif element["type"] == "or":
            if len(input_expressions) == 1:
                return input_expressions[0]
            else:
                return f"({'+'.join(input_expressions)})"
        elif element["type"] == "nor":
            if len(input_expressions) == 1:
                return f"¬({input_expressions[0]})"
            else:
                return f"¬({'+'.join(input_expressions)})"
        elif element["type"] == "xor":
            return f"({'⊕'.join(input_expressions)})"
        elif element["type"] == "xnor":
            return f"¬({'⊕'.join(input_expressions)})"
        elif element["type"] == "not":
            return f"¬({input_expressions[0]})"

        return element["name"]

    def clear_canvas(self):
        if messagebox.askyesno("Clear", "Clear the entire circuit?"):
            self.canvas.delete("all")
            self.elements = []
            self.connections = []
            self.inputs = []
            self.outputs = []
            self.selected_tool = None
            self.dragging = None
            self.connection_start = None
            self.temp_line = None
            self.temp_circle = None
            self.element_counter = 0
            self.wire_id_counter = 0
            self.update_info()
            self.status.config(text="🧹 Circuit cleared")

    def test_circuit(self):
        if not self.inputs:
            messagebox.showinfo("Test", "No inputs for testing")
            return

        # Тест со всеми возможными комбинациями
        num_inputs = len(self.inputs)
        result_text = "🔍 Circuit Test Results:\n\n"

        for i in range(2 ** num_inputs):
            input_vals = [bool((i >> (num_inputs - 1 - j)) & 1) for j in range(num_inputs)]
            results = self.evaluate_circuit(input_vals)

            input_str = "".join(str(int(v)) for v in input_vals)
            output_str = "".join(str(int(v)) for v in results)
            result_text += f"  {input_str} → {output_str}\n"

            if i == 3:  # Показываем только первые 4 строки
                if num_inputs > 3:
                    result_text += f"  ... and {2 ** num_inputs - 4} more combinations\n"
                break

        messagebox.showinfo("Circuit Test", result_text)

    def on_element_double_click(self, event):
        element = self.find_element_at_position(event.x, event.y)
        if element:
            if messagebox.askyesno("Delete", f"Delete element '{element['name']}'?"):
                self.delete_element(element)

    def find_element_at_position(self, x, y):
        """Находит элемент по координатам"""
        for element in self.elements:
            coords = self.canvas.coords(element["rect"])
            if coords and coords[0] <= x <= coords[2] and coords[1] <= y <= coords[3]:
                return element
        return None


if __name__ == "__main__":
    root = tk.Tk()
    app = LogicEditor(root)
    root.mainloop()