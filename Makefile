# Проверки курса. Нужны python3 и, для lab, Linux с Docker.
.PHONY: check docs lab

check: docs lab

docs:            ## ссылки, блоки кода, ответы к чекпоинтам
	python3 check/docs.py

lab:             ## шаблоны и примеры на виртуальных контроллерах
	LAB_TIMEOUT=$${LAB_TIMEOUT:-600} lab/run.sh bash check/lab.sh
