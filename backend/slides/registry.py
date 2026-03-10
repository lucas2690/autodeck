from .slide_projetos_pdi import SlideProjetosPDI
from .slide_numeros_gerais import SlideNumerosGerais
from .slide_unidades_embrapii import SlideUnidadesEmbrapii
from .slide_unidades_brasil import SlideUnidadesBrasil
from .slide_numeros_regiao import SlideNumerosRegiao
from .slide_empresas_apoiadas import SlideEmpresasApoiadas
from .slide_caract_projetos import SlideCaractProjetos
from .slide_caract_projetos_valor import SlideCaractProjetosValor
from .slide_numeros_regiao_empresas import SlideNumerosRegiaoEmpresas
from .slide_recursos_humanos import SlideRecursosHumanos
from .slide_evolucao_contratacao import SlideEvolucaoContratacao
from .slide_recebimento_recursos import SlideRecebimentoRecursos
from .slide_projetos_nib import SlideProjetosNIB
from .slide_brasil_mais_produtivo import SlideBrasilMaisProdutivo
from .slide_recebimento_parceiro import SlideRecebimentoParceiro
from .slide_caract_empresas_apoiadas import SlideCaractEmpresasApoiadas
from .slide_centros_competencia import SlideCentrosCompetencia

REGISTRY: dict = {
    SlideProjetosPDI.id: SlideProjetosPDI,
    SlideNumerosGerais.id: SlideNumerosGerais,
    SlideUnidadesEmbrapii.id: SlideUnidadesEmbrapii,
    SlideUnidadesBrasil.id: SlideUnidadesBrasil,
    SlideNumerosRegiao.id: SlideNumerosRegiao,
    SlideEmpresasApoiadas.id: SlideEmpresasApoiadas,
    SlideCaractProjetos.id: SlideCaractProjetos,
    SlideCaractProjetosValor.id: SlideCaractProjetosValor,
    SlideNumerosRegiaoEmpresas.id: SlideNumerosRegiaoEmpresas,
    SlideRecursosHumanos.id: SlideRecursosHumanos,
    SlideEvolucaoContratacao.id: SlideEvolucaoContratacao,
    SlideRecebimentoRecursos.id: SlideRecebimentoRecursos,
    SlideProjetosNIB.id: SlideProjetosNIB,
    SlideBrasilMaisProdutivo.id: SlideBrasilMaisProdutivo,
    SlideRecebimentoParceiro.id: SlideRecebimentoParceiro,
    SlideCaractEmpresasApoiadas.id: SlideCaractEmpresasApoiadas,
    SlideCentrosCompetencia.id: SlideCentrosCompetencia,
}


def get_slide(slide_id: str, data: dict, filtros: dict):
    if slide_id not in REGISTRY:
        raise ValueError(f"Slide '{slide_id}' não registrado.")
    return REGISTRY[slide_id](data, filtros)
