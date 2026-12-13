from pathlib import Path

from aiofile import async_open

from src.builtin_types import CustomLogger
from src.interfaces.repositories import BaseRepositoryInterface


class StaticFilesRepository(BaseRepositoryInterface):
    """Репозиторий для работы с файлами в памяти."""

    def __init__(self, static_path: str) -> None:
        self._static_path = static_path

    async def get_file_as_bytes(self, file_name: str) -> bytes:
        """Чтение файла как набора байт.

        :param file_name: Имя файла.
        :return: Файл в виде строки байтов.
        """
        CustomLogger.debug(f'Get static file as bytes: {file_name}')
        file_path: Path = Path(self._static_path).joinpath(file_name)
        async with await async_open(file_specifier=file_path, mode='rb') as f:
            return bytes(await f.read())
