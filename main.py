import os
from datetime import datetime
from threading import Lock
from urllib.parse import unquote, urlparse

import pymysql
from pymysql.cursors import DictCursor
from nicegui import ui

QUESTIONNAIRES = [{'key': 'educacao', 'name': 'Educação', 'questions': [{'n': '1', 'q': 'Nome do(a) Diretor(a) da ESCOLA VISITADA:'}, {'n': '2', 'q': 'Etapa(s) de ensino ofertada(s) pela ESCOLA VISITADA:'}, {'n': '3', 'q': 'A ESCOLA VISITADA oferta turno:'}, {'n': '4', 'q': 'O imóvel onde funciona a ESCOLA VISITADA é:'}, {'n': '5', 'q': 'Número de matrículas na data da visita:'}, {'n': '6', 'q': 'Número de matrículas de estudantes com necessidade educacional especial na data da visita:'}, {'n': '7', 'q': 'A ESCOLA VISITADA dispõe dos recursos de acessibilidade nas suas vias de circulação interna para pessoas com deficiência ou mobilidade reduzida? Respostas Total Percentual Sim'}, {'n': '8', 'q': 'Corrimão e guarda corpos'}, {'n': '9', 'q': 'Tem elevador em funcionamento?'}, {'n': '10', 'q': 'Portas com vão livre de no mínimo 80 cm'}, {'n': '11', 'q': 'Rampas de acesso (entre 5% e 8,33%)'}, {'n': '12', 'q': 'Sinalização tátil (piso/paredes)'}, {'n': '13', 'q': 'A ESCOLA VISITADA dispõe de Monitor(a) de apoio à educação especial'}, {'n': '14', 'q': 'Na entrada da ESCOLA VISITADA, foram observadas inadequações aparentes?'}, {'n': '15', 'q': '.- Identificar a inadequação:'}, {'n': '16', 'q': 'Nos pisos da entrada foram observadas inadequações aparentes?'}, {'n': '18', 'q': 'Nos bebedouros inspecionados, foram observadas inadequações aparentes?'}, {'n': '20', 'q': 'A ESCOLA VISITADA dispõe de banheiro em suas dependências internas?'}, {'n': '21', 'q': 'Foi identificada a falta de água nos banheiros inspecionados?'}, {'n': '22', 'q': 'Foi identificada portas faltantes/quebradas nos banheiros inspecionados?'}, {'n': '23', 'q': 'Foi observada a falta de papel higiênico nos banheiros inspecionados?'}, {'n': '24', 'q': 'Foi observada a falta de sabão para higienização das mãos nos banheiros inspecionados?'}, {'n': '25', 'q': 'Foram encontrados banheiros com torneiras faltantes/quebradas?'}, {'n': '26', 'q': 'Nos banheiros inspecionados, foram verificadas inadequações aparentes?'}, {'n': '27', 'q': 'Identificar a inadequação dos banheiros inspecionados:'}, {'n': '28', 'q': 'As instalações do banheiro estão adaptadas - PNE'}, {'n': '29', 'q': 'Nas salas de aula inspecionadas, foram observadas inadequações aparentes?'}, {'n': '30', 'q': 'Identificar a inadequação nas salas de aula inspecionadas:'}, {'n': '31', 'q': 'Nas paredes das salas de aula inspecionadas, foram observadas inadequações aparentes?'}, {'n': '32', 'q': 'As instalações das salas de aula estão adaptadas - PNE?'}, {'n': '33', 'q': 'Na cobertura/teto da cozinha foram observadas inadequações aparentes?'}, {'n': '34', 'q': 'Quais equipamentos ou utensilios existem na cozinha?'}, {'n': '35', 'q': 'Há equipamentos ou utensílios da cozinha que não estão em funcionamento?'}, {'n': '36', 'q': 'Quais equipamentos ou utensilios da cozinha não estão em funcionamento?'}, {'n': '37', 'q': 'A ESCOLA VISITADA dispõe de despensa?'}, {'n': '38', 'q': 'Nas paredes da despensa foram observadas inadequações aparentes?'}, {'n': '40', 'q': 'Foram observadas inadequações aparentes na área de consumo dos alimentos?'}, {'n': '42', 'q': 'A ESCOLA VISITADA define horários específicos de utilização de áreas externas ou áreas recreativas (pátio, área verde e parque) para diferentes etapas de ensino?'}, {'n': '43', 'q': 'A ESCOLA VISITADA dispõe de parque infantil?'}, {'n': '44', 'q': 'Foram observadas inadequações aparentes no parque infantil?'}, {'n': '45', 'q': 'Identificar inadequações: Respostas Total Percentual Rachaduras/trincas nas paredes e/ou nos pisos 19 14,50% Falhas de pintura nas paredes e/ou nos pisos 32 24,43% Goteiras/vazamento na cobertura 8 6,11% Infiltrações/mofo nas paredes e/ou na cobertura 5 3,82% Falta de piso 1 0,76% Desgaste excessivo do piso 20 15,27% Vandalizada 4 3,05% Outros'}, {'n': '46', 'q': 'A ESCOLA VISITADA dispõe de quadra esportiva?'}, {'n': '47', 'q': 'Os computadores em funcionamento na ESCOLA VISITADA tem acesso à rede de internet (banda larga)'}, {'n': '48', 'q': 'Há equipamentos de informática disponíveis aos alunos?'}, {'n': '50', 'q': 'As câmeras de segurança estão funcionando?'}, {'n': '51', 'q': 'Foi realização manutenção preventiva na escola?'}]}, {'key': 'almoxarifado', 'name': 'Almoxarifado', 'questions': [{'n': '1', 'q': 'Nome do responsável pelo almoxarifado:'}, {'n': '2', 'q': 'Cargo do responsável pelo almoxarifado:'}, {'n': '3', 'q': 'Quantos funcionários existem - em serviços burocráticos e na movimentação de estoque (excluído o responsável)?'}, {'n': '4', 'q': 'O prédio apresenta-se externamente em bom estado? Respostas Total Percentual'}, {'n': '5', 'q': 'Observada externamente, a cobertura do almoxarifado está em perfeito estado? Respostas'}, {'n': '6', 'q': 'O local apresenta segurança? Respostas'}, {'n': '7', 'q': 'Existe plataforma para carga e descarga?'}, {'n': '8', 'q': 'Se houver área de carga e descarga ela é coberta?'}, {'n': '9', 'q': 'Os materiais estão protegidos contra intempéries, sinistros e outras forças físicas da natureza? Respostas'}, {'n': '10', 'q': 'O espaço físico é suficiente? Respostas'}, {'n': '11', 'q': 'Quadro de força externo à área de estocagem?'}, {'n': '12', 'q': 'Existem fiações elétricas expostas e não em tubulações?'}, {'n': '13', 'q': 'O local apresenta internamente sinais de infiltrações, goteiras, umidade, etc.? Respostas Total Percentual'}, {'n': '14', 'q': 'Existe proteção contra a entrada de roedores?'}, {'n': '15', 'q': 'Existe proteção contra a entrada de aves?'}, {'n': '16', 'q': 'Existem extintores de incêndio? Respostas'}, {'n': '17', 'q': 'Estão dentro do prazo de validade?'}, {'n': '18', 'q': 'Existem prateleiras em número suficiente para a armazenagem dos materiais? Respostas Total Percentual'}, {'n': '19', 'q': 'Existem equipamentos (empilhadeira, carrinhos de transporte etc.) em número suficiente para operação racional do almoxarifado?'}, {'n': '20', 'q': 'AVCB dentro da validade?'}, {'n': '21', 'q': 'Foi desratizado nos últimos seis meses?'}, {'n': '22', 'q': 'Existe separação física, bem delimitada, entre o recebimento, expedição e a armazenagem geral?'}, {'n': '23', 'q': 'Todos os materiais de consumo e permanente, mesmo que para distribuição direta e imediata, passam obrigatoriamente pelos controles do Almoxarifado?'}, {'n': '24', 'q': 'Existência de materiais acondicionados diretamente no chão, amontoados ou mal acondicionados?'}, {'n': '25', 'q': 'Existência de materiais acondicionados em contato direto com paredes?'}, {'n': '26', 'q': 'Materiais dispostos organizadamente?'}, {'n': '27', 'q': 'CONTROLE DE ESTOQUE'}, {'n': '28', 'q': 'Existe sistema informatizado de controle de estoque?'}, {'n': '29', 'q': 'os arquivos de documentos estão organizados e atualizados?'}, {'n': '30', 'q': 'Sistema apresenta estoque mínimo por item?'}, {'n': '31', 'q': 'Existe relatório com ponto de reposição?'}, {'n': '32', 'q': 'Há controle de itens zerados?'}, {'n': '33', 'q': 'Frequência do inventário?'}]}, {'key': 'transporte', 'name': 'Transporte Escolar', 'questions': [{'n': '1', 'q': 'Foi nomeado fiscal / gestor pela prefeitura / órgão para acompanhamento da execução contratual?'}, {'n': '2', 'q': 'Existe um estudo anual do traçado e tempo de viagem das rotas do transporte escolar?'}, {'n': '3', 'q': 'Quanto ao transporte de alunos, a REDE MUNICIPAL de ensino é atendida?'}, {'n': '4', 'q': 'Possui veículos com mais de 10 anos?'}, {'n': '5', 'q': 'Há pintura (ou adesivo se for o caso) de faixa horizontal na cor amarela, com 40 centímetros de largura, com o dístico ESCOLAR em preto?'}, {'n': '6', 'q': 'Há cintos de segurança em boas condições de uso e em número igual à lotação?'}, {'n': '7', 'q': 'Existe "Controle de Combustível" da frota?'}, {'n': '8', 'q': 'Nos veículos da frota há extintor de incêndio com carga de pó químico seco ou de gás carbônico, com capacidade de acordo com o veículo?'}, {'n': '9', 'q': 'Os pneus dos veículos utilizados no transporte escolar encontram-se em condições aceitáveis de utilização?'}, {'n': '10', 'q': 'Os condutores possuem CNH (Carteira Nacional de Habilitação) válida, na categoria “D” ou “E”?'}, {'n': '11', 'q': 'Os condutores cometeram infração grave ou gravíssima ou são reincidentes em infrações médias durante os 12 (doze) últimos meses?'}, {'n': '12', 'q': 'O condutores possuem comprovante de aprovação em curso especializado de transporte escolar?'}, {'n': '13', 'q': 'Veículo possui cintos de segurança em boas condições de uso e em número igual à lotação?'}, {'n': '14', 'q': 'Foi verificada a presença de Monitor de Transporte Escolar para acompanhamento/orientação dos alunos?'}, {'n': '15', 'q': 'Existem pontos de paradas e horários pré-definidos na rota?'}, {'n': '16', 'q': 'Os veiculos possuem adaptação para alunos com deficiencia?'}]}, {'key': 'residuos', 'name': 'Resíduos Sólidos', 'questions': [{'n': '1', 'q': 'Existe Plano Municipal de Gestão Integrada de Resíduos Sólidos - Lei Nº 12305/2010?'}, {'n': '2', 'q': 'As metas do Plano estão sendo cumpridas?'}, {'n': '3', 'q': 'Existe iniciativas de promoção da educação ambiental?'}, {'n': '4', 'q': 'Está constituído o Conselho de Resíduos Sólidos no Município?'}, {'n': '5', 'q': 'O Município possui coleta seletiva de resíduos sólidos?'}, {'n': '6', 'q': 'Existe programação de coleta seletiva?'}, {'n': '7', 'q': 'Existe outras iniciativas de recepção de resíduos sólidos (ecopontos, cata-bagulho, etc.)?'}, {'n': '8', 'q': 'Existe fiscalização da prestação do serviço de coleta e destinação de resíduos domiciliares?'}, {'n': '9', 'q': 'A Prefeitura possui Plano de Resíduos da Construção Civil que aborde itens como coleta, transporte e destinação final?'}, {'n': '10', 'q': 'Existem áreas de descarte irregular de lixo?'}]}, {'key': 'transparencia', 'name': 'Transparência e Ouvidoria', 'questions': [{'n': '1', 'q': 'A página indica local e instruções que permitam ao interessado comunicar-se, por via eletrônica ou telefônica com o órgão ou entidade detentora da página/portal/sítio?'}, {'n': '2', 'q': 'A página possui linguagem simples, objetiva e compreensível, sem jargões técnicos, siglas ou estrangeirismos?'}, {'n': '3', 'q': 'As informações constantes do Portal são atualizadas em tempo real (dia útil imediatamente anterior)?'}, {'n': '4', 'q': 'O acesso à página/Portal de Transparência independe de utilização de senhas ou de cadastramento de usuários?'}, {'n': '5', 'q': 'Há a indicação dos meios de acesso e identificação do Ouvidor?'}, {'n': '6', 'q': 'Há a normatização de prazos de resposta nas situações onde o cidadão é identificado?'}, {'n': '7', 'q': 'Há possibilidade de acompanhamento dos pedidos registrados no serviço de atendimento eletrônico de Ouvidoria?'}, {'n': '8', 'q': 'O site contém informações sobre a DATA DAS LICITAÇÕES?'}, {'n': '9', 'q': 'O site contém informações sobre a MODALIDADE LICITATÓRIA?'}, {'n': '10', 'q': 'O site contém informações sobre o NÚMERO/ANO DO EDITAL?'}, {'n': '11', 'q': 'O site contém informações sobre o OBJETO LICITADO?'}, {'n': '12', 'q': 'O site contém informações sobre o VALOR LICITADO?'}, {'n': '13', 'q': 'Com relação às despesas do ente, são apresentadas informações em tempo real, contendo dados sobre a UNIDADE GESTORA / CENTRO DE CUSTO?'}, {'n': '14', 'q': 'Contém ferramenta de pesquisa de conteúdo que permita o acesso à informação?'}, {'n': '15', 'q': 'Há divulgação de diárias e passagens por nome de favorecido e constando data, destino, cargo e motivo de viagem?'}, {'n': '16', 'q': 'Há divulgação de remuneração individualizada por nome do agente público, contendo dados sobre os vencimentos, descontos, indenizações e valor líquido?'}, {'n': '17', 'q': 'Há informações sobre a receita incluindo natureza da receita, valor de previsão e valor arrecadado, data de arrecadação, com divulgação em tempo real?'}, {'n': '18', 'q': 'No site está disponibilizado o registro das competências e estrutura organizacional do ente? O acesso aos conteúdos de transparência é concentrado num único Portal? O ente possui informações sobre Transparência na Internet?'}, {'n': '19', 'q': 'O Portal disponibiliza endereços e telefones das respectivas unidades e horários de atendimento ao público?'}, {'n': '20', 'q': 'O site apresenta a LDO vigente (2016)?'}, {'n': '21', 'q': 'O site apresenta a LOA vigente (2016)?'}, {'n': '22', 'q': 'O site apresenta a prestação de Contas do Exercício Anterior?'}, {'n': '23', 'q': 'O site apresenta informações sobre o julgamento das contas do Poder Executivo (Prefeitura)? O site apresenta o PPA vigente)?'}, {'n': '24', 'q': 'O site apresenta o relatório de atividades desenvolvida pelos Senhores Vereadores?'}, {'n': '25', 'q': 'O site apresenta o relatório de Gestão Fiscal dos 02(dois) últimos quadrimestres ou períodos encerrados?'}, {'n': '26', 'q': 'O site apresenta o Relatório Resumido da Execução Orçamentária dos 3 (três) últimos bimestres encerrados?'}, {'n': '27', 'q': 'O site apresenta os resultados de reuniões das Comissões e das Sessões Plenárias?'}, {'n': '28', 'q': 'O site de Transparência é de fácil localização?'}, {'n': '29', 'q': 'O site disponibiliza as respostas às perguntas mais frequentes da sociedade?'}, {'n': '30', 'q': 'O site divulga os repasses ou transferências financeiras a entidades da sociedade civil e repasses à Càmara Municipal?'}, {'n': '31', 'q': 'A solicitação por meio do e-SIC é feita de forma fácil e simples ?'}, {'n': '32', 'q': 'Apresenta possibilidade de acompanhamento posterior do pedido?'}, {'n': '33', 'q': 'Há possibilidade de envio de pedidos de informação de forma eletrônica (E-SIC)?'}]}, {'key': 'teatro', 'name': 'Teatro', 'questions': [{'n': '1', 'q': 'Qual a capacidade / lotação máxima do Teatro'}, {'n': '2', 'q': 'O Teatro possui indicação de sua lotação máxima em local visível ao público?'}, {'n': '3', 'q': 'O Teatro possui alvará de funcionamento atualizado?'}, {'n': '4', 'q': 'Existe responsável designado para a gestão ou supervisão do Teatro?'}, {'n': '5', 'q': 'Há planejamento formal das ações e programações culturais que serão realizadas no Teatro neste exercício?'}, {'n': '6', 'q': 'O Teatro é utilizado por projetos públicos, escolas, associações ou coletivos locais?'}, {'n': '7', 'q': 'O Teatro realiza pesquisa de satisfação com o público?'}, {'n': '8', 'q': 'Há sistema de segurança patrimonial e proteção ao público (estrutura de vigilância e segurança)?'}, {'n': '9', 'q': 'O Teatro possui seguro patrimonial?'}, {'n': '10', 'q': 'O Teatro possui Auto de Vistoria do Corpo de Bombeiros (AVCB) ou documento equivalente (TAACB ou CLCB) vigente?'}, {'n': '11', 'q': 'O Teatro possui saídas de emergência?'}, {'n': '13', 'q': 'O Teatro possui sinalização de emergência?'}, {'n': '14', 'q': 'O Teatro possui extintores dentro do prazo de validade e em local de fácil acesso?'}, {'n': '15', 'q': 'O Teatro possui alarme de incêndio?'}, {'n': '16', 'q': 'O Teatro possui sistema de climatização (ar-condicionado e/ou controle de umidade)?'}, {'n': '17', 'q': 'O Teatro possui estacionamento?'}, {'n': '18', 'q': 'O Teatro possui áreas externas (jardins, praças etc.) bem conservadas?'}, {'n': '19', 'q': 'Em relação às exigências de ACESSIBILIDADE, foi detectado, na data da fiscalização, que o Teatro visitado:'}, {'n': '20', 'q': 'O Teatro possui site ou aplicativo?'}, {'n': '21', 'q': 'Há um controle de inventário atualizado dos equipamentos e mobiliários do Teatro?'}]}, {'key': 'ginasio', 'name': 'Ginásio Esportivo', 'questions': [{'n': '1', 'q': 'Qual a capacidade/lotação máxima do Ginásio?'}, {'n': '2', 'q': 'O Ginásio possui indicação de sua lotação máxima em local visível ao público?'}, {'n': '3', 'q': 'O Ginásio esportivo possui alvará de funcionamento atualizado?'}, {'n': '4', 'q': 'Existe responsável designado para a gestão ou supervisão do Ginásio?'}, {'n': '5', 'q': 'Há planejamento formal das ações e programações esportivas que serão realizadas no Ginásio neste exercício?'}, {'n': '6', 'q': 'O Ginásio esportivo é utilizado por projetos públicos, escolas, associações ou coletivos locais?'}, {'n': '7', 'q': 'O Ginásio esportivo possui seguro patrimonial?'}, {'n': '8', 'q': 'Há sistema de segurança patrimonial e proteção ao público (estrutura de vigilância e segurança)?'}, {'n': '9', 'q': 'O Ginásio possui Auto de Vistoria do Corpo de Bombeiros (AVCB) ou documento equivalente (TAACB ou CLCB) vigente?'}, {'n': '10', 'q': 'O Ginásio possui saídas de emergência?'}, {'n': '11', 'q': 'O Ginásio possui extintores dentro do prazo de validade e em local de fácil acesso?'}, {'n': '12', 'q': 'O Ginásio possui sinalização de emergência?'}, {'n': '13', 'q': 'O Ginásio possui alarme de incêndio?'}, {'n': '14', 'q': 'Há um controle de inventário atualizado dos equipamentos e mobiliários do Ginásio?'}, {'n': '15', 'q': 'Em relação à(s) INSTALAÇÃO(ões), foi detectado, na data da fiscalização, que no Ginásio visitado: (Selecione uma ou mais alternativas)'}, {'n': '16', 'q': 'Há cronograma e evidência de manutenção predial preventiva?'}, {'n': '17', 'q': 'Em relação às exigências de ACESSIBILIDADE, foi detectado, na data da fiscalização, que o Ginásio visitado:'}, {'n': '18', 'q': 'O Ginásio possui estacionamento?'}, {'n': '19', 'q': 'O Ginásio possui sistema de climatização ou refrigeração?'}]}, {'key': 'merenda', 'name': 'Merenda Escolar', 'questions': [{'n': '1', 'q': 'Durante a fiscalização, foram constatados gêneros alimentícios/insumos com data de validade vencida?'}, {'n': '2', 'q': 'As instalações físicas da área de preparo dos alimentos, como piso, paredes e teto possuem revestimento liso, impermeável e lavável?'}, {'n': '3', 'q': 'As instalações físicas da área de preparo dos alimentos são mantidas íntegras, conservadas, livres de rachaduras, trincas, goteiras, vazamentos, infiltrações, bolores, descascamentos, dentre outros?'}, {'n': '4', 'q': 'Há alvará ou licença de funcionamento emitido pela Vigilância Sanitária?'}, {'n': '5', 'q': 'O espaço destinado ao consumo da merenda é adequado?'}, {'n': '6', 'q': 'Há cardápio do dia fixado em local visível, para os alunos?'}, {'n': '7', 'q': 'O cardápio foi elaborado por nutricionista?'}, {'n': '8', 'q': 'O(a) nutricionista responsável elaborou as Fichas Técnicas de Preparo (Documento individual para cada alimento, indicando o tipo – arroz, bife, salada, etc., sua composição nutricional e modo de preparo)?'}, {'n': '9', 'q': 'A merenda fornecida no dia é a mesma do cardápio?'}, {'n': '10', 'q': 'Nos cardápios há previsão de oferta de refeições contendo doces ou preparados doces superior a duas vezes por semana?'}, {'n': '11', 'q': 'Há separação de amostras para o controle da merenda fornecida?'}, {'n': '12', 'q': 'O serviço de merendeira é próprio ou terceirizado?'}, {'n': '13', 'q': 'As merendeiras estavam adequadamente vestidas, com avental, touca, sapatos antiderrapantes e, quando necessário, luvas?'}, {'n': '14', 'q': 'Existe o CAE - Conselho de Alimentação Escolar no Município?'}, {'n': '15', 'q': 'Há registro sobre a última fiscalização do CAE?'}, {'n': '16', 'q': 'A escola possui AVCB – Auto de Vistoria do Corpo de Bombeiros dentro do prazo de validade?'}, {'n': '17', 'q': 'A última desinsetização foi feita há menos de 6 (seis) meses?'}, {'n': '18', 'q': 'A última desratização foi feita há menos de 6 (seis) meses?'}, {'n': '19', 'q': 'É realizada a limpeza e higienização periódica das caixas d’água?'}, {'n': '20', 'q': 'Há registro sobre a última limpeza e higienização das caixas d’água?'}, {'n': '21', 'q': 'As instalações físicas da área de armazenamento dos alimentos, como piso, paredes e prateleiras possuem revestimento liso, impermeável e lavável?'}, {'n': '22', 'q': 'As portas e janelas das áreas de armazenamento e preparo dos alimentos possuem telas milimetradas?'}, {'n': '23', 'q': 'Os alimentos estão estocados adequadamente?'}, {'n': '24', 'q': 'No local há termômetro para aferição da adequação da temperatura dos produtos sob congelamento?'}, {'n': '25', 'q': 'Há controle de itens estocados?'}]}]


