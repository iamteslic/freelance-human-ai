# Troubleshooting

## Python

Если `python: command not found` — используйте `python3`.

```bash
python3 --version
```

## Зависимости

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows:

```powershell
.venv\Scripts\activate
```

## Pillow

Если изображения не генерируются:

```bash
pip install pillow
```

## PDF-инструменты

`automation/pdf-tools/` использует AuditLift из `projects/auditlift/`. Если скрипт не запускается — используйте готовый PDF из `portfolio/`.

## Kwork: 70% русского

Перепишите описание, уберите длинные английские названия. Оставьте технические термины только там, где без них нельзя.

## Kwork: обложка

- минимум 660×440;
- лучше 1200×800;
- файл не меньше 30 КБ;
- без контактов.

## Kwork: демо-отчёт

Если рубрика требует PDF — загрузите его в шаге 4. Без PDF кворк не сохранится.

## Kwork: рубрика не поддерживает демо-отчёт

Прикрепите PDF-пример в шаге 2 через «Прикрепить файл». После сохранения на публичной странице появится блок «Файлы». Это и есть пример работы.

## Kwork: «Подобное изображение уже загружено в портфолио»

Kwork не разрешает использовать одно изображение в двух работах. Не делайте «пример» обрезком обложки: это дубль. Используйте отдельный `demo-*.pdf` или другой файл результата.

## Kwork: на карточке две картинки или коллаж

Оставьте только одну обложку. Пример результата перенесите в демо-отчёт или в блок «Файлы» описания кворка. Вторую картинку из галереи портфолио удалите.

## Kwork: пример стал обложкой

Если Kwork автоматически поставил другой файл на обложку, нажмите «Изменить» у обложки, выберите прежнюю обложку в мини-слайдере и только потом сохраняйте.

## Kwork: трёхуровневый пакет

Некоторые рубрики требуют «Эконом/Стандарт/Бизнес». Заполните три цены или выберите другую рубрику.

## Kwork: портфолио «в процессе подготовки»

Подождите несколько часов. Не создавайте дубль.

## Kwork: нельзя удалить работу

Нужно минимум 5 работ в портфолио для кворка. Сначала добавьте замену.

## Git push отклонён

```bash
git pull --rebase
git push
```

Если переписывали историю — `git push --force` только осознанно.

## Секрет попал в git

1. Отзовите ключ.
2. Удалите из истории.
3. Замените ключ.
4. Проверьте релизы.

## Абсолютные пути

`python3 scripts/check-sensitive.py` покажет пути вида `/path/to/repo` и `C:\path\to\repo`.

## VPN AdGuard: после отключения пропал интернет

Симптом: отключаешь AdGuard VPN, и браузер/приложения теряют интернет, хотя `curl` напрямую работает.

Причина: AdGuard VPN CLI работает в **SOCKS-режиме** на `127.0.0.1:1080`, а системный прокси GNOME стоит в `manual` и указывает на этот SOCKS. Когда VPN выключен, порт `1080` никто не слушает — приложения не идут напрямую.

Проверка:

```bash
gsettings get org.gnome.system.proxy mode
gsettings get org.gnome.system.proxy.socks host
gsettings get org.gnome.system.proxy.socks port
adguardvpn-cli status
curl --noproxy '*' -I https://example.com
```

Если `mode` = `manual`, а `socks host` = `127.0.0.1`, то это оно.

Выключить прокси и вернуть прямой интернет:

```bash
gsettings set org.gnome.system.proxy mode 'none'
```

Включить VPN для браузера обратно:

```bash
adguardvpn-cli connect -l DE
gsettings set org.gnome.system.proxy mode 'manual'
gsettings set org.gnome.system.proxy.socks host '127.0.0.1'
gsettings set org.gnome.system.proxy.socks port 1080
```

Выключить VPN правильно:

```bash
gsettings set org.gnome.system.proxy mode 'none'
adguardvpn-cli disconnect
```

Не закрывай вкладку терминала с `--no-fork` и не жми Ctrl+C: лучше использовать `adguardvpn-cli disconnect`.

Примечание: в SOCKS-режиме AdGuard может предупреждать, что системный DNS не настроен. Это не ломает прямой интернет, но DNS может идти мимо VPN.
