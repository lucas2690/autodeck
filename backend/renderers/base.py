from abc import ABC, abstractmethod


class Renderer(ABC):
    """Interface para renderizadores de apresentação.

    Cada renderer recebe uma lista de slide IDs, dados e filtros,
    e produz um arquivo de saída no formato correspondente.
    """

    format_name: str = ""
    file_extension: str = ""

    @abstractmethod
    def render(
        self,
        slide_ids: list[str],
        data: dict,
        filtros: dict,
        output_path: str,
    ) -> str:
        """Gera o arquivo de saída e retorna o caminho final."""
        ...