PORT = int(os.environ.get('PORT', 8080))
SCHEMA_LOCK = Lock()
SCHEMA_READY = False
SCHEMA_ERROR = None

ESCOLAS_EDUCACAO = [
    'E.M. Alfredo Volpi', 'E.M. Almeida Júnior', 'E.M. Anita Malfatti',
    'E.M. Antonio Federzoni', 'E.M. Antonio Muniz', 'E.M. Cândido Portinari',
    'E.M. Castro Alves', 'E.M. Clarice Lispector', 'E.M. Eliane Maria de Paula Oliveira',
    'E.M. Fernando Pessoa', 'E.M. Graciliano Ramos', 'E.M. Vereador Heitor Hartmann',
    'E.M. João Guimarães Rosa', 'E.M. Lima Barreto', 'E.M. Monteiro Lobato',
    'E.M. Olavo Bilac', 'E.M. Radialista Jaime Gonçalves', 'E.M. Ruth Rocha',
    'E.M. Sonia Regina Francisco de Oliveira', 'E.M. Tatiana Belinky', 'E.M. Vinícius de Moraes',
    'E.M. Zélia Gattai', 'E.M. Antônio Pacheco do Nascimento', 'E.M. Cora Coralina',
    'E.M. Edite Pereira de Arruda', 'E.M. Elba Nóbrega Sobral', 'E.M. Érico Veríssimo',
    'E.M. Leonardo da Vinci', 'E.M. Tarsila do Amaral', 'E.M. Vereador Amado Pinto de Santana',
    'E.M. Anísio Spínola Teixeira', 'E.M. Brigadeiro Roberto Brandini',
    'E.M. Carlos Drummond de Andrade', 'E.M. Dr. Francisco Morato',
    'E.M. Dr. Ulisses Silveira Guimarães', 'E.M. Egon Schaden', 'E.M. Fanny Goldberg',
    'E.M. Giuliano Cecchettini', 'E.M. Isabel Lupianhes Romera Ryan',
    'E.M. Machado de Assis', 'E.M. Padre Luiz Sérgio Pacheco do Nascimento',
    'E.M. Paulo Freire', 'E.M. Pref. Bezerra Sanches', 'E.M. Profa Hosue Morita Aoki',
    'E.M. Profa Lairce dos Santos Lupianha', 'E.M. Profa Tânia Fernandes',
    'E.M. Sandra Regina de Oliveira', 'E.M. Vanda Terezinha Nalin',
    'E.M. Profa Hely Mara da Silva',
]

