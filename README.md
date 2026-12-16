# Config Language Tool

## Общее описание

Инструмент командной строки для преобразования текста на учебном конфигурационном языке в XML. Синтаксические ошибки выявляются с выдачей сообщений. Результат преобразования выводится в стандартный вывод.

## Описание функций и настроек

- `-i, --input` — путь к входному файлу (обязательный ключ).
- Поддерживаемые конструкции языка:
  - числа (`\d+`);
  - строки (`@"..."`);
  - массивы (`'( значение значение ... )`);
  - имена (`[_a-z]+`);
  - объявление констант (`имя = значение`);
  - вычисление константы (`#{имя}`);
  - многострочные комментарии (`<!-- ... -->`).
- Синтаксический разбор выполняется с помощью специализированного инструмента Lark.

## Команды для сборки проекта и запуска тестов

Установка зависимостей:

```
pip install lark pytest
```

Запуск тестов:

```
make test
```

Запуск инструмента на примере:

```
make run INPUT=examples/example1.txt
```

## Примеры использования

Запуск через Python напрямую:

```
python -m src.main -i examples/example1.txt
```

Пример входного файла `examples/example1.txt`:

```
<!-- Конфигурация сервера -->
host = @"localhost"
port = 8080
timeout = 30
allowed_ports = '( 80 443 8080 )
#{port}
```

Пример вывода в стандартный вывод:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<config>
  <constant name="host">
    <string>localhost</string>
  </constant>
  <constant name="port">
    <number>8080</number>
  </constant>
  <constant name="timeout">
    <number>30</number>
  </constant>
  <constant name="allowed_ports">
    <array>
      <number>80</number>
      <number>443</number>
      <number>8080</number>
    </array>
  </constant>
  <evaluation name="port">
    <number>8080</number>
  </evaluation>
</config>
```
