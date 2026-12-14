run:
	uv run python manage.py runserver 0.0.0.0:9006

tailwind:
	uv run python manage.py tailwind start

tailwind-build:
	uv run python manage.py tailwind build

makemigrations:
	uv run python manage.py makemigrations

migrate:
	uv run python manage.py migrate

show-migrations:
	uv run python manage.py showmigrations

shell:
	uv run python manage.py shell