SISTEMAS = [
    ('Contratos', 'Monitoramento e amostragem de contratos.', 'https://prefeitura-contratos.onrender.com', '/static/contratual.png', '#0f766e'),
    ('Balanços', 'Balanços orçamentário, patrimonial e financeiro.', 'https://balancos.onrender.com', '/static/balancos.png', '#1d4ed8'),
    ('Receitas e Despesas', 'Acompanhamento de receitas, despesas e alertas.', 'https://controle-interno-cdrm.onrender.com', '/static/receita_despesa.png', '#b45309'),
]


def database_connection():
    dsn = os.environ.get('DATABASE_URL', '').strip()
    if not dsn:
        raise RuntimeError('DATABASE_URL não está disponível no ambiente.')
    parsed = urlparse(dsn)
    database = parsed.path.lstrip('/')
    if not parsed.hostname or not database:
        raise RuntimeError('DATABASE_URL inválida.')
    return pymysql.connect(
        host=parsed.hostname,
        port=parsed.port or 3306,
        user=unquote(parsed.username or ''),
        password=unquote(parsed.password or ''),
        database=database,
        charset='utf8mb4',
        cursorclass=DictCursor,
        autocommit=True,
        ssl={'ssl': {}},
        connect_timeout=8,
        read_timeout=15,
        write_timeout=15,
    )


