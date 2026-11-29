"""Dashboard pygame para tareas, hábitos y progreso."""


def run():
    """Abre el dashboard y guarda cambios en archivos CSV."""
    from pathlib import Path

    import pygame
    from habit_tracker import (
        load_habits,
        load_tasks,
        progress_summary,
        save_habits,
        save_tasks,
    )

    pygame.init()
    pygame.font.init()
    width, height = 1180, 800
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Shell Check Tracker")
    clock = pygame.time.Clock()
    title_font = pygame.font.Font(None, 32)
    heading_font = pygame.font.Font(None, 29)
    body_font = pygame.font.Font(None, 22)
    small_font = pygame.font.Font(None, 19)

    colors = {
        "background": (242, 248, 243),
        "white": (255, 255, 255),
        "pine": (24, 67, 59),
        "green": (49, 125, 91),
        "mint": (213, 238, 220),
        "pale": (235, 246, 237),
        "text": (30, 49, 65),
        "muted": (105, 123, 125),
        "line": (222, 233, 224),
        "red": (174, 82, 73),
        "ring": (220, 232, 224),
    }
    days = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
    tasks = load_tasks()
    habits, history = load_habits()
    task_text = ""
    habit_text = ""
    goal_value = 3
    goal_menu_open = False
    focus = ""
    message = "Haz clic en un campo para escribir. Desplázate en listas largas."
    task_scroll = 0
    habit_scroll = 0
    matrix_scroll = 0
    running = True

    banner = pygame.Rect(165, 12, 985, 91)
    task_card = pygame.Rect(30, 122, 535, 300)
    habit_card = pygame.Rect(30, 437, 535, 327)
    task_progress_card = pygame.Rect(582, 122, 568, 300)
    weekly_card = pygame.Rect(582, 437, 568, 327)
    task_input = pygame.Rect(50, 177, 365, 39)
    task_add = pygame.Rect(427, 177, 118, 39)
    habit_input = pygame.Rect(50, 486, 285, 39)
    goal_button = pygame.Rect(345, 486, 75, 39)
    habit_add = pygame.Rect(429, 486, 116, 39)
    task_clear = pygame.Rect(50, 383, 155, 27)
    habit_clear = pygame.Rect(50, 724, 150, 27)
    reset_button = pygame.Rect(957, 724, 170, 27)
    task_list_area = pygame.Rect(50, 227, 495, 145)
    habit_list_area = pygame.Rect(50, 535, 495, 178)
    matrix_area = pygame.Rect(601, 500, 531, 212)
    task_hitboxes = []
    habit_hitboxes = []
    matrix_hitboxes = []

    try:
        logo_path = Path(__file__).resolve().parent / "ShellCheck_Logo.svg"
        logo = pygame.image.load(str(logo_path)).convert_alpha()
        logo = pygame.transform.smoothscale(logo, (112, 56))
    except (pygame.error, FileNotFoundError):
        logo = None

    def rounded_card(rect, fill=colors["white"]):
        pygame.draw.rect(screen, (225, 235, 227),
                         rect.move(0, 3), border_radius=18)
        pygame.draw.rect(screen, fill, rect, border_radius=18)

    def wrap_text(text, font, max_width):
        """Divide texto en líneas y corta palabras más largas que el espacio."""
        words = str(text).split()
        lines = []
        current = ""
        for word in words or [""]:
            parts = []
            while font.size(word)[0] > max_width:
                cut = len(word)
                while cut > 1 and font.size(word[:cut])[0] > max_width:
                    cut -= 1
                parts.append(word[:cut])
                word = word[cut:]
            parts.append(word)
            for part in parts:
                candidate = f"{current} {part}".strip()
                if current and font.size(candidate)[0] > max_width:
                    lines.append(current)
                    current = part
                else:
                    current = candidate
        if current or not lines:
            lines.append(current)
        return lines

    def draw_wrapped(text, font, color, x, y, max_width, line_height=19):
        lines = wrap_text(text, font, max_width)
        for line_index, line in enumerate(lines):
            surface = font.render(line, True, color)
            screen.blit(surface, (x, y + line_index * line_height))
        return len(lines) * line_height

    def draw_button(rect, label, fill=colors["green"]):
        pygame.draw.rect(screen, fill, rect, border_radius=10)
        text_surface = small_font.render(label, True, colors["white"])
        screen.blit(text_surface, text_surface.get_rect(center=rect.center))

    def draw_input(rect, value, placeholder, active=False):
        pygame.draw.rect(screen, colors["pale"], rect, border_radius=10)
        border = colors["green"] if active else colors["line"]
        pygame.draw.rect(screen, border, rect, 2, border_radius=10)
        shown = value if value else placeholder
        draw_wrapped(shown, body_font, colors["text"] if value else colors["muted"],
                     rect.x + 10, rect.y + 10, rect.width - 20, 20)

    def draw_donut(center, fraction, radius=61):
        pygame.draw.circle(screen, colors["ring"], center, radius, 13)
        if fraction >= 1:
            pygame.draw.circle(screen, colors["green"], center, radius, 13)
        elif fraction > 0:
            area = pygame.Rect(center[0] - radius, center[1] - radius,
                               radius * 2, radius * 2)
            pygame.draw.arc(screen, colors["green"], area, -1.5708,
                            -1.5708 + 6.2832 * fraction, 13)
        label = f"{fraction * 100:.0f}%"
        text_surface = heading_font.render(label, True, colors["pine"])
        screen.blit(text_surface, text_surface.get_rect(center=center))

    def clip_area(area):
        screen.set_clip(area)

    def add_task():
        nonlocal task_text, message
        if task_text.strip():
            tasks.append({"name": task_text.strip(), "done": False})
            save_tasks(tasks)
            task_text = ""
            message = "Tarea guardada."
        else:
            message = "Escribe una tarea primero."

    def add_habit():
        nonlocal habit_text, message
        if habit_text.strip() and 1 <= goal_value <= 7:
            habits.append({
                "name": habit_text.strip(),
                "goal": goal_value,
                "completed": 0,
            })
            history.append([0] * 7)
            save_habits(habits, history)
            habit_text = ""
            message = "Hábito guardado."
        else:
            message = "Escribe un nombre y elige una meta de 1 a 7."

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEWHEEL:
                pointer = pygame.mouse.get_pos()
                if task_list_area.collidepoint(pointer):
                    task_scroll = max(0, task_scroll - event.y * 35)
                elif habit_list_area.collidepoint(pointer):
                    habit_scroll = max(0, habit_scroll - event.y * 35)
                elif matrix_area.collidepoint(pointer):
                    matrix_scroll = max(0, matrix_scroll - event.y * 35)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                position = event.pos
                if task_input.collidepoint(position):
                    focus = "task"
                elif habit_input.collidepoint(position):
                    focus = "habit"
                elif goal_button.collidepoint(position):
                    goal_menu_open = not goal_menu_open
                    focus = ""
                elif goal_menu_open and pygame.Rect(
                    goal_button.x, goal_button.bottom + 3, goal_button.width, 7 * 23
                ).collidepoint(position):
                    option = (position[1] - goal_button.bottom - 3) // 23
                    goal_value = int(option) + 1
                    goal_menu_open = False
                    focus = ""
                elif task_add.collidepoint(position):
                    add_task()
                    focus = ""
                elif habit_add.collidepoint(position):
                    add_habit()
                    focus = ""
                elif task_clear.collidepoint(position):
                    tasks.clear()
                    save_tasks(tasks)
                    message = "Tareas eliminadas."
                elif habit_clear.collidepoint(position):
                    habits.clear()
                    history.clear()
                    save_habits(habits, history)
                    message = "Hábitos eliminados."
                elif reset_button.collidepoint(position):
                    history = [[0] * 7 for _ in history]
                    save_habits(habits, history)
                    message = "Semana reiniciada; historial total conservado."
                else:
                    focus = ""
                    for rect, task_index in task_hitboxes:
                        if rect.collidepoint(position):
                            tasks[task_index]["done"] = not tasks[task_index]["done"]
                            save_tasks(tasks)
                            message = "Tarea actualizada."
                            break
                    for rect, habit_index, day_index in matrix_hitboxes:
                        if rect.collidepoint(position):
                            history[habit_index][day_index] = 1 - history[habit_index][day_index]
                            habits[habit_index]["completed"] = max(
                                habits[habit_index]["completed"]
                                + (1 if history[habit_index][day_index] else -1),
                                0,
                            )
                            save_habits(habits, history)
                            message = (
                                f"{habits[habit_index]['name']} · "
                                f"{days[day_index]} actualizado."
                            )
                            break
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_RETURN:
                    if focus == "task":
                        add_task()
                    elif focus == "habit":
                        add_habit()
                elif event.key == pygame.K_BACKSPACE:
                    if focus == "task":
                        task_text = task_text[:-1]
                    elif focus == "habit":
                        habit_text = habit_text[:-1]
                elif event.unicode.isprintable():
                    if focus == "task" and len(task_text) < 160:
                        task_text += event.unicode
                    elif focus == "habit" and len(habit_text) < 160:
                        habit_text += event.unicode

        screen.fill(colors["background"])
        rounded_card(banner, colors["pine"])
        if logo:
            screen.blit(logo, (30, 29))
        else:
            screen.blit(heading_font.render("ShellCheck", True, colors["green"]), (35, 42))

        screen.blit(title_font.render("¡Hola de Nuevo!", True, colors["white"]), (190, 28))
        screen.blit(body_font.render("Tu espacio para organizarte y avanzar.", True,
                                     (220, 239, 225)), (192, 63))
        summary = progress_summary(tasks, habits, history)
        task_stats = summary.iloc[0]
        goal_stats = summary.iloc[1]
        stats = [
            (task_stats["completadas"], task_stats["total"], "TAREAS HECHAS"),
            (goal_stats["progreso"], None, "HÁBITOS ESTA SEMANA"),
        ]
        for index, (value, total, label) in enumerate(stats):
            rect = pygame.Rect(720 + index * 205, 27, 185, 60)
            pygame.draw.rect(screen, (54, 99, 83), rect, border_radius=14)
            if total is None:
                main_text = f"{value * 100:.0f}%"
            else:
                main_text = f"{value}/{total}"
            screen.blit(heading_font.render(main_text, True, colors["white"]),
                        (rect.x + 14, rect.y + 7))
            screen.blit(small_font.render(label, True, (218, 237, 224)),
                        (rect.x + 14, rect.y + 37))

        for card in (task_card, habit_card, task_progress_card, weekly_card):
            rounded_card(card)

        # Tarjeta de tareas.
        screen.blit(heading_font.render("Mis tareas", True, colors["text"]), (50, 137))
        pending_count = sum(not task["done"] for task in tasks)
        badge = pygame.Rect(420, 135, 125, 27)
        pygame.draw.rect(screen, colors["mint"], badge, border_radius=12)
        badge_text = small_font.render(f"{pending_count} pendientes", True, colors["green"])
        screen.blit(badge_text, badge_text.get_rect(center=badge.center))
        draw_input(task_input, task_text, "Escribe una tarea", focus == "task")
        draw_button(task_add, "+ Agregar")
        draw_button(task_clear, "Borrar tareas", colors["red"])
        pygame.draw.rect(screen, colors["pale"], task_list_area, border_radius=10)
        clip_area(task_list_area)
        task_hitboxes = []
        task_y = task_list_area.y + 7 - task_scroll
        task_content_height = 0
        for task_index, task in enumerate(tasks):
            lines = wrap_text(task["name"], body_font, task_list_area.width - 52)
            row_height = max(31, len(lines) * 20 + 10)
            row_rect = pygame.Rect(task_list_area.x, task_y, task_list_area.width, row_height)
            if row_rect.bottom > task_list_area.y and row_rect.top < task_list_area.bottom:
                checkbox = pygame.Rect(task_list_area.x + 3, task_y + 5, 19, 19)
                pygame.draw.rect(screen, colors["pale"], checkbox, border_radius=4)
                pygame.draw.rect(screen, colors["green"] if task["done"] else colors["muted"],
                                 checkbox, 2, border_radius=4)
                if task["done"]:
                    pygame.draw.line(screen, colors["green"], (checkbox.x + 4, checkbox.y + 10),
                                     (checkbox.x + 8, checkbox.y + 15), 2)
                    pygame.draw.line(screen, colors["green"], (checkbox.x + 8, checkbox.y + 15),
                                     (checkbox.x + 16, checkbox.y + 4), 2)
                text_color = colors["muted"] if task["done"] else colors["text"]
                draw_wrapped(task["name"], body_font, text_color, task_list_area.x + 31,
                             task_y + 4, task_list_area.width - 38, 20)
                task_hitboxes.append((row_rect, task_index))
            task_y += row_height
            task_content_height += row_height
        if not tasks:
            draw_wrapped("Tus tareas aparecerán aquí.", body_font, colors["muted"],
                         task_list_area.x + 8, task_list_area.y + 12,
                         task_list_area.width - 16)
        task_scroll = min(task_scroll, max(0, task_content_height - task_list_area.height))
        screen.set_clip(None)

        # Tarjeta de hábitos.
        screen.blit(heading_font.render("Mis hábitos", True, colors["text"]), (50, 447))
        habit_badge = pygame.Rect(435, 445, 110, 27)
        pygame.draw.rect(screen, colors["mint"], habit_badge, border_radius=12)
        habit_badge_text = small_font.render(f"{len(habits)} hábitos", True, colors["green"])
        screen.blit(habit_badge_text, habit_badge_text.get_rect(center=habit_badge.center))
        draw_input(habit_input, habit_text, "Nombre del hábito", focus == "habit")
        draw_button(goal_button, f"Meta {goal_value}", colors["pine"])
        arrow_x = goal_button.right - 12
        arrow_y = goal_button.y + 17
        pygame.draw.polygon(screen, colors["white"], [
            (arrow_x - 4, arrow_y - 2),
            (arrow_x + 4, arrow_y - 2),
            (arrow_x, arrow_y + 3),
        ])
        draw_button(habit_add, "+ Agregar")
        draw_button(habit_clear, "Borrar hábitos", colors["red"])
        pygame.draw.rect(screen, colors["pale"], habit_list_area, border_radius=10)
        clip_area(habit_list_area)
        habit_hitboxes = []
        habit_y = habit_list_area.y + 6 - habit_scroll
        habit_content_height = 0
        for habit_index, habit in enumerate(habits):
            lines = wrap_text(habit["name"], body_font, habit_list_area.width - 95)
            row_height = max(32, len(lines) * 20 + 8)
            if habit_y + row_height > habit_list_area.y and habit_y < habit_list_area.bottom:
                draw_wrapped(habit["name"], body_font, colors["text"],
                             habit_list_area.x + 7, habit_y + 4,
                             habit_list_area.width - 105, 20)
                count = small_font.render(f"Meta: {habit['goal']} días", True, colors["green"])
                screen.blit(count, (habit_list_area.right - 92, habit_y + 5))
                habit_hitboxes.append((pygame.Rect(habit_list_area.x, habit_y,
                                                   habit_list_area.width, row_height),
                                       habit_index))
            habit_y += row_height
            habit_content_height += row_height
        if not habits:
            draw_wrapped("Agrega un hábito para iniciar tu seguimiento.", body_font,
                         colors["muted"], habit_list_area.x + 8, habit_list_area.y + 12,
                         habit_list_area.width - 16)
        habit_scroll = min(habit_scroll, max(0, habit_content_height - habit_list_area.height))
        screen.set_clip(None)

        # Progreso de tareas.
        screen.blit(heading_font.render("Progreso de tareas", True, colors["text"]),
                    (612, 141))
        task_fraction = float(task_stats["progreso"])
        task_done = int(task_stats["completadas"])
        task_total = int(task_stats["total"])
        draw_donut((866, 269), task_fraction, 68)
        pygame.draw.line(screen, colors["line"], (617, 359), (1115, 359), 1)
        screen.blit(body_font.render("Completadas", True, colors["muted"]), (620, 377))
        total_text = f"{task_done} de {task_total}"
        total_surface = body_font.render(total_text, True, colors["text"])
        screen.blit(total_surface, (1115 - total_surface.get_width(), 377))

        # Ritmo semanal y matriz clicable.
        screen.blit(heading_font.render("Ritmo semanal", True, colors["text"]),
                    (612, 449))
        draw_donut((1083, 466), float(goal_stats["progreso"]), 24)
        screen.blit(small_font.render("NOMBRE", True, colors["muted"]), (606, 487))
        matrix_hitboxes = []
        label_width = 172
        cell_width = 48
        header_x = matrix_area.x + label_width
        for day_index, day in enumerate(days):
            header = small_font.render(day, True, colors["muted"])
            x = header_x + day_index * cell_width
            screen.blit(header, header.get_rect(center=(x + cell_width // 2, 496)))

        pygame.draw.rect(screen, colors["pale"], matrix_area, border_radius=10)
        clip_area(matrix_area)
        matrix_y = matrix_area.y + 5 - matrix_scroll
        matrix_content_height = 0
        for habit_index, (habit, row) in enumerate(zip(habits, history)):
            lines = wrap_text(habit["name"], small_font, label_width - 12)
            row_height = max(32, len(lines) * 18 + 8)
            if matrix_y + row_height > matrix_area.y and matrix_y < matrix_area.bottom:
                draw_wrapped(habit["name"], small_font, colors["text"],
                             matrix_area.x + 5, matrix_y + 4,
                             label_width - 12, 18)
                for day_index, value in enumerate(row):
                    x = header_x + day_index * cell_width + (cell_width - 20) // 2
                    checkbox = pygame.Rect(x, matrix_y + (row_height - 20) // 2,
                                           20, 20)
                    pygame.draw.rect(screen, colors["pale"], checkbox, border_radius=5)
                    pygame.draw.rect(screen, colors["green"] if value else colors["muted"],
                                     checkbox, 2, border_radius=5)
                    if value:
                        pygame.draw.line(screen, colors["green"],
                                         (checkbox.x + 4, checkbox.y + 10),
                                         (checkbox.x + 8, checkbox.y + 15), 2)
                        pygame.draw.line(screen, colors["green"],
                                         (checkbox.x + 8, checkbox.y + 15),
                                         (checkbox.x + 16, checkbox.y + 4), 2)
                    matrix_hitboxes.append((checkbox, habit_index, day_index))
                pygame.draw.line(screen, colors["line"],
                                 (matrix_area.x, matrix_y + row_height - 1),
                                 (matrix_area.right, matrix_y + row_height - 1), 1)
            matrix_y += row_height
            matrix_content_height += row_height
        if not habits:
            draw_wrapped("Agrega hábitos para verlos aquí, organizados por día.",
                         small_font, colors["muted"], matrix_area.x + 8,
                         matrix_area.y + 12, matrix_area.width - 16, 18)
        matrix_scroll = min(matrix_scroll, max(0, matrix_content_height - matrix_area.height))
        screen.set_clip(None)
        draw_button(reset_button, "Reiniciar semana", colors["pine"])
        if goal_menu_open:
            menu_rect = pygame.Rect(goal_button.x, goal_button.bottom + 3,
                                    goal_button.width, 7 * 23)
            pygame.draw.rect(screen, colors["white"], menu_rect, border_radius=8)
            pygame.draw.rect(screen, colors["line"], menu_rect, 1, border_radius=8)
            for day_count in range(1, 8):
                option_rect = pygame.Rect(menu_rect.x, menu_rect.y + (day_count - 1) * 23,
                                         menu_rect.width, 23)
                option_text = small_font.render(f"{day_count} días", True, colors["text"])
                screen.blit(option_text, option_text.get_rect(center=option_rect.center))

        # Estado de interacción en pie de ventana.
        if message:
            status = small_font.render(message[:115], True, colors["muted"])
            screen.blit(status, (30, 776))
        pygame.display.flip()
        clock.tick(30)

    pygame.quit()
