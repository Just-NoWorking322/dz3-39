# dz3-39

**Стек:** Django / Django REST Framework

## Структура
- `Dockerfile`
- `apps`
- `bot`
- `docker-compose.yml`
- `main`
- `manage.py`
- `nginx`
- `render.yaml`
- `requirements.txt`
- `scripts`

## Запуск
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
