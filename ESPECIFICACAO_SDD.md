# Especificação SDD — TaskFlow

## 1. Visão do produto
TaskFlow é uma aplicação web responsiva para organização individual de tarefas. O MVP permite registrar, consultar, filtrar, atualizar e remover tarefas.

## 2. Personas e objetivo
- Pessoa usuária: deseja registrar atividades, definir prioridade e prazo e acompanhar o andamento.
- Objetivo: reduzir dispersão das tarefas e tornar o estado do trabalho visível em um painel simples.

## 3. Requisitos funcionais
| ID | Requisito | Critério de aceite |
|---|---|---|
| RF01 | Criar tarefa | Ao informar título válido, a tarefa é persistida e aparece na lista. |
| RF02 | Consultar tarefas | A tela lista tarefas e apresenta indicadores agregados. |
| RF03 | Buscar tarefas | A busca considera título e descrição, sem diferenciar maiúsculas/minúsculas conforme SQLite. |
| RF04 | Filtrar tarefas | É possível filtrar por status e prioridade. |
| RF05 | Atualizar status | A pessoa usuária pode alternar entre Pendente, Em andamento e Concluída. |
| RF06 | Excluir tarefa | A tarefa é removida após confirmação no navegador. |
| RF07 | Consultar saúde | GET /health retorna JSON com status ok. |

## 4. Requisitos não funcionais
- RNF01 — Usabilidade: interface responsiva para desktop e dispositivos móveis.
- RNF02 — Manutenibilidade: rotas, templates e estilos separados.
- RNF03 — Integridade: campos de prioridade e status limitados por validação na aplicação e CHECK no SQLite.
- RNF04 — Portabilidade: execução via WSGI/Gunicorn e configuração por variáveis de ambiente.
- RNF05 — Segurança básica: consultas parametrizadas, validação de entrada e chave de sessão configurável.
- RNF06 — Desempenho: operações CRUD síncronas adequadas ao volume demonstrativo do MVP.

## 5. Regras de negócio
- RN01: título da tarefa é obrigatório.
- RN02: prioridade aceita apenas Baixa, Média ou Alta.
- RN03: status aceita apenas Pendente, Em andamento ou Concluída.
- RN04: a data de prazo é opcional.
- RN05: uma tarefa excluída deixa de aparecer na consulta e nos indicadores.
- RN06: indicadores são calculados a partir dos registros persistidos.

## 6. Modelo de dados
Entidade Tarefa:
- id: inteiro, chave primária autoincremental.
- title: texto obrigatório, até 120 caracteres na interface.
- description: texto opcional.
- priority: enum lógico {Baixa, Média, Alta}; padrão Média.
- status: enum lógico {Pendente, Em andamento, Concluída}; padrão Pendente.
- due_date: data opcional em ISO-8601.
- created_at: data/hora de criação em ISO-8601.

## 7. Contratos HTTP
| Método | Rota | Uso | Resposta |
|---|---|---|---|
| GET | / | Painel, busca e filtros | HTML 200 |
| POST | /tasks | Criar tarefa | Redireciona para / |
| POST | /tasks/{id}/update | Atualizar status | Redireciona para / |
| POST | /tasks/{id}/delete | Excluir tarefa | Redireciona para / |
| GET | /health | Health check | JSON 200 |

## 8. Critérios de aceite do MVP
- CA01: criar uma tarefa com título gera registro visível.
- CA02: enviar título vazio não cria registro e apresenta mensagem.
- CA03: alterar status atualiza o registro e os indicadores.
- CA04: filtrar por status/prioridade retorna somente correspondências.
- CA05: busca por termo encontra ocorrências em título ou descrição.
- CA06: excluir tarefa remove registro da lista.
- CA07: endpoint /health informa status ok.

## 9. Plano de testes
- CT01: GET / retorna 200.
- CT02: POST /tasks com título válido cria tarefa.
- CT03: POST /tasks com título vazio não cria tarefa.
- CT04: atualização aceita status válido.
- CT05: atualização rejeita status inválido.
- CT06: exclusão remove tarefa.
- CT07: GET /health retorna {"status":"ok"}.

## 10. Prompt-base utilizado para geração assistida por IA
"Atue como engenheiro de software. Implemente um MVP web chamado TaskFlow em Flask e SQLite a partir desta especificação. Separe backend, templates e CSS; implemente CRUD de tarefas, busca, filtros, indicadores, validação de status/prioridade, endpoint de health check e configuração compatível com Gunicorn/Render. Não invente funcionalidades fora do escopo. Ao final, forneça instruções de execução e testes verificáveis."

## 11. Decomposição de trabalho orientada por especificação
1. Criar estrutura Flask e configuração.
2. Modelar tabela tasks e inicialização idempotente.
3. Implementar leitura, busca, filtros e métricas.
4. Implementar criação, atualização e exclusão.
5. Construir interface responsiva e feedback visual.
6. Preparar execução WSGI e manifesto Render.
7. Executar testes de fumaça e validar critérios de aceite.

## 12. Limites conhecidos
MVP individual sem autenticação, colaboração, anexos, notificações, recorrência ou sincronização multiusuário. SQLite no disco efêmero gratuito do Render não garante retenção permanente; recomenda-se disco persistente ou PostgreSQL antes de uso real.
