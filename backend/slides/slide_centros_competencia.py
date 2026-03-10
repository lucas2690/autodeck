from .base import SlideGenerator


class SlideCentrosCompetencia(SlideGenerator):
    """Slide estático: mapa dos Centros de Competência Embrapii. Apenas atualiza o rodapé."""

    id = "centros_competencia"
    nome = "Centros de Competência Embrapii"
    template_file = "template_centros_competencia.pptx"
    tem_grafico = False

    def _compute(self) -> dict:
        return {}