def initialize_database():
    global SCHEMA_READY, SCHEMA_ERROR
    if SCHEMA_READY:
        return True
    with SCHEMA_LOCK:
        if SCHEMA_READY:
            return True
        try:
            conn = database_connection()
            with conn.cursor() as cur:
                cur.execute('''
                    CREATE TABLE IF NOT EXISTS fiscalizacoes_in_loco (
                        id BIGINT AUTO_INCREMENT PRIMARY KEY,
                        ano SMALLINT NOT NULL,
                        questionario VARCHAR(80) NOT NULL,
                        unidade VARCHAR(255) NOT NULL,
                        criado_em DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        atualizado_em DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                        INDEX idx_fiscalizacao_ano (ano),
                        INDEX idx_fiscalizacao_questionario (questionario)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
                ''')
                cur.execute('''
                    CREATE TABLE IF NOT EXISTS fiscalizacao_respostas (
                        id BIGINT AUTO_INCREMENT PRIMARY KEY,
                        fiscalizacao_id BIGINT NOT NULL,
                        pergunta_numero VARCHAR(12) NOT NULL,
                        pergunta TEXT NOT NULL,
                        resposta TEXT NULL,
                        observacao TEXT NULL,
                        atualizado_em DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                        UNIQUE KEY uq_fiscalizacao_pergunta (fiscalizacao_id, pergunta_numero),
                        CONSTRAINT fk_respostas_fiscalizacao FOREIGN KEY (fiscalizacao_id)
                            REFERENCES fiscalizacoes_in_loco(id) ON DELETE CASCADE
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
                ''')
                cur.execute('''
                    CREATE TABLE IF NOT EXISTS fiscalizacao_fotos (
                        id BIGINT AUTO_INCREMENT PRIMARY KEY,
                        fiscalizacao_id BIGINT NOT NULL,
                        links TEXT NULL,
                        atualizado_em DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                        UNIQUE KEY uq_fotos_fiscalizacao (fiscalizacao_id),
                        CONSTRAINT fk_fotos_fiscalizacao
                            FOREIGN KEY (fiscalizacao_id) REFERENCES fiscalizacoes_in_loco(id) ON DELETE CASCADE
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
                ''')
            conn.close()
            SCHEMA_READY = True
            SCHEMA_ERROR = None
            return True
        except Exception as exc:
            SCHEMA_ERROR = str(exc)
            return False


