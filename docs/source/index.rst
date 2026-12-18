Документация NetShark
=====================

Игра работает на локальных данных учебных стендов. Точка входа создаёт
состояние игрока и связывает экраны справочника и терминала. Терминал
передаёт ввод движку, который выбирает обработчик и возвращает строки
вывода. Прогрессия обновляет состояние и очередь уведомлений.

Запуск игры
-----------

.. automodule:: main
   :members:
   :private-members:

Состояние и прогрессия
----------------------

.. automodule:: netshark.world
   :members:

.. automodule:: netshark.progression
   :members:

.. automodule:: netshark.achievements
   :members:

Терминал и стенды
-----------------

.. automodule:: netshark.terminal.engine
   :members:
   :private-members:

.. automodule:: netshark.terminal.commands
   :members:
   :private-members:

.. automodule:: netshark.terminal.targets
   :members:

Интерфейс и уведомления
-----------------------

.. automodule:: netshark.terminal.gui
   :members:
   :private-members:

.. automodule:: netshark.notifications
   :members:

.. automodule:: netshark.terminal.eye
   :members:

Справочник
----------

.. automodule:: netshark.handbook
   :members:

.. automodule:: netshark.terminal.book
   :members:
