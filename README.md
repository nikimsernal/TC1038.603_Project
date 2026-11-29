# ShellCheck: To-do List y Habit Tracker

Proyecto integrador de **TC1038.603 — Fundamentos de programación**.

**Estudiante:** Kimberly Nikita Serna Lerma

## Descripción

ShellCheck es una aplicación de escritorio desarrollada en Python.
Permite organizar tareas, registrar hábitos y consultar el progreso mediante una interfaz gráfica en pygame.

## Funcionalidades

- Agregar tareas y marcarlas como completadas o pendientes.
- Crear hábitos con una meta semanal de 1 a 7 días.
- Marcar y desmarcar hábitos por día en una matriz semanal.
- Consultar dos indicadores circulares: tareas completadas y metas semanales.
- Guardar información entre ejecuciones mediante archivos CSV.
- Reiniciar la semana sin eliminar el total histórico.
- Mostrar nombres largos en varias líneas y desplazar listas extensas.

## Tecnologías

- **Python:** lógica del programa.
- **pygame-ce:** interfaz gráfica e interacción.
- **pandas:** resumen de datos y cálculo de porcentajes.
- **csv:** lectura y escritura de información.
- **habit_tracker.py:** módulo propio para almacenamiento y resúmenes.

Los gráficos se dibujan con pygame y pandas prepara los datos.

## Instalación y ejecución

Se recomienda utilizar un entorno virtual, pero tiene la opción de consola.

La interfaz gráfica se abre directamente con:
```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python proyecto_integrador_habit_tracker.py
```

## Uso

### Tareas

1. Escribe el nombre de una tarea.
2. Pulsa **+ Agregar** o **Enter**.
3. Haz clic en la tarea para marcarla o desmarcarla.

### Hábitos

1. Escribe el nombre del hábito.
2. Selecciona una meta semanal de 1 a 7 días.
3. Pulsa **+ Agregar**.
4. En **Ritmo semanal**, marca las casillas de los días correspondientes.

Utiliza la rueda del ratón sobre una lista para desplazarte.

### Indicadores

- **Tareas:** porcentaje de tareas completadas respecto al total.
- **Metas:** porcentaje de cumplimientos respecto a las metas semanales.
  Cada hábito aporta como máximo su meta.

### Borrado y reinicio

- **Borrar tareas:** elimina todas las tareas.
- **Borrar hábitos:** elimina hábitos y sus registros.
- **Reiniciar semana:** limpia la matriz y conserva el total histórico.

**Estas acciones se ejecutan con un solo clic, sin confirmación.**

## Archivos del proyecto

| Archivo | Propósito |
|---|---|
| `proyecto_integrador_habit_tracker.py` | Punto de entrada de la aplicación. |
| `pygame_ui.py` | Interfaz gráfica y eventos. |
| `habit_tracker.py` | Módulo propio de almacenamiento y resúmenes. |
| `tasks.csv` | Nombres y estados de las tareas. |
| `habits.csv` | Hábitos, metas e historial semanal. |
| `ShellCheck_Logo.svg` | Logotipo. |
| `requirements.txt` | Dependencias externas. |


### `tasks.csv`

Columnas: nombre y estado (`0` pendiente, `1` completada).

```csv
Estudiar programación,0
Entregar actividad,1
```

Los archivos antiguos con solo nombres se cargan como tareas pendientes.

### `habits.csv`

Columnas: nombre, meta semanal, total histórico y siete estados de lunes a domingo.

```csv
Leer,4,2,1,0,1,0,0,0,0
```

Cada estado semanal utiliza `0` para pendiente y `1` para completado.

El reinicio semanal es manual. No se conserva un calendario detallado de semanas anteriores.