def get_or_create_fiscalizacao(context):
    if context.get('id'):
        return context['id']
    if not initialize_database():
        raise RuntimeError(SCHEMA_ERROR or 'Não foi possível acessar o banco.')
    year = int(context['year'].value or datetime.now().year)
    unit = (context['unit'].value or '').strip()
    if not unit:
        raise ValueError('Informe a escola ou a unidade antes de responder.')
    conn = database_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                'INSERT INTO fiscalizacoes_in_loco (ano, questionario, unidade) VALUES (%s, %s, %s)',
                (year, context['questionnaire']['name'], unit),
            )
            context['id'] = cur.lastrowid
            return context['id']
    finally:
        conn.close()


def save_answer(context, question, answer, observation):
    if not answer and not observation:
        return
    try:
        fiscalizacao_id = get_or_create_fiscalizacao(context)
        conn = database_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    '''INSERT INTO fiscalizacao_respostas
                       (fiscalizacao_id, pergunta_numero, pergunta, resposta, observacao)
                       VALUES (%s, %s, %s, %s, %s)
                       ON DUPLICATE KEY UPDATE
                           resposta = VALUES(resposta), observacao = VALUES(observacao),
                           pergunta = VALUES(pergunta), atualizado_em = CURRENT_TIMESTAMP''',
                    (fiscalizacao_id, question['n'], question['q'], answer or None, observation or None),
                )
        finally:
            conn.close()
    except Exception as exc:
        context['last_error'] = str(exc)


