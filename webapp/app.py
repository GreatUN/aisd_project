from html import escape
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from webapp.dataset import MAX_ROWS_PER_RUN, dataset_rows, find_dataset
from webapp.runner import run_algorithm


BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Алгоритмы на данных")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

ALGORITHMS = {
    "bootstrap": {
        "name": "Bootstrap",
        "short": "Оценивает разброс статистики с помощью повторных выборок.",
        "group": "Статистика",
        "fields": "trip_seconds",
    },
    "binary-search": {
        "name": "Бинарный поиск по ответу",
        "short": "Находит порог, для которого условие меняется монотонно.",
        "group": "Поиск",
        "fields": "trip_miles, trip_total",
    },
    "segment-tree": {
        "name": "Segment Tree",
        "short": "Поддерживает обновление значения и запрос суммы на отрезке.",
        "group": "Структуры данных",
        "fields": "trip_seconds",
    },
    "hash-map": {
        "name": "HashMap",
        "short": "Строит индекс по ключу для быстрого поиска записи.",
        "group": "Структуры данных",
        "fields": "trip_id",
    },
    "minhash-lsh": {
        "name": "MinHash + LSH",
        "short": "Ищет похожие множества, сокращая число точных сравнений.",
        "group": "Поиск похожих объектов",
        "fields": "taxi_id, dropoff_community_area",
    },
    "isolation-forest": {
        "name": "Isolation Forest",
        "short": "Выявляет необычные записи по набору числовых признаков.",
        "group": "Поиск аномалий",
        "fields": "trip_seconds, trip_miles, fare, tips, trip_total",
    },
    "heap-sort": {
        "name": "Heap Sort",
        "short": "Сортирует стоимость поездок с помощью двоичной кучи.",
        "group": "Сортировка",
        "fields": "trip_total",
    },
    "binary-heap": {
        "name": "Бинарная куча",
        "short": "Структура приоритетной очереди: быстро находит минимальную стоимость.",
        "group": "Структуры данных",
        "fields": "trip_total",
    },
    "kosaraju": {
        "name": "Алгоритм Косарайю",
        "short": "Находит компоненты сильной связности в ориентированном графе поездок между районами.",
        "group": "Графы",
        "fields": "pickup_community_area, dropoff_community_area",
    },
}


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(BASE_DIR / "templates" / "index.html")


@app.get("/api/dataset")
def dataset_status():
    path = find_dataset()
    if path is None:
        return JSONResponse({"available": False, "name": None, "rows": None})

    return {
        "available": True,
        "name": path.name,
        "rows": dataset_rows(path),
    }


@app.get("/algorithms/{slug}", response_class=HTMLResponse, include_in_schema=False)
def algorithm_page(slug: str):
    algorithm = ALGORITHMS.get(slug)
    if algorithm is None:
        raise HTTPException(status_code=404, detail="Алгоритм не найден")

    name = escape(algorithm["name"])
    group = escape(algorithm["group"])
    description = escape(algorithm["short"])
    fields = escape(algorithm["fields"])
    controls = ""
    if slug == "bootstrap":
        controls = '<label>Количество повторов<input name="repeats" type="number" min="100" max="5000" value="500"></label>'
    elif slug == "binary-search":
        controls = '<label>Число поездок K<input name="k" type="number" min="1" value="1000"></label><label>Доля поездок<input name="share" type="number" min="0.01" max="1" step="0.01" value="0.9"></label>'
    return f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{name} — Алгоритмы на данных</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/static/styles.css">
</head>
<body>
  <main class="page page-narrow">
    <a class="back-link" href="/">← Все алгоритмы</a>
    <section class="detail-card">
      <span class="eyebrow">{group}</span>
      <h1>{name}</h1>
      <p class="lead">{description}</p>
      <p class="field-note">Поля датасета: <code>{fields}</code></p>
      <div class="active-dataset" id="active-dataset">Определяю доступный CSV…</div>
      <div class="run-panel">
        <p class="run-note">Источник выбирается автоматически. Каждый запуск обрабатывает до {MAX_ROWS_PER_RUN:,} первых строк выбранного файла.</p>
        <form id="run-form" class="run-form">{controls}
          <button type="submit">Запустить на датасете</button>
        </form>
        <p id="run-error" class="run-error" hidden></p>
        <div id="run-result" class="run-result" hidden></div>
      </div>
    </section>
  </main>
  <script>
    const form = document.getElementById('run-form');
    form.addEventListener('submit', async (event) => {{
      event.preventDefault();
      const button = form.querySelector('button');
      const errorBox = document.getElementById('run-error');
      const resultBox = document.getElementById('run-result');
      errorBox.hidden = true;
      resultBox.hidden = true;
      button.disabled = true;
      button.classList.add('loading');
      button.textContent = 'Загружаю данные и выполняю…';
      const parameters = Object.fromEntries(new FormData(form).entries());
      try {{
        const response = await fetch('/api/run/{escape(slug)}', {{
          method: 'POST', headers: {{'Content-Type': 'application/json'}}, body: JSON.stringify(parameters)
        }});
        const result = await response.json();
        if (!response.ok) throw new Error(result.detail || 'Не удалось выполнить алгоритм');
        resultBox.replaceChildren();
        for (const [key, value] of Object.entries(result)) {{
          const row = document.createElement('div');
          row.className = 'result-row';
          const label = document.createElement('span');
          label.textContent = key.replaceAll('_', ' ');
          const output = document.createElement('strong');
          output.textContent = Array.isArray(value) ? JSON.stringify(value) : String(value);
          row.append(label, output);
          resultBox.append(row);
        }}
        resultBox.hidden = false;
      }} catch (error) {{
        errorBox.textContent = error.message;
        errorBox.hidden = false;
      }} finally {{
        button.disabled = false;
        button.classList.remove('loading');
        button.textContent = 'Запустить на датасете';
      }}
    }});
  </script>
  <script>
    fetch('/api/dataset').then(response => response.json()).then(dataset => {{
      const badge = document.getElementById('active-dataset');
      if (!dataset.available) {{ badge.textContent = 'Файл датасета не найден'; return; }}
      const rows = dataset.rows ? ` · ${{dataset.rows.toLocaleString('ru-RU')}} строк в файле` : '';
      badge.textContent = `Источник: ${{dataset.name}}${{rows}}`;
    }}).catch(() => {{
      document.getElementById('active-dataset').textContent = 'Не удалось определить файл датасета';
    }});
  </script>
</body>
</html>"""


@app.post("/api/run/{slug}")
async def run_algorithm_route(slug: str, request: Request):
    if slug not in ALGORITHMS:
        raise HTTPException(status_code=404, detail="Алгоритм не найден")
    try:
        parameters = await request.json()
        return run_algorithm(slug, parameters)
    except FileNotFoundError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except ImportError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except (ValueError, KeyError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
