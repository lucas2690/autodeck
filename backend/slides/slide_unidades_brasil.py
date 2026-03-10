from .base import SlideGenerator


class SlideUnidadesBrasil(SlideGenerator):
    """Slide estático: mapa das Unidades EMBRAPII no Brasil. Apenas atualiza o rodapé."""

    id = "unidades_brasil"
    nome = "Unidades no Brasil"
    template_file = "template_unidades_brasil.pptx"
    tem_grafico = False

    def _compute(self) -> dict:
        return {}