def save_photo_links(context, links):
    if not links and not context.get('id'):
        return
    try:
        fiscalizacao_id = get_or_create_fiscalizacao(context)
        conn = database_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    '''INSERT INTO fiscalizacao_fotos (fiscalizacao_id, links) VALUES (%s, %s)
                       ON DUPLICATE KEY UPDATE links = VALUES(links), atualizado_em = CURRENT_TIMESTAMP''',
                    (fiscalizacao_id, links or None),
                )
        finally:
            conn.close()
    except Exception as exc:
        context['last_error'] = str(exc)


def question_control(question):
    text = question['q'].lower()
    if any(word in text for word in ('nome ', 'cargo ', 'quantos ', 'número de matrículas', 'informe a forma')):
        return 'input'
    if 'capacidade' in text or 'lotação máxima' in text:
        return 'capacity'
    if 'frequência do inventário' in text:
        return 'frequency'
    if 'etapa(s) de ensino' in text:
        return 'education_stage'
    if 'oferta turno' in text:
        return 'shift'
    if 'imóvel onde' in text:
        return 'property'
    if 'quadra esportiva' in text:
        return 'court'
    if 'serviço de merendeira' in text:
        return 'merenda_service'
    if any(word in text for word in ('controle de estoque', 'identificar', 'quais ', 'indicar', 'instalação(ões)', 'exigências de acessibilidade')):
        return 'multiple'
    return 'yes_no'


def answer_options(control_type):
    options = {
        'yes_no': ['Sim', 'Não', 'Não se aplica'],
        'capacity': ['Até 50 pessoas', 'De 51 a 100 pessoas', 'De 101 a 200 pessoas', 'De 201 a 500 pessoas', 'De 501 a 1000 pessoas', 'Acima de 1000 pessoas'],
        'frequency': ['Mensal', 'Semestral', 'Anual', 'Outro', 'Não elaborado'],
        'education_stage': ['Educação Infantil (Creche/Pré-Escola)', 'Ensino Fundamental - Anos Iniciais', 'Observações'],
        'shift': ['Parcial (inferior a 7 horas)', 'Integral (acima de 7 horas)'],
        'property': ['Próprio', 'Cedido'],
        'court': ['Coberta', 'Descoberta', 'Não há'],
        'merenda_service': ['Próprio', 'Terceirizado'],
        'multiple': ['Conforme', 'Não conforme', 'Não se aplica'],
    }
    return options.get(control_type, options['yes_no'])


def notify_save(context, message='Resposta salva no banco de dados.'):
    if context.get('last_error'):
        ui.notify(f'Não foi possível salvar: {context["last_error"]}', type='negative', timeout=7000)
        context['last_error'] = None
    else:
        ui.notify(message, type='positive', timeout=2200)


def render_questionnaire(questionnaire):
    context = {
        'questionnaire': questionnaire,
        'id': None,
        'year': None,
        'unit': None,
        'answers': {},
        'photo_links': None,
        'last_error': None,
    }
    with ui.column().classes('w-full gap-4'):
        with ui.card().classes('w-full p-5 bg-blue-50 border border-blue-100'):
            ui.label(f'Identificação da fiscalização — {questionnaire["name"]}').classes('text-lg font-bold text-blue-950')
            with ui.row().classes('w-full gap-4 items-end flex-wrap mt-3'):
                context['year'] = ui.number('Ano da fiscalização', value=datetime.now().year, min=2000, max=2100, precision=0).classes('w-48')
                if questionnaire['key'] == 'educacao':
                    context['unit'] = ui.select(ESCOLAS_EDUCACAO, label='Escola visitada', with_input=True).classes('min-w-[280px] flex-1')
                else:
                    context['unit'] = ui.input('Unidade / local fiscalizado').classes('min-w-[280px] flex-1')
            ui.label('Cada resposta e observação preenchida é gravada automaticamente.').classes('text-xs text-blue-800 mt-2')

        progress = ui.label(f'0 de {len(questionnaire["questions"])} perguntas respondidas').classes('text-sm font-semibold text-slate-600')
        controls = []

        def update_progress():
            answered = sum(1 for item in context['answers'].values() if item.get('answer') or item.get('observation'))
            progress.text = f'{answered} de {len(questionnaire["questions"])} perguntas respondidas'

        def persist_question(question, answer=None, observation=None):
            item = context['answers'].setdefault(question['n'], {'answer': '', 'observation': ''})
            if answer is not None:
                item['answer'] = answer
            if observation is not None:
                item['observation'] = observation
            update_progress()
            if item['answer'] or item['observation']:
                save_answer(context, question, item['answer'], item['observation'])
                if context.get('last_error'):
                    notify_save(context, 'Erro ao gravar')

        for question in questionnaire['questions']:
            control_type = question_control(question)
            context['answers'][question['n']] = {'answer': '', 'observation': ''}
            with ui.card().classes('w-full p-4 border border-slate-200 shadow-sm'):
                ui.label(f'{question["n"]}. {question["q"]}').classes('font-semibold text-slate-800 leading-6')
                if control_type == 'input':
                    control = ui.input('Resposta').classes('w-full mt-3').props('outlined dense')
                elif control_type == 'multiple':
                    control = ui.select(answer_options(control_type), label='Resposta', multiple=True).classes('w-full mt-3')
                else:
                    control = ui.select(answer_options(control_type), label='Resposta').classes('w-full mt-3')
                observation = ui.textarea('Observação').classes('w-full mt-3').props('outlined autogrow')
                controls.append((question, control, observation))
                control.on_value_change(lambda event, q=question: persist_question(q, answer=event.value if not isinstance(event.value, list) else ', '.join(event.value)))
                observation.on_value_change(lambda event, q=question: persist_question(q, observation=event.value or ''))

        with ui.card().classes('w-full p-5 bg-amber-50 border border-amber-200'):
            ui.label('Links das fotos da fiscalização').classes('font-bold text-amber-900')
            ui.label('Cole um link por linha (Google Drive, OneDrive ou outro endereço acessível).').classes('text-xs text-amber-800 mt-1')
            photos = ui.textarea('Links de fotos').classes('w-full mt-3').props('outlined autogrow')
            context['photo_links'] = photos
            photos.on_value_change(lambda event: save_photo_links(context, event.value or ''))
            ui.button('Salvar questionário', icon='save', on_click=lambda: save_all(context, controls)).classes('bg-blue-900 text-white font-bold mt-3').props('no-caps')


def save_all(context, controls):
    if not context['unit'].value:
        ui.notify('Informe a escola ou a unidade antes de salvar.', type='warning')
        return
    for question, control, observation in controls:
        answer = control.value
        if isinstance(answer, list):
            answer = ', '.join(answer)
        save_answer(context, question, answer or '', observation.value or '')
    save_photo_links(context, context['photo_links'].value or '')
    notify_save(context, 'Questionário salvo no banco de dados.')


@ui.page('/')
def root_page():
    ui.navigate.to('/main.py')


@ui.page('/main.py')
def main_page():
    ui.colors(primary='#1e3a8a')
    with ui.header().classes('bg-blue-950 text-white p-4 flex justify-between items-center shadow-lg'):
        with ui.row().classes('items-center gap-3'):
            ui.icon('account_balance', size='32px').classes('text-blue-300')
            ui.label('Sistema de Controle Interno').classes('text-2xl font-bold tracking-wide')
        ui.label('Acesso direto').classes('text-sm text-blue-200 hidden sm:block')

    with ui.column().classes('w-full p-6 max-w-7xl mx-auto items-center'):
        with ui.column().classes('text-center my-6'):
            ui.label('Módulos do Controle Interno').classes('text-3xl font-extrabold text-gray-800 mb-2')
            ui.label('Selecione o sistema ou inicie uma fiscalização in loco.').classes('text-base text-gray-600')
        with ui.grid().classes('w-full grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 my-4 max-w-7xl'):
            for name, description, url, logo, color in SISTEMAS:
                with ui.link(target=url, new_tab=True).classes('no-underline w-full'):
                    with ui.card().classes('p-6 flex flex-col items-center justify-between shadow-md hover:shadow-2xl transition-all duration-300 rounded-xl border border-gray-100 h-full w-full'):
                        with ui.column().classes('w-full h-44 items-center justify-center mb-2 overflow-hidden'):
                            ui.image(logo).props('fit=contain').classes('w-full h-full')
                        ui.label(name).classes('text-base font-semibold text-gray-800 text-center mb-1')
                        ui.label(description).classes('text-sm text-gray-500 text-center mb-6 flex-grow')
                        ui.button('Acessar Sistema ↗').classes('w-full text-white font-bold py-2 rounded-lg shadow-sm pointer-events-none').style(f'background-color: {color}')
            with ui.link(target='/fiscalizacao').classes('no-underline w-full'):
                with ui.card().classes('p-6 flex flex-col items-center justify-between shadow-md hover:shadow-2xl transition-all duration-300 rounded-xl border border-gray-100 h-full w-full'):
                    with ui.column().classes('w-full h-44 items-center justify-center mb-2'):
                        ui.icon('fact_check', size='90px').classes('text-blue-900')
                    ui.label('Fiscalização in loco').classes('text-base font-semibold text-gray-800 text-center mb-1')
                    ui.label('Questionários de visitas, observações e links de fotos.').classes('text-sm text-gray-500 text-center mb-6 flex-grow')
                    ui.button('Abrir fiscalização').classes('w-full bg-blue-900 text-white font-bold py-2 rounded-lg shadow-sm pointer-events-none').props('no-caps')

    with ui.footer().classes('bg-gray-100 text-gray-600 p-4 text-center text-sm border-t mt-12'):
        ui.label('Sistema de Controle Interno — Francisco Morato © 2026')


@ui.page('/fiscalizacao')
def fiscalizacao_page():
    ui.colors(primary='#1e3a8a')
    if not initialize_database():
        with ui.element('div').classes('w-full bg-red-100 text-red-900 p-3'):
            ui.label(f'Banco indisponível: {SCHEMA_ERROR}')

    with ui.header().classes('bg-blue-950 text-white p-4 flex justify-between items-center shadow-lg'):
        with ui.row().classes('items-center gap-3'):
            ui.icon('fact_check', size='32px').classes('text-blue-300')
            ui.label('Fiscalização in loco').classes('text-2xl font-bold tracking-wide')
        ui.button('Voltar', icon='arrow_back', on_click=lambda: ui.navigate.to('/main.py')).props('flat no-caps color=white')

    with ui.column().classes('w-full max-w-7xl mx-auto p-4 sm:p-6'):
        ui.label('Questionários de fiscalização').classes('text-3xl font-extrabold text-slate-800')
        ui.label('Preencha as respostas durante a visita. Cada alteração é registrada no banco de dados.').classes('text-slate-600 mt-1 mb-5')
        with ui.tabs().classes('w-full bg-white rounded-t-xl shadow-sm overflow-x-auto') as tabs:
            tab_items = [ui.tab(item['name'], icon='assignment') for item in QUESTIONNAIRES]
        with ui.tab_panels(tabs, value=tab_items[0]).classes('w-full bg-white rounded-b-xl shadow-sm p-3 sm:p-6'):
            for item, tab in zip(QUESTIONNAIRES, tab_items):
                with ui.tab_panel(tab).classes('p-0'):
                    render_questionnaire(item)


if __name__ in {'__main__', '__mp_main__'}:
    ui.run(
        host='0.0.0.0',
        port=PORT,
        reload=False,
        title='Sistema de Controle Interno',
        storage_secret=os.getenv('STORAGE_SECRET', 'controle-interno-secret-2026'),
    )
